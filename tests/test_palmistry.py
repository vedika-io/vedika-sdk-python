"""Palm reading: the read call, the photo and PDF helpers, and what the README says.

Every call goes to a local stub server, which answers with trimmed real responses.
"""

import base64
import io
import json
from pathlib import Path

import pytest

from vedika import (
    InvalidInputError,
    PalmErrorCode,
    PalmReading,
    VedikaAPIError,
    decode_palm_pdf,
    encode_palm_image,
)

from palm_stub import PHOTO, PHOTO_B64, ID, fixture, stub_for, always  # noqa: F401


# ── read ──

def test_read_sends_one_photo_as_base64_and_returns_the_reading(stub_for):
    stub = stub_for(always(fixture("reading")))
    reading = stub.client().palmistry.read(PHOTO, hand="right", language="hi", overlay=True)
    request = stub.requests[0]
    assert request["path"] == "/v2/palmistry/ai-reading"
    assert request["body"] == {"image": PHOTO_B64, "hand": "right", "language": "hi", "overlay": True}
    assert request["headers"]["authorization"] == "Bearer vk_test_x"
    assert isinstance(reading, PalmReading)
    assert reading.reading_id == ID
    assert reading.reading["overview"]
    assert reading.lines and reading.mounts and reading.fingers
    assert reading.billing["charged"] == 0.05
    assert reading.raw["readingId"] == ID


@pytest.mark.parametrize(
    "question",
    ["Should I change my job?", "naukri badlu ya nhi, btaiye", "क्या मुझे नौकरी बदलनी चाहिए?", "வேலை மாற வேண்டுமா?"],
)
def test_a_deep_reading_answers_the_question_sent_with_the_photo(stub_for, question):
    answered = json.loads(json.dumps(fixture("reading")))
    based_on = [{"key": "line:head", "name": "Head Line", "kind": "line", "visible": True}]
    answered["data"].update(depth="deep", answer="Your head line is long.", basedOn=based_on)
    stub = stub_for(always(answered))
    reading = stub.client().palmistry.read(PHOTO, depth="deep", question=question)
    assert stub.requests[0]["body"] == {"image": PHOTO_B64, "depth": "deep", "question": question}
    assert (reading.depth, reading.answer) == ("deep", "Your head line is long.")
    assert reading.based_on == based_on
    assert (reading.chart, reading.timing) == (None, None)


def test_a_question_goes_with_the_birth_details_and_the_reading_carries_the_chart(stub_for):
    answered = json.loads(json.dumps(fixture("reading")))
    chart = {"ascendant": {"sign": "Leo", "lord": "Sun"}, "ayanamsa": "Lahiri", "houseSystem": "whole_sign"}
    timing = {"system": "vimshottari", "mahaDasha": None, "antarDasha": None}
    answered["data"].update(depth="deep", answer="Your head line is long.", chart=chart, timing=timing)
    stub = stub_for(always(answered))
    birth = {"datetime": "1990-05-15T10:30:00", "latitude": 28.6139, "longitude": 77.209}
    question = "Should I change my job?"
    reading = stub.client().palmistry.read(PHOTO, depth="deep", question=question, birth_details=birth)
    assert stub.requests[0]["body"] == {
        "image": PHOTO_B64, "depth": "deep", "question": question, "birthDetails": birth,
    }
    assert (reading.chart, reading.timing) == (chart, timing)


def test_read_omits_optional_fields(stub_for):
    stub = stub_for(always(fixture("reading")))
    stub.client().palmistry.read(PHOTO)
    assert stub.requests[0]["body"] == {"image": PHOTO_B64}


def test_read_both_hands_from_two_photos(stub_for):
    stub = stub_for(always(fixture("reading-both-hands")))
    reading = stub.client().palmistry.read(
        images=[{"image": PHOTO, "hand": "left"}, {"image": {"base64": "QUJD"}, "hand": "right"}],
        dominant_hand="right",
    )
    assert stub.requests[0]["body"] == {
        "images": [{"image": PHOTO_B64, "hand": "left"}, {"image": "QUJD", "hand": "right"}],
        "dominantHand": "right",
    }
    assert reading.hands is not None and "left" in reading.hands
    assert reading.comparison is not None


def test_read_returns_the_traced_picture_with_overlay(stub_for):
    stub = stub_for(always(fixture("reading-overlay")))
    reading = stub.client().palmistry.read(PHOTO, overlay=True)
    assert reading.overlay["mediaType"] == "image/jpeg"


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"image": PHOTO, "images": [{"image": PHOTO, "hand": "left"}]},
        {"images": [{"image": PHOTO, "hand": "left"}] * 3},
        {"image": b""},
        {"image": 42},
    ],
)
def test_read_refuses_bad_input_before_sending(stub_for, kwargs):
    stub = stub_for(always(fixture("reading")))
    with pytest.raises(ValueError):
        stub.client().palmistry.read(**kwargs)
    assert stub.requests == []


def test_input_mistakes_are_vedika_errors_and_still_value_errors(stub_for, tmp_path):
    """Empty photo, missing file and the like: `except VedikaAPIError` must catch them, and
    old `except ValueError` code must keep working. Nothing is sent."""
    stub = stub_for(always(fixture("reading")))
    palm = stub.client().palmistry
    for call in (
        lambda: palm.read(b""),
        lambda: palm.read(""),
        lambda: palm.read(tmp_path / "missing.jpg"),
        lambda: palm.read(),
        lambda: palm.ask("not-an-id", "hello"),
        lambda: encode_palm_image(io.StringIO("text")),
    ):
        with pytest.raises(VedikaAPIError) as raised:
            call()
        error = raised.value
        assert isinstance(error, InvalidInputError)
        assert isinstance(error, ValueError)
        assert error.code == "INVALID_INPUT"
        assert error.status_code is None
        assert "HTTP" not in str(error)
    assert stub.requests == []


