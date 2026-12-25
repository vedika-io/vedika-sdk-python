"""
Palm reading: response types, photo and PDF helpers and the ``client.palmistry`` calls.

A photo is read once with :meth:`PalmistryDomain.read`. Every other call uses the
``reading_id`` it returns, so the photo is never sent again. Readings are kept
for 30 days.

Example:
    >>> reading = client.palmistry.read("palm.jpg", hand="right")
    >>> answer = client.palmistry.ask(reading.reading_id, "Meri career line kaisi hai?", language="hinglish")
    >>> pdf = client.palmistry.report_pdf_bytes(reading.reading_id)
    >>> client.palmistry.delete_reading(reading.reading_id)
"""

import base64
import binascii
import os
import re
from dataclasses import dataclass, field
from typing import IO, Any, Dict, List, Optional, Sequence, TypedDict, Union

from .exceptions import InvalidInputError, VedikaAPIError

# Palm calls are slow: the wait is at least this many seconds unless the caller sets one.
PALM_DEFAULT_TIMEOUT = 180.0

_READING_ID_START = "palm_"


# ── Input types ──

PalmImage = Union[bytes, bytearray, memoryview, str, "os.PathLike[str]", Dict[str, str], IO[bytes]]
"""A palm photo: image bytes, a path (``str`` or ``pathlib.Path``), a ``data:`` URI,
``{"base64": "..."}``, or an open binary file (anything with ``read()``)."""


class PalmHandPhoto(TypedDict):
    """One photo of a two-hand reading."""

    image: PalmImage
    hand: str  # "left" or "right"


class PalmHistoryMessage(TypedDict):
    """An earlier message of a question conversation."""

    role: str  # "user" or "assistant"
    content: str


class _PalmReportBrandingOptional(TypedDict, total=False):
    name: str
    logoBase64: str
    logoUrl: str
    accentColor: str  # a hex colour such as "#6d28d9"


class PalmReportBranding(_PalmReportBrandingOptional):
    """White-label settings for the PDF report (all keys optional)."""


def _bad_input(message: str) -> InvalidInputError:
    """An input mistake, raised before anything is sent: a VedikaAPIError and a ValueError."""
    return InvalidInputError(message)


def assert_palm_reading_id(value: Any, field_name: str = "reading_id") -> str:
    """Refuse an id that is not a palm reading id, before any request is sent."""
    if not isinstance(value, str) or not value.strip().startswith(_READING_ID_START):
        raise _bad_input("%s must be the palm_... id returned by palmistry.read" % field_name)
    return value.strip()


_BASE64_PHOTO_MIN_LENGTH = 512
_BASE64_PHOTO = re.compile(r"[A-Za-z0-9+/_\-\r\n]+={0,2}")


def _looks_like_base64_photo(text: str) -> bool:
    trimmed = text.strip()
    return len(trimmed) >= _BASE64_PHOTO_MIN_LENGTH and _BASE64_PHOTO.fullmatch(trimmed) is not None


def _unreadable_photo_message(text: Any) -> str:
    """The error text for a photo path that cannot be read; it never repeats a long string, which may be the photo."""
    hint = "If this is base64, pass {'base64': ...}."
    text = os.fsdecode(text)
    if len(text) > 120:
        return "Cannot read the photo file (%d characters). %s" % (len(text), hint)
    shown = text[:40] + ("..." if len(text) > 40 else "")
    return "Cannot read the photo file: %s (%d characters). %s" % (shown, len(text), hint)


MAX_QUESTION_IMAGES = 600
_QUESTION_BASE64 = re.compile(r"^[A-Za-z0-9+/\r\n]{16,}={0,2}$")


#: ``code`` values the API sends for a refused photo (HTTP 400, not charged).
IMAGE_INPUT_ERROR_CODES = frozenset({
    "IMAGE_INPUT_REQUIRES_PRO_ULTRA",
    "IMAGE_INPUT_TOO_MANY",
    "IMAGE_INPUT_TOO_LARGE",
    "IMAGE_INPUT_UNSUPPORTED_TYPE",
    "IMAGE_INPUT_INVALID",
    "IMAGE_INPUT_INVALID_URL",
})


