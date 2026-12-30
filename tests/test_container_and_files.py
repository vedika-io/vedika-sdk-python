"""The ``container`` of a question goes out as written, and a made file comes back byte for byte."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from vedika import VedikaAPIError, VedikaClient

BIRTH = {"datetime": "2000-01-01T00:00:00Z", "latitude": 0, "longitude": 0}
CONTAINER = {"skills": [{"type": "custom", "skill_id": "pdf", "version": "latest"}], "id": "cont_1"}
FILE_BYTES = b"%PDF\x00\xff\xfe end"
QUESTIONS = [
    "Make my chart a PDF",
    "meri kundli ka pdf bna do, btaiye",
    "मेरी कुंडली की PDF बना दीजिए",
    "என் ஜாதகத்தை PDF ஆக்குங்கள்",
]


@pytest.fixture()
def server():
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _reply(self, status, kind, body):
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            sent = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append((self.path, self.headers["Authorization"], sent))
            if self.path.endswith("/stream"):
                self._reply(200, "text/event-stream", b'event: completed\ndata: {"response": "ok"}\n\n')
            else:
                self._reply(200, "application/json", b'{"response": "ok"}')

        def do_GET(self):
            seen.append((self.path, self.headers["Authorization"], None))
            if "missing" in self.path:
                self._reply(404, "application/json", b'{"error": "No such file", "code": "NOT_FOUND"}')
            else:
                self._reply(200, "application/pdf", FILE_BYTES)

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}", seen
    httpd.shutdown()


@pytest.mark.parametrize("question", QUESTIONS)
@pytest.mark.parametrize("container", [CONTAINER, "cont_abc123"])
def test_the_container_is_sent_as_written(server, question, container):
    base_url, seen = server
    client = VedikaClient(api_key="vk_test_local", base_url=base_url)
    client.ask_question(question, BIRTH, container=container)
    list(client.ask_question_stream(question, BIRTH, container=container))
    with client.stream_question(question, BIRTH, container=container) as stream:
        list(stream)
    assert [body["container"] for _, _, body in seen] == [container] * 3


def test_a_file_comes_back_byte_for_byte(server):
    base_url, seen = server
    client = VedikaClient(api_key="vk_test_local", base_url=base_url)
    assert client.download_file("file_a b?") == FILE_BYTES
    assert seen == [("/v1/files/file_a%20b%3F/content", "Bearer vk_test_local", None)]


def test_a_missing_file_raises_the_kits_error(server):
    base_url, _ = server
    client = VedikaClient(api_key="vk_test_local", base_url=base_url)
    with pytest.raises(VedikaAPIError) as raised:
        client.download_file("missing")
    assert raised.value.status_code == 404
