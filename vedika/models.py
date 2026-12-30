"""
Vedika API Data Models
Response models for the Vedika Astrology API.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

from ._stream import AskUser


@dataclass
class BirthDetails:
    """
    Birth details for astrological calculations.

    Attributes:
        datetime: Birth datetime in ISO 8601 format (e.g., "1990-06-15T14:30:00+05:30")
        latitude: Birth location latitude (-90 to 90)
        longitude: Birth location longitude (-180 to 180)
        timezone: IANA timezone (e.g., "Asia/Kolkata"). Worked out from the coordinates when left out
    """
    datetime: str
    latitude: float
    longitude: float
    timezone: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API requests."""
        birth: Dict[str, Any] = {
            "datetime": self.datetime,
            "latitude": self.latitude,
            "longitude": self.longitude,
        }
        if self.timezone:
            birth["timezone"] = self.timezone
        return birth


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


def _dict(value: Any) -> Dict[str, Any]:
    """``value`` when it is an object, else an empty one."""
    return value if isinstance(value, dict) else {}


def _first(data: Dict[str, Any], *names: str, default: Any = None) -> Any:
    """The first of ``names`` that ``data`` holds with a value."""
    for name in names:
        if data.get(name) is not None:
            return data[name]
    return default


def _metadata_value(metadata: Dict[str, Any], key: str, kind: type) -> Any:
    """``metadata[key]`` when it has the expected JSON type, else None."""
    value = metadata.get(key)
    return value if isinstance(value, kind) else None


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
class Planet:
    """Planet position in birth chart.

    ``longitude`` is 0 to 360. ``latitude`` is ``None``: a chart does not carry it.
    """
    name: str
    longitude: float
    latitude: Optional[float]
    sign: str
    house: int
    nakshatra: str
    retrograde: bool = False


@dataclass
class House:
    """House in birth chart. ``degree`` is ``None`` when the chart has no cusp degree."""
    number: int
    sign: str
    degree: Optional[float]
    lord: str


@dataclass
class BirthChart:
    """
    Complete birth chart (Kundali/Horoscope).

    Attributes:
        ascendant: Rising sign
        planets: Planetary positions
        houses: The twelve houses
        ayanamsa: Ayanamsa system used
        raw: The whole reply, with the drawn chart
    """
    ascendant: str
    planets: List[Planet]
    houses: List[House]
    ayanamsa: str
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any], ayanamsa: str = "lahiri") -> 'BirthChart':
        """Create from API response dictionary."""
        chart = _dict(_dict(data.get("chartData")).get("data")) or data

        def longitude(p: Dict[str, Any]) -> float:
            if p.get("longitude") is not None:
                return p["longitude"]
            if p.get("signNumber") is None or p.get("degree") is None:
                return 0.0
            return (p["signNumber"] - 1) * 30 + p["degree"]

        planets = [
            Planet(
                name=p.get("name", ""),
                longitude=longitude(p),
                latitude=p.get("latitude"),
                sign=p.get("sign", ""),
                house=p.get("house", 1),
                nakshatra=_first(p, "nakshatra", default=""),
                retrograde=_first(p, "isRetrograde", "retrograde", default=False)
            )
            for p in _first(chart, "planets", default=[])
        ]

        houses = [
            House(
                number=_first(h, "house", "number", default=1),
                sign=h.get("sign", ""),
                degree=h.get("degree"),
                lord=_first(h, "signLord", "lord", default="")
            )
            for h in _first(chart, "houses", default=[])
        ]

        ascendant = chart.get("ascendant")
        return cls(
            ascendant=ascendant.get("sign", "") if isinstance(ascendant, dict) else ascendant or "",
            planets=planets,
            houses=houses,
            ayanamsa=_first(chart, "ayanamsa", default=ayanamsa),
            raw=data
        )


@dataclass
class Dasha:
    """Dasha (planetary period) information."""
    planet: str
    start_date: str
    end_date: str
    duration_years: float
    level: str  # "Mahadasha", "Antardasha", or "Pratyantardasha"


