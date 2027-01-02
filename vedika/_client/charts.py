"""Charts, dashas, doshas, matching, muhurta, panchang, predictions and Western readings."""

from __future__ import annotations

from typing import Any, Dict, Optional, Union

from .._url_safety import _path_segment
from ..models import (
    BirthChart,
    CompatibilityResponse,
    DashaResponse,
    DoshaResponse,
    MuhurthaResponse,
    NumerologyResponse,
    YogaResponse,
    normalize_western_relationship,
)
from .fields import _v2_payload
from .transport import _ClientBase


class _ChartCalls(_ClientBase):
    """Charts, dashas, doshas, matching, muhurta, panchang, predictions and Western readings."""

    def get_birth_chart(
        self,
        datetime: str,
        latitude: float,
        longitude: float,
        timezone: Optional[str] = None,
        ayanamsa: str = "lahiri"
    ) -> BirthChart:
        """
        Generate a complete birth chart.

        Args:
            datetime: Birth datetime in ISO 8601 format
            latitude: Birth location latitude
            longitude: Birth location longitude
            timezone: Timezone of the birth time. Worked out from the coordinates when left out
            ayanamsa: Ayanamsa system (default: "lahiri")

        Returns:
            BirthChart with planets, houses, and ascendant
        """
        birth: Dict[str, Any] = {
            "datetime": datetime,
            "latitude": latitude,
            "longitude": longitude,
            "ayanamsa": ayanamsa
        }
        if timezone:
            birth["timezone"] = timezone
        data = {"birthDetails": birth, "ayanamsa": ayanamsa}

        result = self._request("POST", "/api/v1/chart", data=data)
        return BirthChart.from_dict(result, ayanamsa=ayanamsa)

    def get_dashas(
        self,
        birth_details: Dict[str, Any]
    ) -> DashaResponse:
        """
        Get Vimshottari Dasha periods.

        Args:
            birth_details: Birth information

        Returns:
            DashaResponse with mahadashas, antardashas, and pratyantardashas
        """
        result = _v2_payload(self._request("POST", "/v2/astrology/dasha-periods", data=birth_details))
        # Bridge the v2 snake_case period keys to the legacy model shape.
        # v2 nests antar_dasha[] inside each maha period; the legacy model
        # exposes flat mahadashas + the antar/pratyantar of the CURRENT maha
        # (full nesting always available via .raw).
        periods = result.get("maha_dasha") or []
        def _map(d):
            return {
                "planet": d.get("planet", ""),
                "startDate": d.get("start_date", ""),
                "endDate": d.get("end_date", ""),
                "durationYears": d.get("duration_years", 0.0),
            }
        cur = result.get("current_dasha") if isinstance(result.get("current_dasha"), dict) else {}
        cur_maha = cur.get("maha_dasha") or {}
        cur_full = next((p for p in periods if p.get("planet") == cur_maha.get("planet")), {})
        antars = cur_full.get("antar_dasha") or []
        cur_antar = cur.get("antar_dasha") or {}
        cur_antar_full = next((a for a in antars if a.get("planet") == cur_antar.get("planet")), {})
        pratyantars = cur_antar_full.get("pratyantar_dasha") or cur_antar_full.get("pratyantar") or []
        bridged = {
            **result,
            "mahadashas": [_map(d) for d in periods],
            "antardashas": [_map(a) for a in antars],
            "pratyantardashas": [_map(p) for p in pratyantars],
            "currentDasha": cur_maha.get("planet")
                if isinstance(result.get("current_dasha"), dict) else result.get("current_dasha"),
        }
        obj = DashaResponse.from_dict(bridged)
        obj.raw = result
        return obj

    def check_compatibility(
        self,
        person1_details: Dict[str, Any],
        person2_details: Dict[str, Any]
    ) -> CompatibilityResponse:
        """
        Check marriage compatibility using Ashtakoota matching.

        Args:
            person1_details: First person's birth details
            person2_details: Second person's birth details

        Returns:
            CompatibilityResponse with score and analysis
        """
        data = {
            "person1": person1_details,
            "person2": person2_details
        }

        result = self._request("POST", "/api/v1/compatibility", data=data)
        return CompatibilityResponse.from_dict(result)

    def detect_yogas(
        self,
        birth_details: Dict[str, Any]
    ) -> YogaResponse:
        """
        Find the Jaimini rajayogas of a birth chart.

        Args:
            birth_details: Birth information

        Returns:
            YogaResponse with the rajayogas the chart forms. The list is often empty.
        """
        result = _v2_payload(self._request("POST", "/v2/astrology/jaimini/rajayogas", data=birth_details))
        obj = YogaResponse.from_dict(result)
        obj.raw = result
        return obj

    def analyze_doshas(
        self,
        birth_details: Dict[str, Any]
    ) -> DoshaResponse:
        """
        Analyze doshas (Kaal Sarp, Mangal, Pitra and others).

        Sade Sati is not part of it: use ``get_sade_sati()``.

        Args:
            birth_details: Birth information

        Returns:
            DoshaResponse with dosha analysis and remedies
        """
        result = _v2_payload(self._request("POST", "/v2/astrology/all-doshas", data=birth_details))
        obj = DoshaResponse.from_dict(result)
        obj.raw = result
        return obj

    def get_muhurtha(
        self,
        date: str,
        location: Dict[str, float],
        event_type: str
    ) -> MuhurthaResponse:
        """
        Find auspicious times (Muhurtha) for important events.

        Args:
            date: Date in YYYY-MM-DD format
            location: Location coordinates (latitude, longitude)
            event_type: Type of event (wedding, business, etc.)

        Returns:
            MuhurthaResponse with auspicious and inauspicious times
        """
        data = {
            "date": date,
            "latitude": location.get("latitude") if isinstance(location, dict) else None,
            "longitude": location.get("longitude") if isinstance(location, dict) else None,
            "eventType": event_type
        }

        result = _v2_payload(self._request("POST", "/v2/astrology/muhurta", data=data))
        obj = MuhurthaResponse.from_dict(result, date=date, event_type=event_type)
        obj.raw = result
        return obj

    def get_numerology(
        self,
        name: str,
        birth_date: str
    ) -> NumerologyResponse:
        """
        Get numerology analysis (37 calculations).

        Args:
            name: Full name
            birth_date: Birth date in YYYY-MM-DD format

        Returns:
            NumerologyResponse with life path, expression, and soul urge numbers
        """
        data = {
            "name": name,
            "dateOfBirth": birth_date
        }

        result = _v2_payload(self._request("POST", "/v2/astrology/numerology/complete", data=data))
        obj = NumerologyResponse.from_dict(result)
        obj.raw = result
        return obj

    def get_birth_chart_v2(self, type: str, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get birth chart via V2 endpoint (faster, cheaper).

        Args:
            type: kundli, birth-chart, planet-positions, house-cusps, or ascendant
            birth_details: dict with datetime, latitude, longitude, timezone
        """
        return self._request("POST", f"/v2/astrology/{_path_segment('type', type, route=True)}", data=birth_details)

    def get_dasha_v2(self, system: str, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Dasha periods via V2 endpoint.

        Args:
            system: vimshottari-dasha, mahadasha, antardasha, pratyantardasha, or yogini-dasha
            birth_details: dict with datetime, latitude, longitude, timezone
        """
        return self._request("POST", f"/v2/astrology/{_path_segment('system', system, route=True)}", data=birth_details)

    def get_doshas_v2(self, type: str, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Dosha analysis via V2 endpoint.

        Args:
            type: mangal-dosha, kaal-sarp-dosha, sade-sati, pitru-dosha, or all-doshas
            birth_details: dict with datetime, latitude, longitude, timezone
        """
        return self._request("POST", f"/v2/astrology/{_path_segment('type', type, route=True)}", data=birth_details)

    def get_compatibility_v2(
        self, type: str, male: Dict[str, Any], female: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get compatibility matching via V2 endpoint.

        Args:
            type: guna-milan, kundali-matching, ashtakoot-match, or nakshatra-porutham
            male: dict with datetime, latitude, longitude, timezone
            female: dict with datetime, latitude, longitude, timezone
        """
        return self._request("POST", f"/v2/astrology/{_path_segment('type', type, route=True)}", data={"male": male, "female": female})

    def get_panchang(
        self,
        date: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        timezone: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get Panchang (Hindu calendar) data.

        Args:
            date: YYYY-MM-DD format (defaults to today)
            latitude: Location latitude (defaults to Delhi)
            longitude: Location longitude (defaults to Delhi)
            timezone: UTC offset (e.g., "+05:30"). NOT IANA names
        """
        params = {}
        if date: params["date"] = date
        if latitude is not None: params["latitude"] = latitude
        if longitude is not None: params["longitude"] = longitude
        if timezone: params["timezone"] = timezone
        return self._request("GET", "/v2/astrology/panchang", params=params)

    def get_muhurta_v2(
        self,
        type: str,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        timezone: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get Muhurta (auspicious timing) via V2 endpoint.

        Args:
            type: choghadiya, hora, rahu-kaal, abhijit-muhurta, brahma-muhurta, etc.
            latitude: Location latitude
            longitude: Location longitude
            timezone: IANA timezone
        """
        params = {}
        if latitude is not None: params["latitude"] = latitude
        if longitude is not None: params["longitude"] = longitude
        if timezone: params["timezone"] = timezone
        return self._request("GET", f"/v2/astrology/{_path_segment('type', type, route=True)}", params=params)

    # Divisional charts the API serves on their own path. Any other division,
    # including D2 (hora), goes through /v2/astrology/divisional-chart.
    _NAMED_DIVISIONAL_CHARTS = frozenset([
        "navamsa", "dashamsa", "saptamsa", "dwadashamsa", "chaturthamsa",
        "shodasamsa", "vimsamsa", "chaturvimsamsa", "bhamsa", "trimsamsa",
        "khavedamsa", "akshavedamsa", "shashtiamsa",
    ])

    def get_divisional_chart(self, chart: Union[str, int], birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get divisional chart (D1-D60).

        Args:
            chart: a chart name (navamsa, dashamsa, saptamsa, dwadashamsa, ...),
                "hora", or a division as ``9``, ``"D9"`` or ``"9"``. Supported
                divisions: 1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60.
            birth_details: dict with datetime, latitude, longitude, timezone
        """
        name = str(chart).strip().lower()
        if name in self._NAMED_DIVISIONAL_CHARTS:
            return self._request("POST", f"/v2/astrology/{name}", data=birth_details)
        if name == "hora":
            name = "d2"
        digits = name[1:] if name.startswith("d") else name
        if not digits.isdigit():
            raise ValueError(f"Unknown divisional chart {chart!r}; use a name such as 'navamsa' or a division such as 9 or 'D9'")
        # The generic endpoint takes the division number in the body.
        return self._request(
            "POST", "/v2/astrology/divisional-chart", data={**birth_details, "division": int(digits)}
        )

    def get_prediction(
        self,
        period: str,
        rashi: Optional[str] = None,
        birth_details: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Get predictions (daily/weekly/monthly/quarterly/yearly).

        Args:
            period: daily, weekly, monthly, quarterly, or yearly
            rashi: Zodiac sign (e.g., aries, taurus)
            birth_details: Alternative to rashi — derives moon sign automatically
        """
        data = {}
        if rashi: data["rashi"] = rashi
        if birth_details: data["birthDetails"] = birth_details
        return self._request("POST", f"/v2/astrology/prediction/{_path_segment('period', period)}", data=data)

    def get_ashtakavarga(self, type: str, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Ashtakavarga analysis.

        Args:
            type: ashtakavarga or sarvashtakavarga
            birth_details: dict with datetime, latitude, longitude, timezone
        """
        return self._request("POST", f"/v2/astrology/{_path_segment('type', type, route=True)}", data=birth_details)

    def get_varshaphal(self, birth_details: Dict[str, Any], year: Optional[int] = None) -> Dict[str, Any]:
        """Get Varshaphal (annual horoscope / solar return).

        Args:
            birth_details: dict with datetime, latitude, longitude, timezone
            year: Year for the annual chart (defaults to current year)
        """
        data = {**birth_details}
        if year: data["year"] = year
        return self._request("POST", "/v2/astrology/varshaphal", data=data)

    def get_strength(self, type: str, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get planetary strength analysis.

        Args:
            type: shadbala, chandra-bala, or tara-bala
            birth_details: dict with datetime, latitude, longitude, timezone
        """
        return self._request("POST", f"/v2/astrology/{_path_segment('type', type, route=True)}", data=birth_details)

    def get_numerology_v2(
        self,
        type: str,
        name: Optional[str] = None,
        birth_date: Optional[str] = None,
        system: Optional[str] = None,
        year: Optional[int] = None
    ) -> Dict[str, Any]:
        """Get numerology via V2 endpoint.

        Args:
            type: complete, life-path, destiny, personality, soul-urge, personal-year, chaldean/name or
                chaldean/life-path
            name: Full name (required for destiny/personality/soul-urge/complete/chaldean/name)
            birth_date: YYYY-MM-DD (required for life-path/personal-year/complete/chaldean/life-path)
            system: pythagorean, the only value these take. The Chaldean numbers are types of their own.
            year: For personal-year calculation
        """
        data = {}
        if name: data["name"] = name
        if birth_date: data["birthDate"] = birth_date
        if system: data["system"] = system
        if year: data["year"] = year
        return self._request("POST", f"/v2/astrology/numerology/{_path_segment('type', type, route=True)}", data=data)

    def get_horoscope(
        self,
        sign: str,
        period: str = "daily",
        system: str = "vedic"
    ) -> Dict[str, Any]:
        """Get horoscope for a zodiac sign.

        Args:
            sign: aries, taurus, gemini, etc.
            period: daily, weekly, or monthly
            system: vedic or western
        """
        base = "/v2/western" if system == "western" else "/v2/astrology"
        sign = _path_segment("sign", sign)
        # Western only exposes base /horoscope/{sign}; Vedic supports /{period}.
        path = f"{base}/horoscope/{sign}" if (period == "daily" or system == "western") else f"{base}/horoscope/{sign}/{_path_segment('period', period)}"
        return self._request("GET", path)

    def get_western_transits(
        self,
        birth_details: Dict[str, Any],
        transit_date_time: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get Western transit chart and aspects.

        Args:
            birth_details: dict with datetime, latitude, longitude, timezone
            transit_date_time: ISO 8601 datetime for transits (defaults to now)
        """
        data = {**birth_details}
        if transit_date_time: data["transitDateTime"] = transit_date_time
        return self._request("POST", "/v2/western/transit-chart", data=data)

    def get_western_progressions(
        self,
        birth_details: Dict[str, Any],
        progression_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get Western secondary progressions.

        Args:
            birth_details: dict with datetime, latitude, longitude, timezone
            progression_date: ISO 8601 date for progressions (defaults to now)
        """
        data = {**birth_details}
        if progression_date: data["progressionDate"] = progression_date
        return self._request("POST", "/v2/western/progressions", data=data)

    def get_western_solar_return(
        self,
        birth_details: Dict[str, Any],
        year: Optional[int] = None
    ) -> Dict[str, Any]:
        """Get Western solar return chart.

        Args:
            birth_details: dict with datetime, latitude, longitude, timezone
            year: Year for solar return (defaults to current year)
        """
        data = {**birth_details}
        if year: data["year"] = year
        return self._request("POST", "/v2/western/solar-return", data=data)

    def get_western_relationship(
        self,
        type: str,
        person1: Dict[str, Any],
        person2: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get Western relationship analysis.

        Args:
            type: synastry, synastry-aspects, composite, or composite-aspects
            person1: dict with datetime, latitude, longitude, timezone
            person2: dict with datetime, latitude, longitude, timezone

        Server-version note (3.0.6): the result is normalized so the
        version-divergent prose keys (``interpretation``, per-aspect
        ``orb_quality`` / ``signifies``) are always present — a server version
        may omit them while the computed geometry stays parity-exact. Code that
        reads those keys never raises a KeyError from any server version. The full
        payload is preserved; only missing keys are backfilled with empty values.
        """
        result = _v2_payload(self._request("POST", f"/v2/western/{_path_segment('type', type)}",
                                            data={"person1": person1, "person2": person2}))
        return normalize_western_relationship(result if isinstance(result, dict) else {})

    def get_panchang_today(self) -> Dict[str, Any]:
        """Get today's panchang (no parameters needed)."""
        return self._request("GET", "/v2/astrology/panchang/today")

    def get_sade_sati(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Sade Sati status for a birth chart."""
        return self.get_doshas_v2("sade-sati", birth_details)

    def get_chandrashtama(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Chandrashtama (Moon transit) periods."""
        return self._request("POST", "/v2/astrology/chandrashtama", data=birth_details)

    def get_kundli(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Kundli (complete birth chart with all details)."""
        return self.get_birth_chart_v2("kundli", birth_details)

    def get_navamsa(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Navamsa (D9) chart."""
        return self.get_divisional_chart("navamsa", birth_details)

    def get_guna_milan(self, male: Dict[str, Any], female: Dict[str, Any]) -> Dict[str, Any]:
        """Get Guna Milan (36-point matching)."""
        return self.get_compatibility_v2("guna-milan", male, female)

    def get_vimshottari_dasha(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Vimshottari Dasha timeline."""
        return self.get_dasha_v2("vimshottari-dasha", birth_details)

    def get_daily_prediction(self, rashi: str) -> Dict[str, Any]:
        """Get daily prediction for a zodiac sign."""
        return self.get_prediction("daily", rashi=rashi)

    def get_shadbala(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Shadbala (6-fold planetary strength)."""
        return self.get_strength("shadbala", birth_details)
