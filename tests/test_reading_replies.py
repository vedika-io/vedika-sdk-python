"""Every reading method fills its typed fields from the reply the API really sends.

``fixtures/reading-replies.json`` holds replies recorded from the live API on 25 December 2026
for made-up births, and ``dasha_current_all`` on 2 January 2027. Drawings are left out and long
lists are cut.
"""

import copy
import json
import re
import typing
from pathlib import Path

import pytest

from vedika import _vastu_types
from vedika.client import VedikaClient
from vedika.models import BirthDetails

REPLIES = json.loads((Path(__file__).parent / "fixtures" / "reading-replies.json").read_text(encoding="utf-8"))
BIRTH = {"datetime": "1990-06-15T10:30:00", "latitude": 28.6139, "longitude": 77.209, "timezone": "Asia/Kolkata"}


@pytest.fixture
def client(monkeypatch):
    """A client whose next reply is ``client.answer(name)``; ``client.sent`` is what it sent."""
    kit = VedikaClient(api_key="local-fixture-only")

    def answer(name, change=None):
        reply = copy.deepcopy(REPLIES[name])
        if change:
            change(reply)

        def request(method, path, data=None, **_):
            kit.sent = {"method": method, "path": path, "data": data}
            return reply

        monkeypatch.setattr(kit, "_request", request)
        return reply

    kit.answer = answer
    return kit


def test_birth_chart(client):
    reply = client.answer("chart")
    chart = client.get_birth_chart(**BIRTH, ayanamsa="raman")
    assert chart.ascendant == "Leo"
    assert [p.name for p in chart.planets][:3] == ["Sun", "Moon", "Mars"]
    sun = chart.planets[0]
    assert (sun.sign, sun.house, sun.nakshatra, sun.retrograde) == ("Gemini", 11, "Mrigashira", False)
    assert sun.longitude == pytest.approx(60.1236, abs=1e-3)
    assert sun.latitude is None
    assert any(p.retrograde for p in chart.planets)
    assert len(chart.houses) == 12
    assert (chart.houses[0].number, chart.houses[0].sign, chart.houses[0].lord) == (1, "Leo", "Sun")
    assert chart.ayanamsa == "raman"
    assert chart.raw == reply
    # The API reads the ayanamsa inside the birth details.
    assert client.sent["data"]["birthDetails"]["ayanamsa"] == "raman"


def test_a_birth_sends_a_timezone_only_when_the_caller_gives_one(client):
    client.answer("chart")
    client.get_birth_chart(**BIRTH)
    assert client.sent["data"]["birthDetails"]["timezone"] == "Asia/Kolkata"
    birth = {key: value for key, value in BIRTH.items() if key != "timezone"}
    client.get_birth_chart(**birth)
    assert client.sent["data"]["birthDetails"] == {**birth, "ayanamsa": "lahiri"}
    assert BirthDetails(**BIRTH).to_dict() == BIRTH
    assert BirthDetails(**birth).to_dict() == birth


def test_compatibility(client):
    reply = client.answer("compatibility")
    match = client.check_compatibility(BIRTH, BIRTH)
    assert (match.total_score, match.compatibility_level) == (33.0, "Compatible")
    kootas = (match.varna, match.vashya, match.tara, match.yoni, match.graha_maitri, match.gana, match.bhakoot, match.nadi)
    assert kootas == (1, 2, 3, 1, 5, 6, 7, 8)
    assert sum(kootas) == match.total_score
    assert match.raw == reply


def test_rajayogas(client):
    client.answer("rajayogas")
    none = client.detect_yogas(BIRTH)
    assert (none.yogas, none.total_count) == ([], 0)

    def two_yogas(reply):  # the recorded chart forms none; these are the API's own fields
        reply["data"]["rajayogas"] = [
            {"name": "AK-AmK Rajayoga", "formed": True, "description": "Venus (AK) and Mars (AmK) in Kendra", "strength": "strong"},
            {"name": "AK-PK Rajayoga", "formed": False, "description": "", "strength": "moderate"},
        ]

    client.answer("rajayogas", two_yogas)
    found = client.detect_yogas(BIRTH)
    assert [(y.name, y.strength) for y in found.yogas] == [("AK-AmK Rajayoga", "Strong")]
    assert (found.total_count, found.beneficial_count, found.malefic_count) == (1, 1, 0)


def test_doshas(client):
    client.answer("doshas")
    doshas = client.analyze_doshas(BIRTH)
    assert doshas.mangal_dosha.present is True
    assert doshas.mangal_dosha.cancelled is True
    assert doshas.mangal_dosha.severity == "Mild"
    assert doshas.mangal_dosha.remedies == ["No major remedies needed"]
    assert doshas.kaal_sarp_dosha.present is False
    assert doshas.pitra_dosha.present is False
    assert doshas.pitra_dosha.description
    # Not checked by this call, so not reported as absent.
    assert doshas.sade_sati.present is None


