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

from typing import Any, Dict, Optional, Sequence

from ._palm_inputs import (
    _bad_input,
    PalmImage,
    PalmHandPhoto,
    PalmHistoryMessage,
    PalmReportBranding,
    assert_palm_reading_id,
    MAX_QUESTION_IMAGES,
    IMAGE_INPUT_ERROR_CODES,
    encode_question_image,
    encode_question_images,
    encode_palm_image,
    build_palm_read_body,
    decode_palm_pdf,
)
from ._palm_results import (
    PalmReading,
    PalmAnswer,
    PalmCompatibility,
    PalmWithChart,
    PalmReportPdf,
    PalmDeleteResult,
)

__all__ = [
    "PALM_DEFAULT_TIMEOUT",
    "PalmImage",
    "PalmHandPhoto",
    "PalmHistoryMessage",
    "PalmReportBranding",
    "assert_palm_reading_id",
    "MAX_QUESTION_IMAGES",
    "IMAGE_INPUT_ERROR_CODES",
    "encode_question_image",
    "encode_question_images",
    "encode_palm_image",
    "build_palm_read_body",
    "decode_palm_pdf",
    "PalmReading",
    "PalmAnswer",
    "PalmCompatibility",
    "PalmWithChart",
    "PalmReportPdf",
    "PalmDeleteResult",
    "PalmistryDomain",
]

# Palm calls are slow: the wait is at least this many seconds unless the caller sets one.
PALM_DEFAULT_TIMEOUT = 180.0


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