@dataclass
class DashaResponse:
    """
    Vimshottari Dasha periods.

    Attributes:
        mahadashas: Major planetary periods (120 years)
        antardashas: Sub-periods within current Mahadasha
        pratyantardashas: Sub-sub-periods within current Antardasha
        current_dasha: Currently active Mahadasha
    """
    mahadashas: List[Dasha]
    antardashas: List[Dasha] = field(default_factory=list)
    pratyantardashas: List[Dasha] = field(default_factory=list)
    current_dasha: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DashaResponse':
        """Create from API response dictionary."""
        mahadashas = [
            Dasha(
                planet=d.get("planet", ""),
                start_date=d.get("startDate", ""),
                end_date=d.get("endDate", ""),
                duration_years=d.get("durationYears", 0.0),
                level="Mahadasha"
            )
            for d in data.get("mahadashas", [])
        ]

        def _periods(key):
            return [
                Dasha(
                    planet=d.get("planet", ""),
                    start_date=d.get("startDate", ""),
                    end_date=d.get("endDate", ""),
                    duration_years=d.get("durationYears", 0.0),
                    level=key,
                )
                for d in data.get(key, [])
            ]
        return cls(
            mahadashas=mahadashas,
            antardashas=_periods("antardashas"),
            pratyantardashas=_periods("pratyantardashas"),
            current_dasha=data.get("currentDasha"),
        )


@dataclass
class CompatibilityResponse:
    """
    Marriage compatibility analysis (Ashtakoota).

    Attributes:
        total_score: Total compatibility score (0-36), can be a half point
        compatibility_level: The match in words, such as "Compatible"
        varna: Varna koota score (1)
        vashya: Vashya koota score (2)
        tara: Tara koota score (3)
        yoni: Yoni koota score (4)
        graha_maitri: Graha Maitri koota score (5)
        gana: Gana koota score (6)
        bhakoot: Bhakoot koota score (7)
        nadi: Nadi koota score (8)
        mangal_dosha_check: Empty: this call does not check Mangal dosha.
            Use ``client.matrimony.unified_match()`` for it.
        raw: The whole reply
    """
    total_score: float
    compatibility_level: str
    varna: float = 0
    vashya: float = 0
    tara: float = 0
    yoni: float = 0
    graha_maitri: float = 0
    gana: float = 0
    bhakoot: float = 0
    nadi: float = 0
    mangal_dosha_check: str = ""
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CompatibilityResponse':
        """Create from API response dictionary."""
        match = _dict(data.get("compatibility")) or data
        # The kootas are named "Graha Maitri", "Vasya" and so on.
        factors = {
            name.lower().replace(" ", "").replace("_", ""): score
            for name, score in (_dict(match.get("factors")) or match).items()
        }
        return cls(
            total_score=_first(match, "score", "totalScore", default=0),
            compatibility_level=_first(match, "matchResult", "compatibilityLevel", default="Unknown"),
            varna=_first(factors, "varna", default=0),
            vashya=_first(factors, "vasya", "vashya", default=0),
            tara=_first(factors, "tara", default=0),
            yoni=_first(factors, "yoni", default=0),
            graha_maitri=_first(factors, "grahamaitri", default=0),
            gana=_first(factors, "gana", default=0),
            bhakoot=_first(factors, "bhakoot", default=0),
            nadi=_first(factors, "nadi", default=0),
            mangal_dosha_check=match.get("mangalDoshaCheck", ""),
            raw=data
        )


@dataclass
class Yoga:
    """Astrological Yoga (planetary combination)."""
    name: str
    description: str
    strength: str  # "Strong", "Moderate", "Weak"
    effects: List[str] = field(default_factory=list)


@dataclass
class YogaResponse:
    """
    Jaimini rajayogas found in a chart.

    Attributes:
        yogas: The rajayogas this chart forms. Often empty.
        total_count: Number of yogas in ``yogas``
        beneficial_count: Number of beneficial yogas (every rajayoga is one)
        malefic_count: Number of malefic yogas
        raw: The whole reply
    """
    yogas: List[Yoga]
    total_count: int = 0
    beneficial_count: int = 0
    malefic_count: int = 0
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'YogaResponse':
        """Create from API response dictionary."""
        rajayogas = data.get("rajayogas")
        found = data.get("yogas", []) if rajayogas is None else [
            y for y in rajayogas if y.get("formed", True)
        ]
        yogas = [
            Yoga(
                name=y.get("name", ""),
                description=y.get("description", ""),
                strength=_first(y, "strength", default="Moderate").capitalize(),
                effects=y.get("effects", [])
            )
            for y in found
        ]

        return cls(
            yogas=yogas,
            total_count=data.get("totalCount", len(yogas)),
            beneficial_count=data.get("beneficialCount", 0 if rajayogas is None else len(yogas)),
            malefic_count=data.get("maleficCount", 0),
            raw=data
        )


@dataclass
class DoshaInfo:
    """Information about a specific dosha.

    ``present`` is ``None`` when the call did not check it. ``cancelled`` is true when
    the chart has the dosha and the classical exceptions cancel it.
    """
    present: Optional[bool]
    type: str = ""
    severity: str = ""  # "None", "Mild", "Moderate", "Severe"
    description: str = ""
    remedies: List[str] = field(default_factory=list)
    cancelled: bool = False