def encode_question_image(image) -> str:
    """A photo to send with a question: bytes, ``{"base64": ...}``, a ``data:``
    URI, bare base64 or a public https URL. A file path is not read: pass
    ``Path(...).read_bytes()``.
    """
    if isinstance(image, (bytes, bytearray, memoryview, dict)):
        return encode_palm_image(image)
    if isinstance(image, str):
        text = image.strip()
        if text.startswith(("data:", "https://")) or _QUESTION_BASE64.match(text):
            return text
    raise _bad_input(
        "A question image must be bytes, a data: URI, base64 or an https URL; pass file contents as bytes"
    )


def encode_question_images(images) -> list:
    if isinstance(images, (str, bytes, dict)):
        raise _bad_input("images must be a list")
    items = list(images)
    if len(items) > MAX_QUESTION_IMAGES:
        raise _bad_input(f"Send at most {MAX_QUESTION_IMAGES} images per question")
    return [encode_question_image(item) for item in items]


def encode_palm_image(image: PalmImage) -> str:
    """The base64 text the API expects for a photo.

    Accepts bytes, a file path (``str`` or ``pathlib.Path``), a ``data:`` URI,
    ``{"base64": "..."}`` and an open binary file. Raises ``InvalidInputError`` (a ``VedikaAPIError`` and a
    ``ValueError``) for an empty or unreadable photo.
    """
    if isinstance(image, (bytes, bytearray, memoryview)):
        data = bytes(image)
        if not data:
            raise _bad_input("The photo is empty")
        return base64.b64encode(data).decode("ascii")
    if isinstance(image, dict):
        text = image.get("base64")
        if not isinstance(text, str) or not text.strip():
            raise _bad_input("The base64 photo is empty")
        return text.strip()
    if isinstance(image, str) and image.startswith("data:"):
        return image
    if isinstance(image, (str, os.PathLike)):
        if isinstance(image, str) and not image.strip():
            raise _bad_input("The photo path is empty")
        # A long string of base64 characters is a photo, not a path.
        if isinstance(image, str) and _looks_like_base64_photo(image):
            return image.strip()
        try:
            with open(image, "rb") as handle:
                data = handle.read()
        except OSError:
            raise _bad_input(_unreadable_photo_message(os.fspath(image))) from None
        if not data:
            raise _bad_input("The photo file is empty")
        return base64.b64encode(data).decode("ascii")
    reader = getattr(image, "read", None)
    if callable(reader):
        data = reader()
        if isinstance(data, str) or not data:
            raise _bad_input("The photo file must be open in binary mode and not empty")
        return base64.b64encode(bytes(data)).decode("ascii")
    raise _bad_input("image must be bytes, a file path, a data: URI, {'base64': ...} or an open binary file")


