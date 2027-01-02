"""What an error answer of the API becomes."""

from __future__ import annotations

from ..exceptions import (
    AuthenticationError,
    DailyLimitError,
    InsufficientCreditsError,
    OutputBudgetExhaustedError,
    ProUltraUnavailableError,
    QuestionErrorCode,
    RateLimitError,
    SubscriptionExpiredError,
    ValidationError,
    VedikaAPIError,
)


def _refuse_redirect(response):
    """Raise for any 3xx: it is never followed, so nothing is forwarded."""
    if 300 <= response.status_code < 400:
        raise VedikaAPIError(
            f"Unexpected redirect (HTTP {response.status_code}) not followed; credentials and the "
            "request body were not forwarded. Check base_url.",
            status_code=response.status_code,
        )


# 429 codes that a short wait cannot fix: the allowance resets later, so a retry
# only burns calls. Anything else on a 429 is treated as a per-minute limit.
# MONTHLY_SPEND_LIMIT_REACHED clears only when the UTC month rolls over or the
# account owner raises or removes the limit.
_NON_RETRYABLE_429_CODES = frozenset(
    ["DAILY_LIMIT_EXCEEDED", "PLAN_LIMIT_EXCEEDED", "MONTHLY_SPEND_LIMIT_REACHED"]
)


def _number(value):
    """A finite non-negative float from a JSON number or numeric string, else None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        number = float(value)
    elif isinstance(value, str):
        try:
            number = float(value.strip())
        except ValueError:
            return None
    else:
        return None
    return number if number == number and number not in (float("inf"), float("-inf")) and number >= 0 else None


def _error_body(response):
    try:
        body = response.json()
    except ValueError:
        return {}
    return body if isinstance(body, dict) else {}


def _error_code(body):
    code = body.get("code")
    error = body.get("error")
    if not isinstance(code, str) and isinstance(error, dict):
        code = error.get("code") or error.get("type")
    return code if isinstance(code, str) and code else None


def _retry_after_seconds(response, body):
    """Seconds to wait from the 429/503/529 body ``retryAfter`` / ``retryAfterSeconds`` or Retry-After header."""
    value = _number(body.get("retryAfter"))
    if value is None:
        error = body.get("error")
        value = _number(error.get("retryAfter")) if isinstance(error, dict) else None
    if value is None:
        value = _number(body.get("retryAfterSeconds"))
    if value is None:
        value = _number(response.headers.get("Retry-After"))
    return value


def _raise_api_error(response, api_key):
    """Raise the typed SDK exception for a >= 400 response (never retries).

    The error carries ``request_id`` and ``rate_limit`` from the response
    headers, so a failed call can be quoted to support.
    """
    from .._stream import attach_response_meta

    with attach_response_meta(response):
        status = response.status_code
        body = _error_body(response)
        code = _error_code(body)
        error = body.get("error")
        message = next((value for value in (
            body.get("message"), error,
            error.get("message") if isinstance(error, dict) else None,
        ) if isinstance(value, str) and value.strip()), None)
        # The sandbox client holds no key (api_key is None): redact only a real key.
        if message is not None and isinstance(api_key, str) and api_key:
            message = message.replace(api_key, "[REDACTED]")
        if status == 401:
            raise AuthenticationError("Invalid API key", code=code)
        if status == 402:
            if code == "SUBSCRIPTION_EXPIRED":
                raise SubscriptionExpiredError(message or "Subscription expired", code=code)
            wallet = body.get("wallet")
            if not isinstance(wallet, dict):
                wallet = {}
            purchase_url = body.get("purchaseUrl")
            raise InsufficientCreditsError(
                message or "Payment required",
                code=code,
                required=_number(wallet.get("required")),
                available=_number(wallet.get("available")),
                deficit=_number(wallet.get("deficit")),
                purchase_url=purchase_url if isinstance(purchase_url, str) else None,
            )
        if status == 429:
            retry_after = _retry_after_seconds(response, body)
            if code in _NON_RETRYABLE_429_CODES:
                fallback = "Monthly spend limit reached" if code == "MONTHLY_SPEND_LIMIT_REACHED" else "Daily call limit reached"
                raise DailyLimitError(message or fallback, code=code, retry_after=retry_after)
            raise RateLimitError(message or "Rate limit exceeded. Please wait a moment.", code=code, retry_after=retry_after)
        if status == 422:
            data = body.get("data")
            tips = data.get("retakeTips") if isinstance(data, dict) else None
            raise ValidationError(
                message or "Invalid input",
                code=code,
                retake_tips=[tip for tip in tips if isinstance(tip, str)] if isinstance(tips, list) else None,
            )
        # Pro Ultra's two refusals get their own types. Both are answered before
        # anything is billed, and neither is ever retried with other settings.
        if status == 503 and code == QuestionErrorCode.PRO_ULTRA_UNAVAILABLE:
            raise ProUltraUnavailableError(
                message or "Vedika Pro Ultra is temporarily unavailable",
                code=code,
                retry_after=_retry_after_seconds(response, body),
            )
        if status == 400 and code == QuestionErrorCode.OUTPUT_BUDGET_EXHAUSTED:
            raise OutputBudgetExhaustedError(
                message or "The output budget for this request was used up before an answer was written",
                code=code,
            )
        raise VedikaAPIError(message or "API request failed", status_code=status, code=code)
