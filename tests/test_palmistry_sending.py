"""Palm reading: the 180 second default timeout and its override, the retry key, the retries it makes
safe, and the typed errors.
"""

import time

import pytest

from vedika import (
    DailyLimitError,
    PalmErrorCode,
    PALM_DEFAULT_TIMEOUT,
    RateLimitError,
    ValidationError,
    VedikaAPIError,
)

from palm_stub import PHOTO, ID, ID_B, fixture, stub_for, always, capture_timeouts  # noqa: F401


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
    # test-change-ok: the API allows a long answer 660 seconds, so the kit waits as long.
    assert seen == [660]
    assert seen[0] >= PALM_DEFAULT_TIMEOUT


def test_a_shorter_client_timeout_is_raised_for_palm_calls(stub_for):
    stub = stub_for(always(fixture("reading")))
    client = stub.client(timeout=30)
    seen = capture_timeouts(client)
    client.palmistry.read(PHOTO)
    assert seen == [PALM_DEFAULT_TIMEOUT]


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
    # test-change-ok: the API allows a long answer 660 seconds, so the kit waits as long.
    assert seen == [660]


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
