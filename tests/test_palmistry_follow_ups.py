"""Palm reading: the calls that use a reading made before (ask, compatibility, with_chart, report and delete)."""

import pytest

from vedika import (
    PalmAnswer,
    PalmCompatibility,
    PalmDeleteResult,
    PalmErrorCode,
    PalmReportPdf,
    PalmWithChart,
    VedikaAPIError,
)

from palm_stub import ID, ID_B, fixture, stub_for, always  # noqa: F401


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
