"""Past calls, saved agents, voices and speech models: what the SDK sends for each."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, urlsplit

import pytest

from vedika.client import VedikaClient
from vedika.exceptions import VedikaAPIError

AGENT = {
    "identity": "You are a patient family astrologer.",
    "name": "Pandit Keshav",
    "tone_directives": ["Speak warmly."],
    "patient": False,
    "variables": {"name": "friend"},
}
AGENT_BODY = {
    "identity": "You are a patient family astrologer.",
    "name": "Pandit Keshav",
    "toneDirectives": ["Speak warmly."],
    "patient": False,
    "variables": {"name": "friend"},
}


def _call(run, status=200, reply=None, retries=0):
    """Make one call against a local API; return its answer and what it was sent."""
    reply = {"success": True} if reply is None else reply
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def _serve(self):
            url = urlsplit(self.path)
            raw = self.rfile.read(int(self.headers.get("Content-Length", 0) or 0))
            requests.append({
                "method": self.command,
                "path": url.path,
                "query": dict(parse_qsl(url.query)),
                "headers": dict(self.headers),
                "body": json.loads(raw) if raw else None,
            })
            payload = json.dumps(reply).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        do_GET = do_POST = do_PUT = do_DELETE = _serve

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        client = VedikaClient(
            api_key="vk_test_local",
            base_url=f"http://127.0.0.1:{server.server_address[1]}",
            max_retries=retries,
        )
        return run(client), requests
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.parametrize("run, method, path", [
    (lambda c: c.list_voice_calls(), "GET", "/api/v1/voice/calls"),
    (lambda c: c.get_voice_call("vc-1"), "GET", "/api/v1/voice/calls/vc-1"),
    (lambda c: c.delete_voice_call("vc-1"), "DELETE", "/api/v1/voice/calls/vc-1"),
    (lambda c: c.list_voice_agents(), "GET", "/api/v1/voice/agents"),
    (lambda c: c.get_voice_agent("vp-1"), "GET", "/api/v1/voice/agents/vp-1"),
    (lambda c: c.create_voice_agent(**AGENT), "POST", "/api/v1/voice/agents"),
    (lambda c: c.update_voice_agent("vp-1", **AGENT), "PUT", "/api/v1/voice/agents/vp-1"),
    (lambda c: c.delete_voice_agent("vp-1"), "DELETE", "/api/v1/voice/agents/vp-1"),
    (lambda c: c.list_voices(), "GET", "/api/v1/voice/voices"),
    (lambda c: c.list_voice_models(), "GET", "/api/v1/voice/models"),
])
def test_each_method_asks_its_route(run, method, path):
    answer, requests = _call(run)
    assert answer == {"success": True}
    (sent,) = requests
    assert (sent["method"], sent["path"], sent["query"]) == (method, path, {})
    assert sent["headers"]["Authorization"] == "Bearer vk_test_local"
    assert bool(sent["headers"].get("Idempotency-Key")) == ((method, path) != ("POST", "/api/v1/voice/agents"))
    assert sent["body"] == (AGENT_BODY if method in ("POST", "PUT") else None)


def test_the_list_sends_every_filter_and_the_cursor():
    _, requests = _call(lambda c: c.list_voice_calls(
        limit=50, cursor="row/9+a", from_date="2026-12-01", to_date="2026-12-31", agent_id="none",
        key_id="k-1", language="hi", tier="vedika-voice-turbo", end_reason="caller-left",
        q="शादी kab", min_wait_ms=0, interrupted=True,
    ))
    assert requests[0]["query"] == {
        "limit": "50", "cursor": "row/9+a", "from": "2026-12-01", "to": "2026-12-31",
        "agentId": "none", "keyId": "k-1", "language": "hi", "tier": "vedika-voice-turbo",
        "endReason": "caller-left", "q": "शादी kab", "minWaitMs": "0", "interrupted": "1",
    }


def test_interrupted_false_is_not_sent():
    _, requests = _call(lambda c: c.list_voice_calls(interrupted=False))
    assert requests[0]["query"] == {}


@pytest.mark.parametrize("run", [
    lambda c: c.get_voice_call("../agents"),
    lambda c: c.delete_voice_agent(""),
    lambda c: c.delete_voice_call("a/b"),
])
def test_an_id_cannot_leave_its_path_segment(run):
    def check(client):
        with pytest.raises((ValueError, VedikaAPIError)):
            run(client)

    _, requests = _call(check)
    assert requests == []


@pytest.mark.parametrize("status, code, run", [
    (404, "VOICE_CALL_NOT_FOUND", lambda c: c.get_voice_call("vc-gone")),
    (403, "KEY_SCOPE_DENIED", lambda c: c.delete_voice_agent("vp-1")),
])
def test_a_refusal_is_the_kits_error_with_its_code(status, code, run):
    with pytest.raises(VedikaAPIError) as caught:
        _call(run, status, {"error": {"code": code, "message": "refused"}})
    assert (caught.value.status_code, caught.value.code) == (status, code)
    assert "refused" in str(caught.value)


HINDI = {"name": "शुल्क सूची", "text": "पूजा की बुकिंग 501 रुपये की है।"}
TOOLS = [{"name": "book_visit", "inputSchema": {"type": "object"}}]
A = "/api/v1/voice/agents/vp-1"


@pytest.mark.parametrize("run, method, path, body", [
    (lambda c: c.list_voice_agent_documents("vp-1"), "GET", f"{A}/documents", None),
    (lambda c: c.add_voice_agent_document("vp-1", **HINDI), "POST", f"{A}/documents", HINDI),
    (lambda c: c.get_voice_agent_document("vp-1", "vd-1"), "GET", f"{A}/documents/vd-1", None),
    (lambda c: c.update_voice_agent_document("vp-1", "vd-1", **HINDI), "PUT", f"{A}/documents/vd-1", HINDI),
    (lambda c: c.delete_voice_agent_document("vp-1", "vd-1"), "DELETE", f"{A}/documents/vd-1", None),
    (lambda c: c.set_voice_agent_tools("vp-1", "https://hooks.example.com/voice", TOOLS, new_secret=True),
     "PUT", f"{A}/tools", {"address": "https://hooks.example.com/voice", "tools": TOOLS, "newSecret": True}),
    (lambda c: c.turn_off_voice_agent_tools("vp-1"), "DELETE", f"{A}/tools", None),
    (lambda c: c.set_voice_agent_own_ai("vp-1", "https://ai.example.com/answer"),
     "PUT", f"{A}/own-ai", {"address": "https://ai.example.com/answer"}),
    (lambda c: c.turn_off_voice_agent_own_ai("vp-1"), "DELETE", f"{A}/own-ai", None),
    (lambda c: c.set_voice_agent_website_limits("vp-1", call_seconds=120),
     "PUT", f"{A}/website-limits", {"callSeconds": 120}),
    (lambda c: c.create_voice_agent("x", max_call_seconds=600),
     "POST", "/api/v1/voice/agents", {"identity": "x", "maxCallSeconds": 600}),
    (lambda c: c.update_voice_agent("vp-1", "x", finish_answers=True),
     "PUT", A, {"identity": "x", "finishAnswers": True}),
])
def test_each_setup_method(run, method, path, body):
    _, requests = _call(run)
    (sent,) = requests
    assert (sent["method"], sent["path"], sent["body"]) == (method, path, body)


@pytest.mark.parametrize("run, times", [
    (lambda c: c.create_voice_agent("x"), 1),
    (lambda c: c.add_voice_agent_document("vp-1", **HINDI), 1),
    (lambda c: c.update_voice_agent("vp-1", "x"), 2),
])
def test_a_create_is_not_sent_again_after_a_server_error(run, times):
    def check(client):
        with pytest.raises(VedikaAPIError):
            run(client)

    _, requests = _call(check, 503, {"success": False, "code": "VOICE_AGENTS_UNAVAILABLE"}, retries=1)
    assert len(requests) == times