@dataclass
class DoshaResponse:
    """
    Comprehensive dosha analysis.

    Attributes:
        kaal_sarp_dosha: Kaal Sarp Dosha details
        mangal_dosha: Mangal/Kuja Dosha details
        sade_sati: ``present`` is ``None``: this call does not check Sade Sati.
            Use ``client.get_sade_sati()`` for it.
        pitra_dosha: Pitra Dosha details
        raw: The whole reply, with every dosha that was checked
    """
    kaal_sarp_dosha: DoshaInfo
    mangal_dosha: DoshaInfo
    sade_sati: DoshaInfo
    pitra_dosha: DoshaInfo
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DoshaResponse':
        """Create from API response dictionary."""
        def parse_dosha(*names: str) -> DoshaInfo:
            d = _dict(_first(data, *names))
            status = _dict(_dict(d.get("interpretation")).get("currentStatus"))
            return DoshaInfo(
                present=_first(d, "has_dosha", "present"),
                type=_first(d, "type", "dosha_type", default=""),
                severity=_first(d, "severity", default=""),
                description=_first(d, "description", default=status.get("description", "")),
                remedies=_first(d, "remedies", default=[]),
                cancelled=d.get("is_cancelled", False)
            )

        return cls(
            kaal_sarp_dosha=parse_dosha("kaal_sarp_dosha", "kaalSarpDosha"),
            mangal_dosha=parse_dosha("mangal_dosha", "mangalDosha"),
            sade_sati=parse_dosha("sade_sati", "sadeSati"),
            pitra_dosha=parse_dosha("pitru_dosha", "pitraDosha"),
            raw=data
        )


@dataclass
class TimeWindow:
    """Auspicious or inauspicious time window."""
    start_time: str
    end_time: str
    quality: str  # "Excellent", "Good", "Average", "Avoid"
    reason: str = ""


@dataclass
class MuhurthaResponse:
    """
    Muhurtha (auspicious timing) analysis.

    Attributes:
        date: Date analyzed
        good_times: Abhijit and Brahma muhurta and the good Choghadiya periods, in order of time
        bad_times: Rahu Kaal and the bad Choghadiya periods, in order of time
        best_time: Start of Abhijit muhurta
        event_type: Type of event
        raw: The whole reply, with every Choghadiya and Hora
    """
    date: str
    good_times: List[TimeWindow]
    bad_times: List[TimeWindow]
    best_time: Optional[str] = None
    event_type: str = ""
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any], date: str = "", event_type: str = "") -> 'MuhurthaResponse':
        """Create from API response dictionary."""
        def window(t: Dict[str, Any], quality: str, reason: str) -> TimeWindow:
            return TimeWindow(
                start_time=_first(t, "startsAt", "start", "startTime", default=""),
                end_time=_first(t, "endsAt", "end", "endTime", default=""),
                quality=_first(t, "quality", default=quality),
                reason=_first(t, "reason", "description", default=reason)
            )

        good_times = [window(t, "Good", "") for t in data.get("goodTimes", [])]
        bad_times = [window(t, "Avoid", "") for t in data.get("badTimes", [])]
        abhijit = _dict(data.get("abhijit_muhurta"))
        if abhijit:
            good_times.append(window(abhijit, "Excellent", "Abhijit Muhurta"))
        if data.get("brahma_muhurta"):
            good_times.append(window(data["brahma_muhurta"], "Good", "Brahma Muhurta"))
        if data.get("rahu_kaal"):
            bad_times.append(window(data["rahu_kaal"], "Avoid", "Rahu Kaal"))
        choghadiya = _dict(data.get("choghadiya"))
        for period in (choghadiya.get("day") or []) + (choghadiya.get("night") or []):
            kind = _dict(period.get("choghadiya"))
            reason = f"{kind.get('name', '')} Choghadiya: {kind.get('meaning', '')}"
            if kind.get("vpiType") == "good":
                good_times.append(window(period, "Good", reason))
            elif kind.get("vpiType") == "bad":
                bad_times.append(window(period, "Avoid", reason))

        return cls(
            date=data.get("date", date),
            good_times=sorted(good_times, key=lambda t: t.start_time),
            bad_times=sorted(bad_times, key=lambda t: t.start_time),
            best_time=_first(data, "bestTime", default=_first(abhijit, "startsAt", "start")),
            event_type=data.get("eventType", event_type),
            raw=data
        )


