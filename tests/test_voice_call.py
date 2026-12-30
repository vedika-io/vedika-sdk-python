"""Live voice call links: the request the SDK sends, and the persona on a voice question."""

import inspect
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from vedika.client import VedikaClient
from vedika.exceptions import VedikaAPIError
from vedika.voice_call import voice_call_body

LINK = {
    "url": "wss://voice.example.invalid",
    "token": "header.payload.signature",
    "room": "vc-00000000-0000-4000-8000-000000000001",
    "expiresAt": "2027-01-15T08:10:00Z",
    "tier": "vedika-voice-expressive",
}
BIRTH = {"datetime": "1990-05-15T10:30:00+05:30", "latitude": 28.6139, "longitude": 77.209}


class _Server:
    """A local API that records each request and answers from `answer(path)`."""

    def __init__(self, answer):
        self.requests = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length", 0) or 0))
                outer.requests.append({"path": self.path, "headers": dict(self.headers), "body": raw})
                status, content_type, payload = answer(self.path)
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def client(self, **options):
        port = self.server.server_address[1]
        return VedikaClient(api_key="vk_test_local", base_url=f"http://127.0.0.1:{port}", **options)

    def close(self):
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def api():
    """Start local APIs; every one is stopped when the test ends."""
    started = []

    def make(answer):
        started.append(_Server(answer))
        return started[-1]

    yield make
    for server in started:
        server.close()


def _json_answer(status, body):
    return lambda path: (status, "application/json", json.dumps(body).encode())


def test_create_voice_call_posts_camel_case_and_returns_the_parsed_link(api):
    server = api(_json_answer(200, LINK))
    link = server.client().create_voice_call(
        tier="vedika-voice-turbo",
        language="hi",
        conversation_id="conv-1",
        birth=BIRTH,
        ttl_seconds=600,
        agent="agent-1",
        voice="kabir",
        model="turbo-3",
        speed=1.1,
        stability=0.4,
        volume=1.2,
        variables={"name": "आशा"},
        show=["chart", "card"],
    )
    assert link == LINK
    assert len(server.requests) == 1
    sent = server.requests[0]
    assert sent["path"] == "/api/v1/voice/call"
    assert sent["headers"]["Content-Type"].startswith("application/json")
    assert json.loads(sent["body"]) == {
        "tier": "vedika-voice-turbo",
        "language": "hi",
        "conversationId": "conv-1",
        "birth": BIRTH,
        "ttlSeconds": 600,
        "agent": "agent-1",
        "voice": "kabir",
        "model": "turbo-3",
        "speed": 1.1,
        "stability": 0.4,
        "volume": 1.2,
        "variables": {"name": "आशा"},
        "show": ["chart", "card"],
    }


def test_create_voice_call_omits_every_field_left_as_none(api):
    server = api(_json_answer(200, LINK))
    server.client().create_voice_call()
    server.client().create_voice_call(language="hi", ttl_seconds=60)
    assert [json.loads(r["body"]) for r in server.requests] == [{}, {"language": "hi", "ttlSeconds": 60}]


def test_voice_call_body_keeps_falsy_values_that_are_not_none():
    assert voice_call_body(language="", ttl_seconds=0, birth={}) == {"language": "", "ttlSeconds": 0, "birth": {}}
    assert voice_call_body() == {}


def test_create_voice_call_sends_only_the_fields_the_call_route_accepts():
    # The route refuses unknown fields with 400, so the method takes exactly its fields.
    params = list(inspect.signature(VedikaClient.create_voice_call).parameters)
    assert params == [
        "self", "tier", "language", "conversation_id", "birth", "ttl_seconds", "agent", "voice", "model", "speed",
        "stability", "volume", "variables", "show",
    ]
    every = voice_call_body("t", "hi", "conv", {"datetime": "x"}, 60)
    assert sorted(every) == ["birth", "conversationId", "language", "tier", "ttlSeconds"]


