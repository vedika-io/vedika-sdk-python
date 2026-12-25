"""Your own tools on a question, and what a turn gives beside its words."""

from __future__ import annotations

import json
from unittest.mock import MagicMock

import pytest

from vedika import VedikaClient
from vedika._stream import parse_stream_event
from vedika.models import QuestionResponse

BIRTH = {"datetime": "2000-01-01T00:00:00Z", "latitude": 0, "longitude": 0}
TOOLS = [
    {
        "name": "order_status",
        "description": "Where an order is.",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": {"order": {"type": "string"}}},
    },
    {"type": "computer_toolset_20260801"},
]
CALLS = {
    "stopReason": "tool_use",
    "toolTurnId": "turn_1",
    "toolUses": [
        {"id": "call_1", "name": "order_status", "input": {"order": "A-7"}},
        {"id": "call_2", "name": "left_click", "toolsetName": "computer", "input": {}},
    ],
}
CHART = {"type": "natal", "title": "Birth chart", "alt": "Saturn in house 10", "dataUrl": "data:image/svg+xml;base64,PHN2Zy8+"}


def _frame(event, data):
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _client(body: str):
    client = VedikaClient(api_key="vk_test_local")
    response = MagicMock(status_code=200, headers={})
    response.__enter__.return_value = response
    response.iter_content.side_effect = lambda chunk_size=512: iter([body.encode("utf-8")])
    client.session.post = MagicMock(return_value=response)
    return client


@pytest.mark.parametrize(
    "question, words",
    [
        ("Where is my order?", "One moment."),
        ("mera order kha h, btaiye", "Ek minute, dekhte h."),
        ("मेरा ऑर्डर कहाँ है?", "एक क्षण।"),
    ],
)
def test_a_stream_gives_the_calls_and_the_charts_and_takes_the_results(question, words):
    client = _client(_frame("chart", CHART) + _frame("tool_use", CALLS) + _frame("completed", {"response": words}))
    first = client.stream_question(question, BIRTH, speed="pro-ultra", tools=TOOLS).final_answer()
    assert client.session.post.call_args.kwargs["json"]["tools"] == TOOLS
    assert (first.answer, first.tool_calls, first.charts) == (words, CALLS, [CHART])

    results = [{"toolUseId": "call_1", "content": {"state": "भेजा"}}]
    client.stream_question(question, BIRTH, speed="pro-ultra", tool_turn_id="turn_1", tool_results=results)
    sent = client.session.post.call_args.kwargs["json"]
    assert (sent["question"], sent["toolTurnId"], sent["toolResults"]) == (question, "turn_1", results)
    assert "tools" not in sent


def test_ask_question_sends_the_fields_only_when_set():
    client = VedikaClient(api_key="vk_test_local")
    client._request = MagicMock(return_value={"response": "One moment.", "charts": [CHART], **CALLS})
    answer = client.ask_question("q", BIRTH, speed="pro-ultra", tools=TOOLS)
    assert client._request.call_args.kwargs["data"]["tools"] == TOOLS
    assert (answer.tool_calls, answer.charts) == (CALLS, [CHART])
    assert answer.tool_calls["toolUses"][1]["toolsetName"] == "computer"
    client.ask_question("q", BIRTH)
    assert not {"tools", "toolTurnId", "toolResults"} & set(client._request.call_args.kwargs["data"])


def test_a_plain_answer_has_no_calls_and_a_malformed_frame_is_unknown():
    plain = QuestionResponse.from_dict({"response": "ok", "charts": None})
    assert (plain.tool_calls, plain.charts) == (None, [])
    assert parse_stream_event("tool_use", '{"toolUses": "no"}').type == "unknown"
    assert parse_stream_event("tool_use", "null").type == "unknown"
