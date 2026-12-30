"""A caller value never changes which path is called, and the key only travels where it should."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
import requests

from vedika.client import VedikaClient
from vedika.exceptions import InvalidInputError


class _Recorder:
    """A loopback server that keeps every request line and Authorization header it gets."""

    def __init__(self):
        self.seen = []
        self.bodies = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def _record(self):
                outer.bodies.append(self.rfile.read(int(self.headers.get("Content-Length", 0) or 0)))
                outer.seen.append((self.command, self.path, self.headers.get("Authorization")))
                payload = json.dumps({"success": True, "data": {}}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            do_GET = do_POST = do_DELETE = _record

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def close(self):
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def server(monkeypatch):
    for name in ("HTTP_PROXY", "http_proxy", "ALL_PROXY", "all_proxy"):
        monkeypatch.delenv(name, raising=False)
    recorder = _Recorder()
    yield recorder
    recorder.close()


def _client(server, key="vk_test_x"):
    return VedikaClient(api_key=key, base_url=server.url, max_retries=0)


BIRTH = {"datetime": "1990-06-15T14:30:00+05:30", "latitude": 28.6, "longitude": 77.2}

# Every method that puts a single value into the path.
SINGLE = {
    "delete_conversation": lambda c, v: c.delete_conversation(v),
    "extend_conversation": lambda c, v: c.extend_conversation(v),
    "compact_conversation": lambda c, v: c.compact_conversation(v),
    "get_conversation": lambda c, v: c.get_conversation(v),
    "horoscope_sign": lambda c, v: c.get_horoscope(v),
    "horoscope_period": lambda c, v: c.get_horoscope("aries", period=v),
    "western_horoscope_sign": lambda c, v: c.get_horoscope(v, system="western"),
    "prediction": lambda c, v: c.get_prediction(v),
    "western_relationship": lambda c, v: c.get_western_relationship(v, BIRTH, BIRTH),
    "mandala": lambda c, v: c.vastu_mandala_project(v, {}),
    "room": lambda c, v: c.vastu_room(v, {}),
    "placement": lambda c, v: c.vastu_placement(v, {}),
    "audit": lambda c, v: c.vastu_audit(v, {}),
    "score": lambda c, v: c.vastu_score(v, {}),
    "tarot": lambda c, v: c.tarot.draw(v),
    "crystals": lambda c, v: c.crystals.by_zodiac(v),
    "daily_horoscope": lambda c, v: c.daily.horoscope(v),
}

# Methods whose value names an operation and may hold several segments.
ROUTES = {
    "birth_chart": lambda c, v: c.get_birth_chart_v2(v, BIRTH),
    "dasha": lambda c, v: c.get_dasha_v2(v, BIRTH),
    "doshas": lambda c, v: c.get_doshas_v2(v, BIRTH),
    "compatibility": lambda c, v: c.get_compatibility_v2(v, BIRTH, BIRTH),
    "muhurta": lambda c, v: c.get_muhurta_v2(v),
    "ashtakavarga": lambda c, v: c.get_ashtakavarga(v, BIRTH),
    "strength": lambda c, v: c.get_strength(v, BIRTH),
    "numerology": lambda c, v: c.get_numerology_v2(v),
    "vastu": lambda c, v: c.vastu(v, {}),
    "vastu_reference": lambda c, v: c.vastu_reference(v),
}

ALWAYS_BAD = ["..", ".", "", "a\\b", "../memory/x"]


@pytest.mark.parametrize("name", sorted(SINGLE))
@pytest.mark.parametrize("value", ALWAYS_BAD + ["a/b"])
def test_a_single_value_that_would_change_the_path_is_refused_before_sending(server, name, value):
    with pytest.raises(InvalidInputError):
        SINGLE[name](_client(server), value)
    assert server.seen == []


@pytest.mark.parametrize("name", sorted(ROUTES))
@pytest.mark.parametrize("value", ["..", ".", "a\\b", "../memory/x", "a/../b", "a//b"])
def test_an_operation_name_with_a_dot_or_empty_segment_is_refused_before_sending(server, name, value):
    with pytest.raises(InvalidInputError):
        ROUTES[name](_client(server), value)
    assert server.seen == []


def _sent(server, call):
    try:
        call(_client(server))
    except (KeyError, TypeError, AttributeError):
        pass  # the stub's empty answer is not a typed result
    return server.seen[-1][1].split("?", 1)[0]


@pytest.mark.parametrize("call, path", [
    (lambda c: c.delete_conversation("conv_1-a.b~c:d@e"), "/api/v1/conversations/conv_1-a.b~c:d@e"),
    (lambda c: c.get_horoscope("aries", period="weekly"), "/v2/astrology/horoscope/aries/weekly"),
    (lambda c: c.tarot.draw("celtic-cross"), "/v2/tarot/draw/celtic-cross"),
    (lambda c: c.get_numerology_v2("chaldean/life-path"), "/v2/astrology/numerology/chaldean/life-path"),
    (lambda c: c.get_doshas_v2("dosha/grahan", BIRTH), "/v2/astrology/dosha/grahan"),
    (lambda c: c.vastu_reference("/reference/directions/8"), "/v2/astrology/vastu/reference/directions/8"),
    (lambda c: c.vastu("score/overall", {}), "/v2/astrology/vastu/score/overall"),
])
def test_a_valid_value_gives_the_same_url_as_before(server, call, path):
    assert _sent(server, call) == path


# The API refuses an extension with no JSON body (400 INVALID_JSON).
@pytest.mark.parametrize("given, sent", [({}, 24), ({"hours": 72}, 72)])
def test_a_chat_is_kept_for_the_hours_asked(server, given, sent):
    _client(server).extend_conversation("conv_1", **given)
    assert [row[:2] for row in server.seen] == [("POST", "/api/v1/conversations/conv_1/extend")]
    assert json.loads(server.bodies[0]) == {"hours": sent}


def test_a_chat_is_made_smaller_on_its_own_address(server):
    _client(server).compact_conversation("conv_1")
    assert [row[:2] for row in server.seen] == [("POST", "/api/v1/conversations/conv_1/compact")]


@pytest.mark.parametrize("value, encoded", [
    ("a?x=1", "a%3Fx=1"), ("a#b", "a%23b"), ("%2e%2e", "%252e%252e"),
])
def test_url_syntax_in_a_value_stays_inside_its_segment(server, value, encoded):
    _client(server).delete_conversation(value)
    assert server.seen[-1][1] == f"/api/v1/conversations/{encoded}"


@pytest.mark.parametrize("from_env", [False, True])
def test_whitespace_around_the_api_key_is_removed(server, monkeypatch, from_env):
    monkeypatch.delenv("VEDIKA_API_KEY", raising=False)
    key = "vk_test_x\n"
    if from_env:
        monkeypatch.setenv("VEDIKA_API_KEY", key)
    client = _client(server, None if from_env else key)
    client.get_panchang_today()
    assert client.api_key == "vk_test_x"
    assert server.seen[-1][2] == "Bearer vk_test_x"


def test_a_loopback_call_ignores_an_environment_proxy(server, monkeypatch):
    proxy = _Recorder()
    try:
        monkeypatch.setenv("HTTP_PROXY", proxy.url)
        monkeypatch.setenv("http_proxy", proxy.url)
        monkeypatch.delenv("NO_PROXY", raising=False)
        monkeypatch.delenv("no_proxy", raising=False)
        _client(server).get_panchang_today()
    finally:
        proxy.close()
    assert proxy.seen == []
    assert len(server.seen) == 1


def test_the_official_origin_still_uses_the_environment_proxy():
    session = VedikaClient(api_key="vk_test_x").session
    assert isinstance(session, requests.Session) and session.trust_env is True


def test_a_netrc_login_never_takes_the_place_of_the_api_key(tmp_path, monkeypatch):
    netrc = tmp_path / "netrc"
    netrc.write_text("machine api.vedika.io login someone password something\n", encoding="utf-8")
    netrc.chmod(0o600)
    monkeypatch.setenv("NETRC", str(netrc))
    client = VedikaClient(api_key="local-fixture-only")

    sent = client.session.prepare_request(requests.Request("GET", "https://api.vedika.io/health"))

    assert sent.headers["Authorization"] == "Bearer local-fixture-only"