def build_palm_read_body(
    image: Optional[PalmImage] = None,
    *,
    hand: Optional[str] = None,
    images: Optional[Sequence[PalmHandPhoto]] = None,
    dominant_hand: Optional[str] = None,
    language: Optional[str] = None,
    overlay: Optional[bool] = None,
    depth: Optional[str] = None,
    question: Optional[str] = None,
    birth_details: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """The JSON body of an ``ai-reading`` call."""
    if (image is None) == (images is None):
        raise _bad_input("Send either image (one photo) or images (one or two photos), not both and not neither")
    body: Dict[str, Any] = {}
    if image is not None:
        body["image"] = encode_palm_image(image)
        if hand is not None:
            body["hand"] = hand
    else:
        if not isinstance(images, (list, tuple)) or not 1 <= len(images) <= 2:
            raise _bad_input("images must hold one or two photos")
        body["images"] = [
            {"image": encode_palm_image(entry["image"]), "hand": entry["hand"]} for entry in images
        ]
    if dominant_hand is not None:
        body["dominantHand"] = dominant_hand
    if language is not None:
        body["language"] = language
    if overlay is not None:
        body["overlay"] = overlay
    if depth is not None:
        body["depth"] = depth
    if question is not None:
        body["question"] = question
    if birth_details is not None:
        body["birthDetails"] = dict(birth_details)
    return body


def decode_palm_pdf(pdf_base64: Any) -> bytes:
    """The PDF file from a report's ``pdfBase64``. Raises ``VedikaAPIError`` if it is not a PDF."""
    if not isinstance(pdf_base64, str) or not pdf_base64:
        raise VedikaAPIError("The report response carried no PDF")
    try:
        data = base64.b64decode(pdf_base64, validate=True)
    except (binascii.Error, ValueError):
        raise VedikaAPIError("The report response did not hold a PDF") from None
    if not data.startswith(b"%PDF"):
        raise VedikaAPIError("The report response did not hold a PDF")
    return data


# ── Response types ──

def _payload(result: Any) -> Dict[str, Any]:
    """The ``data`` object of a /v2 envelope (or the object itself when unwrapped)."""
    if isinstance(result, dict) and isinstance(result.get("data"), dict):
        return result["data"]
    return result if isinstance(result, dict) else {}


def _billing(result: Any) -> Optional[Dict[str, Any]]:
    billing = result.get("billing") if isinstance(result, dict) else None
    return billing if isinstance(billing, dict) else None


@dataclass
class PalmReading:
    """One palm reading. Keep ``reading_id``: it names this reading in every later call.

    For a two-hand reading, ``hands`` holds each hand's own reading and ``comparison``
    how they differ. ``raw`` is the full response data, so no field is ever lost.
    """

    reading_id: str
    hand: str = ""
    language: str = "en"
    summary: str = ""
    reading: Dict[str, Any] = field(default_factory=dict)
    lines: List[Dict[str, Any]] = field(default_factory=list)
    mounts: List[Dict[str, Any]] = field(default_factory=list)
    fingers: List[Dict[str, Any]] = field(default_factory=list)
    hand_shape: Dict[str, Any] = field(default_factory=dict)
    image_quality: Optional[str] = None
    retake_tips: List[str] = field(default_factory=list)
    overlay: Optional[Dict[str, Any]] = None
    hands: Optional[Dict[str, Any]] = None
    comparison: Optional[Dict[str, Any]] = None
    disclaimer: str = ""
    billing: Optional[Dict[str, Any]] = field(default=None, repr=False)
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)
    depth: Optional[str] = None
    """Which reading this is, and which one was charged: ``"standard"`` or ``"deep"``."""
    answer: Optional[str] = None
    """The answer to the ``question`` you sent with a deep reading."""
    based_on: List[Dict[str, Any]] = field(default_factory=list)
    """What ``answer`` rests on."""
    chart: Optional[Dict[str, Any]] = None
    """The birth chart ``answer`` used, when you sent ``birth_details``."""
    timing: Optional[Dict[str, Any]] = None
    """The running periods of that chart."""

    @classmethod
    def from_response(cls, result: Any) -> "PalmReading":
        data = _payload(result)
        return cls(
            reading_id=str(data.get("readingId", "")),
            hand=str(data.get("hand", "")),
            language=str(data.get("language", "en")),
            summary=str(data.get("summary", "")),
            reading=dict(data.get("reading") or {}),
            lines=list(data.get("lines") or []),
            mounts=list(data.get("mounts") or []),
            fingers=list(data.get("fingers") or []),
            hand_shape=dict(data.get("handShape") or {}),
            image_quality=data.get("imageQuality"),
            retake_tips=[t for t in (data.get("retakeTips") or []) if isinstance(t, str)],
            overlay=data.get("overlay") if isinstance(data.get("overlay"), dict) else None,
            hands=data.get("hands") if isinstance(data.get("hands"), dict) else None,
            comparison=data.get("comparison") if isinstance(data.get("comparison"), dict) else None,
            disclaimer=str(data.get("disclaimer", "")),
            billing=_billing(result),
            raw=data,
            depth=data.get("depth"),
            answer=data.get("answer"),
            based_on=list(data.get("basedOn") or []),
            chart=data.get("chart") if isinstance(data.get("chart"), dict) else None,
            timing=data.get("timing") if isinstance(data.get("timing"), dict) else None,
        )


