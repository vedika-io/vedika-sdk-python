# Vedika Python SDK

Supports Python 3.11 and later (tested on 3.11 and 3.12), and requires Requests 2.33.0 or later within 2.x, and urllib3 2.7.0 or later within 2.x. Upgrade Python 3.8, 3.9 and 3.10 before installing 4.0. These dependency floors include the current credential, redirect, and decompression security fixes.

Official Python SDK for the Vedika Astrology API - structured calculations and conversational readings for application developers.

[![PyPI version](https://badge.fury.io/py/vedika-sdk.svg)](https://badge.fury.io/py/vedika-sdk)
[![Python Versions](https://img.shields.io/pypi/pyversions/vedika-sdk.svg)](https://pypi.org/project/vedika-sdk/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Capabilities

The SDK provides access to these Vedika capabilities:
- ✅ **AI-Powered Chatbot Queries** (conversational astrology questions)
- ✅ **Voice AI** (spoken answers in Indian languages and English; see `/api/v1/voice/pricing` for the current tiers and their languages)
- ✅ **Two models: Vedika Pro Ultra and Vedika Pro Ultra Max** (choose with `model`; response time depends on the request)
- ✅ **Multi-Turn Conversations** (maintain context via conversationId)
- ✅ **Traditional Vedic Coverage** (birth charts, dashas, yogas, doshas, compatibility)
- ✅ **Multi-Language Answers** (availability varies by operation and plan; see the current API reference)

Use structured calculations and conversational readings through the same authenticated API.

## 🚀 Quick Start

### Installation

```bash
pip install vedika-sdk
```

### Basic Usage

```python
from vedika import VedikaClient

# Initialize client
client = VedikaClient(api_key="vk_live_...")

birth_info = {
    "datetime": "1990-06-15T14:30:00+05:30",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "+05:30"
}

# Ask a conversational astrology question
response = client.ask_question(
    question="What are my career prospects for this year?",
    birth_details=birth_info,
    # language="hi",  # Leave it out and the answer comes in the question's own language.
    # model="pro-ultra-max",  # The stronger model. Leave it out for Vedika Pro Ultra.
)

print(response.answer)
print(f"Conversation ID: {response.conversation_id}")  # Use for multi-turn
# confidence/credits_used are legacy fields the live engine may not populate;
# response.raw has the full server payload (metadata.cost, metadata.wallet, ...)
print(f"Full metadata: {response.raw.get('metadata')}")

# Continue conversation — re-send the SAME birth_details you used originally;
# the server does not echo them back on the response.
follow_up = client.ask_question(
    question="Tell me about my marriage prospects",
    birth_details=birth_info,
    conversation_id=response.conversation_id  # Maintains context
)
```

### Output Example

```
Answer: Based on your birth chart analysis, this year shows strong career potential...
[Detailed astrological insights across the relevant chart factors]

Conversation ID: conv_8f3a21
Full metadata: {'model': 'Vedika AI', 'processing_time_ms': 18420, 'cost': {'costUsd': 0.0142, 'currency': 'USD'}, ...}
```

## 📚 Features

### 🤖 AI Chatbot Queries

```python
# Conversational astrology with documented request fields
response = client.ask_question(
    question="When should I start my new business?",
    birth_details=birth_info,
    language="hi"  # Ask in Hindi!
)
```

### 📊 Birth Chart Analysis

```python
# Generate complete birth chart
chart = client.get_birth_chart(
    datetime="1990-06-15T14:30:00+05:30",
    latitude=28.6139,
    longitude=77.2090,
    ayanamsa="lahiri"  # 16 ayanamsa systems supported
)

print(chart.planets)
print(chart.houses)
print(chart.ascendant)
```

### 🔮 Dasha Periods

```python
# Get Vimshottari Dasha periods
dashas = client.get_dashas(birth_details=birth_info)

for dasha in dashas.mahadashas:
    print(f"{dasha.planet}: {dasha.start_date} to {dasha.end_date}")
```

### 💑 Compatibility Analysis

```python
# Ashtakoota matching for marriage compatibility
birth_info_1 = {"datetime": "1990-06-15T14:30:00+05:30", "latitude": 28.6139, "longitude": 77.2090, "timezone": "+05:30"}
birth_info_2 = {"datetime": "1992-11-02T06:10:00+05:30", "latitude": 19.0760, "longitude": 72.8777, "timezone": "+05:30"}
compatibility = client.check_compatibility(
    person1_details=birth_info_1,
    person2_details=birth_info_2
)

print(f"Total score: {compatibility.total_score}/36")
print(f"Compatibility: {compatibility.compatibility_level}")
```

### 🌟 Yoga Detection

```python
# Jaimini rajayogas of a birth chart (the list is often empty)
yogas = client.detect_yogas(birth_details=birth_info)

print(f"Found {len(yogas.yogas)} yogas:")
for yoga in yogas.yogas:
    print(f"- {yoga.name}: {yoga.description}")
```

### ⚠️ Dosha Analysis

```python
# Check for Kaal Sarp, Mangal and Pitra dosha (for Sade Sati: client.get_sade_sati)
doshas = client.analyze_doshas(birth_details=birth_info)

if doshas.kaal_sarp_dosha.present:
    print("Kaal Sarp Dosha detected")
    print(f"Type: {doshas.kaal_sarp_dosha.type}")
    print(f"Remedies: {doshas.kaal_sarp_dosha.remedies}")
```

### 🎯 Muhurtha (Auspicious Timing)

```python
# Find auspicious times for important events
muhurtha = client.get_muhurtha(
    date="2025-11-01",
    location={"latitude": 28.6139, "longitude": 77.2090},
    event_type="wedding"
)

print(f"Best time: {muhurtha.best_time}")
for window in muhurtha.good_times:
    print(f"{window.start_time} to {window.end_time}: {window.reason}")
```

### 🔢 Numerology

```python
# 37 numerology calculations
numerology = client.get_numerology(
    name="John Doe",
    birth_date="1990-06-15"
)

print(f"Life Path Number: {numerology.life_path}")
print(f"Expression Number: {numerology.expression}")
print(f"Soul Urge Number: {numerology.soul_urge}")
```

### 🃏 Tarot

```python
# Card of the day
card = client.tarot.card_of_the_day()
print(f"{card.name} ({card.orientation}): {card.meaning}")

# Draw a Celtic Cross spread
reading = client.tarot.draw("celtic-cross", question="What does my career hold?")
print(reading.interpretation)

# List available spreads
spreads = client.tarot.spreads()
```

### 🐉 Chinese Astrology

```python
# Chinese zodiac animal
zodiac = client.chinese.zodiac_animal(1995)
print(f"{zodiac.animal} ({zodiac.year_element})")
print(f"Polarity: {zodiac.polarity}")

# BaZi (Four Pillars) chart
bazi = client.chinese.bazi(birth_info)
print(f"Day Master: {bazi.day_master}, day pillar {bazi.day_pillar['hanzi']}")

# Feng Shui Kua number
kua = client.chinese.feng_shui.kua_number(1990, "male")
print(f"Kua: {kua.kua_number}, Group: {kua.group}")
```

### ☯️ I Ching

```python
# Cast a hexagram with a question
hexagram = client.iching.cast("Should I change careers?")
print(f"{hexagram.english_name}: {hexagram.judgment}")

# Daily hexagram
daily = client.iching.daily()
```

### 💎 Crystals

```python
# Crystals for your zodiac sign
crystals = client.crystals.by_zodiac("aries")
for c in crystals:
    print(f"{c.name}: {', '.join(c.properties)}")

# Full catalog
catalog = client.crystals.catalog()
```

### 🔺 Human Design

```python
# Full body graph
graph = client.human_design.chart(birth_info)
print(f"Type: {graph.type}, Strategy: {graph.strategy}")
print(f"Authority: {graph.authority}, Profile: {graph.profile}")

# Quick type lookup
hd_type = client.human_design.type(birth_info)
print(f"{hd_type.type}: {hd_type.strategy}")
```

### 💍 Matrimony (Advanced Matching)

```python
# Unified match (Vedic + KP)
# person1 is scored as the man, person2 as the woman: give the groom first
person1, person2 = birth_info_1, birth_info_2   # the two birth details from Compatibility Analysis
match = client.matrimony.unified_match(person1, person2)
print(f"Score: {match.total_score}/{match.max_score} - {match.verdict}")

# Dosha cancellation check
dosha = client.matrimony.dosha_cancellation(person1, person2)
print(f"Cancelled: {dosha.cancelled}")
```

### 🙏 Spiritual Guidance

```python
# Personalized mantra
mantra = client.spiritual.mantra(birth_info)
print(f"{mantra.mantra} - chant {mantra.repetitions}x")

# Recommended deity
deity = client.spiritual.deity(birth_info)
print(f"Worship {deity.deity}: {deity.reason}")

# Past life indicators
past_life = client.spiritual.past_life(birth_info)
print(past_life.interpretation)
```

### 📅 Daily Insights

```python
# Complete daily bundle
bundle = client.daily.bundle()
print(bundle.horoscope.get("prediction"))
print(f"Tithi: {bundle.panchang['tithi']['name']}")

# Daily horoscope for a sign
horoscope = client.daily.horoscope("aries")
```

### 🪐 Extended Dasha Systems

```python
# Ashtottari Dasha (108-year cycle)
ashtottari = client.dasha.ashtottari(birth_info)

# Chara (Jaimini) Dasha
chara = client.dasha.chara(birth_info)

# All dasha systems at once
all_dasha = client.dasha.current_all(birth_info)
print(f"Vimshottari: {all_dasha.vimshottari['planet']} until {all_dasha.vimshottari['endDate']}")
```

### 🏥 Health & Career Astrology

```python
# Health analysis
health = client.health.analysis(birth_info)
print(f"Watch: {', '.join(v['area'] for v in health.vulnerable_areas)}")

# Career analysis
career = client.career.analysis(birth_info)
print(f"Best fields: {', '.join(career.suitable_fields)}")
```

### 🏠 Vastu Shastra (150 operations)

Vastu takes a building: a plot polygon, room list, and compass zone. All 150 operations use `/v2/astrology/vastu/`. Python returns the full API envelope; read its `data` field for the result.

```python
from vedika.client import VastuOperation

rooms = [
    {"name": "Kitchen", "roomType": "kitchen", "zone": "SE"},
    {"name": "Pooja", "roomType": "pooja", "zone": "NE"},
]
score = client.vastu_operation(VastuOperation.SCORE_OVERALL, {"rooms": rooms})
print(score["data"]["score"], score["data"]["scoring"]["version"])

# Retain this ID with this exact batch before sending. Reuse it after a
# lost response or client restart; use a new ID for a different batch.
batch_key = "property-import-001"
batch = client.vastu_operation(
    VastuOperation.ASSESSMENTS_BATCH,
    {"items": [{"id": "property-1", "assessment": {
        "inputSource": "plan-derived",
        "rooms": [{"roomType": "kitchen", "zone": "SE"}],
    }}]},
    idempotency_key=batch_key,
)
for item in batch["data"]["results"]:
    print(item["id"], item["status"], item["response"])

plan = client.vastu_operation(VastuOperation.PLAN_FROM_REQUIREMENTS, {
    "plot": {"width": 40, "length": 60, "facing": "east"},
    "requirements": {
        "bedrooms": 2, "toilets": 2, "floors": 1,
        "hasKitchen": True, "hasLiving": True, "hasDining": True, "hasPooja": True,
        "hasStudy": True, "hasGuest": False, "hasStore": False, "hasStaircase": False,
    },
    "includeSvg": False,
})
print(plan["data"]["rooms"])  # Geometry remains; SVG drawings are omitted.

report = client.vastu_operation(VastuOperation.PLAN_REPORT, {
    "rooms": [{"name": "Kitchen", "zone": "SE"}, {"name": "Pooja", "zone": "NE"}],
    "format": "html",
    "brand": {"reportTitle": "Property Vastu Report", "generatedFor": "Buyer"},
})
artifact = report["data"]["artifact"]
print(artifact["filename"], artifact["content"])
```

Large jobs and report questions:

```python
# Queue 1-1,000 assessments. The key is mandatory: store it with this exact
# body and reuse it after a lost response to get the original job back
# (data["replayed"] is True) instead of paying twice. Each item is charged
# after it succeeds.
submitted = client.vastu_job_submit(
    {"operation": "assessments", "items": [{"id": "p1", "input": {"inputSource": "plan-derived", "rooms": rooms}}]},
    idempotency_key="import-2026-10-01",
)
job_id = submitted["data"]["jobId"]
print(client.vastu_job_status(job_id)["data"]["counts"])
for item in client.vastu_job_result_items(job_id):  # follows nextCursor
    print(item["id"], item["status"])
client.vastu_job_cancel(job_id)  # stops the items that have not run

# Ask about a report PDF. The upload is paid; its key names this one file.
from pathlib import Path
pdf_bytes = Path("plan.pdf").read_bytes()   # your report
upload = client.upload_vastu_report(pdf_bytes, idempotency_key="plan-upload-001", filename="plan.pdf")
answer = client.ask_vastu_report(
    "What should I fix first?",
    report_ref={"type": "upload", "id": upload["uploadId"]},
)
```

`vastu_job_result_items` follows `nextCursor` even when a page has no results. If the server returns a cursor already seen during that iteration (including a cycle such as `a → b → a`), it raises `ValueError` before requesting that cursor again. Results already yielded remain available to the caller.

The named helpers (`vastu_listing_assessment`, `vastu_score`, `vastu_audit`, `vastu_room`, `vastu_placement` and the rest) take `idempotency_key=`. Pass a key you saved when a retry may come from a new call.

A batch contains 1–20 properties. Missing or blank caller keys fail before network. Each item uses the existing assessment price; there is no batch fee. Inspect every item status even when the batch succeeds. The HTML artifact opens offline and can be printed to PDF. Scores are versioned conventions; compare the same version and equivalent room coverage. Detailed audits report missing input and do not certify physical survey completeness.

### 🖐️ Palm Reading

Read a palm photo, ask follow-up questions about the stored reading, compare two readings, set a reading beside the birth chart, download a PDF report and delete the reading. A photo is read once; every other call uses the `reading_id` it returns, so the photo is never sent again. Readings are kept for 30 days.

```python
reading = client.palmistry.read("palm.jpg", hand="right")
print(reading.reading_id, reading.summary)
reading_id = reading.reading_id

# Both hands: one photo each
client.palmistry.read(
    images=[{"image": "left.jpg", "hand": "left"}, {"image": "right.jpg", "hand": "right"}],
    dominant_hand="right",
)

# Follow-up question in English ("en"), Hindi ("hi") or Hinglish ("hinglish" or "hi-Latn")
answer = client.palmistry.ask(reading.reading_id, "Meri career line kaisi hai?", language="hinglish")
print(answer.answer)

other = client.palmistry.read("partner-palm.jpg", hand="right")
client.palmistry.compatibility(reading_id, other.reading_id, name_a="Asha", name_b="Ravi")
client.palmistry.with_chart(reading_id, "1990-05-15T10:30:00", 28.6139, 77.209, "+05:30")

pdf = client.palmistry.report_pdf_bytes(reading_id, name="Asha")  # bytes
open("palm-report.pdf", "wb").write(pdf)

client.palmistry.delete_reading(reading_id)  # free
```

- **Photos**: pass bytes, a path (`str` or `pathlib.Path`), an open binary file, a `data:` URI or `{"base64": "..."}`. JPEG, PNG, WebP and GIF up to 5 MB each for palm readings (a Pro Ultra question takes up to 600 photos, 10 MB each as base64, in a 25 MB request). The SDK does the base64 encoding.
- **Timeout**: palm calls are slow, so they wait the client `timeout`, and never less than 180 seconds. Pass `timeout=` (seconds) to change it for one call.
- **Retries**: every palm call carries a retry key (made for you, or pass `idempotency_key=`), so a resend after a dropped connection or a 5xx is never charged twice.
- **Errors**: a photo that is not a palm, or too unclear, raises `ValidationError` (422, not charged) with `code` `PALM_NOT_DETECTED` or `PALM_IMAGE_UNCLEAR`; `e.retake_tips` has tips for a better photo. A bad language is a 400 `INVALID_LANG_PARAM`, an oversized request a 413 `PAYLOAD_TOO_LARGE`, an unknown, expired or foreign id a 404 `PALM_READING_NOT_FOUND` (all `VedikaAPIError` with `status_code` and `code`; the codes are in `PalmErrorCode`). A 429 is a `RateLimitError`.
- **Billing**: the charge is on each result, for example `reading.billing`. `reading.raw` holds the whole response data.
- **Test free in the sandbox**: the typed methods call the live routes and need a live key; a `vk_sandbox_` key gets `403 SANDBOX_KEY_SCOPE` from them. To try palm without a charge, send the same bodies to the sandbox routes (`/sandbox/v2/palmistry/ai-reading`, `ask`, `compatibility`, `with-chart`, `report-pdf` and `delete-reading`) with `client.request`. They return sample readings and charge nothing:

```python
import os
from vedika import VedikaClient, encode_palm_image

sandbox = VedikaClient(api_key=os.environ["VEDIKA_SANDBOX_KEY"])  # a vk_sandbox_ key
sample = sandbox.request("POST", "/sandbox/v2/palmistry/ai-reading", json={"image": encode_palm_image("palm.jpg")})
answer = sandbox.request(
    "POST",
    "/sandbox/v2/palmistry/ask",
    json={"readingId": sample["data"]["readingId"], "question": "Meri career line kaisi hai?", "language": "hinglish"},
)
```

## 🌍 Multi-Language Support

Set the response language using the codes below. Availability varies by operation and plan; confirm your route in the [API reference](https://vedika.io/api-reference).

```python
# Ask in Hindi
response = client.ask_question(
    question="मेरी कुंडली में कौन से योग हैं?",
    birth_details=birth_info,
    language="hi"
)

# Ask in Tamil
response = client.ask_question(
    question="என் ஜாதகத்தில் என்ன யோகங்கள் உள்ளன?",
    birth_details=birth_info,
    language="ta"
)
```

**Language codes:**
- 🇮🇳 South Asian: Hindi (`hi`), Bengali (`bn`), Tamil (`ta`), Telugu (`te`), Marathi (`mr`),
  Gujarati (`gu`), Kannada (`kn`), Malayalam (`ml`), Punjabi (`pa`), Odia (`od`), Assamese (`as`),
  Urdu (`ur`), Nepali (`ne`), Sinhala (`si`)
- 🌍 Other: English (`en`), Spanish (`es`), French (`fr`), German (`de`), Italian (`it`),
  Portuguese (`pt`), Russian (`ru`), Arabic (`ar`), Persian (`fa`), Chinese (`zh`),
  Japanese (`ja`), Korean (`ko`), Vietnamese (`vi`), Indonesian (`id`), Malay (`ms`)

Leave it out and the answer comes in the question's own language.

Pass one of the codes above. An unrecognised code is not rejected, and the language of the
answer is then not guaranteed, so validate the code on your side.
Voice answers cover a smaller set than text; read `/api/v1/voice/pricing` for the current
per-tier voice languages.

## 🎨 Advanced Features

### Voice AI

`ask_voice()` uploads recorded audio and returns a `VoiceResponse`. Supply the
voice tier identifier from the current API catalog. Check current availability,
languages, access and pricing before calling it.

```python
import os

with open("question.wav", "rb") as audio:
    voice = client.ask_voice(
        audio=audio,
        birth_details=birth_info,
        tier=os.environ["VEDIKA_VOICE_TIER"],
        language="hi",
    )

if voice.audio is not None:
    # The reply is WAV audio normally; the response Content-Type names the format.
    with open("answer.wav", "wb") as output:
        output.write(voice.audio)
else:
    print(voice.response_text)
```

### Live voice call links

`create_voice_call()` makes a live voice call link. Call it from your backend with your API key
and pass the returned `url` and `token` to your web or mobile app, which joins the call's room
with them; the person in the room then talks to Vedika by voice until the link expires. Every
field is optional. Making a link is free, each spoken turn is billed like a voice question, and a
key may hold 3 live links at once (a fourth is refused with 429 `VOICE_CALL_LIMIT`).

```python
link = client.create_voice_call(language="hi", ttl_seconds=600)
# link["url"], link["token"], link["room"], link["expiresAt"], link["tier"]
# The token is a credential: do not log it.
```

A link can also name a saved `agent`, a `voice`, a speech `model` and a `speed` (0.7 to 1.2). Where the
model offers them it takes `stability` (0 to 1) and `volume` (0.5 to 2). `variables` fills the
`{{name}}` places of the agent, and `show=["chart"]` lets the AI draw a birth chart in the call.
[Every field](https://vedika.io/developers/voice/call-link.html#request).

`ask_voice()` takes `persona` to pick the voice of a spoken answer.

### Past calls and saved agents

Save an agent, name it on a call link, and read the calls it answered. These requests are free.
A read-only key cannot use the calls and agents, and saving an agent needs the Business,
Enterprise or Flagship plan.

```python
agent = client.create_voice_agent(
    name="Front desk",
    identity="You are a patient family astrologer. You listen first.",
)["agent"]
link = client.create_voice_call(agent=agent["id"])

# Later, after the call has ended. Calls are kept for 30 days.
page = client.list_voice_calls(agent_id=agent["id"], limit=20)
for past in page["calls"]:
    for turn in client.get_voice_call(past["id"])["turns"]:
        print(turn["question"], "->", turn["answer"])
# page["nextCursor"]: pass it as cursor, with the same filters, until it is None.
```

Also: `delete_voice_call`, `list_voice_agents`, `get_voice_agent`, `update_voice_agent` (send
every setting; one left out goes back to its usual value), `delete_voice_agent`, `list_voices`
and `list_voice_models`. The shapes are in `vedika.voice_types`.
[Past calls](https://vedika.io/developers/voice/past-calls.html) and
[agents](https://vedika.io/developers/voice/agents.html).

A full setup from code: make an agent, give it a document, make a call link.

```python
agent = client.create_voice_agent(name="Front desk", identity="You help callers book a visit.")["agent"]
client.add_voice_agent_document(agent["id"], name="Price list", text="A puja booking costs 501 rupees.")
link = client.create_voice_call(agent=agent["id"])
```

Also for an agent: `list_voice_agent_documents`, `get_voice_agent_document`,
`update_voice_agent_document`, `delete_voice_agent_document`, `set_voice_agent_tools`,
`turn_off_voice_agent_tools`, `set_voice_agent_own_ai`, `turn_off_voice_agent_own_ai` and
`set_voice_agent_website_limits`. The signing `secret` of your system or your AI comes only with
the first save: keep it, and do not log it.

### Models

Vedika Pro Ultra answers when you leave `model` out. Vedika Pro Ultra Max is the stronger model and costs more; `get_models()` has both prices. The controls below work on both. Response time depends on the question, the answer length and `effort`.

```python
# Vedika Pro Ultra: a short answer
short_resp = client.ask_question(
    question="Quick career check?",
    birth_details=birth_info,
    detail="brief",
)

# Vedika Pro Ultra Max: the stronger model
full_resp = client.ask_question(
    question="Full career analysis?",
    birth_details=birth_info,
    model="pro-ultra-max",
    detail="detailed",
)
```

Older code keeps working. `speed` chose between levels that are retired: `"standard"`, `"fast"` and `"eco"` are still accepted and answered by Vedika Pro Ultra, at its price. Leave it out in new code.

### Answer length, depth and other controls

`ask_question`, `stream_question` and `ask_question_stream` send these
keyword-only arguments only when you set them. `ask_vastu_report` supports
`detail`, `max_tokens` and `stop` from this table.

| Argument | Value |
| --- | --- |
| `model` | `"pro-ultra"` (left out means this) or `"pro-ultra-max"`, the stronger model, which costs more. |
| `detail` | Answer length. Choose `"brief"`, `"standard"` or `"detailed"`. |
| `effort` | How deeply it thinks: `"low"`, `"medium"`, `"high"`, `"xhigh"` or `"max"`. Left out, it is `"medium"`, whatever `detail` is. |
| `thinking` | `{"type": "disabled"}` answers without thinking first; it goes with `effort` `"high"` or lower. Pro Ultra Max always thinks. |
| `max_tokens` | The most tokens the model may write, its thinking included: an integer from 1 to 128,000, sent as `maxTokens`. Left out, the written answer has 8,192 and thinking has room of its own. A whole number outside the range is clamped to it. |
| `stop` | One string, or a list of as many as you need: none empty, 8,192 bytes together. |

`speed`, `version` and `seed` belong to the retired levels. Older code that sends them still gets an answer from Vedika Pro Ultra; leave them out in new code.

```python
brief = client.ask_question(
    question="What are my career prospects this year?",
    birth_details=birth_info,
    detail="brief",     # a complete, shorter answer
    max_tokens=4096,    # limit on thinking and answer together
    stop=["END"],       # one string, or a list
)
```

The SDK passes your values through to the API, which checks them before
billing. Higher effort can increase response time and token usage. Tokens
are billed at the model's rates.

| Refusal | Code | Charged |
| --- | --- | --- |
| `seed` sent together with `speed="pro-ultra"` | 400 `CONTROL_UNSUPPORTED_FOR_TIER` | No |
| Unknown `effort` value | 400 `INVALID_EFFORT` | No |
| Unknown `model` value | 400 `INVALID_MODEL` | No |
| `thinking` off with `effort` `"xhigh"` or `"max"`, or off on Pro Ultra Max | 400 `INVALID_THINKING` | No |
| `detail` is not `brief`, `standard` or `detailed` | 400 `INVALID_DETAIL` | No |
| `stop` has an empty string, or more than 8,192 bytes together | 400 `INVALID_STOP` | No |
| A `stop` sequence matched before any answer text was written | 400 `STOP_MATCHED_BEFORE_ANSWER` (on a stream, an `error` event). Change or remove `stop`. | No |
| `version` sent together with `speed="pro-ultra"`, or a value other than `"2"` or `"2.5"` | 400 `VALIDATION_ERROR` | No |
| The model cannot serve right now | 503 `PRO_ULTRA_UNAVAILABLE`, raised as `ProUltraUnavailableError` | No |
| The whole output budget was used before any text was written | 400 `OUTPUT_BUDGET_EXHAUSTED`, raised as `OutputBudgetExhaustedError` | No |

`QuestionErrorCode` has the codes of the question routes. For `INVALID_EFFORT` and
`VALIDATION_ERROR`, compare `e.code` directly with the code string.

```python
from vedika import (
    OutputBudgetExhaustedError,
    ProUltraUnavailableError,
    QuestionErrorCode,
    VedikaAPIError,
)

try:
    answer = client.ask_question(
        question="What are my career prospects this year?",
        birth_details=birth_info,
        max_tokens=4096,
    )
    print(answer.answer)
except ProUltraUnavailableError as e:
    # 503, not charged.
    print(f"Pro Ultra is unavailable; try again in {e.retry_after or 5}s")
except OutputBudgetExhaustedError as e:
    # 400, not charged. Retry with a higher max_tokens, or detail="brief".
    print(e.message)
except VedikaAPIError as e:
    if e.code == QuestionErrorCode.CONTROL_UNSUPPORTED_FOR_TIER:
        print("Drop the setting it does not support:", e.message)
    else:
        raise
```

Both are `VedikaAPIError`s, so `except VedikaAPIError` still catches them, with
`status_code` and `code` set. `ProUltraUnavailableError` is also a `ServerError`.
Other 5xx responses still raise `VedikaAPIError` with `status_code`.

**A cut-off answer is a normal response.** When an answer reaches its output
limit, the call returns normally with `response.finish_reason` set to `"length"`
(or `"budgetExceeded"` when it was found to end mid-sentence),
`response.truncated` and `response.degraded` both `True`, and
`response.degraded_reason` set to `"budget_truncated"`. It is not charged. The
text may stop mid-sentence, so check `truncated` before showing it as final,
then ask again with a higher `max_tokens` or `detail="brief"`. Every answer, cut off
or not, carries `finish_reason` and `truncated`, whatever you sent: a finished
answer reads `"complete"` and `False`. A `stop` match reads `"stopSequence"`.

A stream reports a cut-off the same way, in the `metadata` of its `completed`
event: `finishReason`, `truncated`, `degraded: true` and
`degradedReason: "budget_truncated"`. A cut-off stream is not charged either; the
text it already delivered stays with you.

```python
answer = client.ask_question(
    question="What are my career prospects this year?",
    birth_details=birth_info,
    max_tokens=300,
)
if answer.truncated:
    print(f"Cut off ({answer.finish_reason}); not charged. Retry with a higher max_tokens.")
```

`max_tokens` covers thinking and the written answer together and goes up to
128,000, so leave room for both. Both are billed as output.
`answer.raw["metadata"]` has the `usage` and `cost` that were actually used. A question that spends all its
tokens on thinking, before any text is written, is never charged:
it is the 400 `OUTPUT_BUDGET_EXHAUSTED`.

### Search the web, and your own instructions

```python
answer = client.ask_question(
    question="What time does the Kashi Vishwanath temple open today?",
    birth_details=birth_info,
    web_search=True,
)
print(answer.answer)
if answer.web_search:
    for page in answer.web_search["sources"]:
        print(page["title"], page["url"])
    print(answer.web_search["searches"], answer.web_search["priceUsd"])
```

| Option | What it does |
| --- | --- |
| `web_search` | `True` lets the answer search the web and read pages. The model decides on each turn whether a search helps, so `searches` can be 0. Each search costs USD 0.02, at most 5 for one answer. |
| `system_prompt` | Your own instructions for the assistant (Enterprise). Leave it out to use the default saved on your key or account; send `""` to skip that default. |
| `prompt_system` | Another way to choose the chart system: `"vedic"`, `"western"`, `"kp"` or `"vastu"`. It is kept with the chat, and `system` wins over it. `"numerology"`, `"faith"` and `"general"` are accepted and change nothing. |
| `thinking_summary` | Streams only. `True` adds a short note on how the model reasoned, though not on every turn. |

### Models, prices and token counts

Both calls are free.

```python
for model in client.get_models()["models"]:
    print(model["name"], model["available"], model.get("inputUsdPerMillion"), model.get("outputUsdPerMillion"))

count = client.count_tokens("How is my career?", conversation_id=answer.conversation_id)
print(count["inputTokens"], count["savedChatMessages"])
```

`count_tokens` takes the same options as `ask_question` and counts the question
with its instructions, photos and saved conversation. The birth chart joins only
when the answer is written, so the bill shows more tokens.

### Skills and files

`container` takes skills and goes with a question as you write it. A skill needs
only its `skill_id`: `pdf`, `docx`, `xlsx` and `pptx` are ready to use.

A finished file the model made with code or a skill is listed in `answer.files`,
whatever `show` says. Each has `format` (always `"file"`), `id` and `title`, and
may have `mimeType` and `sizeBytes`. `download_file(id)` returns the bytes. A
file is stored until you delete it.

```python
import tempfile
from pathlib import Path

answer = client.ask_question(
    "Make my chart a PDF", birth_info,
    container={"skills": [{"skill_id": "pdf"}]},
)
# The answer writes each file's name, so save into a new folder and never over a file.
folder = Path(tempfile.mkdtemp(prefix="answer-files-", dir="."))
for made in answer.files:
    data = client.download_file(made["id"])
    with open(folder / Path(made["title"]).name, "xb") as out:
        out.write(data)
```

### Streaming Responses (Real-Time)

The iterator yields one string per complete Server-Sent Event (`data` payload),
not per network chunk. Multiline data is joined with newlines; an unfinished
event at connection end is discarded. Closing the iterator releases the
response. A stream is never automatically retried.

```python
# Stream responses for better UX
for chunk in client.ask_question_stream(
    question="What are my career prospects?",
    birth_details=birth_info,
):
    print(chunk, end="", flush=True)

# Events: 'started', 'step', 'progress', 'stage_completed', 'safety', 'clause', 'completed', 'billing_completed', 'data_sources' and a few more.
# All of them: https://vedika.io/developers/capabilities/streaming.html
```

#### Typed events and the final answer

`stream_question` opens the same stream and hands you named, parsed events. An
event the SDK does not know arrives as `type == "unknown"`, never as an error.
Use it in a `with` block (or call `close()`) to cancel and release the
connection.

```python
with client.stream_question("What are my career prospects?", birth_info) as stream:
    print(stream.request_id, stream.rate_limit)   # x-request-id and x-ratelimit-* of this call
    for event in stream:
        print(event.text, end="", flush=True)      # the next piece of the answer, or ""
        if event.type == "web_search":
            show_sources(event.data["sources"])    # with web_search=True
        if event.type == "ask_user":
            show_card(event.data)                  # an AskUser, see below
    print(stream.conversation_id)
```

`stream.final_answer()` reads it to the end and returns a `FinalAnswer`
(`answer`, `conversation_id`, `ask_user`, `web_search`, `thinking_summary`, `billing`, `request_id`); it raises
`VedikaAPIError` (with `code` and `request_id`) if the server sent an `error`
event. Pass `conversation_id=` to continue a conversation; both
`ask_question_stream` and `stream_question` accept it. A timeout raises
`vedika.exceptions.TimeoutError` and a dropped connection raises `NetworkError`,
for buffered calls and streams alike; both are `VedikaAPIError`s.

#### When the model asks you a question (`ask_user`)

The model may ask the person a question instead of guessing. The
`ask_user` event carries 1 to 4 questions, each with up to 4 options (a `label`,
and `recommended` on one the model suggests), or none when the person types the
answer. Show them, then send the pick as the next question on the same conversation; the
server keeps no pending state. A client that ignores the event still sees the
questions as plain lines at the end of the `completed` response.

```python
question = "Should I change jobs?"
first = client.stream_question(question, birth_info).final_answer()
if first.ask_user:
    pick = show_card_and_wait(first.ask_user)       # a label from the options, or the user's own words
    reply = client.reply_to_ask_user(pick, birth_info, conversation_id=first.conversation_id)
    print(reply.final_answer().answer)
```

#### Files with a question

Send files, such as an old reading as a PDF, and the answer uses them. A file is
a PDF or plain text (`text/plain`, `text/csv`, `text/markdown` or
`application/json`). We add no limit on the number of files or pages beyond the
25 MB request body. A PDF may have at most 600 pages and no password, and
everything sent must fit in 1,000,000 tokens. Send a larger PDF by https link: a block with
`source: {type: "url", url: ...}`. A refused file is not
charged; `ATTACHMENT_INPUT_ERROR_CODES` names the reasons.

```python
from pathlib import Path

reading = client.ask_question(
    "What did this reading say about my career, and does my chart agree?",
    birth_info,
    attachments=[{
        "data": Path("reading-2024.pdf").read_bytes(),
        "media_type": "application/pdf",
        "title": "reading-2024.pdf",
    }],
)
```

#### Charts, drawings and cards beside the answer

Name what your app can show in `show`: `chart` (a drawn birth, transit or dasha
chart), `art` (a drawn planet or sign) and `card` (the result of one
calculation). The model makes one only when you name it and it helps the answer.
Leave `show` out and the answer is words only. A finished file the model wrote with
code, such as a CSV, always comes in `files`, with its `id`. `"file"` in `show` is
accepted and changes nothing.

```python
shown = client.ask_question(
    "Show me my birth chart and explain my Moon",
    birth_info,
    show=["chart", "card"],
)
for chart in shown.charts:
    show_image(chart["dataUrl"], chart["alt"])   # an SVG data URL
for card in shown.cards:
    show_card(card["tool"], card["data"])        # the calculation's own result
```

On a stream they arrive as `chart`, `card` and `file` events before `completed`, and on
`final_answer()`. A `tool_use_delta` event shows a tool's input as it is written;
run calls only from `tool_use`.

#### Memory for each of your users

Send your own id for the end user as `memory_user_id`. With cross-chat memory on
for the key (dashboard, AI defaults), the next chat can use what was saved for that
id. You can read, correct and delete it:

```python
client.ask_question("How is my week?", birth_info, memory_user_id="user_42")

saved = client.get_memory("user_42")             # memoryUserId, text, updatedAt
client.replace_memory("user_42", "Prefers short answers in Hindi.")
client.delete_memory("user_42")                  # works with memory off too
```

#### Your own tools

Name your tools with a question: names are 1 to 128
letters, digits, `_` or `-`, and the input schema can be any schema the model API
takes. `tool_choice` says which tool the model may or must call. You can also send the model
API's own tools that your app runs, with a `type` that starts with `bash_`,
`text_editor_`, `computer_`, `browser_`, `memory_` or `wait_`, and with their own keys, which are sent as written.
The `computer_toolset_20260801` and `browser_toolset_20260801` toolsets take no `name`, and their calls carry `toolsetName`. When the answer needs a tool, the turn stops
and the call comes back; run it in your app and ask the same question again with
the result. `input` is what the model wrote: check it before you use it. A turn waits 24 hours
for its results, 7 days with an Enterprise key. A request that stops on your tools costs its
tokens and no platform fee; the request that brings the answer carries the fee. Your tool's
run is never charged.

`run_tools` does that for you. Give each tool a `run(input, call)` function: every
call goes to it, and the results go back with the same question until an answer
asks for no tool. Each round is a request of its own. There is **no limit on rounds
by default**.

```python
answer = client.run_tools(
    "Which of my saved dates suits a house move?",
    birth_info,
    tools=[{
        "name": "saved_dates",
        "description": "The dates this person saved in the app.",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}},
        "run": lambda inputs, call: {"dates": load_saved_dates()},  # text, content blocks or a dict
    }],
    max_iterations=10,
)
print(answer.answer)
```

A `run` that raises, and a call with no `run`, go back to the model as a failed
result (`isError`). `max_iterations` is the most requests to make; leave it out
for no limit. When the last one still asks for tools, the answer comes back with
`tool_calls`, and those calls are not run. `tool_choice` goes with every round, so
with `any` or `tool` you must set `max_iterations`: without it the model has to call
a tool every time, the loop does not end, and each round is paid. An `idempotency_key` is the key of the
first request; each later round has its own. A list that `run` returns is read as
content blocks, so put your own list inside a dict. Once an action of the computer
or browser toolset fails, the later actions of that toolset in the same turn are
not run.

To run the calls yourself, or on a stream:

```python
tools = [{
    "name": "saved_dates",
    "description": "The dates this person saved in the app.",
    "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}},
}]
question = "Which of my saved dates suits a house move?"
result = client.stream_question(question, birth_info, tools=tools).final_answer()
while result.tool_calls:
    results = [
        {"toolUseId": call["id"], "content": run_my_tool(call["name"], call["input"])}
        for call in result.tool_calls["toolUses"]
    ]
    result = client.stream_question(
        question, birth_info,
        tool_turn_id=result.tool_calls["toolTurnId"], tool_results=results,
    ).final_answer()
print(result.answer)
```

`ask_question` returns the same calls as `tool_calls`.

Read one conversation back with `client.get_conversation(conversation_id)`.
Every failed call carries `error.request_id` and `error.rate_limit`.

### Batch Processing

```python
# Process multiple queries efficiently
birth1 = birth2 = birth3 = birth_info   # one per person
queries = [
    {"question": "Career prospects?", "birth_details": birth1},
    {"question": "Marriage timing?", "birth_details": birth2},
    {"question": "Business success?", "birth_details": birth3}
]

results = client.batch_process(queries)
```

### Caching

Vedika caches repeated identical queries. How a cached answer is billed is on the pricing page: https://vedika.io/pricing

Every new request gets a new answer. Only a repeat of the same
request with the same `Idempotency-Key` within 6 hours returns the same answer, free.
Pass your own as `idempotency_key=` to `ask_question`, `stream_question` or `ask_question_stream`.

## 📖 Complete Documentation

- **API Reference:** https://vedika.io/docs.html
- **Tutorials:** https://vedika.io/docs.html#tutorials
- **Examples:** https://github.com/vedika-io/vedika-sdk-python/tree/main/examples (not shipped in `pip install` — see the Examples section below)
- **Changelog:** [CHANGELOG.md](CHANGELOG.md)

## Upgrading from 3.x to 4.x

- **Python 3.11 or newer** (`python_requires` is `>=3.11`). Python 3.8 to 3.10 are end-of-life.
- **`InvalidInputError`**: a mistake the SDK finds before sending (a missing photo, a bad argument) is now `InvalidInputError`, with code `INVALID_INPUT` and `status_code` of `None`. It subclasses both `VedikaAPIError` and `ValueError`, so existing `except ValueError` code keeps working.
- **Streams**: 3.3.1 fixed `ask_question_stream` dropping or splitting events across network chunks. It still yields one string per event; new code should use `stream_question` for named, typed events.
- **Typed transport errors**: a timeout is now `vedika.exceptions.TimeoutError` and a dropped connection `NetworkError` (both `VedikaAPIError`); they were a plain `VedikaAPIError` before, and a streamed read failure raised a raw `requests` error. `except VedikaAPIError` keeps catching them.
- `PalmErrorCode.INVALID_BIRTH_DETAILS` is the code the server sends; `BIRTH_DETAILS_INVALID` stays as a deprecated alias.

## 💰 Pricing

You pay per query, and the price depends on the model and the request. Current prices and plans are on the pricing page: https://vedika.io/pricing

**Free sandbox:** Test with 65 mock endpoints at [vedika.io/sandbox](https://vedika.io/sandbox) — no signup required. Production starts at $12/month.

## 🔧 Configuration

### Environment Variables

```bash
export VEDIKA_API_KEY="vk_live_..."
```

To call a local stub instead, pass `base_url=` to `VedikaClient`.

### Client Options

```python
client = VedikaClient(
    api_key="vk_live_...",
    timeout=660,  # Request timeout in seconds (the default, 11 minutes)
    max_retries=3,  # Retries for 429 rate limits and for calls that are safe to resend
    max_retry_wait=60,  # Longest pause between retries, in seconds
    cache_enabled=True,  # No effect; caching is automatic
    # language="hi",  # Default language for responses. Leave it out and the answer comes in the question's own language.
    allow_insecure_http=False  # Legacy option; cannot enable custom origins or remote HTTP
)
```

### Structured JSON Output

Pass `response_format='json'` to receive a parsed section-by-section object alongside the markdown text:

```python
response = client.ask_question(
    question="What is my marriage timing?",
    birth_details={...},
    response_format="json"
)

# Access structured sections
print(response.structured_response.title)     # "Marriage Timing"
print(response.structured_response.sections)  # List of section objects

# Each section has: heading, level (1-6), paragraphs, bullets, numbered
for section in response.structured_response.sections:
    print(f"## {section.heading}")
    for p in section.paragraphs:
        print(p)
    for b in section.bullets:
        print(f"• {b}")
    for i, n in enumerate(section.numbered, 1):
        print(f"{i}. {n}")

# Original markdown still available
print(response.answer)
```

Perfect for rendering sections independently without parsing markdown.

## 🧪 Testing

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=vedika

# Run specific test
pytest tests/test_chatbot.py::test_ask_question
```

## 📝 Examples

`examples/` is **not included in a `pip install`** (only the `vedika` package
is — `examples/` has no `__init__.py` and isn't declared as `package_data`) —
clone the repo or browse it on GitHub to run these:
https://github.com/vedika-io/vedika-sdk-python/tree/main/examples

- `basic_chatbot.py` - Simple conversational astrology bot
- `birth_chart_analysis.py` - Complete birth chart generation
- `compatibility_checker.py` - Marriage compatibility analysis
- `dosha_detector.py` - Comprehensive dosha analysis
- `streaming_example.py` - Real-time streaming responses
- `ask_user.py` - Answer the model's question and continue the conversation
- `vastu_audit.py` - Vastu mandala projection, room placement, audit and scoring
- `room_scan.py` - Upload a finished room scan and show the floor merge rule (a dry run unless you pass `--live`)
- `palmistry.py` - Read a palm photo, ask in Hinglish, save the PDF report and delete the reading

## 🤝 Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md).

### Development Setup

```bash
# Clone repository
git clone https://github.com/vedika-io/vedika-sdk-python.git
cd vedika-sdk-python

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest
```

## 🐛 Troubleshooting

### "Invalid API Key"

Make sure you're using a valid API key from https://vedika.io/dashboard.html

Keys start with:
- `vk_live_` for production
- `vk_ent_` for enterprise accounts

Keys that start with `vk_test_` are rejected. To test without a key, use the free sandbox at `https://api.vedika.io/sandbox/...`. From the SDK, create the client with `VedikaClient(sandbox=True)`: no API key is needed or sent, and `/v2/astrology/...` calls go to the matching `/sandbox/astrology/...` route on the production origin. Calls with no sandbox route (`ask_question`, streaming, voice, wallet) raise `ValueError`.

### "Insufficient Credits"

Add credits to your account: https://vedika.io/dashboard.html

A 402 is never retried. The exception carries the wallet figures from the response, in USD:

```python
from vedika import InsufficientCreditsError

try:
    client.ask_question(question="...", birth_details={...})
except InsufficientCreditsError as e:
    print(e.required, e.available, e.deficit, e.purchase_url)
```

### "Request Timeout"

A call waits 11 minutes by default, because an answer that is not streamed can take several minutes at high `effort`. If you set a shorter `timeout`, leave it off for such questions, or use `stream_question`, which shows the words as they come.

### "Rate Limit Exceeded"

The client reads the response `code`, not the `x-ratelimit-*` headers. A per-minute limit (`RATE_LIMIT_EXCEEDED`) is retried after the `retryAfter` the API gives, up to `max_retries`; a wait longer than `max_retry_wait` is raised instead of slept on. A daily allowance that is used up (`DAILY_LIMIT_EXCEEDED`) is never retried and raises `DailyLimitError`, a subclass of `RateLimitError`. So is the account's monthly spend limit (`MONTHLY_SPEND_LIMIT_REACHED`): it clears only in the new month, or when the owner raises or removes the limit under Billing, so read `e.code` to tell the two apart:

```python
from vedika import DailyLimitError, RateLimitError

try:
    client.get_usage()
except DailyLimitError as e:
    ...  # allowance used up (see e.code): upgrade your plan, raise the spend limit, or wait for the reset
except RateLimitError as e:
    print(e.code, e.retry_after)
```

### Retries and idempotency

A call is resent after a 5xx or a timeout only when that cannot charge you twice: every call carries an idempotency key that stays the same across its retries, and the API charges a key once. A 400 is never retried, whatever its code (`CONTROL_UNSUPPORTED_FOR_TIER`, `DETAIL_BUDGET_CONFLICT`, `OUTPUT_BUDGET_EXHAUSTED` and the rest), and the client never changes your settings to make a retry fit: the request was refused before billing, so change it and send it again. A 503 `PRO_ULTRA_UNAVAILABLE` is retried like any other 503: `ask_question` and `ask_vastu_report` carry a key, so they are sent again, always on Pro Ultra, waiting the API's `Retry-After`; after the last retry it is raised as `ProUltraUnavailableError`. `ask_question_stream` is never retried. The client makes that `Idempotency-Key` for each call; the Vastu scan operations are the exception, since they are identified by `scanId` or `requestId` in the body. To make a call you resend from your own code count once, keep your own key and pass it as `idempotency_key=` where a method offers it. For an operation without a named method, use the generic call:

```python
data = client.request("POST", "/v2/astrology/kundli", json={"datetime": "1990-06-15T14:30:00", "latitude": 28.6139, "longitude": 77.209, "timezone": "+05:30"})
```

## 📊 Performance

Response time depends on the operation, request complexity, answer length and the model. Measure representative requests for your application and configure an appropriate timeout.

## 🔒 Security

- ✅ API keys encrypted in transit (HTTPS)
- ✅ **Credential-routing policy:** credentials may use only `https://api.vedika.io` on its default HTTPS port, or literal loopback HTTP (`localhost`, `127.x.x.x`, `::1`) for local development. Custom HTTPS origins and remote HTTP are rejected, even with the legacy insecure-HTTP flag. Redirects are never followed (a 3xx raises an error and no second request is sent), so keys and request bodies stay on the approved origin. Browser applications must keep the real key on their server and use their own app-session transport.

## 📜 License

MIT License - see [LICENSE](LICENSE) file

## 🌐 Links

- **Website:** https://vedika.io
- **Documentation:** https://vedika.io/docs.html
- **API Reference:** https://vedika.io/api-reference.html
- **Dashboard:** https://vedika.io/dashboard.html
- **Support:** support@vedika.io
- **GitHub:** https://github.com/vedika-io

## ⭐ Support

If you find this SDK helpful, please:
- ⭐ Star this repository
- 🐛 Report issues on GitHub
- 💬 Join our community discussions
- 📧 Contact support@vedika.io for help

---

## Choosing an integration

Use the SDK when your application needs structured chart data, conversational readings, or both. Available operations, response languages and usage limits depend on your plan and the selected route.

- Start with the [API reference](https://vedika.io/api-reference) for request and response contracts.
- Use the [keyless sandbox](https://vedika.io/sandbox) for fixed mock examples.
- Review [pricing](https://vedika.io/pricing) before sending authenticated production requests.

---

**Built with ❤️ by Vedika Intelligence**

**Astrology APIs with structured calculations and conversational readings.**

Get started: https://vedika.io
