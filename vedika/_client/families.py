"""The smaller families, one object each: tarot, Chinese, I Ching, crystals, human design and the rest."""

from __future__ import annotations

from typing import Any, Dict, Optional

from .._url_safety import _path_segment
from ..models import (
    AllDashaResult,
    BaZiChart,
    BodyGraph,
    CareerResult,
    ChineseZodiac,
    Crystal,
    DailyBundle,
    DeityResult,
    DoshaMatchResult,
    HDType,
    HealthResult,
    Hexagram,
    KuaResult,
    MantraResult,
    MatchResult,
    PastLifeResult,
    SpreadList,
    TarotCard,
    TarotReading,
)
from ..palmistry import PalmistryDomain
from .fields import _offset_from_datetime, _v2_list, _v2_payload
from .transport import _ClientBase


class _FamilyCalls(_ClientBase):
    """The smaller families, one object each: tarot, Chinese, I Ching, crystals, human design and the rest."""

    @property
    def tarot(self) -> '_TarotDomain':
        """Tarot domain methods."""
        return self._TarotDomain(self)

    @property
    def chinese(self) -> '_ChineseDomain':
        """Chinese astrology domain methods."""
        return self._ChineseDomain(self)

    @property
    def iching(self) -> '_IChingDomain':
        """I Ching domain methods."""
        return self._IChingDomain(self)

    @property
    def crystals(self) -> '_CrystalsDomain':
        """Crystal recommendations domain."""
        return self._CrystalsDomain(self)

    @property
    def human_design(self) -> '_HumanDesignDomain':
        """Human Design domain methods."""
        return self._HumanDesignDomain(self)

    @property
    def matrimony(self) -> '_MatrimonyDomain':
        """Matrimony / advanced matching domain."""
        return self._MatrimonyDomain(self)

    @property
    def spiritual(self) -> '_SpiritualDomain':
        """Spiritual guidance domain."""
        return self._SpiritualDomain(self)

    @property
    def daily(self) -> '_DailyDomain':
        """Daily insights domain."""
        return self._DailyDomain(self)

    @property
    def dasha(self) -> '_DashaDomain':
        """Extended dasha systems domain."""
        return self._DashaDomain(self)

    @property
    def health(self) -> '_HealthDomain':
        """Health astrology domain."""
        return self._HealthDomain(self)

    @property
    def career(self) -> '_CareerDomain':
        """Career astrology domain."""
        return self._CareerDomain(self)

    @property
    def palmistry(self) -> PalmistryDomain:
        """Palm reading: read a photo, ask follow-ups, compare, PDF report, delete."""
        return PalmistryDomain(self)

    class _TarotDomain:
        def __init__(self, client: _ClientBase):
            self._c = client

        def card_of_the_day(self) -> TarotCard:
            """Get a single card of the day."""
            _r = _v2_payload(self._c._request("GET", "/v2/tarot/card-of-the-day"))
            _o = TarotCard.from_dict(_r.get("cardOfTheDay") or _r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def draw(self, spread: str, question: Optional[str] = None) -> TarotReading:
            """Draw a tarot spread.

            Args:
                spread: Spread type (e.g. "celtic-cross", "three-card", "single")
                question: Optional question for the reading
            """
            data: Dict[str, Any] = {}
            if question:
                data["question"] = question
            _r = _v2_payload(self._c._request("POST", f"/v2/tarot/draw/{_path_segment('spread', spread)}", data=data))
            _obj = TarotReading.from_dict(_r)
            _obj.raw = _r
            return _obj

        def spreads(self) -> SpreadList:
            """List available tarot spreads."""
            _r = _v2_payload(self._c._request("GET", "/v2/tarot/spreads"))
            _o = SpreadList.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

    class _ChineseDomain:
        def __init__(self, client: _ClientBase):
            self._c = client

        def zodiac_animal(self, year: int) -> ChineseZodiac:
            """Get Chinese zodiac animal for a year.

            Args:
                year: Year to look up (e.g. 1995)
            """
            _r = _v2_payload(self._c._request("POST", "/v2/chinese/zodiac-animal", data={"year": year}))
            _o = ChineseZodiac.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def bazi(self, birth_details: Dict[str, Any]) -> BaZiChart:
            """Get BaZi (Four Pillars of Destiny) chart.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/chinese/bazi/chart", data=birth_details))
            _obj = BaZiChart.from_dict(_r)
            _obj.raw = _r
            return _obj

        @property
        def feng_shui(self) -> '_FamilyCalls._FengShuiDomain':
            return _FamilyCalls._FengShuiDomain(self._c)

    class _FengShuiDomain:
        def __init__(self, client: _ClientBase):
            self._c = client

        def kua_number(self, birth_year: int, gender: str) -> KuaResult:
            """Calculate personal Kua number.

            Args:
                birth_year: Year of birth
                gender: "male" or "female"
            """
            _r = _v2_payload(self._c._request("POST", "/v2/chinese/feng-shui/kua-number",
                                              data={"birthYear": birth_year, "gender": gender}))
            _obj = KuaResult.from_dict(_r)
            _obj.raw = _r
            return _obj

    class _IChingDomain:
        def __init__(self, client: _ClientBase):
            self._c = client

        def cast(self, question: Optional[str] = None) -> Hexagram:
            """Cast an I Ching hexagram.

            Args:
                question: Optional question to ask the oracle
            """
            data: Dict[str, Any] = {}
            if question:
                data["question"] = question
            _r = _v2_payload(self._c._request("POST", "/v2/iching/cast", data=data))
            _o = Hexagram.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def daily(self) -> Hexagram:
            """Get daily I Ching hexagram."""
            _r = _v2_payload(self._c._request("GET", "/v2/iching/daily"))
            _o = Hexagram.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

    class _CrystalsDomain:
        def __init__(self, client: _ClientBase):
            self._c = client

        def by_zodiac(self, sign: str) -> list:
            """Get crystals recommended for a zodiac sign.

            Args:
                sign: Zodiac sign (e.g. "aries", "taurus")
            """
            result = self._c._request("GET", f"/v2/crystals/by-zodiac/{_path_segment('sign', sign)}")
            if isinstance(result, list):
                return [Crystal.from_dict(c) for c in result]
            return [Crystal.from_dict(c) for c in _v2_payload(result).get("crystals", [])]

        def catalog(self) -> list:
            """Get full crystal catalog."""
            result = self._c._request("GET", "/v2/crystals/catalog")
            if isinstance(result, list):
                return [Crystal.from_dict(c) for c in result]
            return [Crystal.from_dict(c) for c in _v2_payload(result).get("crystals", [])]

    class _HumanDesignDomain:
        def __init__(self, client: _ClientBase):
            self._c = client

        def chart(self, birth_details: Dict[str, Any]) -> BodyGraph:
            """Get full Human Design body graph chart.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/human-design/chart", data=birth_details))
            _o = BodyGraph.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def type(self, birth_details: Dict[str, Any]) -> HDType:
            """Get Human Design type summary.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/human-design/type", data=birth_details))
            _o = HDType.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

    class _MatrimonyDomain:
        def __init__(self, client: _ClientBase):
            self._c = client

        def unified_match(self, person1: Dict[str, Any], person2: Dict[str, Any]) -> MatchResult:
            """Unified match analysis (Vedic + KP combined).

            Args:
                person1: the groom, scored as the man: dict with datetime, latitude, longitude, timezone
                person2: the bride, scored as the woman: dict with datetime, latitude, longitude, timezone
            """
            # Server-version tolerance (3.0.6): unwrap the v2 envelope like every other
            # v2 domain (this path previously parsed the raw envelope, which on an
            # enveloped response silently zeroed the score — a money/verdict-
            # sensitive family). Full payload kept on `.raw`. The matchmaking
            # TOTAL may differ by engine (value divergence, not shape); kootas /
            # doshaAnalysis are passthrough dicts so any server version parses cleanly.
            _r = _v2_payload(self._c._request("POST", "/v2/matrimony/unified-match",
                                              data={"male": person1, "female": person2}))
            _o = MatchResult.from_dict(_r)
            _o.raw = _r
            return _o

        def dosha_cancellation(self, person1: Dict[str, Any], person2: Dict[str, Any]) -> DoshaMatchResult:
            """Check dosha cancellation between two charts.

            Args:
                person1: dict with datetime, latitude, longitude, timezone
                person2: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_list(self._c._request("POST", "/v2/matrimony/dosha-cancellation",
                                           data={"male": person1, "female": person2}))
            _o = DoshaMatchResult.from_dict(_r)
            _o.raw = _r
            return _o

    class _SpiritualDomain:
        def __init__(self, client: _ClientBase):
            self._c = client

        def mantra(self, birth_details: Dict[str, Any]) -> MantraResult:
            """Get personalized mantra recommendation.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_list(self._c._request("POST", "/v2/spiritual/mantra", data=birth_details))
            _o = MantraResult.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def deity(self, birth_details: Dict[str, Any]) -> DeityResult:
            """Get recommended deity for worship.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/spiritual/deity", data=birth_details))
            _o = DeityResult.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def past_life(self, birth_details: Dict[str, Any]) -> PastLifeResult:
            """Get past life karmic indicators.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/spiritual/past-life", data=birth_details))
            _o = PastLifeResult.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

    class _DailyDomain:
        def __init__(self, client: _ClientBase):
            self._c = client

        def bundle(self) -> DailyBundle:
            """Get the daily bundle: horoscopes, panchang and the tithi forecast."""
            _r = _v2_payload(self._c._request("GET", "/v2/daily/bundle"))
            _o = DailyBundle.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def horoscope(self, sign: str) -> Dict[str, Any]:
            """Get daily horoscope for a zodiac sign.

            Args:
                sign: Zodiac sign (e.g. "aries", "taurus")
            """
            return self._c._request("GET", f"/v2/astrology/horoscope/{_path_segment('sign', sign)}")

    class _DashaDomain:
        def __init__(self, client: _ClientBase):
            self._c = client

        def ashtottari(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
            """Get Ashtottari Dasha periods (108-year cycle).

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            return self._c._request("POST", "/v2/astrology/ashtottari-dasha", data=birth_details)

        def chara(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
            """Get Chara (Jaimini) Dasha periods.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            return self._c._request("POST", "/v2/astrology/chara-dasha", data=birth_details)

        def current_all(self, birth_details: Dict[str, Any]) -> AllDashaResult:
            """Get current periods from ALL dasha systems at once.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            # Server-version tolerance (3.0.6): unwrap the v2 envelope before parsing
            # (was parsing the raw envelope). Each system block is a passthrough
            # dict, so a missing optional system from any server version never crashes.
            _r = _v2_payload(self._c._request("POST", "/v2/astrology/dasha/current-all", data=birth_details))
            _o = AllDashaResult.from_dict(_r)
            _o.raw = _r
            return _o

    class _HealthDomain:
        def __init__(self, client: _ClientBase):
            self._c = client

        def analysis(self, birth_details: Dict[str, Any]) -> HealthResult:
            """Get health analysis from birth chart.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/health/vulnerabilities", data={
                "dateOfBirth": str(birth_details.get("datetime", ""))[:10],
                "timeOfBirth": str(birth_details.get("datetime", ""))[11:16],
                "latitude": birth_details.get("latitude"),
                "longitude": birth_details.get("longitude"),
                "timezone": birth_details.get("timezone") or _offset_from_datetime(str(birth_details.get("datetime", ""))),
            }))
            _obj = HealthResult.from_dict(_r)
            _obj.raw = _r
            return _obj

    class _CareerDomain:
        def __init__(self, client: _ClientBase):
            self._c = client

        def analysis(self, birth_details: Dict[str, Any]) -> CareerResult:
            """Get career analysis from birth chart.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/career/suitable", data={
                "dateOfBirth": str(birth_details.get("datetime", ""))[:10],
                "timeOfBirth": str(birth_details.get("datetime", ""))[11:16],
                "latitude": birth_details.get("latitude"),
                "longitude": birth_details.get("longitude"),
                "timezone": birth_details.get("timezone") or _offset_from_datetime(str(birth_details.get("datetime", ""))),
            }))
            _obj = CareerResult.from_dict(_r)
            _obj.raw = _r
            return _obj
