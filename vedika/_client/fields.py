"""Small helpers that read and write the fields of a request or an answer."""

from __future__ import annotations

import re


def _generation_controls(speed=None, version=None, detail=None, max_tokens=None, stop=None, seed=None, effort=None):
    """Map optional question controls to their API field names.

    A field is included only when it is not None (``0`` is a valid ``seed``).
    ``max_tokens`` goes out as ``maxTokens``. The API checks every value and
    refuses an unsupported one before billing, so nothing is validated here.
    """
    fields = {
        "speed": speed,
        "version": version,
        "detail": detail,
        "maxTokens": max_tokens,
        "stop": stop if stop is None or isinstance(stop, str) else list(stop),
        "seed": seed,
        "effort": effort,
    }
    return {key: value for key, value in fields.items() if value is not None}


def _offset_from_datetime(dt):
    """Extract UTC offset ('+05:30' / 'Z') from an ISO datetime, else None."""
    import re
    m = re.search(r'([+-]\d{2}:?\d{2}|Z)$', dt or '')
    return m.group(1) if m else None

def _v2_list(result):
    """The list of a V2 reply whose ``data`` is a list; any other reply as ``_v2_payload`` gives it."""
    if isinstance(result, dict) and isinstance(result.get("data"), list):
        return result["data"]
    return _v2_payload(result)


def _v2_payload(result):
    """Unwrap a V2 envelope response ({success, data, billing, meta}) to its
    payload. V2 endpoints (Jun 2026 route migration) wrap the body; the legacy
    typed models predate that. Callers attach the full payload to the returned
    model as `.raw` so no field is ever lost to a model-shape mismatch.

    Server-version tolerance (3.0.6): recognise the envelope by the
    load-bearing ``success`` + ``data`` (object) signature that every server
    version shares, rather than blindly returning any top-level ``data`` key.
    Supported versions share the v2 contract, but ``billing`` may be
    absent (moved into ``meta`` or omitted on free/idempotent paths), so we do
    NOT require it. A bare reading payload that itself happens to carry a
    ``data`` field (without ``success: True``) is now left untouched, which
    fixes the previous over-eager unwrap.
    """
    if isinstance(result, dict) and isinstance(result.get("data"), dict):
        # Treat as an envelope when ANY canonical envelope marker is present.
        # This stays tolerant whether the engine sends success/billing/meta or
        # just success, while not unwrapping a bare reading that incidentally
        # carries a nested `data` block with no envelope markers around it.
        if ("success" in result) or ("billing" in result) or ("meta" in result):
            return result["data"]
    return result
