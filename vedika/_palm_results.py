"""
The results of the palm calls, one class for each.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from ._palm_inputs import decode_palm_pdf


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
