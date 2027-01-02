"""The login, the retries and the errors every call of the client stands on."""

from __future__ import annotations

import os
import re
import time
import uuid
from typing import Any, Dict, Optional

import requests
from requests.adapters import HTTPAdapter

from .._url_safety import _is_loopback_host
from .._version import __version__
from ..exceptions import AuthenticationError
from .errors import (
    _NON_RETRYABLE_429_CODES,
    _error_body,
    _error_code,
    _number,
    _raise_api_error,
    _refuse_redirect,
    _retry_after_seconds,
)


def _is_vedika_host(host):
    """Legacy domain classifier; not the credential-routing authority.

    Since 3.0.8 the constructor requires the exact official API origin.
    Retained for historical compatibility; its broader result cannot
    authorize another Vedika subdomain.

    Matching is on the registrable name, never a bare string suffix.
    ``notvedika.io`` ends with "vedika.io" but is a different site and must be
    rejected; ``api.vedika.io.attacker.com`` merely starts with ours. A trailing
    dot is the absolute form of the same name, so it is normalised away rather
    than rejected."""
    if not host:
        return False
    h = host.strip("[]").lower().rstrip(".")
    return h == "vedika.io" or h.endswith(".vedika.io")


class _VedikaSession(requests.Session):
    """A requests.Session that never follows a redirect.

    Stripping auth headers on a redirect is not enough: a 307 or 308 resends
    the private JSON body, and the retained ``Idempotency-Key``, to whatever
    origin the 3xx names. So every request made through this session is sent
    with ``allow_redirects=False`` (ordinary, streaming and voice alike, since
    all of them go through ``send``), the 3xx comes back as the response, and
    the client turns it into a ``VedikaAPIError``. No second request is made.
    """

    def __init__(self):
        super().__init__()
        # With no auth of its own, requests reads ~/.netrc for the host and puts
        # that login over the Authorization header this client set.
        self.auth = self._headers_as_set

    @staticmethod
    def _headers_as_set(request):
        return request

    def send(self, request, **kwargs):
        kwargs["allow_redirects"] = False
        return super().send(request, **kwargs)


_IDEMPOTENCY_HEADER_NAMES = ("idempotency-key", "x-idempotency-key", "x-request-id")
_NO_IDEMPOTENCY = {"Idempotency-Key": None, "X-Idempotency-Key": None, "X-Request-Id": None}
_RETRY_SAFE_METHODS = frozenset(["GET", "HEAD", "OPTIONS", "DELETE", "PUT"])
_RETRYABLE_SERVER_STATUSES = frozenset([500, 502, 503, 504, 529])
# A retry key that can travel in a header: visible ASCII only.
_HEADER_KEY = re.compile(r"[\x21-\x7e]+")


def _body_retry_key(data):
    """The retry key the caller put in a JSON body, if any."""
    if isinstance(data, dict):
        key = data.get("idempotencyKey") or data.get("idempotency_key")
        if isinstance(key, str) and key.strip():
            return key.strip()
    return None


_BODY_IDENTITY_SCAN_OPS = frozenset({"save", "retrieve", "list", "delete", "timelapse"})


def _uses_body_identity(endpoint):
    """True for the scan operations whose retry identity lives in the JSON body."""
    path = endpoint.split("?", 1)[0]
    for prefix in ("/v2/vastu/scans/", "/v2/astrology/vastu/scans/"):
        if path.startswith(prefix):
            return path[len(prefix):] in _BODY_IDENTITY_SCAN_OPS
    return False


# Saving a new voice agent or document: the server reads no retry key here, so a resend after a
# lost answer would save a second one.
_UNKEYED_CREATE_PATH = re.compile(r"/api/v1/voice/agents(?:/[^/]+/documents)?")