@dataclass
class NumerologyResponse:
    """
    Numerology analysis (37 calculations).

    Attributes:
        life_path: Life path number (1-9, 11, 22, 33)
        expression: Expression/Destiny number
        soul_urge: Soul urge/Heart's desire number
        personality: Personality number
        birth_day: Birth day number
        maturity: Maturity number
        lucky_numbers: Lucky numbers of the life path
        lucky_colors: Lucky colors of the life path
        lucky_days: Empty: the reply has no lucky days
        raw: The whole reply, with the meaning of every number
    """
    life_path: int
    expression: int
    soul_urge: int
    personality: int
    birth_day: int
    maturity: int
    lucky_numbers: List[int] = field(default_factory=list)
    lucky_colors: List[str] = field(default_factory=list)
    lucky_days: List[str] = field(default_factory=list)
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'NumerologyResponse':
        """Create from API response dictionary."""
        core = _dict(data.get("coreNumbers"))
        life_path = _dict(core.get("lifePath"))

        def number(name: str, old_name: str) -> int:
            return _first(_dict(core.get(name)), "number", default=data.get(old_name, 0))

        return cls(
            life_path=number("lifePath", "lifePath"),
            expression=number("destiny", "expression"),
            soul_urge=number("soulUrge", "soulUrge"),
            personality=number("personality", "personality"),
            birth_day=number("birthday", "birthDay"),
            maturity=number("maturity", "maturity"),
            lucky_numbers=_first(life_path, "luckyNumbers", default=data.get("luckyNumbers", [])),
            lucky_colors=_first(life_path, "luckyColors", default=data.get("luckyColors", [])),
            lucky_days=data.get("luckyDays", []),
            raw=data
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

    The server returns binary audio (``audio/wav`` or ``audio/mpeg``; read the
    Content-Type) with metadata in the
    ``X-Vedika-Voice-Meta`` base64-JSON header. When TTS fails, it falls back
    to a JSON body with ``audio=None`` and the text answer in ``response``.

    This model normalizes both paths: ``audio`` holds the binary audio bytes
    (or None in fallback mode), ``response_text`` holds the narrated answer,
    and everything else is parsed from either the JSON body or the decoded
    header.

    Attributes:
        audio: Raw audio bytes (WAV or MP3, per the Content-Type) or None on TTS fallback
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


# ═══════════════════════════════════════════
# Extended Domain Models
# ═══════════════════════════════════════════


@dataclass
class TarotCard:
    """A single tarot card."""
    name: str = ""
    arcana: str = ""  # "major" or "minor"
    suit: Optional[str] = None
    number: Optional[int] = None
    orientation: str = "upright"  # "upright" or "reversed"
    meaning: str = ""
    keywords: List[str] = field(default_factory=list)
    image_url: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TarotCard':
        # A drawn card sits under "card", and "isReversed" beside it says which way up it fell.
        card = data.get("card") if isinstance(data.get("card"), dict) else data
        return cls(
            name=card.get("name", ""),
            arcana=card.get("arcana", ""),
            suit=card.get("suit"),
            number=card.get("number"),
            orientation="reversed" if data.get("isReversed") else data.get("orientation", "upright"),
            meaning=data.get("meaning") or data.get("interpretation", ""),
            keywords=card.get("keywords", []),
            image_url=card.get("imageUrl"),
        )


@dataclass
class TarotReading:
    """Full tarot reading with spread."""
    spread: str = ""
    question: Optional[str] = None
    cards: List[TarotCard] = field(default_factory=list)
    interpretation: str = ""
    theme: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TarotReading':
        reading = data.get("reading") if isinstance(data.get("reading"), dict) else data
        spread = reading.get("spread", "")
        return cls(
            spread=spread.get("id", "") if isinstance(spread, dict) else spread,
            question=reading.get("question"),
            cards=[TarotCard.from_dict(c) for c in reading.get("cards", [])],
            interpretation=reading.get("interpretation") or reading.get("summary", ""),
            theme=reading.get("theme"),
        )


@dataclass
class SpreadInfo:
    """Tarot spread definition."""
    id: str = ""
    name: str = ""
    card_count: int = 0
    description: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SpreadInfo':
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            card_count=data.get("cardCount", 0),
            description=data.get("description", ""),
        )


@dataclass
class SpreadList:
    """List of available tarot spreads."""
    spreads: List[SpreadInfo] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SpreadList':
        return cls(
            spreads=[SpreadInfo.from_dict(s) for s in data.get("spreads", [])],
        )


@dataclass
class ChineseZodiac:
    """Chinese zodiac animal result."""
    animal: str = ""
    polarity: str = ""
    fixed_element: str = ""
    year_element: str = ""
    traits: List[str] = field(default_factory=list)
    compatible: List[str] = field(default_factory=list)
    incompatible: List[str] = field(default_factory=list)
    year: int = 0

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ChineseZodiac':
        return cls(
            animal=data.get("animal", ""),
            polarity=data.get("polarity", ""),
            fixed_element=data.get("fixedElement", ""),
            year_element=_first(data, "element", "yearElement", default=""),
            traits=data.get("traits", []),
            compatible=data.get("compatible", []),
            incompatible=data.get("incompatible", []),
            year=data.get("year", 0),
        )


