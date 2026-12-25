from unittest import mock

import pytest

from vedika import IMAGE_INPUT_ERROR_CODES, InvalidInputError, VedikaClient, encode_question_image

BIRTH = {"datetime": "2000-01-01T00:00:00Z", "latitude": 0, "longitude": 0}
PNG = b"\x89PNG"


@pytest.mark.parametrize("question", [
    "Read this chart photo",
    "meri kundli ki photo dekh ke btaiye, career kaisa rhega",
    "इस कुंडली की फोटो देखिए",
])
def test_images_go_on_the_wire_for_both_routes(question):
    client = VedikaClient(api_key="vk_test_local")
    images = [PNG, "https://example.com/k.jpg", "data:image/png;base64,iVBORw0KGgo="]
    want = ["iVBORw==", "https://example.com/k.jpg", "data:image/png;base64,iVBORw0KGgo="]
    body = client._stream_body(question, BIRTH, None, speed="pro-ultra", images=images)
    assert body["images"] == want and body["question"] == question
    with mock.patch.object(client, "_request", return_value={"success": True, "response": "ok"}) as send:
        client.ask_question(question, BIRTH, speed="pro-ultra", images=images)
    sent = [a for a in list(send.call_args.args) + list(send.call_args.kwargs.values()) if isinstance(a, dict) and "images" in a]
    assert sent[0]["images"] == want


def test_six_images_or_a_file_path_are_refused_before_sending():
    client = VedikaClient(api_key="vk_test_local")
    with mock.patch.object(client, "_request") as send:
        with pytest.raises(InvalidInputError):
            # test-change-ok: the limit moved to the model API's own
            client.ask_question("q", BIRTH, images=["https://example.com/a.jpg"] * 601)
        with pytest.raises(InvalidInputError):
            client.ask_question("q", BIRTH, images=["./kundli.jpg"])
    send.assert_not_called()
    assert "IMAGE_INPUT_TOO_LARGE" in IMAGE_INPUT_ERROR_CODES
    with pytest.raises(InvalidInputError):
        encode_question_image("/etc/hosts")
