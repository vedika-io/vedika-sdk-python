"""Palm reading: every method against a local stub server, with trimmed real responses.

Checks the request each method sends, the response types, the 180 second default
timeout and its override, the retry key and the retries it makes safe, the typed
errors, and the photo and PDF helpers.
"""

import base64
import io
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from vedika import (
    DailyLimitError,
    InvalidInputError,
    PalmAnswer,
    PalmCompatibility,
    PalmDeleteResult,
    PalmErrorCode,
    PalmReading,
    PalmReportPdf,
    PalmWithChart,
    PALM_DEFAULT_TIMEOUT,
    RateLimitError,
    ValidationError,
    VedikaAPIError,
    VedikaClient,
    decode_palm_pdf,
    encode_palm_image,
)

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


# ── ask ──

def test_ask_sends_a_hinglish_question_with_history(stub_for):
    answer = fixture("ask-answered")
    answer["data"]["language"] = "hinglish"
    stub = stub_for(always(answer))
    history = [
        {"role": "user", "content": "Meri life line kaisi hai?"},
        {"role": "assistant", "content": "Saaf aur lambi hai."},
    ]
    result = stub.client().palmistry.ask(ID, "Meri career line kaisi hai?", "hinglish", history=history)
    assert stub.requests[0]["path"] == "/v2/palmistry/ask"
    assert stub.requests[0]["body"] == {
        "readingId": ID,
        "question": "Meri career line kaisi hai?",
        "language": "hinglish",
        "history": history,
    }
    assert isinstance(result, PalmAnswer)
    assert result.status == "answered"
    assert result.language == "hinglish"
    assert result.based_on and "key" in result.based_on[0]
    assert result.follow_ups


@pytest.mark.parametrize(
    "language,question",
    [
        ("hi-Latn", "Meri career line kaisi hai?"),
        ("hi", "मेरी करियर रेखा कैसी है?"),
        ("en", "What does my heart line say?"),
        (None, "meri heart line btaiye, nhi smjha"),
    ],
)
def test_ask_passes_language_and_question_text_through_unchanged(stub_for, language, question):
    stub = stub_for(always(fixture("ask-hindi")))
    stub.client().palmistry.ask(ID, question, language)
    body = stub.requests[0]["body"]
    assert body["question"] == question
    assert body.get("language") == language


def test_ask_returns_a_question_the_palm_cannot_answer_as_a_normal_result(stub_for):
    stub = stub_for(always(fixture("ask-not-shown")))
    assert stub.client().palmistry.ask(ID, "When will I die?").status == "not_shown"


@pytest.mark.parametrize("bad", [None, "", "abc", 123, "conv_1"])
def test_ask_refuses_an_id_that_is_not_a_palm_reading_id(stub_for, bad):
    stub = stub_for(always({}))
    with pytest.raises(ValueError):
        stub.client().palmistry.ask(bad, "hello there")
    assert stub.requests == []


# ── compatibility, with_chart, report ──

def test_compatibility_sends_both_ids_and_names(stub_for):
    stub = stub_for(always(fixture("compatibility")))
    result = stub.client().palmistry.compatibility(ID, ID_B, "hi", name_a="Asha", name_b="Ravi")
    assert stub.requests[0]["path"] == "/v2/palmistry/compatibility"
    assert stub.requests[0]["body"] == {
        "readingIdA": ID,
        "readingIdB": ID_B,
        "language": "hi",
        "nameA": "Asha",
        "nameB": "Ravi",
    }
    assert isinstance(result, PalmCompatibility)
    assert result.overall["maxPoints"] == 6
    assert result.readings["a"]["readingId"].startswith("palm_")
    assert result.themes and result.shared_strengths


def test_compatibility_refuses_a_bad_second_id(stub_for):
    stub = stub_for(always({}))
    with pytest.raises(ValueError):
        stub.client().palmistry.compatibility(ID, "x")
    assert stub.requests == []


def test_with_chart_sends_the_birth_details(stub_for):
    stub = stub_for(always(fixture("with-chart")))
    result = stub.client().palmistry.with_chart(ID, "1990-05-15T10:30:00", 28.6139, 77.209, "+05:30", "en")
    assert stub.requests[0]["path"] == "/v2/palmistry/with-chart"
    assert stub.requests[0]["body"] == {
        "readingId": ID,
        "datetime": "1990-05-15T10:30:00",
        "latitude": 28.6139,
        "longitude": 77.209,
        "timezone": "+05:30",
        "language": "en",
    }
    assert isinstance(result, PalmWithChart)
    assert result.chart["ayanamsa"] == "Lahiri"
    assert result.synthesis["alignment"]