@dataclass
class BaZiChart:
    """BaZi (Four Pillars) chart."""
    year_pillar: Dict[str, Any] = field(default_factory=dict)
    month_pillar: Dict[str, Any] = field(default_factory=dict)
    day_pillar: Dict[str, Any] = field(default_factory=dict)
    hour_pillar: Dict[str, Any] = field(default_factory=dict)
    day_master: str = ""
    day_master_strength: str = ""
    favorable_elements: List[str] = field(default_factory=list)
    unfavorable_elements: List[str] = field(default_factory=list)
    luck_pillars: List[Dict[str, Any]] = field(default_factory=list)
    interpretation: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaZiChart':
        chart = _dict(data.get("chart")) or data
        day_master = chart.get("dayMaster", "")
        return cls(
            year_pillar=chart.get("yearPillar", {}),
            month_pillar=chart.get("monthPillar", {}),
            day_pillar=chart.get("dayPillar", {}),
            hour_pillar=chart.get("hourPillar", {}),
            day_master=day_master.get("name", "") if isinstance(day_master, dict) else day_master,
            day_master_strength=chart.get("dayMasterStrength", ""),
            favorable_elements=chart.get("favorableElements", []),
            unfavorable_elements=chart.get("unfavorableElements", []),
            luck_pillars=chart.get("luckPillars", []),
            interpretation=chart.get("interpretation", ""),
        )


@dataclass
class KuaResult:
    """Feng Shui Kua number result."""
    kua_number: int = 0
    group: str = ""
    auspicious_directions: List[str] = field(default_factory=list)
    inauspicious_directions: List[str] = field(default_factory=list)
    best_directions: Dict[str, str] = field(default_factory=dict)
    gender: str = ""
    birth_year: int = 0

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'KuaResult':
        return cls(
            kua_number=data.get("kuaNumber", 0),
            group=data.get("group", ""),
            auspicious_directions=_first(data, "auspicious", "auspiciousDirections", default=[]),
            inauspicious_directions=_first(data, "inauspicious", "inauspiciousDirections", default=[]),
            best_directions=data.get("bestDirections") or {
                use: data[name] for use, name in (
                    ("success", "shengQi"), ("health", "tianYi"),
                    ("relationships", "yanNian"), ("personal", "fuWei"),
                ) if name in data
            },
            gender=data.get("gender", ""),
            birth_year=data.get("birthYear", 0),
        )


@dataclass
class Hexagram:
    """I Ching hexagram result."""
    number: int = 0
    chinese_name: str = ""
    english_name: str = ""
    lines: List[int] = field(default_factory=list)  # 6, 7, 8 or 9, first line at the bottom
    upper_trigram: str = ""
    lower_trigram: str = ""
    judgment: str = ""
    image: str = ""
    moving_lines: List[int] = field(default_factory=list)
    relating_hexagram: Optional[Dict[str, Any]] = None
    interpretation: str = ""
    question: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Hexagram':
        hexagram = _dict(data.get("hexagram")) or data
        trigrams = _dict(hexagram.get("trigrams"))
        return cls(
            number=hexagram.get("number", 0),
            chinese_name=hexagram.get("chineseName", ""),
            english_name=_first(hexagram, "name", "englishName", default=""),
            lines=data.get("lines", []),
            upper_trigram=_first(trigrams, "upper", default=hexagram.get("upperTrigram", "")),
            lower_trigram=_first(trigrams, "lower", default=hexagram.get("lowerTrigram", "")),
            judgment=hexagram.get("judgment", ""),
            image=hexagram.get("image", ""),
            moving_lines=_first(data, "changingLines", "movingLines", default=[]),
            relating_hexagram=_first(data, "resultingHexagram", "relatingHexagram"),
            interpretation=data.get("interpretation", ""),
            question=data.get("question"),
        )


@dataclass
class Crystal:
    """Crystal recommendation."""
    name: str = ""
    properties: List[str] = field(default_factory=list)
    chakra: str = ""
    element: str = ""
    zodiac_affinity: List[str] = field(default_factory=list)
    color: str = ""
    usage: str = ""
    image_url: Optional[str] = None
    description: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Crystal':
        return cls(
            name=data.get("name", ""),
            properties=_first(data, "healingProperties", "properties", default=[]),
            chakra=", ".join(data["chakras"]) if data.get("chakras") else data.get("chakra", ""),
            element=data.get("element", ""),
            zodiac_affinity=_first(data, "zodiacSigns", "zodiacAffinity", default=[]),
            color=data.get("color", ""),
            usage=data.get("usage", ""),
            image_url=data.get("imageUrl"),
            description=data.get("description", ""),
        )


