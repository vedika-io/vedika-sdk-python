"""Questions to the AI, typed or spoken: the answer, its citations and structure."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .._stream import AskUser
from .read import _metadata_value


@dataclass
class StructuredResponseSection:
    """
    Section within a structured response.

    Attributes:
        heading: Section heading text
        level: Heading level (1-6)
        paragraphs: List of paragraph strings
        bullets: List of bullet points
        numbered: List of numbered items
    """
    heading: str
    level: int
    paragraphs: List[str] = field(default_factory=list)
    bullets: List[str] = field(default_factory=list)
    numbered: List[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'StructuredResponseSection':
        """Create from API response dictionary."""
        return cls(
            heading=data.get("heading", ""),
            level=int(data.get("level", 2)),
            paragraphs=list(data.get("paragraphs", [])),
            bullets=list(data.get("bullets", [])),
            numbered=list(data.get("numbered", []))
        )


@dataclass
class StructuredResponse:
    """
    Structured JSON response object (when response_format='json').

    Attributes:
        title: Title of the response (from H1/H2)
        preamble: Content before first heading
        sections: List of parsed sections
        raw: Echo of the raw markdown
    """
    title: Optional[str] = None
    preamble: Optional[str] = None
    sections: List[StructuredResponseSection] = field(default_factory=list)
    raw: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'StructuredResponse':
        """Create from API response dictionary."""
        return cls(
            title=data.get("title"),
            preamble=data.get("preamble"),
            sections=[StructuredResponseSection.from_dict(s) for s in data.get("sections", [])],
            raw=data.get("raw", "")
        )


@dataclass
class Citation:
    """
    A single citation referencing a classical astrological source.

    All fields are optional and populated only when returned by the API.

    Attributes:
        id: Short ID of the cited passage
        topic: Classical topic/rule reference (e.g. "Marriage — 7th house lord")
        source: Source text (e.g. "BPHS", "Saravali", "Phaladeepika")
        reference: Chapter and verse label supplied by the API
        text: The cited passage text, if provided
    """
    id: Optional[str] = None
    topic: Optional[str] = None
    source: Optional[str] = None
    reference: Optional[str] = None
    text: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Citation':
        """Create from API response dictionary."""
        return cls(
            id=data.get("id"),
            topic=data.get("topic"),
            source=data.get("source"),
            reference=data.get("reference"),
            text=data.get("text"),
        )


@dataclass
class QuestionResponse:
    """
    Response from an AI query, with the original envelope retained in raw.

    Attributes:
        answer: The returned answer text
        confidence: Legacy confidence field; zero when not returned
        credits_used: Legacy credit count; zero when not returned, not a USD charge
        processing_time: Reported duration in seconds; zero when not returned
        language: Response language
        sources: Astrological factors considered
        citations: Classical-source citations when returned
        structured_response: Parsed sections when response_format='json'
        finish_reason: How the answer ended, from ``metadata.finishReason``:
            "complete", "length" (reached the output limit), "budgetExceeded"
            (found to end mid-sentence), "stopSequence" (a ``stop`` match),
            "filtered", "cancelled" (you stopped its run; the answer is the part
            already written) or "unknown" (no completion signal; do not treat it
            as complete). Set on every answer, whatever you sent; None only when
            the response carries no metadata.
        truncated: True when the answer reached its output limit or was found
            incomplete, False when it finished; None only when the response
            carries no metadata. A truncated answer may be cut off.
        degraded: True only on a reduced answer; None on a normal one.
        degraded_reason: Why it is reduced: "budget_truncated" (the answer
            reached its output limit). Set exactly when ``degraded`` is. A "budget_truncated"
            answer is not charged: ask again with a higher ``max_tokens`` or
            ``detail="brief"``.
    """
    answer: str
    confidence: float
    credits_used: int
    processing_time: float
    language: str = "en"
    sources: List[str] = field(default_factory=list)
    citations: List[Citation] = field(default_factory=list)
    structured_response: Optional[StructuredResponse] = None
    # the live server (verified against openapi.json
    # /api/v1/astrology/query) returns `response` (not `answer`), nests
    # engine/cost/wallet info under `metadata` (not top-level `confidence` /
    # `creditsUsed` / `processingTime`), and returns `conversationId` — a field
    # this model never exposed at all. `conversation_id` and `raw` are added
    # (additive) so a caller who was reading the README's `response.birth_details`
    # or `response.conversation_id` has a real, populated field to switch to.
    conversation_id: Optional[str] = None
    raw: Dict[str, Any] = field(default_factory=dict)
    # Present when the answer came from a Vastu report (`ask_vastu_report`):
    # row ids, cited rows, and whether the report was reused from the
    # conversation. The report is caller-supplied and never verified.
    vastu_context: Optional[Dict[str, Any]] = None
    # Completion and degradation signals, read from `metadata`. None when the
    # response does not carry them: finish_reason and truncated are on every
    # answer, the degraded fields only on a reduced one.
    finish_reason: Optional[str] = None
    truncated: Optional[bool] = None
    degraded: Optional[bool] = None
    degraded_reason: Optional[str] = None
    # Optional user-input safety context; never inferred from assistant text.
    safety: Optional[Dict[str, Any]] = None
    # With ``show``: the pictures the turn drew.
    charts: List[Dict[str, Any]] = field(default_factory=list)
    # The calls to your own tools the turn stopped on (``stopReason``,
    # ``toolTurnId``, ``toolUses``; a call of a toolset has ``toolsetName``).
    tool_calls: Optional[Dict[str, Any]] = None
    # What the web search found and cost, when the question set web_search=True:
    # ``searches``, ``pagesRead``, ``priceUsd``, ``usageUncertain``, ``sources``
    # (each ``url`` and ``title``) and ``results`` (every page the searches
    # returned; ``pageAge`` too when the search knows). Show the sources.
    web_search: Optional[Dict[str, Any]] = None
    # With ``show``: the cards the turn chose to show, each ``tool`` and ``data``.
    cards: List[Dict[str, Any]] = field(default_factory=list)
    # The finished files the model wrote with code: ``title``, ``id``, ``mimeType``
    # and ``sizeBytes``. Read one with ``download_file(id)``.
    files: List[Dict[str, Any]] = field(default_factory=list)
    # Set when the answer was written at a limit, so it may be less complete;
    # ``reason`` says which.
    answer_limited: Optional[Dict[str, Any]] = None
    # Set when the model asked the person a question instead of finishing. Send
    # the pick with ``reply_to_ask_user``.
    ask_user: Optional[AskUser] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'QuestionResponse':
        """Create from API response dictionary.

        Accepts BOTH the legacy shape (`answer`/`confidence`/`creditsUsed`/
        `processingTime`, top-level) and the live v2 shape (`response`/
        `metadata.cost`/`metadata.processing_time_ms`/`conversationId`) so
        neither an older fixture nor the current server breaks this model.
        """
        structured = None
        if data.get("structuredResponse"):
            structured = StructuredResponse.from_dict(data["structuredResponse"])

        # Parse optional citations array.
        # Tolerant to both missing key and null/non-list values.
        raw_citations = data.get("citations") or []
        citations = [
            Citation.from_dict(c) if isinstance(c, dict) else Citation(text=str(c))
            for c in raw_citations
        ] if isinstance(raw_citations, list) else []

        metadata = data.get("metadata") if isinstance(data.get("metadata"), dict) else {}
        processing_time = data.get("processingTime")
        if processing_time is None:
            ms = metadata.get("processing_time_ms")
            processing_time = (ms / 1000.0) if isinstance(ms, (int, float)) else 0.0

        return cls(
            answer=data.get("answer", data.get("response", "")),
            confidence=data.get("confidence", 0.0),
            credits_used=data.get("creditsUsed", 0),
            processing_time=processing_time,
            language=data.get("language", metadata.get("language", "en")),
            sources=data.get("sources", []),
            citations=citations,
            structured_response=structured,
            conversation_id=data.get("conversationId") or data.get("conversation_id"),
            raw=data,
            vastu_context=data.get("vastuContext") if isinstance(data.get("vastuContext"), dict) else None,
            finish_reason=_metadata_value(metadata, "finishReason", str),
            truncated=_metadata_value(metadata, "truncated", bool),
            degraded=_metadata_value(metadata, "degraded", bool),
            degraded_reason=_metadata_value(metadata, "degradedReason", str),
            safety=_metadata_value(metadata, "safety", dict),
            charts=data["charts"] if isinstance(data.get("charts"), list) else [],
            cards=data["cards"] if isinstance(data.get("cards"), list) else [],
            files=data["files"] if isinstance(data.get("files"), list) else [],
            answer_limited=data.get("answerLimited") if isinstance(data.get("answerLimited"), dict) else None,
            ask_user=AskUser.from_dict(data.get("askUser")),
            tool_calls={k: data.get(k) for k in ("stopReason", "toolTurnId", "toolUses")}
            if isinstance(data.get("toolUses"), list) else None,
            web_search=data.get("webSearch") if isinstance(data.get("webSearch"), dict) else None,
        )


@dataclass
class VoiceBilling:
    """Customer-facing billing block on a voice response."""
    cost_usd: float = 0.0
    currency: str = "USD"

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VoiceBilling':
        return cls(
            cost_usd=float(data.get("costUsd", 0.0)),
            currency=data.get("currency", "USD"),
        )


@dataclass
class VoiceResponse:
    """
    Voice query result envelope.

    Types the response from ``/api/v1/voice``.

    The server returns binary audio (``audio/wav``; read the
    Content-Type) with metadata in the
    ``X-Vedika-Voice-Meta`` base64-JSON header. When TTS fails, it falls back
    to a JSON body with ``audio=None`` and the text answer in ``response``.

    This model normalizes both paths: ``audio`` holds the binary audio bytes
    (or None in fallback mode), ``response_text`` holds the narrated answer,
    and everything else is parsed from either the JSON body or the decoded
    header.

    Attributes:
        audio: Raw audio bytes (WAV) or None on TTS fallback
        response_text: AI-generated text answer (always present)
        language: Detected/output language (ISO 639-1)
        tier: Public voice-tier label
        billing: Customer-facing cost block
        duration_ms: End-to-end processing duration
        stt_duration_sec: Speech-to-text duration
        tts_duration_sec: Text-to-speech duration (None on fallback)
        conversation_id: Conversation ID for multi-turn threading
        is_fallback: True when TTS failed and audio is None
    """
    audio: Optional[bytes] = None
    response_text: str = ""
    language: Optional[str] = None
    tier: Optional[str] = None
    billing: Optional[VoiceBilling] = None
    duration_ms: Optional[int] = None
    stt_duration_sec: Optional[float] = None
    tts_duration_sec: Optional[float] = None
    conversation_id: Optional[str] = None
    is_fallback: bool = False

    @classmethod
    def from_binary(
        cls,
        audio_bytes: bytes,
        meta: Dict[str, Any],
    ) -> 'VoiceResponse':
        """Build from binary audio + parsed X-Vedika-Voice-Meta header."""
        billing_data = meta.get("billing")
        return cls(
            audio=audio_bytes,
            response_text="",  # text is spoken, not embedded
            language=meta.get("language"),
            tier=meta.get("tier"),
            billing=VoiceBilling.from_dict(billing_data) if isinstance(billing_data, dict) else None,
            duration_ms=meta.get("durationMs"),
            stt_duration_sec=meta.get("sttDurationSec"),
            tts_duration_sec=meta.get("ttsDurationSec"),
            conversation_id=meta.get("conversationId"),
            is_fallback=False,
        )

    @classmethod
    def from_json(cls, data: Dict[str, Any]) -> 'VoiceResponse':
        """Build from JSON fallback body (TTS failed)."""
        billing_data = data.get("billing")
        return cls(
            audio=None,
            response_text=data.get("response", ""),
            language=data.get("language"),
            tier=data.get("tier"),
            billing=VoiceBilling.from_dict(billing_data) if isinstance(billing_data, dict) else None,
            duration_ms=data.get("durationMs"),
            stt_duration_sec=data.get("sttDurationSec"),
            tts_duration_sec=data.get("ttsDurationSec"),
            conversation_id=data.get("conversationId"),
            is_fallback=True,
        )