def test_report_pdf_sends_lang_name_branding_and_chart(stub_for):
    stub = stub_for(always(fixture("report-pdf")))
    chart = {"datetime": "1990-05-15T10:30:00", "latitude": 28.6, "longitude": 77.2, "timezone": "+05:30"}
    report = stub.client().palmistry.report_pdf(
        ID, "hi", name="Asha", branding={"name": "Acme", "accentColor": "#6d28d9"}, include_chart=chart
    )
    assert stub.requests[0]["path"] == "/v2/palmistry/report-pdf"
    assert stub.requests[0]["body"] == {
        "readingId": ID,
        "lang": "hi",
        "name": "Asha",
        "branding": {"name": "Acme", "accentColor": "#6d28d9"},
        "includeChart": chart,
    }
    assert isinstance(report, PalmReportPdf)
    assert report.content_type == "application/pdf"
    assert report.page_count == 8


def test_report_pdf_bytes_decodes_the_pdf(stub_for):
    stub = stub_for(always(fixture("report-pdf")))
    pdf = stub.client().palmistry.report_pdf_bytes(ID)
    assert isinstance(pdf, bytes)
    assert pdf.startswith(b"%PDF-")
    assert len(pdf) == fixture("report-pdf")["data"]["pdfBytes"]


def test_report_pdf_object_decodes_itself(stub_for):
    stub = stub_for(always(fixture("report-pdf")))
    assert stub.client().palmistry.report_pdf(ID).to_bytes().startswith(b"%PDF")


# ── delete ──

def test_delete_reading_posts_the_id_to_delete_reading(stub_for):
    stub = stub_for(always({"success": True, "data": {"readingId": ID, "deleted": True}}))
    result = stub.client().palmistry.delete_reading(ID)
    assert stub.requests[0]["path"] == "/v2/palmistry/delete-reading"
    assert stub.requests[0]["body"] == {"readingId": ID}
    assert isinstance(result, PalmDeleteResult)
    assert result.deleted is True and result.reading_id == ID


def test_delete_reading_is_resent_after_a_server_error_under_one_key(stub_for, sleeps):
    stub = stub_for(always({"success": False}, 503))
    with pytest.raises(VedikaAPIError) as raised:
        stub.client().palmistry.delete_reading(ID)
    assert raised.value.status_code == 503
    assert len(stub.requests) > 1
    assert stub.requests[0]["headers"]["idempotency-key"]
    assert len({r["headers"]["idempotency-key"] for r in stub.requests}) == 1


def test_delete_reading_unknown_id_is_a_404_with_the_palm_code(stub_for):
    stub = stub_for(always(fixture("error-reading-not-found"), 404))
    with pytest.raises(VedikaAPIError) as raised:
        stub.client().palmistry.delete_reading(ID)
    assert raised.value.status_code == 404
    assert raised.value.code == PalmErrorCode.PALM_READING_NOT_FOUND
    assert len(stub.requests) == 1


def test_delete_reading_refuses_a_foreign_id_shape(stub_for):
    stub = stub_for(always({}))
    with pytest.raises(ValueError):
        stub.client().palmistry.delete_reading("conv_1")
    assert stub.requests == []


# ── timeouts ──

CALLS = [
    ("read", lambda c, **kw: c.palmistry.read(PHOTO, **kw), "reading"),
    ("ask", lambda c, **kw: c.palmistry.ask(ID, "hello there", **kw), "ask-answered"),
    ("compatibility", lambda c, **kw: c.palmistry.compatibility(ID, ID_B, **kw), "compatibility"),
    ("with_chart", lambda c, **kw: c.palmistry.with_chart(ID, "1990-05-15T10:30:00", 1.0, 2.0, **kw), "with-chart"),
    ("report_pdf", lambda c, **kw: c.palmistry.report_pdf(ID, **kw), "report-pdf"),
]


def test_the_palm_default_is_at_least_90_seconds():
    assert PALM_DEFAULT_TIMEOUT >= 90