@dataclass
class PalmAnswer:
    """The answer to a follow-up question.

    ``status`` is ``answered``, ``not_shown`` (the palm does not show it)
    or ``safety`` (a refused question).
    """

    reading_id: str
    status: str
    answer: str
    language: str = "en"
    based_on: List[Dict[str, Any]] = field(default_factory=list)
    follow_ups: List[str] = field(default_factory=list)
    history_turns_used: int = 0
    safety_note: Optional[str] = None
    disclaimer: str = ""
    billing: Optional[Dict[str, Any]] = field(default=None, repr=False)
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_response(cls, result: Any) -> "PalmAnswer":
        data = _payload(result)
        return cls(
            reading_id=str(data.get("readingId", "")),
            status=str(data.get("status", "")),
            answer=str(data.get("answer", "")),
            language=str(data.get("language", "en")),
            based_on=list(data.get("basedOn") or []),
            follow_ups=[f for f in (data.get("followUps") or []) if isinstance(f, str)],
            history_turns_used=int(data.get("historyTurnsUsed") or 0),
            safety_note=data.get("safetyNote"),
            disclaimer=str(data.get("disclaimer", "")),
            billing=_billing(result),
            raw=data,
        )


@dataclass
class PalmCompatibility:
    """Palm compatibility of two stored readings."""

    overall: Dict[str, Any] = field(default_factory=dict)
    themes: List[Dict[str, Any]] = field(default_factory=list)
    shared_strengths: List[Dict[str, Any]] = field(default_factory=list)
    friction_points: List[Dict[str, Any]] = field(default_factory=list)
    practical_advice: List[Dict[str, Any]] = field(default_factory=list)
    caveats: List[str] = field(default_factory=list)
    readings: Dict[str, Any] = field(default_factory=dict)
    language: str = "en"
    disclaimer: str = ""
    billing: Optional[Dict[str, Any]] = field(default=None, repr=False)
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_response(cls, result: Any) -> "PalmCompatibility":
        data = _payload(result)
        return cls(
            overall=dict(data.get("overall") or {}),
            themes=list(data.get("themes") or []),
            shared_strengths=list(data.get("sharedStrengths") or []),
            friction_points=list(data.get("frictionPoints") or []),
            practical_advice=list(data.get("practicalAdvice") or []),
            caveats=[c for c in (data.get("caveats") or []) if isinstance(c, str)],
            readings=dict(data.get("readings") or {}),
            language=str(data.get("language", "en")),
            disclaimer=str(data.get("disclaimer", "")),
            billing=_billing(result),
            raw=data,
        )


@dataclass
class PalmWithChart:
    """A palm reading set beside the birth chart."""

    reading_id: str
    hand: str = ""
    synthesis: Dict[str, Any] = field(default_factory=dict)
    themes: List[Dict[str, Any]] = field(default_factory=list)
    chart: Dict[str, Any] = field(default_factory=dict)
    timing: Dict[str, Any] = field(default_factory=dict)
    caveats: List[str] = field(default_factory=list)
    language: str = "en"
    disclaimer: str = ""
    billing: Optional[Dict[str, Any]] = field(default=None, repr=False)
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_response(cls, result: Any) -> "PalmWithChart":
        data = _payload(result)
        return cls(
            reading_id=str(data.get("readingId", "")),
            hand=str(data.get("hand", "")),
            synthesis=dict(data.get("synthesis") or {}),
            themes=list(data.get("themes") or []),
            chart=dict(data.get("chart") or {}),
            timing=dict(data.get("timing") or {}),
            caveats=[c for c in (data.get("caveats") or []) if isinstance(c, str)],
            language=str(data.get("language", "en")),
            disclaimer=str(data.get("disclaimer", "")),
            billing=_billing(result),
            raw=data,
        )


@dataclass
class PalmReportPdf:
    """The PDF report as the API returns it. :meth:`to_bytes` gives the file."""

    reading_id: str
    pdf_base64: str = field(default="", repr=False)
    content_type: str = "application/pdf"
    page_count: int = 0
    size_bytes: int = 0
    hand: str = ""
    language: str = "en"
    includes_chart: bool = False
    billing: Optional[Dict[str, Any]] = field(default=None, repr=False)
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_response(cls, result: Any) -> "PalmReportPdf":
        data = _payload(result)
        return cls(
            reading_id=str(data.get("readingId", "")),
            pdf_base64=str(data.get("pdfBase64", "")),
            content_type=str(data.get("contentType", "application/pdf")),
            page_count=int(data.get("pageCount") or 0),
            size_bytes=int(data.get("pdfBytes") or 0),
            hand=str(data.get("hand", "")),
            language=str(data.get("language", "en")),
            includes_chart=bool(data.get("includesChart", False)),
            billing=_billing(result),
            raw=data,
        )

    def to_bytes(self) -> bytes:
        """The PDF file, decoded."""
        return decode_palm_pdf(self.pdf_base64)


