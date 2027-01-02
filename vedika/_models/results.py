"""Results of the tarot, Chinese, Human Design, matching and daily families."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .read import _dict, _first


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