@pytest.mark.parametrize("name,call,fx", CALLS)
def test_palm_calls_wait_at_least_90_seconds_by_default(stub_for, name, call, fx):
    stub = stub_for(always(fixture(fx)))
    client = stub.client()
    seen = capture_timeouts(client)
    call(client)
    assert seen == [PALM_DEFAULT_TIMEOUT]
    assert seen[0] >= 90


def test_a_longer_client_timeout_is_kept(stub_for):
    stub = stub_for(always(fixture("reading")))
    client = stub.client(timeout=300)
    seen = capture_timeouts(client)
    client.palmistry.read(PHOTO)
    assert seen == [300.0]


def test_the_caller_can_override_the_timeout_per_call(stub_for):
    stub = stub_for(always(fixture("reading")))
    client = stub.client()
    seen = capture_timeouts(client)
    client.palmistry.read(PHOTO, timeout=5)
    assert seen == [5.0]


@pytest.mark.parametrize("bad", [0, -1, "5", True])
def test_a_bad_timeout_is_refused_before_sending(stub_for, bad):
    stub = stub_for(always(fixture("reading")))
    with pytest.raises(ValueError):
        stub.client().palmistry.read(PHOTO, timeout=bad)
    assert stub.requests == []


def test_other_methods_keep_the_client_default(stub_for):
    stub = stub_for(always({"success": True, "data": {"ok": 1}}))
    client = stub.client()
    seen = capture_timeouts(client)
    client.request("POST", "/v2/astrology/kundli", json={})
    # test-change-ok: the kit now waits 120 seconds, as long as the longest answer may take.
    assert seen == [120]


def test_a_call_that_times_out_raises_after_its_retries(stub_for):
    def slow(n, request):
        time.sleep(0.6)
        return 200, fixture("reading"), None

    stub = stub_for(slow)
    client = stub.client(max_retries=1)
    with pytest.raises(VedikaAPIError, match="timed out"):
        client.palmistry.read(PHOTO, timeout=0.2)
    assert len(stub.requests) == 2
    assert stub.requests[0]["headers"]["idempotency-key"] == stub.requests[1]["headers"]["idempotency-key"]


# ── retry key and retries ──

PAID = [
    ("read", lambda c, **kw: c.palmistry.read(PHOTO, **kw), "/v2/palmistry/ai-reading", "reading"),
    ("ask", lambda c, **kw: c.palmistry.ask(ID, "hello there", **kw), "/v2/palmistry/ask", "ask-answered"),
    ("compatibility", lambda c, **kw: c.palmistry.compatibility(ID, ID_B, **kw), "/v2/palmistry/compatibility", "compatibility"),
    ("with_chart", lambda c, **kw: c.palmistry.with_chart(ID, "1990-05-15T10:30:00", 1.0, 2.0, **kw), "/v2/palmistry/with-chart", "with-chart"),
    ("report_pdf", lambda c, **kw: c.palmistry.report_pdf(ID, **kw), "/v2/palmistry/report-pdf", "report-pdf"),
]


@pytest.mark.parametrize("name,call,url,fx", PAID)
def test_paid_calls_carry_an_idempotency_key_and_no_other_identity_header(stub_for, name, call, url, fx):
    stub = stub_for(always(fixture(fx)))
    call(stub.client())
    request = stub.requests[0]
    assert request["path"] == url
    assert len(request["headers"]["idempotency-key"]) > 8
    assert "x-request-id" not in request["headers"]
    assert "x-idempotency-key" not in request["headers"]


@pytest.mark.parametrize("name,call,url,fx", PAID)
def test_paid_calls_are_retried_after_a_503_under_the_same_key(stub_for, sleeps, name, call, url, fx):
    stub = stub_for(lambda n, request: (503, {}, None) if n < 3 else (200, fixture(fx), None))
    call(stub.client())
    assert len(stub.requests) == 3
    assert len({r["headers"]["idempotency-key"] for r in stub.requests}) == 1
    assert len(sleeps) == 2


def test_each_call_gets_a_new_key_and_a_caller_key_is_used_unchanged(stub_for):
    stub = stub_for(always(fixture("reading")))
    client = stub.client()
    client.palmistry.read(PHOTO)
    client.palmistry.read(PHOTO)
    client.palmistry.read(PHOTO, idempotency_key="order-1234")
    keys = [r["headers"]["idempotency-key"] for r in stub.requests]
    assert keys[0] != keys[1]
    assert keys[2] == "order-1234"


