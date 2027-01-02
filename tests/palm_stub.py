"""What the palm tests share: a local server that answers in the API's place, and the replies it gives."""

import base64
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from vedika import VedikaClient

FIXTURES = Path(__file__).parent / "fixtures" / "palmistry"
PHOTO = bytes([0xFF, 0xD8, 0xFF, 0xE0, 0x00, 0x10, 0x4A, 0x46, 0x49, 0x46, 0x00, 0x01])
PHOTO_B64 = base64.b64encode(PHOTO).decode()
ID = "palm_01HZX3K7Q9V5N2M8R4T6W0YBCD"
ID_B = "palm_01HZX3K7Q9V5N2M8R4T6W0YBEF"
IDENTITY_HEADERS = ("idempotency-key", "x-idempotency-key", "x-request-id")


def fixture(name):
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


class Stub:
    """A local API: records every request and answers from `respond(n, request)`."""

    def __init__(self, respond):
        self.requests = []
        stub = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers.get("Content-Length", 0))
                raw = self.rfile.read(length)
                request = {
                    "path": self.path,
                    "headers": {k.lower(): v for k, v in self.headers.items()},
                    "body": json.loads(raw) if raw else None,
                }
                stub.requests.append(request)
                status, payload, extra = respond(len(stub.requests), request)
                data = json.dumps(payload).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                for key, value in (extra or {}).items():
                    self.send_header(key, value)
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = "http://127.0.0.1:%d" % self.server.server_address[1]

    def client(self, **options):
        options.setdefault("max_retries", 3)
        return VedikaClient(api_key="vk_test_x", base_url=self.url, **options)

    def close(self):
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def stub_for():
    stubs = []

    def make(respond):
        stub = Stub(respond)
        stubs.append(stub)
        return stub

    yield make
    for stub in stubs:
        stub.close()


def always(payload, status=200):
    return lambda n, request: (status, payload, None)


def capture_timeouts(client):
    """Record the timeout of every send, then send for real."""
    seen = []
    original = client.session.request

    def wrapper(**kwargs):
        seen.append(kwargs.get("timeout"))
        return original(**kwargs)

    client.session.request = wrapper
    return seen
