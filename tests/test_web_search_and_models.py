"""Web search, your own instructions, the model list and the token count.

These tests read the bodies a real HTTP server receives, and answer with the
shapes the API sends.
"""

import json
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from vedika import VedikaAPIError, VedikaClient
from vedika._stream import parse_stream_event

BIRTH = {"datetime": "1990-06-15T14:30:00+05:30", "latitude": 28.6139, "longitude": 77.209, "timezone": "+05:30"}
SEARCHED = {
    "searches": 1, "pagesRead": 2, "priceUsd": 0.02, "usageUncertain": False,
    "sources": [{"url": "https://example.org/darshan", "title": "Darshan timings"}],
}
STREAM = "".join(
    f"event: {event}\ndata: {json.dumps(data)}\n\n"
    for event, data in [
        ("started", {"status": "processing"}),
        ("step", {"tool": "vedika_natal_chart", "count": 1, "status": "completed"}),
        ("safety", {"metadata": {"safety": {"category": "user_crisis", "source": "current_user", "imminent": False, "supportCard": "Help line"}}}),
        ("thinking_progress", {"text": "Looking"}),
        ("clause", {"text": "It opens"}),
        ("clause", {"text": "at 4."}),
        ("thinking_summary", {"text": "I looked up the timings."}),
        ("completed", {"success": True, "response": "It opens at 4.", "conversationId": "conv_1"}),
        ("billing_completed", {"charged": 0.03}),
        ("web_search", SEARCHED),
        ("data_sources", {"message": "m", "sources": []}),
    ]
)


