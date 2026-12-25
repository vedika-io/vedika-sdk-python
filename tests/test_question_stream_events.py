"""Typed answer-stream events: the shared fixture, ask_user, conversation id, headers, errors."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest
import requests

import vedika
from vedika import AskUser, QuestionStream, VedikaClient
from vedika._stream import parse_stream_event
from vedika.exceptions import (
    InvalidInputError,
    NetworkError,
    TimeoutError as VedikaTimeoutError,
    VedikaAPIError,
)

WIRE = (Path(__file__).parent / "fixtures" / "ask-user-stream.sse").read_bytes()
BIRTH = {"datetime": "2000-01-01T00:00:00Z", "latitude": 0, "longitude": 0}
HEADERS = {
    "x-request-id": "req-123",
    "x-ratelimit-limit": "60",
    "x-ratelimit-remaining": "59",
    "x-ratelimit-reset": "30",
    "x-ratelimit-policy": "per-minute",
}


class _Response:
    def __init__(self, body: bytes = WIRE, status: int = 200, headers=None, chunk=512):
        self.status_code = status
        self.headers = HEADERS if headers is None else headers
        self._body = body
        self._chunk = chunk
        self.closed = False
        self.content = body
        self.text = body.decode("utf-8", "replace")

    def iter_content(self, chunk_size=512):
        for i in range(0, len(self._body), self._chunk):
            yield self._body[i : i + self._chunk]

    def json(self):
        import json

        return json.loads(self._body)

    def close(self):
        self.closed = True

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def _client(response=None, side_effect=None):
    client = VedikaClient(api_key="vk_test_local")
    client.session = MagicMock()
    if side_effect is not None:
        client.session.post.side_effect = side_effect
    else:
        client.session.post.return_value = response or _Response()
    return client


def test_the_shared_fixture_streams_as_typed_named_events():
    client = _client()
    with client.stream_question("q", BIRTH) as stream:
        events = list(stream)
    assert [e.type for e in events] == [
        "started", "stage_completed", "progress", "clause", "ask_user",
        "completed", "billing_completed", "data_sources",
    ]
    ask = next(e.data for e in events if e.type == "ask_user")
    assert isinstance(ask, AskUser)
    assert ask.call_id == "call_ask1"
    assert [o.label for o in ask.questions[0].options] == ["Career", "करियर और धन", "Shaadi"]
    assert ask.questions[0].options[0].recommended is True
    assert stream.conversation_id == "conv_abc123"


def test_every_byte_split_of_the_fixture_gives_the_same_events():
    whole = [e.type for e in _client().stream_question("q", BIRTH)]
    for chunk in (1, 7, 100):
        client = _client(_Response(chunk=chunk))
        assert [e.type for e in client.stream_question("q", BIRTH)] == whole


def test_final_answer_has_the_answer_conversation_ask_and_request_headers():
    stream = _client().stream_question("q", BIRTH)
    assert isinstance(stream, QuestionStream)
    assert stream.request_id == "req-123"
    assert (stream.rate_limit.limit, stream.rate_limit.remaining, stream.rate_limit.reset) == (60, 59, 30)
    assert stream.rate_limit.policy == "per-minute"
    final = stream.final_answer()
    assert final.conversation_id == "conv_abc123"
    assert final.ask_user.questions[0].header == "Focus"
    assert "Kaunsa area pehle dekhein?" in final.answer
    assert final.billing["chargedCents"] == 6
    assert final.request_id == "req-123"


def test_a_stream_that_ends_without_completed_is_a_network_error_not_an_answer():
    text = "\n\n".join(f for f in WIRE.decode().split("\n\n") if not f.startswith("event: completed")) + "\n\n"
    with pytest.raises(NetworkError) as info:
        _client(_Response(text.encode())).stream_question("q", BIRTH).final_answer()
    assert "before the answer was complete" in str(info.value)
    assert info.value.partial_answer == "Pehle ek sawaal. "
    assert info.value.request_id == "req-123"


def test_an_error_event_raises_with_its_code():
    frame = b'event: error\ndata: {"code":"BILLING_UNAVAILABLE","message":"Billing temporarily unavailable.","statusCode":503}\n\n'
    with pytest.raises(VedikaAPIError) as info:
        _client(_Response(frame)).stream_question("q", BIRTH).final_answer()
    assert info.value.code == "BILLING_UNAVAILABLE"
    assert info.value.status_code == 503
    assert info.value.request_id == "req-123"


@pytest.mark.parametrize("data, status, code", [
    ({"success": False, "error": "Billing failed: insufficient balance", "code": "INSUFFICIENT_BALANCE"}, 402, "INSUFFICIENT_BALANCE"),
    ({"success": False, "error": {"message": "Billing failed: insufficient balance", "code": "INSUFFICIENT_BALANCE"}}, 402, "INSUFFICIENT_BALANCE"),
    ({"success": False, "error": "Billing failed after query completed"}, 500, None),
])
def test_an_answer_that_could_not_be_paid_for_is_taken_back(data, status, code):
    frames = 'event: clause\ndata: {"text":"Your Moon is"}\n\nevent: billing_error\ndata: ' + json.dumps(data) + "\n\n"
    with pytest.raises(VedikaAPIError) as info:
        _client(_Response(frames.encode())).stream_question("q", BIRTH).final_answer()
    assert (info.value.status_code, info.value.code) == (status, code)
    assert "Billing failed" in str(info.value)


def test_unknown_and_non_json_frames_are_surfaced_not_raised():
    assert parse_stream_event("future_thing", '{"a": 1}').type == "unknown"
    assert parse_stream_event("clause", "not json").data == "not json"
    assert parse_stream_event("ask_user", '{"questions": "no"}').type == "unknown"


def test_conversation_id_is_sent_and_closing_releases_the_connection():
    client = _client()
    stream = client.stream_question("q", BIRTH, conversation_id="conv_1")
    body = client.session.post.call_args.kwargs["json"]
    assert body["conversationId"] == "conv_1"
    assert client.session.post.call_args.kwargs["stream"] is True
    response = client.session.post.return_value
    next(iter(stream))
    stream.close()
    assert response.closed is True


def test_ask_question_stream_still_yields_data_strings_and_takes_conversation_id():
    client = _client()
    out = list(client.ask_question_stream("q", BIRTH, conversation_id="c9"))
    assert len(out) == 8
    assert client.session.post.call_args.kwargs["json"]["conversationId"] == "c9"


def test_reply_to_ask_user_sends_the_picked_label_on_the_same_conversation():
    client = _client()
    client.reply_to_ask_user("करियर और धन", BIRTH, conversation_id="conv_abc123").close()
    body = client.session.post.call_args.kwargs["json"]
    assert body["question"] == "करियर और धन"
    assert body["conversationId"] == "conv_abc123"
    client.reply_to_ask_user(["Career", "Shaadi"], BIRTH, conversation_id="conv_abc123").close()
    assert client.session.post.call_args.kwargs["json"]["question"] == "Career, Shaadi"


def test_reply_to_ask_user_refuses_a_missing_conversation_or_empty_pick_before_sending():
    client = _client()
    with pytest.raises(InvalidInputError):
        client.reply_to_ask_user("Career", BIRTH, conversation_id="")
    with pytest.raises(InvalidInputError):
        client.reply_to_ask_user([" "], BIRTH, conversation_id="c")
    client.session.post.assert_not_called()


def test_a_timeout_opening_the_stream_is_a_typed_timeout_error():
    client = _client(side_effect=requests.exceptions.ReadTimeout("slow"))
    with pytest.raises(VedikaTimeoutError):
        client.stream_question("q", BIRTH)
    with pytest.raises(VedikaTimeoutError):
        list(client.ask_question_stream("q", BIRTH))


def test_a_dropped_connection_is_a_typed_network_error():
    client = _client(side_effect=requests.exceptions.ConnectionError("down"))
    with pytest.raises(NetworkError):
        client.stream_question("q", BIRTH)


def test_a_connection_lost_mid_stream_is_a_typed_network_error():
    class Broken(_Response):
        def iter_content(self, chunk_size=512):
            yield WIRE[:60]
            raise requests.exceptions.ChunkedEncodingError("cut")

    client = _client(Broken())
    with pytest.raises(NetworkError):
        list(client.stream_question("q", BIRTH))


def test_buffered_calls_raise_typed_timeout_and_network_errors():
    client = VedikaClient(api_key="vk_test_local", max_retries=0)
    client.session = MagicMock()
    client.session.request.side_effect = requests.exceptions.ReadTimeout("slow")
    with pytest.raises(VedikaTimeoutError) as timeout:
        client.get_usage()
    assert timeout.value.status_code is None
    assert isinstance(timeout.value, VedikaAPIError)
    client.session.request.side_effect = requests.exceptions.ConnectionError("down")
    with pytest.raises(NetworkError):
        client.get_usage()


def test_an_http_error_carries_request_id_and_rate_limit():
    body = b'{"code":"INVALID_REQUEST","message":"bad"}'
    client = _client(_Response(body, status=400, headers={"x-request-id": "req-bad", "x-ratelimit-remaining": "7"}))
    with pytest.raises(VedikaAPIError) as info:
        client.stream_question("q", BIRTH)
    assert info.value.request_id == "req-bad"
    assert info.value.rate_limit.remaining == 7


def test_get_conversation_reads_one_conversation():
    client = VedikaClient(api_key="vk_test_local")
    client._request = MagicMock(return_value={"id": "c1", "hasSummarizedContext": True})
    assert client.get_conversation("c1")["hasSummarizedContext"] is True
    client._request.assert_called_once_with("GET", "/api/v1/conversations/c1")
    with pytest.raises(InvalidInputError):
        client.get_conversation("")
    with pytest.raises(InvalidInputError):
        client.get_conversation("a/b")


def test_the_public_names_are_exported():
    for name in ("QuestionStream", "StreamEvent", "AskUser", "AskQuestion", "AskOption", "FinalAnswer", "RateLimitInfo", "NetworkError"):
        assert hasattr(vedika, name) and name in vedika.__all__


def test_a_read_timeout_in_the_middle_of_a_stream_is_a_timeout_error():
    from urllib3.exceptions import ReadTimeoutError

    class Slow(_Response):
        def iter_content(self, chunk_size=512):
            yield WIRE[:60]
            # What requests raises when the body stalls past the timeout.
            raise requests.exceptions.ConnectionError(ReadTimeoutError(None, None, "Read timed out."))

    with pytest.raises(VedikaTimeoutError):
        list(_client(Slow()).stream_question("q", BIRTH))


ANSWERS = [
    ("Your Moon is in Aquarius.", "It sits in your 6th house.", "Keep evenings for rest."),
    ("Aapka Moon Kumbh mein hai.", "Yeh 6th house mein baitha hai.", "Shaam ko aaram kijiye, btaiye kb free hain?"),
    ("आपका चंद्रमा कुंभ में है।", "यह छठे भाव में है।", "शाम को आराम कीजिए।"),
]


def _wire(*events) -> bytes:
    import json

    return "".join(f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n" for name, data in events).encode()


@pytest.mark.parametrize("first,second,third", ANSWERS)
def test_printing_the_text_of_every_event_prints_the_answer(first, second, third):
    answer = f"{first} {second}\n\n{third}"
    pieces = [("clause", {"text": first}), ("clause", {"text": second}), ("clause", {"text": third, "gap": "\n\n"})]
    done = ("completed", {"success": True, "response": answer})
    # In pieces, and whole: a short answer has no clause event.
    for body in (_wire(("started", {}), *pieces, done), _wire(("started", {}), done)):
        assert "".join(e.text for e in _client(_Response(body)).stream_question("q", BIRTH)) == answer
    with pytest.raises(NetworkError) as cut:
        _client(_Response(_wire(*pieces))).stream_question("q", BIRTH).final_answer()
    assert cut.value.partial_answer == answer
