"""A kit sends ``language`` only when the developer chose one.

A default of "en" made a Hindi, Hinglish or Tamil question come back in English.
These tests read the bodies a real HTTP server receives.
"""

import json
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from vedika.client import VedikaClient

BIRTH = {"datetime": "1990-06-15T14:30:00+05:30", "latitude": 28.6139, "longitude": 77.209, "timezone": "+05:30"}
REPORT = {"method": "audit", "defects": [{"room": "toilet", "zone": "NE"}]}
QUESTIONS = {
    "English": "When will I get married?",
    "Hinglish": "mri shadi kb hogi btaiye",
    "Hindi": "मेरी शादी कब होगी?",
    "Tamil": "என் திருமணம் எப்போது?",
}

# Every way a question leaves the client.
CALLS = {
    "ask": lambda client, question, **extra: client.ask_question(question, BIRTH, **extra),
    "stream": lambda client, question, **extra: list(client.stream_question(question, BIRTH, **extra)),
    "raw stream": lambda client, question, **extra: list(client.ask_question_stream(question, BIRTH, **extra)),
    "token count": lambda client, question, **extra: client.count_tokens(question, BIRTH, **extra),
    "Vastu report question": lambda client, question, **extra: client.ask_vastu_report(question, REPORT, **extra),
}


@contextmanager
def api(**client_options):
    """A local API that records every request body and answers JSON, or SSE on the stream route."""
    bodies = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            bodies.append(json.loads(self.rfile.read(length)))
            if self.path.endswith("/stream"):
                payload = b'event: completed\ndata: {"success":true}\n\n'
                content_type = "text/event-stream"
            else:
                payload = json.dumps({"success": True, "response": "ok", "inputTokens": 1}).encode()
                content_type = "application/json"
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{server.server_address[1]}"
        yield VedikaClient(api_key="vk_test_x", base_url=url, **client_options), bodies
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.parametrize("question", QUESTIONS.values(), ids=QUESTIONS.keys())
@pytest.mark.parametrize("call", CALLS.values(), ids=CALLS.keys())
def test_no_language_is_sent_when_none_was_set(call, question):
    with api() as (client, bodies):
        call(client, question)
    assert bodies[0]["question"] == question
    assert "language" not in bodies[0]


@pytest.mark.parametrize("call", CALLS.values(), ids=CALLS.keys())
def test_the_clients_language_is_sent_and_the_call_wins(call):
    with api(language="hi") as (client, bodies):
        call(client, "mri shadi kb hogi btaiye")
        call(client, "mri shadi kb hogi btaiye", language="ta")
        call(client, "mri shadi kb hogi btaiye", language="en")
    assert [body["language"] for body in bodies] == ["hi", "ta", "en"]


@pytest.mark.parametrize("call", CALLS.values(), ids=CALLS.keys())
def test_a_language_on_the_call_is_sent_and_so_is_an_explicit_en(call):
    with api() as (client, bodies):
        call(client, "मेरी शादी कब होगी?", language="en")
        call(client, "मेरी शादी कब होगी?", language="hi")
    assert [body["language"] for body in bodies] == ["en", "hi"]


@pytest.mark.parametrize("call", CALLS.values(), ids=CALLS.keys())
def test_a_client_that_chose_en_sends_it(call):
    with api(language="en") as (client, bodies):
        call(client, "என் திருமணம் எப்போது?")
    assert bodies[0]["language"] == "en"