def test_muhurtha(client):
    client.answer("muhurta")
    times = client.get_muhurtha("2026-12-26", {"latitude": 28.6139, "longitude": 77.209}, "marriage")
    assert times.best_time == "2026-12-26T12:00:56+05:30"
    assert (times.date, times.event_type) == ("2026-12-26", "marriage")
    assert [t.quality for t in times.good_times].count("Excellent") == 1
    assert "Rahu Kaal" in [t.reason for t in times.bad_times]
    assert all("Shubh" not in t.reason and "Labh" not in t.reason for t in times.bad_times)
    for windows in (times.good_times, times.bad_times):
        assert len(windows) > 5
        assert all(t.start_time and t.end_time for t in windows)
        assert windows == sorted(windows, key=lambda t: t.start_time)


def test_numerology(client):
    client.answer("numerology")
    n = client.get_numerology("Asha Rao", "1990-06-15")
    assert (n.life_path, n.expression, n.soul_urge, n.personality, n.birth_day, n.maturity) == (4, 9, 9, 9, 6, 4)
    assert n.lucky_numbers == [4, 13, 22, 31]
    assert n.lucky_colors[0] == "Green"


def test_chinese_readings(client):
    client.answer("zodiac_animal")
    animal = client.chinese.zodiac_animal(1990)
    assert (animal.animal, animal.year_element, animal.polarity) == ("Horse", "Metal", "Yang")
    client.answer("bazi")
    bazi = client.chinese.bazi(BIRTH)
    assert bazi.year_pillar["label"] == "Geng Wu"
    assert bazi.day_master and bazi.month_pillar and bazi.day_pillar and bazi.hour_pillar
    client.answer("kua")
    kua = client.chinese.feng_shui.kua_number(1990, "female")
    assert (kua.kua_number, kua.group) == (8, "West")
    assert kua.auspicious_directions == ["SW", "NW", "W", "NE"]
    assert kua.inauspicious_directions == ["S", "N", "E", "SE"]
    assert kua.best_directions["success"] == "SW"


def test_iching(client):
    client.answer("iching_cast")
    cast = client.iching.cast()
    assert (cast.number, cast.chinese_name, cast.english_name) == (38, "睽", "Opposition")
    assert (cast.upper_trigram, cast.lower_trigram) == ("Li", "Dui")
    assert cast.lines == [7, 7, 8, 7, 8, 7]
    assert cast.judgment and cast.image
    client.answer("iching_daily")
    assert client.iching.daily().english_name == "The Gentle"


def test_crystals(client):
    client.answer("crystals")
    for crystals in (client.crystals.by_zodiac("aries"), client.crystals.catalog()):
        ruby = crystals[0]
        assert (ruby.name, ruby.chakra) == ("Ruby", "heart, root")
        assert "aries" in ruby.zodiac_affinity
        assert "courage" in ruby.properties


def test_human_design(client):
    client.answer("body_graph")
    graph = client.human_design.chart(BIRTH)
    assert (graph.type, graph.profile) == ("Projector", "2/4")
    assert graph.defined_centers == ["Throat", "G"]
    assert len(graph.open_centers) == 7
    assert graph.channels[0]["name"] == "The Prodigal"
    assert len(graph.gates) == 20
    client.answer("hd_type")
    assert client.human_design.type(BIRTH).signature == "Success"


def test_matrimony(client):
    client.answer("unified_match")
    match = client.matrimony.unified_match(BIRTH, BIRTH)
    assert (match.total_score, match.max_score, match.percentage) == (33.0, 36, 91.7)
    assert (match.verdict, match.overall_score) == ("excellent", 92)
    assert match.kootas[0]["name"] == "Varna" and match.kootas[0]["max"] == 1
    assert match.dosha_analysis["mangalDosha"]["cancelled"] is True
    assert match.dosha_analysis["nadiDosha"]["present"] is False
    assert match.recommendation
    client.answer("dosha_cancellation")
    dosha = client.matrimony.dosha_cancellation(BIRTH, BIRTH)
    assert (dosha.dosha_type, dosha.present, dosha.cancelled) == ("Mangal Dosha", True, True)
    assert len(dosha.cancellation_reasons) == 1
    assert len(dosha.raw) == 3


def test_spiritual_readings(client):
    client.answer("mantra")
    mantra = client.spiritual.mantra(BIRTH)
    assert mantra.mantra.startswith("Om ")
    assert (mantra.planet, mantra.repetitions, mantra.best_time) == ("Sun", 7000, "Sunday")
    client.answer("deity")
    deity = client.spiritual.deity(BIRTH)
    assert (deity.deity, deity.associated_planet) == ("Goddess Durga", "Venus")
    client.answer("past_life")
    past = client.spiritual.past_life(BIRTH)
    assert [(i["planet"], i["house"]) for i in past.indicators] == [("Rahu", 6), ("Ketu", 12)]
    assert past.interpretation


