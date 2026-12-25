"""Files with a question, what a turn shows beside its words, and what is saved for an end user."""

from __future__ import annotations

import json
from unittest.mock import MagicMock

import pytest

from vedika import ATTACHMENT_INPUT_ERROR_CODES, InvalidInputError, VedikaClient, encode_question_file

BIRTH = {"datetime": "2000-01-01T00:00:00Z", "latitude": 0, "longitude": 0}
PDF = b"%PDF-1.7"
SENT_PDF = {
    "type": "document",
    "title": "reading.pdf",
    "source": {"type": "base64", "media_type": "application/pdf", "data": "JVBERi0xLjc="},
}
CARD = {"tool": "vedika_dasha", "data": {"current": "Saturn"}}
FILE = {"format": "excel", "title": "Dasha", "columns": ["Lord", "Years"], "rows": [["शनि", 19], ["Mercury", 12.5]]}
DELTA = {"id": "call_1", "name": "order_status", "partialJson": '{"ord'}
ASK = {
    "call_id": "c1",
    "questions": [{"id": "1", "header": "Topic", "question": "Which one?", "options": [{"label": "Career"}, {"label": "Marriage"}]}],
}
QUESTIONS = [
    "What does this reading say?",
    "is reading me kya likha h, btaiye",
    "इस रीडिंग में क्या लिखा है?",
    "இந்த அறிக்கை என்ன சொல்கிறது?",
]


def _frame(event, data):
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _streaming(body: str):
    client = VedikaClient(api_key="vk_test_local")
    response = MagicMock(status_code=200, headers={})
    response.__enter__.return_value = response
    response.iter_content.side_effect = lambda chunk_size=512: iter([body.encode("utf-8")])
    client.session.post = MagicMock(return_value=response)
    return client


@pytest.mark.parametrize("question", QUESTIONS)
def test_files_show_and_the_end_users_id_go_out_on_every_route(question):
    client = _streaming(_frame("completed", {"response": "ok"}))
    client._request = MagicMock(return_value={"response": "ok", "inputTokens": 1})
    options = dict(
        speed="pro-ultra",
        attachments=[
            {"data": PDF, "media_type": "application/pdf", "title": "reading.pdf"},
            {"data": question, "media_type": "text/plain"},
        ],
        show=["chart", "card", "file"],
        memory_user_id="user_42",
    )
    client.ask_question(question, BIRTH, **options)
    sent = [client._request.call_args.kwargs["data"]]
    client.count_tokens(question, BIRTH, **options)
    sent.append(client._request.call_args.kwargs["data"])
    client.stream_question(question, BIRTH, **options).final_answer()
    sent.append(client.session.post.call_args.kwargs["json"])
    list(client.ask_question_stream(question, BIRTH, **options))
    sent.append(client.session.post.call_args.kwargs["json"])
    text = {"type": "document", "source": {"type": "text", "media_type": "text/plain", "data": question}}
    for body in sent:
        assert body["question"] == question
        assert body["attachments"] == [SENT_PDF, text]
        assert (body["show"], body["memoryUserId"]) == (["chart", "card", "file"], "user_42")


def test_a_typed_tool_tool_choice_a_pdf_by_link_and_the_callers_key_go_out_on_ask_and_stream():
    typed = {"type": "computer_20250124", "name": "computer", "display_width_px": 1024, "display_height_px": 768}
    linked = {"type": "document", "title": "report", "source": {"type": "url", "url": "https://example.com/report.pdf"}}
    options = dict(speed="pro-ultra", tools=[typed], tool_choice={"type": "any"}, attachments=[linked],
                   idempotency_key="caller-key-0000001")
    client = _streaming(_frame("completed", {"response": "ok"}))
    reply = MagicMock(status_code=200, headers={})
    reply.json.return_value = {"response": "ok"}
    client.session.request = MagicMock(return_value=reply)
    client.ask_question("q", BIRTH, **options)
    list(client.ask_question_stream("q", BIRTH, **options))
    client.stream_question("q", BIRTH, **options).final_answer()
    calls = [client.session.request.call_args, *client.session.post.call_args_list]
    assert len(calls) == 3
    for call in calls:
        body = call.kwargs["json"]
        assert body["tools"] == [typed] and body["tool_choice"] == {"type": "any"} and body["attachments"] == [linked]
        assert call.kwargs["headers"]["Idempotency-Key"] == "caller-key-0000001"