@dataclass
class BodyGraph:
    """Human Design body graph."""
    type: str = ""
    strategy: str = ""
    authority: str = ""
    profile: str = ""
    defined_centers: List[str] = field(default_factory=list)
    open_centers: List[str] = field(default_factory=list)
    channels: List[Dict[str, Any]] = field(default_factory=list)
    incarnation_cross: str = ""
    gates: List[Dict[str, Any]] = field(default_factory=list)
    interpretation: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BodyGraph':
        def names(centers: List[Any]) -> List[str]:
            return [c.get("name", "") if isinstance(c, dict) else c for c in centers]

        profile = data.get("profile", "")
        return cls(
            type=data.get("type", ""),
            strategy=data.get("strategy", ""),
            authority=data.get("authority", ""),
            profile=f"{profile.get('line1')}/{profile.get('line2')}" if isinstance(profile, dict) else profile,
            defined_centers=names(data.get("definedCenters", [])),
            open_centers=names(_first(data, "undefinedCenters", "openCenters", default=[])),
            channels=_first(data, "activeChannels", "channels", default=[]),
            incarnation_cross=data.get("incarnationCross", ""),
            gates=_first(data, "activeGates", "gates", default=[]),
            interpretation=data.get("interpretation", ""),
        )


@dataclass
class HDType:
    """Human Design type summary."""
    type: str = ""
    strategy: str = ""
    not_self_theme: str = ""
    signature: str = ""
    authority: str = ""
    description: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'HDType':
        return cls(
            type=data.get("type", ""),
            strategy=data.get("strategy", ""),
            not_self_theme=data.get("notSelfTheme", ""),
            signature=data.get("signature", ""),
            authority=data.get("authority", ""),
            description=data.get("description", ""),
        )


@dataclass
class MatchResult:
    """Matrimony unified match result.

    ``raw`` holds the full original payload so no version-specific field is ever
    lost to the typed-model shape — important across server versions,
    where the matchmaking TOTAL may differ (value divergence) while
    ``kootas`` / ``dosha_analysis`` stay passthrough dicts that parse from any.
    """
    total_score: float = 0
    max_score: int = 36
    percentage: float = 0.0
    verdict: str = ""
    kootas: List[Dict[str, Any]] = field(default_factory=list)
    dosha_analysis: Dict[str, Any] = field(default_factory=dict)
    recommendation: str = ""
    raw: Optional[Dict[str, Any]] = None
    overall_score: Optional[float] = None  # 0 to 100, over every system that was matched

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MatchResult':
        gunas = _dict(data.get("ashtakoota"))
        total = _first(gunas, "totalScore", default=data.get("totalScore", 0))
        maximum = _first(gunas, "maxScore", default=data.get("maxScore", 36))
        doshas = {d.get("doshaName"): d for d in data.get("doshas") or []}
        return cls(
            total_score=total,
            max_score=maximum,
            percentage=data.get("percentage", round(total / maximum * 100, 1) if maximum else 0.0),
            verdict=data.get("verdict", ""),
            kootas=[
                {**k, "name": k.get("koota", ""), "max": k.get("maxScore")} for k in gunas["scores"]
            ] if gunas.get("scores") else data.get("kootas", []),
            dosha_analysis=data.get("doshaAnalysis") or {
                key: {
                    "present": doshas[name].get("present", False),
                    "cancelled": doshas[name].get("cancelled", False),
                    "details": doshas[name].get("explanation", ""),
                }
                for key, name in (
                    ("mangalDosha", "Mangal Dosha"), ("nadiDosha", "Nadi Dosha"), ("bhaKoot", "Bhakoot Dosha"),
                ) if name in doshas
            },
            recommendation=_first(data, "narrative", "recommendation", default=""),
            raw=data,
            overall_score=data.get("overallScore"),
        )