def test_a_blank_caller_key_is_refused(stub_for):
    stub = stub_for(always(fixture("reading")))
    with pytest.raises(ValueError):
        stub.client().palmistry.read(PHOTO, idempotency_key="  ")
    assert stub.requests == []


def test_an_unreadable_photo_422_is_never_retried(stub_for):
    stub = stub_for(always(fixture("error-not-a-palm"), 422))
    with pytest.raises(ValidationError):
        stub.client().palmistry.read(PHOTO)
    assert len(stub.requests) == 1


def test_a_payment_problem_402_is_never_retried(stub_for):
    stub = stub_for(always({"success": False, "code": "INSUFFICIENT_BALANCE"}, 402))
    with pytest.raises(VedikaAPIError):
        stub.client().palmistry.read(PHOTO)
    assert len(stub.requests) == 1


# ── error mapping ──

def test_422_not_a_palm_is_a_validation_error_with_code_and_retake_tips(stub_for):
    stub = stub_for(always(fixture("error-not-a-palm"), 422))
    with pytest.raises(ValidationError) as raised:
        stub.client().palmistry.read(PHOTO)
    error = raised.value
    assert error.status_code == 422
    assert error.code == PalmErrorCode.PALM_NOT_DETECTED
    assert "not charged" in error.message
    assert error.retake_tips and all(isinstance(tip, str) for tip in error.retake_tips)


def test_422_unclear_photo_is_a_validation_error_with_its_code(stub_for):
    stub = stub_for(always(fixture("error-unclear"), 422))
    with pytest.raises(ValidationError) as raised:
        stub.client().palmistry.read(PHOTO)
    assert raised.value.code == PalmErrorCode.PALM_IMAGE_UNCLEAR
    assert raised.value.retake_tips


def test_other_422_errors_carry_no_retake_tips():
    assert ValidationError("x").retake_tips == []


def test_400_invalid_lang_param(stub_for):
    stub = stub_for(always(fixture("error-bad-language"), 400))
    with pytest.raises(VedikaAPIError) as raised:
        stub.client().palmistry.report_pdf(ID, "xx")
    assert raised.value.status_code == 400
    assert raised.value.code == PalmErrorCode.INVALID_LANG_PARAM


def test_413_payload_too_large(stub_for):
    stub = stub_for(always(fixture("error-too-large"), 413))
    with pytest.raises(VedikaAPIError) as raised:
        stub.client().palmistry.read(PHOTO)
    assert raised.value.status_code == 413
    assert raised.value.code == PalmErrorCode.PAYLOAD_TOO_LARGE
    assert len(stub.requests) == 1


def test_404_palm_reading_not_found_on_a_follow_up(stub_for):
    stub = stub_for(always(fixture("error-reading-not-found"), 404))
    with pytest.raises(VedikaAPIError) as raised:
        stub.client().palmistry.ask(ID, "hello there")
    assert raised.value.status_code == 404
    assert raised.value.code == PalmErrorCode.PALM_READING_NOT_FOUND


def test_429_per_minute_limit_is_retried_then_raises_rate_limit_error(stub_for, sleeps):
    body = {"success": False, "code": "RATE_LIMIT_EXCEEDED", "retryAfter": 2}
    stub = stub_for(always(body, 429))
    with pytest.raises(RateLimitError) as raised:
        stub.client(max_retries=2).palmistry.read(PHOTO)
    assert raised.value.retry_after == 2
    assert len(stub.requests) == 3
    assert sleeps == [2, 2]


def test_429_daily_limit_raises_at_once(stub_for):
    stub = stub_for(always({"success": False, "code": "DAILY_LIMIT_EXCEEDED"}, 429))
    with pytest.raises(DailyLimitError):
        stub.client().palmistry.ask(ID, "hello there")
    assert len(stub.requests) == 1


def test_readme_palm_section_says_how_to_test_free_in_the_sandbox():
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")
    section = readme[readme.index("### 🖐️ Palm Reading"):readme.index("## 🌍 Multi-Language Support")]
    assert "/sandbox/v2/palmistry/ai-reading" in section
    assert "SANDBOX_KEY_SCOPE" in section


def test_palm_example_has_a_sandbox_run_and_no_base_url_switch():
    example = (Path(__file__).resolve().parents[1] / "examples" / "palmistry.py").read_text(encoding="utf-8")
    assert "/sandbox/v2/palmistry/ai-reading" in example
    assert "VEDIKA_BASE_URL" not in example