def test_health_and_career(client):
    client.answer("health")
    health = client.health.analysis(BIRTH)
    assert (health.vulnerable_areas[0]["area"], health.vulnerable_areas[0]["risk"]) == ("Knees & Bones", "moderate")
    client.answer("career")
    career = client.career.analysis(BIRTH)
    assert career.suitable_fields[0] == "Arts" and "Spirituality" in career.suitable_fields
    assert career.tenth_house == "Taurus"
    assert career.auspicious_periods[0]["description"]
    assert career.guidance


def test_dashas(client):
    client.answer("dashas")
    dashas = client.get_dashas(BIRTH)
    assert dashas.current_dasha == "Saturn"
    assert dashas.mahadashas[0].start_date and dashas.antardashas


def test_tarot_card_of_the_day(client):
    reply = client.answer("tarot-card-of-the-day")
    card = client.tarot.card_of_the_day()
    drawn = reply["data"]["cardOfTheDay"]
    assert card.name == drawn["card"]["name"]
    assert card.arcana == drawn["card"]["arcana"]
    assert card.orientation == ("reversed" if drawn["isReversed"] else "upright")
    assert card.meaning == drawn["meaning"]
    assert card.keywords == drawn["card"]["keywords"]


def test_tarot_draw(client):
    reply = client.answer("tarot-draw")
    reading = client.tarot.draw("three-card")
    drawn = reply["data"]["reading"]
    assert reading.spread == "three-card"
    assert [c.name for c in reading.cards] == [c["card"]["name"] for c in drawn["cards"]]
    assert [c.orientation for c in reading.cards] == [
        "reversed" if c["isReversed"] else "upright" for c in drawn["cards"]
    ]
    assert reading.cards[0].meaning == drawn["cards"][0]["interpretation"]
    assert reading.interpretation == drawn["summary"]


def test_daily_bundle(client):
    reply = client.answer("daily-bundle")
    bundle = client.daily.bundle()
    data = reply["data"]
    assert bundle.weekday == data["weekday"]
    assert bundle.tithi_forecast == data["tithiForecast"]
    assert [h["sign"] for h in bundle.horoscopes] == [h["sign"] for h in data["horoscopes"]]


def test_the_listing_help_names_the_input_sources_the_server_takes():
    taken = set(typing.get_args(typing.get_type_hints(_vastu_types.VastuAssessmentBadgeEligibility)["inputSource"]))
    said = set(re.findall(r'"([a-z]+(?:-[a-z]+)?)"', VedikaClient.vastu_listing_assessment.__doc__.split("ceiling")[0]))
    assert said == taken


def test_every_field_the_readme_prints_from_a_reading_is_in_the_reply(client):
    """A README sample that prints a field no reply has shows an empty value, after a paid call."""
    readme = (Path(__file__).parents[1] / "README.md").read_text(encoding="utf-8")
    readings = {
        "zodiac": ("zodiac_animal", lambda: client.chinese.zodiac_animal(1990)),
        "bazi": ("bazi", lambda: client.chinese.bazi(BIRTH)),
        "kua": ("kua", lambda: client.chinese.feng_shui.kua_number(1990, "male")),
        "hexagram": ("iching_cast", lambda: client.iching.cast("Should I move?")),
        "graph": ("body_graph", lambda: client.human_design.chart(BIRTH)),
        "hd_type": ("hd_type", lambda: client.human_design.type(BIRTH)),
        "dosha": ("dosha_cancellation", lambda: client.matrimony.dosha_cancellation(BIRTH, BIRTH)),
        "mantra": ("mantra", lambda: client.spiritual.mantra(BIRTH)),
        "deity": ("deity", lambda: client.spiritual.deity(BIRTH)),
        "past_life": ("past_life", lambda: client.spiritual.past_life(BIRTH)),
        "all_dasha": ("dasha_current_all", lambda: client.dasha.current_all(BIRTH)),
        "health": ("health", lambda: client.health.analysis(BIRTH)),
        "career": ("career", lambda: client.career.analysis(BIRTH)),
    }
    unsent = []
    for name, (fixture, call) in readings.items():
        client.answer(fixture)
        reading = call()
        printed = set(re.findall(rf"[{{( ]{name}\.(\w+)", "\n".join(re.findall(r"print\(.*", readme))))
        assert printed, name
        unsent += [f"{name}.{field}" for field in sorted(printed) if getattr(reading, field) in ("", None, [], {})]
    assert unsent == []