def test_a_key_at_its_live_link_limit_gets_the_429_with_its_code(api):
    refusal = {"error": {"code": "VOICE_CALL_LIMIT", "message": "This key already has 3 live call links."}}
    server = api(_json_answer(429, refusal))
    with pytest.raises(VedikaAPIError) as raised:
        server.client(max_retries=0).create_voice_call()
    assert raised.value.status_code == 429
    assert raised.value.code == "VOICE_CALL_LIMIT"
    assert len(server.requests) == 1


def test_a_bad_ttl_is_the_apis_400_with_its_code(api):
    refusal = {"error": {"code": "INVALID_TTL", "message": "ttlSeconds must be 60 to 3600."}}
    server = api(_json_answer(400, refusal))
    with pytest.raises(VedikaAPIError) as raised:
        server.client().create_voice_call(ttl_seconds=5)
    assert raised.value.status_code == 400
    assert raised.value.code == "INVALID_TTL"


def test_the_sandbox_client_has_no_call_route_and_sends_nothing():
    with pytest.raises(ValueError, match="no sandbox route"):
        VedikaClient(sandbox=True).create_voice_call()


@pytest.fixture
def wav_api(api):
    return api(lambda path: (200, "audio/wav", b"RIFF-test-audio"))


def test_ask_voice_sends_the_persona_header_only_when_given(wav_api):
    client = wav_api.client()
    client.ask_voice(b"audio-bytes", persona="maitri")
    client.ask_voice(b"audio-bytes")
    with_persona, without = wav_api.requests
    assert with_persona["path"] == "/api/v1/voice"
    assert with_persona["headers"]["x-vedika-voice-persona"] == "maitri"
    assert "x-vedika-voice-persona" not in {name.lower() for name in without["headers"]}
    # The upload still sets its own multipart content type.
    assert with_persona["headers"]["Content-Type"].startswith("multipart/form-data; boundary=")


def test_ask_voice_keeps_its_form_fields(wav_api):
    wav_api.client().ask_voice(
        b"audio-bytes",
        birth_details={"datetime": "1990-05-15T10:30:00+05:30"},
        language="hi",
        include_daily_context=True,
        allow_general=False,
        conversation_id="conv-1",
    )
    body = wav_api.requests[0]["body"]
    for name, value in [
        (b"language", b"hi"),
        (b"includeDailyContext", b"true"),
        (b"allow_general", b"false"),
        (b"conversationId", b"conv-1"),
    ]:
        assert re.search(re.escape(b'name="%s"\r\n\r\n%s\r\n' % (name, value)), body), name
    assert b'name="birthDetails"' in body
    assert b'name="partnerBirthDetails"' not in body


def test_ask_voice_sends_no_tier_field_unless_one_is_given(wav_api):
    # No default tier: a call without a tier is priced by the server's own default, never by a tier
    # this SDK picked for the caller.
    assert inspect.signature(VedikaClient.ask_voice).parameters["tier"].default is None
    wav_api.client().ask_voice(b"audio-bytes")
    assert b'name="tier"' not in wav_api.requests[0]["body"]


def test_ask_voice_still_sends_an_explicit_tier(wav_api):
    wav_api.client().ask_voice(b"audio-bytes", tier="vedika-voice-turbo")
    assert re.search(re.escape(b'name="tier"\r\n\r\nvedika-voice-turbo\r\n'), wav_api.requests[0]["body"])


def test_the_call_link_code_names_no_voice_vendor():
    # Built from pieces so this file does not carry the names either.
    vendors = re.compile("|".join(["Carte" "sia", "Eleven" "Labs", "Open" "AI", "Live" "Kit"]), re.IGNORECASE)
    source = (Path(__file__).resolve().parent.parent / "vedika" / "voice_call.py").read_text(encoding="utf-8")
    assert vendors.findall(source) == []
    assert vendors.findall(VedikaClient.create_voice_call.__doc__) == []
