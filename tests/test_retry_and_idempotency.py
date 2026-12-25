"""Retry + idempotency tests.

Every billed route takes a caller retry key, and a resend under the same key is
charged once. So the client puts an ``Idempotency-Key`` on every call except the
Vastu scan operations, and a retry keeps it. These tests pin that on the wire.
"""

import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from vedika import VedikaAPIError
from vedika.client import VastuOperation, VedikaClient


def _serve(handler_cls):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), handler_cls)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def test_certified_post_is_retried_on_503_with_a_stable_idempotency_key():
    seen_keys = []
    attempts = {"n": 0}

    class FlakyThenOK(BaseHTTPRequestHandler):
        def do_POST(self):
            attempts["n"] += 1
            seen_keys.append(self.headers.get("Idempotency-Key"))
            content_length = int(self.headers.get("Content-Length", 0))
            self.rfile.read(content_length)
            if attempts["n"] < 3:
                self.send_response(503)
                self.end_headers()
                return
            payload = b'{"ok": true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *args):
            pass

    server = _serve(FlakyThenOK)
    port = server.server_address[1]
    try:
        client = VedikaClient(
            api_key="vk_test_x",
            base_url=f"http://127.0.0.1:{port}",
            max_retries=3,
        )
        result = client.vastu("properties/list", {"limit": 5})
    finally:
        server.shutdown()

    assert attempts["n"] == 3, "a keyed POST must be retried on 503"
    assert result == {"ok": True}
    assert len(set(seen_keys)) == 1, (
        f"Idempotency-Key must be IDENTICAL across every retry of one call, got {seen_keys}"
    )
    assert seen_keys[0], "Idempotency-Key must actually be set"


IDENTITY = ("idempotency-key", "x-idempotency-key", "x-request-id")


