"""Sandbox client error handling and guards (row MS-05 review fixes)."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from vedika.client import VedikaClient
from vedika.exceptions import (
    RateLimitError,
    ValidationError,
    VedikaAPIError,
)

BIRTH = {"datetime": "1990-05-15T10:30:00", "latitude": 28.6139, "longitude": 77.2090, "timezone": "+05:30"}


class _ErrorServer:
    def __init__(self, status, message):
        self.requests = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def _reply(self):
                length = int(self.headers.get("Content-Length", 0) or 0)
                self.rfile.read(length)
                outer.requests.append(self.path)
                payload = json.dumps({"success": False, "message": message}).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            do_GET = do_POST = _reply

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = "http://127.0.0.1:%d" % self.server.server_address[1]


def _serve(status, message="Sandbox says no"):
    return _ErrorServer(status, message)


@pytest.mark.parametrize(
    "status, expected",
    [(400, VedikaAPIError), (404, VedikaAPIError), (422, ValidationError), (429, RateLimitError)],
)
def test_sandbox_error_raises_typed_exception_not_typeerror(status, expected, monkeypatch):
    monkeypatch.delenv("VEDIKA_API_KEY", raising=False)
    srv = _serve(status)
    try:
        client = VedikaClient(base_url=srv.url, sandbox=True, max_retries=0)
        with pytest.raises(expected) as info:
            client._request("POST", "/v2/astrology/birth-chart", data=BIRTH)
        assert info.value.status_code == status
        assert "Sandbox says no" in str(info.value)
    finally:
        srv.server.shutdown()


def test_keyed_client_still_redacts_its_key_in_error_messages():
    key = "vk_live_se" + "cret123456"
    srv = _serve(400, "bad request for key " + key)
    try:
        client = VedikaClient(api_key=key, base_url=srv.url, max_retries=0)
        with pytest.raises(VedikaAPIError) as info:
            client._request("POST", "/v2/astrology/birth-chart", data=BIRTH)
        assert key not in str(info.value)
        assert "[REDACTED]" in str(info.value)
    finally:
        srv.server.shutdown()


def test_sandbox_stream_is_refused_before_any_request():
    srv = _serve(401)
    try:
        client = VedikaClient(base_url=srv.url, sandbox=True)
        with pytest.raises(ValueError, match="no sandbox route"):
            list(client.ask_question_stream("when will I marry?", BIRTH))
        assert srv.requests == []
    finally:
        srv.server.shutdown()


def test_sandbox_voice_is_refused_before_any_request():
    srv = _serve(401)
    try:
        client = VedikaClient(base_url=srv.url, sandbox=True)
        with pytest.raises(ValueError, match="no sandbox route"):
            client.ask_voice(b"RIFF....WAVE")
        assert srv.requests == []
    finally:
        srv.server.shutdown()