class _ClientBase:
    """The login, the retries and the errors every call of the client stands on."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.vedika.io",
        timeout: int = 660,  # an answer that is not streamed can take 10 minutes
        max_retries: int = 3,
        cache_enabled: bool = True,
        language: Optional[str] = None,
        allow_insecure_http: bool = False,
        max_retry_wait: float = 60.0,
        sandbox: bool = False,
    ):
        self.sandbox = bool(sandbox)
        # The sandbox is keyless: a key passed in or found in the environment
        # is dropped so it can never travel to a free, unauthenticated route.
        self.api_key = None if self.sandbox else ((api_key or os.getenv("VEDIKA_API_KEY") or "").strip() or None)
        if not self.api_key and not self.sandbox:
            raise AuthenticationError(
                "API key is required. Get one at https://vedika.io/dashboard.html"
            )

        self.base_url = base_url.rstrip("/")

        # Validate before creating a session that holds credential headers.
        # The legacy allow_insecure_http argument cannot bypass this policy.
        from urllib.parse import urlparse
        try:
            parsed = urlparse(self.base_url)
            scheme = (parsed.scheme or "").lower()
            host = parsed.hostname
            port = parsed.port
        except ValueError:
            raise ValueError("Invalid base_url") from None
        # Reject embedded credentials / path / query / fragment: the URL
        # "https://api.vedika.io@attacker.invalid" parses with host
        # "attacker.invalid" but reads as api.vedika.io, so the Bearer API key
        # would ride to the attacker on the first request.
        if parsed.username or parsed.password:
            raise ValueError(
                "base_url must not contain embedded credentials (user:pass@host)"
            )
        if (parsed.path and parsed.path != "/") or parsed.query or parsed.fragment:
            raise ValueError(
                "base_url must be a bare origin (scheme://host[:port]) with no "
                "path, query, or fragment"
            )
        official = scheme == "https" and host == "api.vedika.io" and port in (None, 443)
        local = scheme == "http" and _is_loopback_host(host)
        if not (official or local):
            raise ValueError(
                "base_url must use https://api.vedika.io or loopback http://; "
                "custom origins are not allowed"
            )

        # Loopback never leaves the machine, so cleartext is fine there and local
        # development against a stub server keeps working without an escape hatch.
        if not _is_loopback_host(parsed.hostname):
            # Retain the Vedika domain guard beneath the stricter exact-origin
            # gate above. It cannot broaden the accepted destination set.
            if not _is_vedika_host(parsed.hostname):
                raise ValueError(
                    "base_url must be a Vedika origin (vedika.io or a "
                    "*.vedika.io subdomain) or loopback - refusing to send the "
                    "API key to %s://%s. To route requests through your own "
                    "gateway, proxy them server-side and keep the key there."
                    % (scheme, parsed.netloc)
                )
            if scheme != "https":
                raise ValueError(
                    "base_url must be https:// - refusing to send the API key "
                    "to %s in the clear." % parsed.netloc
                )

        # `allow_insecure_http` predates the origin policy above. It could only
        # ever have permitted one thing: the API key, in cleartext, to a remote
        # host. That is a credential leak rather than a configuration
        # preference, so it no longer has anything left to allow. The parameter
        # is still accepted so existing callers do not crash on an unexpected
        # keyword, but passing it where it would have mattered now fails loudly
        # instead of silently doing nothing - a caller who believes they opted
        # in deserves to be told they did not.
        if allow_insecure_http and not _is_loopback_host(parsed.hostname):
            raise ValueError(
                "allow_insecure_http no longer permits sending the API key over "
                "remote cleartext HTTP; it was a credential leak. Use https:// "
                "to a Vedika origin, or proxy server-side and keep the key there."
            )

        self.timeout = timeout
        self.max_retries = max(0, int(max_retries))
        self.max_retry_wait = float(max_retry_wait)
        self.cache_enabled = cache_enabled
        self.language = language

        # _VedikaSession never follows a redirect (see the class docstring).
        # Retries are NOT delegated to urllib3: its status retry swallowed the
        # typed 402/429 errors into a generic RetryError once attempts ran out,
        # slept on a daily-limit 429 and trusted an uncapped Retry-After. `_request`
        # runs the retry policy itself (see `_retry_delay`), so the adapter makes
        # exactly one attempt.
        self.session = _VedikaSession()
        # A local server is called directly.
        self.session.trust_env = not _is_loopback_host(host)
        adapter = HTTPAdapter(max_retries=0)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

        # Authorization: Bearer is the documented credential and takes
        # precedence at the API. The key is sent once, not duplicated into
        # X-API-Key as well.
        self.session.headers.update({
            "Content-Type": "application/json",
            "User-Agent": f"vedika-python-sdk/{__version__}"
        })
        if not self.sandbox:
            self.session.headers["Authorization"] = f"Bearer {self.api_key}"

    def _sandbox_endpoint(self, endpoint: str) -> str:
        """Map a production endpoint to its keyless sandbox route, or refuse."""
        if endpoint.startswith("/v2/astrology/"):
            return "/sandbox/astrology/" + endpoint[len("/v2/astrology/"):]
        if endpoint.startswith("/sandbox/"):
            return endpoint
        raise ValueError(
            "This call has no sandbox route (%s). Create the client without "
            "sandbox=True and an API key to use it." % endpoint.split("?", 1)[0]
        )

    def _retry_delay(self, response, attempt, retry_safe):
        """Seconds to wait before retrying this response, or None to give up.

        Policy (decided from the response body ``code``, never from the
        ``x-ratelimit-*`` headers, which describe the per-minute limiter even
        when another limiter refused the call):

        * 401, 402, 4xx other than 429: never retried.
        * 429 ``DAILY_LIMIT_EXCEEDED`` / ``PLAN_LIMIT_EXCEEDED`` /
          ``MONTHLY_SPEND_LIMIT_REACHED``: never retried.
        * any other 429: refused before the call ran, so it is safe to resend.
          Waits the body ``retryAfter`` (or Retry-After), and gives up when
          that exceeds ``max_retry_wait``.
        * 500/502/503/504: retried only when resending cannot charge twice, that
          is GET/DELETE or a call that carries an idempotency key.
        """
        if attempt >= self.max_retries:
            return None
        status = response.status_code
        backoff = min(self.max_retry_wait, 0.5 * (2 ** attempt))
        if status == 429:
            body = _error_body(response)
            if _error_code(body) in _NON_RETRYABLE_429_CODES:
                return None
            wait = _retry_after_seconds(response, body)
            if wait is None:
                return backoff
            return wait if wait <= self.max_retry_wait else None
        if status in _RETRYABLE_SERVER_STATUSES and retry_safe:
            wait = _retry_after_seconds(response, _error_body(response)) if status == 529 else _number(response.headers.get("Retry-After"))
            return min(self.max_retry_wait, wait) if wait is not None else backoff
        return None

    def _retry_key_headers(self, data=None) -> Optional[Dict[str, str]]:
        """The retry key header of one call that got no ``idempotency_key``.

        None when the caller set an identity header on the session (it is never
        replaced), or named a body key that no header can carry. A body key is
        otherwise repeated in the header, so no second key sits beside it.
        """
        if any(name.lower() in _IDEMPOTENCY_HEADER_NAMES for name in self.session.headers):
            return None
        own = _body_retry_key(data)
        if own is None:
            return {"Idempotency-Key": str(uuid.uuid4())}
        return {"Idempotency-Key": own} if _HEADER_KEY.fullmatch(own) else None

    def _request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        *,
        idempotency_key: Optional[str] = None,
        files: Optional[Dict[str, Any]] = None,
        timeout: Optional[float] = None,
        raw: bool = False,
    ) -> Any:
        """Make HTTP request to the API.

        Idempotency: every call carries an ``Idempotency-Key`` (the caller's,
        else a new one), so a resend of a billed call is charged once. Vastu
        scan operations are the exception: the API refuses a key there. The key
        is created once per logical call and reused by every retry.
        """
        method = method.upper()
        if self.sandbox:
            endpoint = self._sandbox_endpoint(endpoint)
        url = f"{self.base_url}{endpoint}"
        path = endpoint.split("?", 1)[0]

        batch = path in (
            "/v2/vastu/assessments/batch", "/v2/astrology/vastu/assessments/batch",
            "/v2/vastu/jobs", "/v2/astrology/vastu/jobs",
            "/v2/vastu/plan/instant-report", "/v2/astrology/vastu/plan/instant-report",
        )
        if (batch or idempotency_key is not None) and (
            not isinstance(idempotency_key, str) or not idempotency_key.strip()
        ):
            raise ValueError("A nonblank caller-retained Idempotency-Key is required")

        # Scan save/retrieve/list/delete/timelapse carry their retry identity in
        # the body (scanId or requestId); the server answers 422 to any retry
        # header, including one set on the session, so all three are removed.
        body_identity = _uses_body_identity(endpoint)
        unkeyed = method == "POST" and _UNKEYED_CREATE_PATH.fullmatch(path) is not None
        headers: Optional[Dict[str, Any]] = None
        if body_identity:
            if idempotency_key is not None:
                raise ValueError(
                    "Scan operations use scanId or requestId in the body; do not pass an Idempotency-Key"
                )
            headers = dict(_NO_IDEMPOTENCY)
        elif idempotency_key is not None:
            headers = {"Idempotency-Key": idempotency_key}
        elif not unkeyed:
            headers = self._retry_key_headers(data)

        raw_body = None
        if files is not None:
            # Encode the multipart body ONCE. A retry that let requests encode it
            # again would pick a new boundary, so the same Idempotency-Key would
            # arrive with different bytes and read as a conflicting request.
            raw_body, content_type = requests.models.RequestEncodingMixin._encode_files(files, {})
            headers = {**(headers or {}), "Content-Type": content_type}

        keyed = not body_identity and (
            headers is not None and any(
                name.lower() in _IDEMPOTENCY_HEADER_NAMES and value for name, value in headers.items()
            ) or any(name.lower() in _IDEMPOTENCY_HEADER_NAMES for name in self.session.headers)
        )
        # A POST that carries no key is never resent after a 5xx or a timeout: the
        # first attempt may already have been charged. Scan operations dedupe on
        # the body identity, so they are safe to resend.
        # A token count is free, so it is safe too.
        repeatable = method in _RETRY_SAFE_METHODS or body_identity or path == "/api/v1/models/count-tokens"
        retry_safe = repeatable or keyed
        attempt = 0
        while True:
            try:
                response = self.session.request(
                    method=method,
                    url=url,
                    json=data if raw_body is None else None,
                    data=raw_body,
                    params=params,
                    timeout=self.timeout if timeout is None else timeout,
                    headers=headers,
                )
            except requests.exceptions.RequestException as exc:
                if retry_safe and attempt < self.max_retries:
                    time.sleep(min(self.max_retry_wait, 0.5 * (2 ** attempt)))
                    attempt += 1
                    continue
                from ..exceptions import NetworkError, TimeoutError

                if isinstance(exc, requests.exceptions.Timeout):
                    raise TimeoutError(
                        "Request timed out. For complex queries, try increasing timeout.", status_code=None
                    ) from None
                raise NetworkError("Request failed. Check the connection and retry.") from None

            _refuse_redirect(response)
            if response.status_code < 400:
                return response.content if raw else response.json()

            delay = self._retry_delay(response, attempt, retry_safe)
            if delay is None:
                _raise_api_error(response, self.api_key)
            time.sleep(delay)
            attempt += 1

    def request(
        self,
        method: str,
        path: str,
        *,
        json: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        idempotency_key: Optional[str] = None,
    ) -> Any:
        """Call any API operation, with the client's auth, retry and error handling.

        Use it for operations that have no named method yet. ``path`` is a path on
        the API origin, for example ``"/v2/astrology/kundli"``; a full URL is
        refused so the API key can only travel to ``base_url``. Returns the
        decoded JSON body, or raises the same typed errors as the named methods.

        A new ``Idempotency-Key`` is made for the call and kept across its
        retries. Pass ``idempotency_key`` to make a resend from your own code a
        retry of the same call.
        """
        if not isinstance(path, str) or not path.startswith("/") or path.startswith("//") or "://" in path or "\\" in path:
            raise ValueError("path must be a path on the API origin such as '/v2/astrology/kundli'")
        return self._request(
            method, path, data=json, params=params, idempotency_key=idempotency_key
        )

    def __repr__(self) -> str:
        return f"VedikaClient(api_key={'***' + self.api_key[-4:] if self.api_key else 'None'})"