def _flaky(seen, failures=1):
    """A server that answers 503 ``failures`` times, then 200, and records identity headers."""

    class Handler(BaseHTTPRequestHandler):
        def _handle(self):
            seen.append({k.lower(): v for k, v in self.headers.items() if k.lower() in IDENTITY})
            self.rfile.read(int(self.headers.get("Content-Length", 0) or 0))
            failed = len(seen) <= failures
            payload = b"{}" if failed else b'{"ok": true}'
            self.send_response(503 if failed else 200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Retry-After", "0")
            self.end_headers()
            self.wfile.write(payload)

        do_GET = do_POST = _handle

        def log_message(self, *args):
            pass

    return _serve(Handler)


def _run(call, failures=1):
    seen = []
    server = _flaky(seen, failures)
    try:
        client = VedikaClient(api_key="vk_test_x", base_url=f"http://127.0.0.1:{server.server_address[1]}")
        result = call(client)
    finally:
        server.shutdown()
    return seen, result


@pytest.mark.parametrize("method,path", [
    ("GET", "/v2/astrology/panchang"),
    ("GET", "/v2/vastu/reference/directions/8"),
    ("GET", "/v2/calculators/flames/Asha/Ravi"),
    ("POST", "/v2/astrology/kundli"),
    ("POST", "/api/v1/chart"),
    ("POST", "/api/v1/astrology/query"),
    ("POST", "/v2/astrology/karana"),
    ("POST", "/v2/reports/prebuilt/generate"),
])
def test_a_billed_call_is_retried_on_503_under_the_same_key(method, path):
    seen, result = _run(lambda c: c.request(method, path, json={} if method == "POST" else None))
    assert result == {"ok": True}
    assert len(seen) == 2
    assert list(seen[0]) == ["idempotency-key"] and seen[0]["idempotency-key"]
    assert seen[1] == seen[0]


def test_a_key_the_caller_put_in_the_body_is_repeated_in_the_header():
    seen, _ = _run(lambda c: c.request("POST", "/v2/reports/prebuilt/generate", json={"idempotencyKey": "order-123"}))
    assert seen == [{"idempotency-key": "order-123"}] * 2


def test_a_body_key_no_header_can_carry_gets_no_second_key_and_is_not_resent():
    def call(client):
        with pytest.raises(VedikaAPIError):
            client.request("POST", "/v2/astrology/kundli", json={"idempotency_key": "आदेश-१२३"})

    seen, _ = _run(call)
    assert seen == [{}]


def test_every_billed_vastu_get_carries_a_key_and_caller_headers_are_kept():
    seen = []
    server = _flaky(seen, failures=0)
    try:
        client = VedikaClient(api_key="vk_test_x", base_url=f"http://127.0.0.1:{server.server_address[1]}")
        operations = [op for op, contract in client.VASTU_OPERATION_CONTRACTS.items()
                      # Rule versions and job status/results are free reads, not billed GETs.
                      if op != "rules/versions" and not op.startswith("jobs/") and contract["method"] in ("GET", "GET_OR_POST")]
        assert len(operations) == 12
        for prefix in ("/v2/vastu/", "/v2/astrology/vastu/"):
            for operation in operations:
                client._request("GET", prefix + operation, params={"lat": 18.5, "lon": 73.8})
        assert len(seen) == 24
        assert all(list(headers) == ["idempotency-key"] for headers in seen)
        assert len({headers["idempotency-key"] for headers in seen}) == 24

        for header in ("Idempotency-Key", "x-IDEMPOTENCY-key", "X-Request-ID"):
            client.session.headers[header] = "caller-get-key"
            client.vastu_reference("reference/directions/8")
            assert seen[-1] == {header.lower(): "caller-get-key"}
            del client.session.headers[header]
    finally:
        server.shutdown()


def test_two_separate_certified_calls_get_two_different_idempotency_keys():
    seen_keys = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            seen_keys.append(self.headers.get("Idempotency-Key"))
            content_length = int(self.headers.get("Content-Length", 0))
            self.rfile.read(content_length)
            payload = b'{"ok": true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *args):
            pass

    server = _serve(Handler)
    port = server.server_address[1]
    try:
        client = VedikaClient(api_key="vk_test_x", base_url=f"http://127.0.0.1:{port}")
        client.vastu("properties/list", {"limit": 5})
        client.vastu("properties/list", {"limit": 5})
    finally:
        server.shutdown()

    assert len(seen_keys) == 2
    assert seen_keys[0] != seen_keys[1], "two distinct logical calls must NOT share a key"


def test_scan_operations_send_no_retry_header_and_still_retry():
    """Scan save/retrieve/list/delete/timelapse identify a retry by scanId or
    the body's requestId; the server answers 422 to any retry header."""
    seen = []
    attempts = {"n": 0}

    class FlakyThenOK(BaseHTTPRequestHandler):
        def do_POST(self):
            attempts["n"] += 1
            seen.append({k.lower(): v for k, v in self.headers.items()})
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            if attempts["n"] < 2:
                self.send_response(503)
                self.end_headers()
                return
            payload = b'{"success": true, "data": {"scans": [], "nextCursor": null}}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *args):
            pass

    server = _serve(FlakyThenOK)
    try:
        client = VedikaClient(api_key="vk_test_x", base_url=f"http://127.0.0.1:{server.server_address[1]}", max_retries=3)
        client.session.headers["X-Request-Id"] = "session-level-id"
        client.vastu_operation(VastuOperation.SCANS_LIST, {"requestId": "request-00000001", "limit": 1})
    finally:
        server.shutdown()

    assert attempts["n"] == 2, "a scan read is still retried: its identity is in the body"
    for headers in seen:
        assert not {"idempotency-key", "x-idempotency-key", "x-request-id"} & set(headers), headers


def test_scan_operations_refuse_a_caller_idempotency_key():
    import pytest

    client = VedikaClient(api_key="vk_test_x", base_url="http://127.0.0.1:9")
    with pytest.raises(ValueError, match="requestId"):
        client.vastu_operation(VastuOperation.SCANS_LIST, {"requestId": "request-00000001", "limit": 1}, idempotency_key="k")
