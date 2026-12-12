"""VedikaClient(sandbox=True): the keyless quickstart path (row MS-05)."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from vedika.client import VedikaClient


class _Recorder:
    def __init__(self):
        self.requests = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def _record(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length", 0) or 0))
                outer.requests.append({"method": self.command, "path": self.path, "headers": dict(self.headers), "body": raw})
                payload = b'{"success": true, "data": {"ascendant": "Pisces"}}'
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            do_GET = do_POST = _record

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = "http://127.0.0.1:%d" % self.server.server_address[1]


@pytest.fixture
def server():
    rec = _Recorder()
    yield rec
    rec.server.shutdown()


BIRTH = {"datetime": "1990-05-15T10:30:00", "latitude": 28.6139, "longitude": 77.2090, "timezone": "+05:30"}


def test_sandbox_client_needs_no_key_and_sends_none(server, monkeypatch):
    monkeypatch.setenv("VEDIKA_API_KEY", "vk_live_should_never_travel")
    client = VedikaClient(base_url=server.url, sandbox=True)
    assert client.api_key is None
    client._request("POST", "/v2/astrology/birth-chart", data=BIRTH)
    sent = server.requests[0]
    assert sent["path"] == "/sandbox/astrology/birth-chart"
    lowered = {k.lower(): v for k, v in sent["headers"].items()}
    assert "authorization" not in lowered and "x-api-key" not in lowered
    assert json.loads(sent["body"])["latitude"] == 28.6139


def test_explicit_key_is_dropped_in_sandbox_mode(server):
    client = VedikaClient(api_key="vk_live_abc", base_url=server.url, sandbox=True)
    client._request("GET", "/v2/astrology/panchang", params={"latitude": 28.6})
    sent = server.requests[0]
    assert sent["path"].startswith("/sandbox/astrology/panchang")
    assert "authorization" not in {k.lower() for k in sent["headers"]}


def test_sandbox_refuses_calls_with_no_sandbox_route(server):
    client = VedikaClient(base_url=server.url, sandbox=True)
    with pytest.raises(ValueError, match="no sandbox route"):
        client._request("POST", "/api/v1/astrology/query", data={})
    with pytest.raises(ValueError, match="no sandbox route"):
        client._request("GET", "/api/v1/usage/wallet")
    assert server.requests == []


def test_default_client_still_requires_a_key_and_sends_it(server, monkeypatch):
    monkeypatch.delenv("VEDIKA_API_KEY", raising=False)
    from vedika.exceptions import AuthenticationError

    with pytest.raises(AuthenticationError):
        VedikaClient(base_url=server.url)
    client = VedikaClient(api_key="vk_live_abc", base_url=server.url)
    client._request("POST", "/v2/astrology/birth-chart", data=BIRTH)
    sent = server.requests[0]
    assert sent["path"] == "/v2/astrology/birth-chart"
    assert sent["headers"]["Authorization"] == "Bearer vk_live_abc"


def test_production_origin_with_sandbox_flag_is_accepted():
    client = VedikaClient(sandbox=True)
    assert client.base_url == "https://api.vedika.io"
    assert client.sandbox is True