@dataclass
class DoshaMatchResult:
    """Dosha cancellation result for matrimony.

    The API checks Mangal, Nadi and Bhakoot dosha. This is the first one the couple
    has, or the first one checked when they have none. ``raw`` is the list of all.
    """
    dosha_type: str = ""
    person1_has_dosha: Optional[bool] = None  # None: the reply speaks of the couple, not of each person
    person2_has_dosha: Optional[bool] = None
    cancelled: bool = False
    cancellation_reasons: List[str] = field(default_factory=list)
    severity: Optional[str] = None
    remedies: List[str] = field(default_factory=list)
    explanation: str = ""
    raw: Any = None
    present: Optional[bool] = None

    @classmethod
    def from_dict(cls, data: Any) -> 'DoshaMatchResult':
        checked = data if isinstance(data, list) else [data]
        dosha = next((d for d in checked if d.get("present")), checked[0] if checked else {})
        return cls(
            dosha_type=_first(dosha, "doshaName", "doshaType", default=""),
            person1_has_dosha=dosha.get("person1HasDosha"),
            person2_has_dosha=dosha.get("person2HasDosha"),
            cancelled=dosha.get("cancelled", False),
            cancellation_reasons=_first(dosha, "cancellationRules", "cancellationReasons", default=[]),
            severity=dosha.get("severity"),
            remedies=dosha.get("remedies", []),
            explanation=dosha.get("explanation", ""),
            raw=data,
            present=dosha.get("present"),
        )


@dataclass
class MantraResult:
    """Mantra recommendation."""
    mantra: str = ""
    transliteration: str = ""
    meaning: str = ""
    deity: str = ""
    planet: str = ""
    repetitions: int = 0
    best_time: str = ""
    additional_mantras: List[Dict[str, str]] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Any) -> 'MantraResult':
        mantras = data if isinstance(data, list) else [data]
        first = mantras[0] if mantras else {}
        return cls(
            mantra=first.get("mantra", ""),
            transliteration=first.get("transliteration", ""),
            meaning=first.get("meaning", ""),
            deity=first.get("deity", ""),
            planet=first.get("planet", ""),
            repetitions=first.get("repetitions", 0),
            best_time=_first(first, "bestTime", "bestDay", default=""),
            additional_mantras=first.get("additionalMantras", mantras[1:]),
        )


@dataclass
class DeityResult:
    """Deity recommendation."""
    deity: str = ""
    reason: str = ""
    associated_planet: str = ""
    worship_method: str = ""
    auspicious_day: str = ""
    offerings: List[str] = field(default_factory=list)
    direction: str = ""
    additional_deities: List[Dict[str, str]] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DeityResult':
        ishta = _dict(data.get("ishtaDevata"))
        return cls(
            deity=_first(ishta, "deity", default=data.get("deity", "")),
            reason=_first(ishta, "derivedFrom", default=data.get("reason", "")),
            associated_planet=_first(ishta, "atmakaraka", default=data.get("associatedPlanet", "")),
            worship_method=data.get("worshipMethod", ""),
            auspicious_day=data.get("auspiciousDay", ""),
            offerings=data.get("offerings", []),
            direction=data.get("direction", ""),
            additional_deities=data.get("additionalDeities", []),
        )


@dataclass
class PastLifeResult:
    """Past life karmic indicators."""
    indicators: List[Dict[str, Any]] = field(default_factory=list)
    purva_punya: str = ""
    twelfth_house: str = ""
    karmic_debts: List[str] = field(default_factory=list)
    karmic_blessings: List[str] = field(default_factory=list)
    interpretation: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PastLifeResult':
        return cls(
            indicators=data.get("indicators") or [
                {"planet": planet, "house": data[f"{key}House"], "sign": data.get(f"{key}Sign", "")}
                for planet, key in (("Rahu", "rahu"), ("Ketu", "ketu")) if f"{key}House" in data
            ],
            purva_punya=data.get("purvaPunya", ""),
            twelfth_house=data.get("twelfthHouse", ""),
            karmic_debts=data.get("karmicDebts", []),
            karmic_blessings=data.get("karmicBlessings", []),
            interpretation=_first(data, "summary", "interpretation", default=""),
        )


@dataclass
class DailyBundle:
    """The day's horoscopes, panchang and tithi forecast.

    The API sends no ``tarot_card``, ``mantra``, ``crystal`` or ``date``: those stay empty.
    """
    horoscope: Dict[str, Any] = field(default_factory=dict)
    panchang: Dict[str, Any] = field(default_factory=dict)
    tarot_card: Optional[TarotCard] = None
    mantra: Optional[Dict[str, str]] = None
    crystal: Optional[Dict[str, Any]] = None
    date: str = ""
    horoscopes: List[Dict[str, Any]] = field(default_factory=list)
    tithi_forecast: Dict[str, Any] = field(default_factory=dict)
    weekday: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DailyBundle':
        tc = data.get("tarotCard")
        return cls(
            horoscope=data.get("horoscope", {}),
            panchang=data.get("panchang", {}),
            tarot_card=TarotCard.from_dict(tc) if isinstance(tc, dict) else None,
            mantra=data.get("mantra"),
            crystal=data.get("crystal"),
            date=data.get("date", ""),
            horoscopes=data.get("horoscopes", []),
            tithi_forecast=data.get("tithiForecast", {}),
            weekday=data.get("weekday", ""),
        )