@dataclass
class PalmDeleteResult:
    """Result of :meth:`PalmistryDomain.delete_reading`."""

    reading_id: str
    deleted: bool
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_response(cls, result: Any) -> "PalmDeleteResult":
        data = _payload(result)
        return cls(
            reading_id=str(data.get("readingId", "")),
            deleted=bool(data.get("deleted", False)),
            raw=data,
        )


# ── The calls ──

class PalmistryDomain:
    """Palm reading calls, reached as ``client.palmistry``.

    Palm calls are slow, so they wait at least 180 seconds by default (or the
    client's ``timeout``, if that is longer). Pass ``timeout=`` (seconds) to
    change it for one call. Every call carries a retry key (made for you, or
    pass ``idempotency_key=``), so a resend after a dropped connection or a 5xx
    is never charged twice.
    """

    def __init__(self, client: Any):
        self._c = client

    def _timeout(self, timeout: Optional[float]) -> float:
        if timeout is None:
            return max(float(self._c.timeout), PALM_DEFAULT_TIMEOUT)
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not timeout > 0:
            raise _bad_input("timeout must be a positive number of seconds")
        return float(timeout)

    def _post(
        self,
        path: str,
        body: Dict[str, Any],
        timeout: Optional[float],
        idempotency_key: Optional[str] = None,
    ) -> Any:
        return self._c._request(
            "POST", path, data=body, idempotency_key=idempotency_key, timeout=self._timeout(timeout)
        )

    def read(
        self,
        image: Optional[PalmImage] = None,
        *,
        hand: Optional[str] = None,
        images: Optional[Sequence[PalmHandPhoto]] = None,
        dominant_hand: Optional[str] = None,
        language: Optional[str] = None,
        overlay: Optional[bool] = None,
        depth: Optional[str] = None,
        question: Optional[str] = None,
        birth_details: Optional[Dict[str, Any]] = None,
        timeout: Optional[float] = None,
        idempotency_key: Optional[str] = None,
    ) -> PalmReading:
        """Read one palm photo, or both hands from two photos (``images``).

        Args:
            image: One photo (bytes, path, ``data:`` URI, ``{"base64": ...}`` or open binary file).
            hand: Which hand ``image`` shows, ``"left"`` or ``"right"``.
            images: One or two ``{"image": ..., "hand": ...}`` entries; two read both hands.
            dominant_hand: The hand the person writes with (default ``"right"``).
            language: Reading language: any palm language code, for example ``"en"``, ``"hi"``, ``"ta"`` or ``"hinglish"``.
            overlay: Also trace the lines on the photo (one photo only).
            depth: ``"deep"`` for a closer, longer reading at its own price; it can take up to 110 seconds.
            question: What the person wants to know. With ``depth="deep"`` the reading answers it in ``answer``.
            birth_details: ``{"datetime", "latitude", "longitude"}`` and optionally ``"timezone"`` of the person who
                asks; ``question`` is then answered from the palm and their birth chart.

        A photo that is not a palm, or too unclear, raises ``ValidationError``
        (422, not charged); its ``retake_tips`` say how to take a better one.
        """
        body = build_palm_read_body(
            image,
            hand=hand,
            images=images,
            dominant_hand=dominant_hand,
            language=language,
            overlay=overlay,
            depth=depth,
            question=question,
            birth_details=birth_details,
        )
        return PalmReading.from_response(self._post("/v2/palmistry/ai-reading", body, timeout, idempotency_key))

    def ask(
        self,
        reading_id: str,
        question: str,
        language: Optional[str] = None,
        *,
        history: Optional[Sequence[PalmHistoryMessage]] = None,
        timeout: Optional[float] = None,
        idempotency_key: Optional[str] = None,
    ) -> PalmAnswer:
        """Ask a follow-up question about a stored reading.

        Args:
            reading_id: The ``palm_...`` id from :meth:`read`.
            question: 3 to 500 characters.
            language: Any palm language code (``"hinglish"`` is Hindi in Roman letters; ``"hi-Latn"`` is the
                same). Detected from the question when omitted.
            history: Earlier ``{"role": "user" | "assistant", "content": ...}`` turns, oldest first.
        """
        body: Dict[str, Any] = {"readingId": assert_palm_reading_id(reading_id), "question": question}
        if language is not None:
            body["language"] = language
        if history is not None:
            body["history"] = [dict(message) for message in history]
        return PalmAnswer.from_response(self._post("/v2/palmistry/ask", body, timeout, idempotency_key))

    def compatibility(
        self,
        reading_id_a: str,
        reading_id_b: str,
        language: Optional[str] = None,
        *,
        name_a: Optional[str] = None,
        name_b: Optional[str] = None,
        timeout: Optional[float] = None,
        idempotency_key: Optional[str] = None,
    ) -> PalmCompatibility:
        """Compare two stored palm readings. ``language`` is any palm language code (default ``"en"``)."""
        body: Dict[str, Any] = {
            "readingIdA": assert_palm_reading_id(reading_id_a, "reading_id_a"),
            "readingIdB": assert_palm_reading_id(reading_id_b, "reading_id_b"),
        }
        if language is not None:
            body["language"] = language
        if name_a is not None:
            body["nameA"] = name_a
        if name_b is not None:
            body["nameB"] = name_b
        return PalmCompatibility.from_response(
            self._post("/v2/palmistry/compatibility", body, timeout, idempotency_key)
        )

    def with_chart(
        self,
        reading_id: str,
        datetime: str,
        latitude: float,
        longitude: float,
        timezone: Optional[str] = None,
        language: Optional[str] = None,
        *,
        timeout: Optional[float] = None,
        idempotency_key: Optional[str] = None,
    ) -> PalmWithChart:
        """Set a stored palm reading beside the birth chart.

        ``datetime`` must include the birth time, for example ``"1990-05-15T10:30:00"``.
        """
        body: Dict[str, Any] = {
            "readingId": assert_palm_reading_id(reading_id),
            "datetime": datetime,
            "latitude": latitude,
            "longitude": longitude,
        }
        if timezone is not None:
            body["timezone"] = timezone
        if language is not None:
            body["language"] = language
        return PalmWithChart.from_response(self._post("/v2/palmistry/with-chart", body, timeout, idempotency_key))

    def report_pdf(
        self,
        reading_id: str,
        language: Optional[str] = None,
        *,
        name: Optional[str] = None,
        branding: Optional[PalmReportBranding] = None,
        include_chart: Optional[Dict[str, Any]] = None,
        timeout: Optional[float] = None,
        idempotency_key: Optional[str] = None,
    ) -> PalmReportPdf:
        """The PDF report as the API returns it; ``.to_bytes()`` gives the file."""
        body: Dict[str, Any] = {"readingId": assert_palm_reading_id(reading_id)}
        if language is not None:
            body["lang"] = language
        if name is not None:
            body["name"] = name
        if branding is not None:
            body["branding"] = dict(branding)
        if include_chart is not None:
            body["includeChart"] = dict(include_chart)
        return PalmReportPdf.from_response(self._post("/v2/palmistry/report-pdf", body, timeout, idempotency_key))

    def report_pdf_bytes(
        self,
        reading_id: str,
        language: Optional[str] = None,
        *,
        name: Optional[str] = None,
        branding: Optional[PalmReportBranding] = None,
        include_chart: Optional[Dict[str, Any]] = None,
        timeout: Optional[float] = None,
        idempotency_key: Optional[str] = None,
    ) -> bytes:
        """The PDF report as bytes, ready to write to a file."""
        return self.report_pdf(
            reading_id,
            language,
            name=name,
            branding=branding,
            include_chart=include_chart,
            timeout=timeout,
            idempotency_key=idempotency_key,
        ).to_bytes()

    def delete_reading(self, reading_id: str, *, timeout: Optional[float] = None) -> PalmDeleteResult:
        """Delete a stored reading. Free.

        An unknown, expired or foreign id raises ``VedikaAPIError`` with status 404 and
        code ``PALM_READING_NOT_FOUND``. A delete that is sent twice answers 404 the
        second time, so this call is not resent automatically after a lost response.
        """
        body = {"readingId": assert_palm_reading_id(reading_id)}
        if timeout is None:
            timeout = float(self._c.timeout)
        return PalmDeleteResult.from_response(self._post("/v2/palmistry/delete-reading", body, timeout))