@pytest.mark.parametrize("words", QUESTIONS)
def test_a_stream_gives_the_cards_and_says_when_the_answer_was_limited(words):
    body = "".join(
        _frame(name, data)
        for name, data in [("card", CARD), ("file", FILE), ("tool_use_delta", DELTA), ("answer_limited", {"reason": "time"}), ("completed", {"response": words})]
    )
    with _streaming(body).stream_question("q", BIRTH, speed="pro-ultra", show=["card", "file"]) as stream:
        seen = [(event.type, event.data) for event in stream]
    assert ("file", FILE) in seen and ("tool_use_delta", DELTA) in seen
    answer = _streaming(body).stream_question("q", BIRTH, speed="pro-ultra", show=["card", "file"]).final_answer()
    assert (answer.answer, answer.cards, answer.answer_limited) == (words, [CARD], {"reason": "time"})
    assert answer.files == [FILE]


def test_ask_question_gives_the_cards_the_limit_and_the_models_question():
    client = VedikaClient(api_key="vk_test_local")
    client._request = MagicMock(
        return_value={"response": "ok", "cards": [CARD], "files": [FILE], "answerLimited": {"reason": "length"}, "askUser": ASK}
    )
    answer = client.ask_question("q", BIRTH, speed="pro-ultra")
    assert (answer.cards, answer.answer_limited) == ([CARD], {"reason": "length"})
    assert answer.files == [FILE]
    assert [o.label for o in answer.ask_user.questions[0].options] == ["Career", "Marriage"]
    client._request = MagicMock(return_value={"response": "ok"})
    plain = client.ask_question("q", BIRTH)
    assert (plain.cards, plain.files, plain.answer_limited, plain.ask_user) == ([], [], None, None)
    assert not {"attachments", "show", "memoryUserId"} & set(client._request.call_args.kwargs["data"])


def test_a_file_is_base64_for_a_pdf_and_plain_text_for_a_text_file():
    uri = {"data": "data:application/pdf;base64,JVBERi0xLjc=", "media_type": "application/pdf", "title": "reading.pdf"}
    assert encode_question_file(uri) == SENT_PDF
    assert encode_question_file(SENT_PDF) is SENT_PDF
    text = encode_question_file({"data": "शनि".encode("utf-8"), "media_type": "text/csv"})
    assert text["source"] == {"type": "text", "media_type": "text/csv", "data": "शनि"}
    # test-change-ok: the limit moved to the model API's own
    assert "ATTACHMENT_INPUT_UNREADABLE" in ATTACHMENT_INPUT_ERROR_CODES


@pytest.mark.parametrize(
    "attachments",
    [
        ["./reading.pdf"],
        "reading.pdf",
        [{"media_type": "application/pdf"}],
        [{"data": PDF}],
        [{"data": "", "media_type": "text/plain"}],
        [{"data": b"\xff\xfe", "media_type": "text/plain"}],
        # test-change-ok: the limit moved to the model API's own
    ],
)
def test_a_file_that_cannot_be_sent_is_refused_before_sending(attachments):
    client = VedikaClient(api_key="vk_test_local")
    client._request = MagicMock()
    with pytest.raises(InvalidInputError):
        client.ask_question("q", BIRTH, speed="pro-ultra", attachments=attachments)
    client._request.assert_not_called()


def test_what_is_saved_for_an_end_user_can_be_read_replaced_and_deleted():
    client = VedikaClient(api_key="vk_test_local")
    saved = {"memoryUserId": "a:b@c", "text": "हिंदी में", "updatedAt": "2026-12-22T10:00:00+00:00"}
    client._request = MagicMock(return_value=saved)
    assert client.get_memory("a:b@c") == saved
    client._request.assert_called_with("GET", "/api/v1/memory/a:b@c")
    client.replace_memory("a:b@c", "हिंदी में")
    client._request.assert_called_with("PUT", "/api/v1/memory/a:b@c", data={"text": "हिंदी में"})
    client.delete_memory("a:b@c")
    client._request.assert_called_with("DELETE", "/api/v1/memory/a:b@c")
    with pytest.raises(InvalidInputError):
        client.get_memory("a/b")