def test_birth_details_code_is_the_one_the_api_sends():
    """The old BIRTH_DETAILS_INVALID name never matched; it is now an alias of the real code."""
    assert PalmErrorCode.INVALID_BIRTH_DETAILS == "INVALID_BIRTH_DETAILS"
    assert PalmErrorCode.BIRTH_DETAILS_INVALID == PalmErrorCode.INVALID_BIRTH_DETAILS


# ── photo and PDF helpers ──

def test_encode_accepts_bytes_path_data_uri_base64_and_file_objects(tmp_path):
    photo = tmp_path / "palm.jpg"
    photo.write_bytes(PHOTO)
    assert encode_palm_image(PHOTO) == PHOTO_B64
    assert encode_palm_image(bytearray(PHOTO)) == PHOTO_B64
    assert encode_palm_image(memoryview(PHOTO)) == PHOTO_B64
    assert encode_palm_image(photo) == PHOTO_B64  # a pathlib.Path
    assert encode_palm_image(str(photo)) == PHOTO_B64  # a str path
    assert encode_palm_image(io.BytesIO(PHOTO)) == PHOTO_B64
    with open(photo, "rb") as handle:
        assert encode_palm_image(handle) == PHOTO_B64
    data_uri = "data:image/jpeg;base64," + PHOTO_B64
    assert encode_palm_image(data_uri) == data_uri
    assert encode_palm_image({"base64": " " + PHOTO_B64 + " "}) == PHOTO_B64


def test_encode_refuses_missing_empty_and_text_mode_files(tmp_path):
    empty = tmp_path / "empty.jpg"
    empty.write_bytes(b"")
    for bad in (tmp_path / "missing.jpg", empty, "", {"base64": "  "}, io.StringIO("text"), io.BytesIO(b"")):
        with pytest.raises(ValueError):
            encode_palm_image(bad)


def test_encode_takes_a_long_base64_string_as_the_photo_not_a_path(stub_for):
    big = base64.b64encode(bytes([7]) * 3000).decode()
    assert encode_palm_image(big) == big
    assert encode_palm_image(" " + big + "\n") == big
    stub = stub_for(always(fixture("reading")))
    stub.client().palmistry.read(big)
    assert stub.requests[0]["body"]["image"] == big


def test_unreadable_path_error_never_repeats_a_long_string():
    photo_text = "not a path: " + "QUJDRA" * 500 + " tail"
    with pytest.raises(ValueError) as raised:
        encode_palm_image(photo_text)
    message = str(raised.value)
    assert len(message) < 200
    assert "QUJDRA" not in message
    assert "%d characters" % len(photo_text) in message
    assert "base64" in message


def test_short_unreadable_path_is_named_but_cut_at_40_characters():
    short_path = "/no/such/dir/" + "x" * 60 + ".jpg"
    with pytest.raises(ValueError) as raised:
        encode_palm_image(short_path)
    assert short_path[:40] in str(raised.value)
    assert short_path not in str(raised.value)


def test_error_codes_name_what_callers_meet_on_the_palm_routes():
    for code in (
        "SANDBOX_KEY_SCOPE", "LIVE_KEY_REQUIRED", "PALM_ASK_UNAVAILABLE", "ANSWER_CHECK_UNAVAILABLE", "NAME_INVALID",
        "BRANDING_INVALID", "CHART_UNAVAILABLE", "PALM_READING_INCOMPLETE", "PALM_COMPARISON_NOT_POSSIBLE",
    ):
        assert getattr(PalmErrorCode, code) == code


def test_read_takes_a_file_path(stub_for, tmp_path):
    photo = tmp_path / "palm.jpg"
    photo.write_bytes(PHOTO)
    stub = stub_for(always(fixture("reading")))
    stub.client().palmistry.read(photo, hand="left")
    assert stub.requests[0]["body"] == {"image": PHOTO_B64, "hand": "left"}


def test_decode_pdf_returns_the_bytes_and_refuses_anything_else():
    pdf = base64.b64decode(fixture("report-pdf")["data"]["pdfBase64"])
    assert decode_palm_pdf(base64.b64encode(pdf).decode()) == pdf
    for bad in (None, "", "%%%not base64%%%", base64.b64encode(b"not a pdf at all").decode()):
        with pytest.raises(VedikaAPIError):
            decode_palm_pdf(bad)


def test_readme_palm_section_says_how_to_test_free_in_the_sandbox():
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")
    section = readme[readme.index("### 🖐️ Palm Reading"):readme.index("## 🌍 Multi-Language Support")]
    assert "/sandbox/v2/palmistry/ai-reading" in section
    assert "SANDBOX_KEY_SCOPE" in section


def test_palm_example_has_a_sandbox_run_and_no_base_url_switch():
    example = (Path(__file__).resolve().parents[1] / "examples" / "palmistry.py").read_text(encoding="utf-8")
    assert "/sandbox/v2/palmistry/ai-reading" in example
    assert "VEDIKA_BASE_URL" not in example
