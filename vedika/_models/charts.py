"""Birth charts: what a chart, period, match or number call returns."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .read import _dict, _first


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