@contextmanager
def api(*replies):
    """A local API that records each request and answers the next of ``replies`` (the last one again after that)."""
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def _reply(self):
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            seen.append((self.command, self.path, json.loads(body) if body else None))
            status, payload = replies[min(len(seen), len(replies)) - 1]
            raw = (payload if isinstance(payload, str) else json.dumps(payload)).encode()
            self.send_response(status)
            self.send_header("Content-Type", "text/event-stream" if isinstance(payload, str) else "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        do_GET = do_POST = _reply

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        client = VedikaClient(api_key="vk_test_x", base_url=f"http://127.0.0.1:{server.server_address[1]}", max_retry_wait=0)
        yield client, seen
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.parametrize(
    "question",
    ["What time does the temple open today?", "aaj mandir kb khulega btaiye", "आज मंदिर कब खुलेगा?", "இன்று கோவில் எப்போது திறக்கும்?"],
)
def test_a_question_can_search_the_web(question):
    with api((200, {"success": True, "response": "At 4.", "webSearch": SEARCHED})) as (client, seen):
        answer = client.ask_question(question, BIRTH, speed="pro-ultra", web_search=True)
    assert seen[0][2] == {"question": question, "birthDetails": BIRTH, "language": "en", "speed": "pro-ultra", "webSearch": True}
    assert answer.web_search == SEARCHED


def test_your_own_instructions_go_out_as_written_and_an_empty_one_is_still_sent():
    schema = {"type": "object", "properties": {"day": {"type": "string"}}}
    with api((200, {"success": True})) as (client, seen):
        client.ask_question(
            "q", BIRTH, system_prompt="Answer in two lines.", prompt_system="kp", response_format="json_schema", response_schema=schema
        )
        client.ask_question("q", BIRTH, system_prompt="", web_search=False)
        answer = client.ask_question("q", BIRTH)
    plain = {"question": "q", "birthDetails": BIRTH, "language": "en"}
    assert seen[0][2] == {
        **plain, "systemPrompt": "Answer in two lines.", "promptSystem": "kp", "responseFormat": "json_schema", "responseSchema": schema,
    }
    assert seen[1][2] == {**plain, "systemPrompt": "", "webSearch": False}
    assert seen[2][2] == plain
    assert answer.web_search is None


def test_a_stream_sends_every_option_and_names_what_the_search_found():
    options = dict(
        speed="pro-ultra", web_search=True, thinking_summary=True, system="kp", partner_birth_details=BIRTH,
        include_remedies=False, category="career", system_prompt="Be brief.", prompt_system="kp",
    )
    sent = {
        "question": "q", "birthDetails": BIRTH, "language": "en", "speed": "pro-ultra", "webSearch": True, "thinkingSummary": True,
        "system": "kp", "partnerBirthDetails": BIRTH, "includeRemedies": False, "category": "career", "systemPrompt": "Be brief.", "promptSystem": "kp",
    }
    with api((200, STREAM)) as (client, seen):
        with client.stream_question("q", BIRTH, **options) as stream:
            events = list(stream)
        final = client.stream_question("q", BIRTH, **options).final_answer()
        assert len(list(client.ask_question_stream("q", BIRTH, **options))) == 11
    assert [path for _, path, _ in seen] == ["/api/v1/astrology/query/stream"] * 3
    assert [body for _, _, body in seen] == [sent] * 3
    assert "unknown" not in {event.type for event in events}
    assert "".join(event.text for event in events) == "It opens at 4."
    assert (final.answer, final.web_search, final.thinking_summary) == ("It opens at 4.", SEARCHED, "I looked up the timings.")


def test_every_event_the_api_documents_has_its_own_type_and_unknown_stays_unknown():
    for event in (
        "started", "step", "stage_started", "stage_completed", "progress", "safety", "thinking_progress", "clause",
        "thinking_summary", "chart", "card", "answer_limited", "completed", "billing_completed", "billing_error",
        "web_search", "data_sources", "error",
    ):
        assert parse_stream_event(event, "{}").type == event
    assert parse_stream_event(
        "ask_user",
        json.dumps({"call_id": "c1", "questions": [{"id": "q1", "header": "h", "question": "q", "options": [{"label": "a"}]}]}),
    ).type == "ask_user"
    assert parse_stream_event("tool_use", json.dumps({"stopReason": "tool_use", "toolTurnId": "t1", "toolUses": []})).type == "tool_use"
    assert parse_stream_event("future_event_v9", '{"ok": true}').type == "unknown"


def test_the_models_come_back_with_prices_and_limits():
    listed = {
        "success": True,
        "models": [{"id": "pro-ultra", "name": "Vedika Pro Ultra", "speed": "pro-ultra", "available": True, "inputUsdPerMillion": 0.4}],
        "limits": {"questionCharacters": 2000, "systemPromptCharacters": 12000, "images": 5},
    }
    with api((200, listed)) as (client, seen):
        assert client.get_models() == listed
    assert seen == [("GET", "/api/v1/models", None)]


def test_a_count_sends_the_question_as_an_ask_would_and_is_tried_again_because_it_is_free():
    failed = (503, {"error": "The count failed.", "code": "SERVICE_UNAVAILABLE"})
    counted = (200, {"success": True, "inputTokens": 812, "savedChatMessages": 6})
    with api(failed, counted) as (client, seen):
        count = client.count_tokens("मेरा करियर?", speed="pro-ultra", conversation_id="conv_1", system_prompt="Be brief.")
    assert (count["inputTokens"], count["savedChatMessages"]) == (812, 6)
    body = {
        "question": "मेरा करियर?", "language": "en", "speed": "pro-ultra", "conversationId": "conv_1", "systemPrompt": "Be brief.",
    }
    assert seen == [("POST", "/api/v1/models/count-tokens", body)] * 2


def test_a_speed_that_cannot_be_counted_is_an_error_not_a_zero():
    with api((400, {"error": "This speed has no token count.", "code": "CONTROL_UNSUPPORTED_FOR_TIER"})) as (client, seen):
        with pytest.raises(VedikaAPIError) as refused:
            client.count_tokens("q", speed="eco")
    assert (refused.value.status_code, refused.value.code) == (400, "CONTROL_UNSUPPORTED_FOR_TIER")
    assert len(seen) == 1


def test_an_option_that_does_not_exist_is_refused_before_anything_is_sent():
    with api((200, {})) as (client, seen):
        with pytest.raises(TypeError, match="sped"):
            client.count_tokens("q", sped="pro-ultra")
    assert seen == []