@dataclass
class AllDashaResult:
    """All dasha systems current periods. Every system block beyond
    ``vimshottari`` is optional, so a response that omits a system (version-
    specific across server versions) parses cleanly."""
    vimshottari: Dict[str, Any] = field(default_factory=dict)
    ashtottari: Optional[Dict[str, Any]] = None
    chara: Optional[Dict[str, Any]] = None
    yogini: Optional[Dict[str, Any]] = None
    recommended: str = ""
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AllDashaResult':
        return cls(
            vimshottari=data.get("vimshottari", {}),
            ashtottari=data.get("ashtottari"),
            chara=data.get("chara"),
            yogini=data.get("yogini"),
            recommended=data.get("recommended", ""),
            raw=data if isinstance(data, dict) else None,
        )


@dataclass
class HealthResult:
    """Health astrology result."""
    vulnerable_areas: List[Dict[str, Any]] = field(default_factory=list)
    current_transits: str = ""
    recommendations: List[str] = field(default_factory=list)
    ayurvedic_dosha: str = ""
    healing_modalities: List[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'HealthResult':
        return cls(
            vulnerable_areas=[
                {**v, "area": v.get("bodyArea", ""), "risk": v.get("severity", "")} for v in data["vulnerabilities"]
            ] if data.get("vulnerabilities") else data.get("vulnerableAreas", []),
            current_transits=data.get("currentTransits", ""),
            recommendations=data.get("recommendations", []),
            ayurvedic_dosha=data.get("ayurvedicDosha", ""),
            healing_modalities=data.get("healingModalities", []),
        )


@dataclass
class CareerResult:
    """Career astrology result."""
    suitable_fields: List[str] = field(default_factory=list)
    tenth_house: str = ""
    career_yogas: List[Dict[str, str]] = field(default_factory=list)
    transit_forecast: str = ""
    auspicious_periods: List[Dict[str, Any]] = field(default_factory=list)
    guidance: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CareerResult':
        return cls(
            suitable_fields=data.get("suitableFields")
                or [*data.get("primaryCareers", []), *data.get("secondaryCareers", [])],
            tenth_house=_first(data, "tenthHouseSign", "tenthHouse", default=""),
            career_yogas=data.get("careerYogas", []),
            transit_forecast=data.get("transitForecast", ""),
            auspicious_periods=[
                {**p, "description": p.get("influence", "")} for p in data["careerTiming"]
            ] if data.get("careerTiming") else data.get("auspiciousPeriods", []),
            guidance=_first(data, "workStyle", "guidance", default=""),
        )


# ═══════════════════════════════════════════
# Server-Version-Tolerant Helpers (SDK 3.0.6)
# ═══════════════════════════════════════════
#
# Supported server versions share the v2 contract, so most
# families parse unchanged from any of them (the ``.get(default)`` parsing in
# the models above is already shape-tolerant). A few families have a KNOWN
# transition divergence between supported server versions:
#   - western synastry/composite: a server version may OMIT the ``interpretation``,
#     ``orbQuality`` / ``orb_quality`` and ``signifies`` prose blocks while the
#     computed geometry (planets, aspects, orbs) stays parity-exact.
#   - matchmaking scoring: total may differ by version (value, not shape).
# Western relationship results are returned as raw dicts (untyped), which is
# already tolerant; this helper additionally GUARANTEES the divergent keys exist
# (defaulted) so downstream code that reads ``["interpretation"]`` never raises a
# KeyError regardless of which engine produced the response. It invents no data.


def normalize_western_relationship(raw: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Return a western synastry/composite dict with the transition-divergent
    prose keys always present (defaulted to "" / []), regardless of engine.

    Pure shape-tolerance — no data is fabricated, the original payload is
    preserved and only missing keys are backfilled with empty values. Per-aspect
    ``orb_quality``/``orbQuality`` are normalised to a single ``orb_quality`` key
    while keeping the original keys intact.
    """
    r: Dict[str, Any] = dict(raw) if isinstance(raw, dict) else {}
    aspects = r.get("aspects")
    if isinstance(aspects, list):
        norm_aspects = []
        for a in aspects:
            if isinstance(a, dict):
                a = dict(a)
                a.setdefault("orb_quality", a.get("orbQuality", ""))
                a.setdefault("signifies", "")
                a.setdefault("interpretation", "")
            norm_aspects.append(a)
        r["aspects"] = norm_aspects
    else:
        r.setdefault("aspects", [])
    r.setdefault("interpretation", "")
    return r
