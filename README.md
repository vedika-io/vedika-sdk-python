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
- ✅ **Fast, Standard, Eco & Pro Ultra Delivery Tiers** (availability varies by route and plan; response time depends on the request and selected tier)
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

# Ask a conversational astrology question
response = client.ask_question(
    question="What are my career prospects for this year?",
    birth_details={
        "datetime": "1990-06-15T14:30:00+05:30",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "timezone": "+05:30"
    },
    # language="hi",  # Leave it out and the answer comes in the question's own language.
    speed="standard"  # 'fast', 'standard' (default), 'eco' or 'pro-ultra'; availability varies by route and plan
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
    ayanamsa="lahiri"  # 8 ayanamsa systems supported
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
print(f"Compatible: {', '.join(zodiac.compatible)}")

# BaZi (Four Pillars) chart
bazi = client.chinese.bazi(birth_info)
print(f"Day Master: {bazi.day_master} ({bazi.day_master_strength})")

# Feng Shui Kua number
kua = client.chinese.feng_shui.kua_number(1990, "male")
print(f"Kua: {kua.kua_number}, Group: {kua.group}")
```

### ☯️ I Ching

```python
# Cast a hexagram with a question
hexagram = client.iching.cast("Should I change careers?")
print(f"{hexagram.english_name}: {hexagram.interpretation}")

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
print(f"{hd_type.type}: {hd_type.description}")
```

### 💍 Matrimony (Advanced Matching)

```python
# Unified match (Vedic + KP)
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
print(f"{mantra.transliteration} - chant {mantra.repetitions}x")

# Recommended deity
deity = client.spiritual.deity(birth_info)
print(f"Worship {deity.deity} on {deity.auspicious_day}")

# Past life indicators
past_life = client.spiritual.past_life(birth_info)
print(past_life.interpretation)
```

### 📅 Daily Insights

```python
# Complete daily bundle
bundle = client.daily.bundle()
print(bundle.horoscope.get("prediction"))
print(f"Tithi: {bundle.panchang.get('tithi')}")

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
print(f"Recommended system: {all_dasha.recommended}")
```

### 🏥 Health & Career Astrology

```python
# Health analysis
health = client.health.analysis(birth_info)
print(f"Ayurvedic dosha: {health.ayurvedic_dosha}")

# Career analysis
career = client.career.analysis(birth_info)
print(f"Best fields: {', '.join(career.suitable_fields)}")
```

### 🏠 Vastu Shastra (148 operations)

Vastu takes a building: a plot polygon, room list, and compass zone. All 148 operations use `/v2/astrology/vastu/`. Python returns the full API envelope; read its `data` field for the result.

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

# Both hands: one photo each
client.palmistry.read(
    images=[{"image": "left.jpg", "hand": "left"}, {"image": "right.jpg", "hand": "right"}],
    dominant_hand="right",
)

# Follow-up question in English ("en"), Hindi ("hi") or Hinglish ("hinglish" or "hi-Latn")
answer = client.palmistry.ask(reading.reading_id, "Meri career line kaisi hai?", language="hinglish")
print(answer.answer)

client.palmistry.compatibility(reading_id_a, reading_id_b, name_a="Asha", name_b="Ravi")
client.palmistry.with_chart(reading_id, "1990-05-15T10:30:00", 28.6139, 77.209, "+05:30")

pdf = client.palmistry.report_pdf_bytes(reading_id, name="Asha")  # bytes
open("palm-report.pdf", "wb").write(pdf)

client.palmistry.delete_reading(reading_id)  # free
```

- **Photos**: pass bytes, a path (`str` or `pathlib.Path`), an open binary file, a `data:` URI or `{"base64": "..."}`. JPEG, PNG, WebP and GIF up to 5 MB each for palm readings (a Pro Ultra question takes up to 600 photos, 10 MB each as base64, in a 25 MB request). The SDK does the base64 encoding.
- **Timeout**: palm calls are slow, so they wait up to 180 seconds by default (or the client `timeout`, if that is longer). Pass `timeout=` (seconds) to change it for one call.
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

Set the response language using the codes below. Availability varies by operation, delivery tier and plan; confirm your route in the [API reference](https://vedika.io/api-reference).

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

A link can also name a saved `agent`, a `voice`, a speech `model` and a `speed` (0.7 to 1.2).

`ask_voice()` takes `persona` to pick the voice of a spoken answer.

### Speed Modes

Choose a supported tier for your operation and plan. Response time depends on the route, request complexity, answer length and selected tier; tier names do not guarantee a fixed duration.

```python
# Select the fast tier when supported by your route and plan
fast_resp = client.ask_question(
    question="Quick career check?",
    birth_details=birth_info,
    speed="fast"  # Optimized for latency
)

# Standard is the default tier; language and answer controls depend on the route
full_resp = client.ask_question(
    question="Full career analysis?",
    birth_details=birth_info,
    speed="standard"  # Comprehensive response
)
```

### Pro Ultra and answer-length controls

`ask_question`, `stream_question` and `ask_question_stream` send these
keyword-only arguments only when you set them. `ask_vastu_report` supports
all the controls in this table except `effort`.

| Argument | Value |
| --- | --- |
| `speed` | `"standard"` (default), `"fast"`, `"eco"` or `"pro-ultra"` |
| `version` | Standard only. The legacy labels `"2.5"` and `"2"` both use the same unified engine as an unversioned Standard request. |
| `detail` | Answer length. Choose `"brief"`, `"standard"` or `"detailed"`. Without an explicit `effort`, Pro Ultra also uses `detail` to choose reasoning depth. |
| `effort` | Reasoning depth for questions on Pro Ultra and Standard on the unified engine, including Standard with `version="2.5"`. Choose `"low"`, `"medium"`, `"high"` or `"max"`. Omit it to keep the tier's rule. |
| `max_tokens` | Integer output-token limit, 1 to 4000 (1 to 8192 on `"eco"`, 1 to 128,000 on `"pro-ultra"`), sent as `maxTokens`. Default 2500 (2000 on `"fast"`, 8192 on `"eco"` and `"pro-ultra"`) when you set neither `max_tokens` nor `detail`. A whole number outside the range is clamped to it. |
| `stop` | One string, or 1 to 4 strings of 1 to 64 characters each. All tiers accept it, including Standard with either version label. |
| `seed` | Integer sampling hint for `"fast"` and `"eco"`. Identical output is not guaranteed. Standard accepts and ignores it with or without a version. Pro Ultra refuses it. |

```python
brief = client.ask_question(
    question="What are my career prospects this year?",
    birth_details=birth_info,
    speed="pro-ultra",
    detail="brief",     # a complete, shorter answer
    max_tokens=600,     # output-token limit for this answer
    stop=["END"],       # one string, or up to 4
)

# Standard accepts the retired version label and ignores the seed
legacy = client.ask_question(
    question="Full career analysis?",
    birth_details=birth_info,
    speed="standard",
    version="2",
    seed=42,
)
```

The SDK passes your values through to the API, which checks them before
billing. Higher effort can increase response time and token usage. Tokens
are billed at the tier's rates.

| Refusal | Code | Charged |
| --- | --- | --- |
| `seed` on Pro Ultra or `effort` on Fast or Eco | 400 `CONTROL_UNSUPPORTED_FOR_TIER` | No |
| Unknown `effort` value | 400 `INVALID_EFFORT` | No |
| Explicit `version="2.5"` when the unified engine is unavailable | 503 `VERSION_UNAVAILABLE` | No |
| `detail` is not `brief`, `standard` or `detailed` | 400 `INVALID_DETAIL` | No |
| `stop` is not 1 to 4 strings of 1 to 64 characters | 400 `INVALID_STOP` | No |
| A `stop` sequence matched before any answer text was written | 400 `STOP_MATCHED_BEFORE_ANSWER` (on a stream, an `error` event). Change or remove `stop`. | No |
| `detail="detailed"` with a `max_tokens` below 384 (not on `"eco"`) | 400 `DETAIL_BUDGET_CONFLICT` | No |
| `version` with a speed other than standard, or a value other than `"2"` or `"2.5"` | 400 `VALIDATION_ERROR` | No |
| Pro Ultra cannot serve right now | 503 `PRO_ULTRA_UNAVAILABLE`, raised as `ProUltraUnavailableError` | No |
| Pro Ultra used its whole output budget before writing any text, and the request had no birth chart | 400 `OUTPUT_BUDGET_EXHAUSTED`, raised as `OutputBudgetExhaustedError` | No |

`QuestionErrorCode` includes `CONTROL_UNSUPPORTED_FOR_TIER`, `VERSION_UNAVAILABLE`
and `ECO_UNAVAILABLE`. For `INVALID_EFFORT` and `VALIDATION_ERROR`, compare
`e.code` directly with the code string.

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
        speed="pro-ultra",
        max_tokens=600,
    )
    print(answer.answer)
except ProUltraUnavailableError as e:
    # 503, not charged, and no other tier answered in its place.
    print(f"Pro Ultra is unavailable; try again in {e.retry_after or 5}s")
except OutputBudgetExhaustedError as e:
    # 400, not charged. Retry with a higher max_tokens, or detail="brief".
    print(e.message)
except VedikaAPIError as e:
    if e.code == QuestionErrorCode.CONTROL_UNSUPPORTED_FOR_TIER:
        print("Drop the control the tier does not support:", e.message)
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
answer reads `"complete"` and `False`. On Vedika Pro Ultra a `stop` match reads
`"stopSequence"`; on the other speeds it reads `"complete"`.

A stream reports a cut-off the same way, in the `metadata` of its `completed`
event: `finishReason`, `truncated`, `degraded: true` and
`degradedReason: "budget_truncated"`. A cut-off stream is not charged either; the
text it already delivered stays with you.

```python
answer = client.ask_question(
    question="What are my career prospects this year?",
    birth_details=birth_info,
    speed="pro-ultra",
    max_tokens=300,
)
if answer.truncated:
    print(f"Cut off ({answer.finish_reason}); not charged. Retry with a higher max_tokens.")
```

On Pro Ultra, `max_tokens` covers the written answer and goes up to 128,000. Thinking
is extra and billed as output; the two together never pass 128,000.
`answer.raw["metadata"]` has the `usage` and `cost` that were actually used. A question that spends all its
tokens on thinking, before any text is written, is never charged:
with a birth chart you get the response above (`budget_truncated`, with a
chart-only answer), without one the 400 `OUTPUT_BUDGET_EXHAUSTED`.

### Search the web, and your own instructions

```python
answer = client.ask_question(
    question="What time does the Kashi Vishwanath temple open today?",
    birth_details=birth_info,
    speed="pro-ultra",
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
| `web_search` | `True` lets the answer search the web and read pages. The model decides on each turn whether a search helps, so `searches` can be 0. Each search costs USD 0.02, at most 5 for one answer. Works on Pro Ultra; the other speeds ignore it. |
| `system_prompt` | Your own instructions for the assistant (Enterprise). Leave it out to use the default saved on your key or account; send `""` to skip that default. |
| `prompt_system` | The answer style: `"vedic"`, `"kp"`, `"western"`, `"vastu"`, `"numerology"`, `"faith"` or `"general"`. Without it the style is picked from the question. On Pro Ultra `"vedic"`, `"western"`, `"kp"` and `"vastu"` also pick the chart system when `system` is not set, and it is kept with the chat. |
| `thinking_summary` | Streams only. `True` adds a short note on how the model reasoned. Standard and Pro Ultra give one, though not on every turn. |

### Models, prices and token counts

Both calls are free.

```python
for model in client.get_models()["models"]:
    print(model["name"], model["available"], model.get("inputUsdPerMillion"), model.get("outputUsdPerMillion"))

count = client.count_tokens("How is my career?", speed="pro-ultra", conversation_id=conversation_id)
print(count["inputTokens"], count["savedChatMessages"])
```

`count_tokens` takes the same options as `ask_question` and counts the question
with its instructions, photos and saved conversation. The birth chart joins only
when the answer is written, so the bill shows more tokens. Standard and Pro Ultra
can be counted.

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
    speed="standard"  # "fast", "eco" and "pro-ultra" work on streaming too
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
        if event.type == "safety":
            show_support(event.data["metadata"]["safety"].get("supportCard"))  # show it as it is, and keep it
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

On Pro Ultra the model may ask the person a question instead of guessing. The
`ask_user` event carries 1 to 4 questions, each with 2 to 4 options (`label` up
to 40 characters, optional `description`, `recommended` and `preview`). Show
them, then send the pick as the next question on the same conversation; the
server keeps no pending state. A client that ignores the event still sees the
questions as plain lines at the end of the `completed` response.

```python
first = client.stream_question(question, birth_info).final_answer()
if first.ask_user:
    pick = show_card_and_wait(first.ask_user)       # a label from the options, or the user's own words
    reply = client.reply_to_ask_user(pick, birth_info, conversation_id=first.conversation_id)
    print(reply.final_answer().answer)
```

#### Files with a question

Send files, such as an old reading as a PDF, and the answer uses them. A file is
a PDF or plain text (`text/plain`, `text/csv`, `text/markdown` or
`application/json`). There is no limit on the number of files or pages beyond the
25 MB request body, and all of it must fit in what one question holds (1,000,000
tokens). Send a larger PDF by https link: a block with
`source: {type: "url", url: ...}`. Needs speed `pro-ultra`. A refused file is not
charged; `ATTACHMENT_INPUT_ERROR_CODES` names the reasons.

```python
reading = client.ask_question(
    "What did this reading say about my career, and does my chart agree?",
    birth_info,
    speed="pro-ultra",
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
With `file` it makes a sheet or document when the person asks for one. You get its
content in `files`, and your app builds the .xlsx or .docx.
Leave `show` out and the answer is words only. Needs `speed="pro-ultra"`.

```python
shown = client.ask_question(
    "Show me my birth chart and explain my Moon",
    birth_info,
    speed="pro-ultra",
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
client.ask_question(question, birth_info, speed="pro-ultra", memory_user_id="user_42")

saved = client.get_memory("user_42")             # memoryUserId, text, updatedAt
client.replace_memory("user_42", "Prefers short answers in Hindi.")
client.delete_memory("user_42")                  # works with memory off too
```

#### Your own tools

Tools need speed `pro-ultra`. Name your tools with a question: names are 1 to 128
letters, digits, `_` or `-`, and the input schema can be any schema the model API
takes. `tool_choice` says which tool the model may or must call. You can also send the model
API's own tools that your app runs, with a `type` that starts with `bash_`,
`text_editor_`, `computer_`, `browser_`, `memory_` or `wait_`, and with their own keys, which are sent as written.
The `computer_toolset_20260801` and `browser_toolset_20260801` toolsets take no `name`, and their calls carry `toolsetName`. When the answer needs a tool, the turn stops
and the call comes back; run it in your app and ask the same question again with
the result. `input` is what the model wrote: check it before you use it. A turn waits one hour for
its results. Each request is charged for its own answer work only; your tool's
run is never charged.

```python
tools = [{
    "name": "saved_dates",
    "description": "The dates this person saved in the app.",
    "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}},
}]
question = "Which of my saved dates suits a house move?"
result = client.stream_question(question, birth_info, speed="pro-ultra", tools=tools).final_answer()
while result.tool_calls:
    results = [
        {"toolUseId": call["id"], "content": run_my_tool(call["name"], call["input"])}
        for call in result.tool_calls["toolUses"]
    ]
    result = client.stream_question(
        question, birth_info, speed="pro-ultra",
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
queries = [
    {"question": "Career prospects?", "birth_details": birth1},
    {"question": "Marriage timing?", "birth_details": birth2},
    {"question": "Business success?", "birth_details": birth3}
]

results = client.batch_process(queries)
```

### Caching

Vedika caches repeated identical queries. How a cached answer is billed is on the pricing page: https://vedika.io/pricing

On Pro Ultra every new request gets a new answer. Only a repeat of the same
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
export VEDIKA_API_URL="https://api.vedika.io"  # Optional
```

### Client Options

```python
client = VedikaClient(
    api_key="vk_live_...",
    timeout=120,  # Request timeout in seconds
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

For complex queries, increase timeout:

```python
client = VedikaClient(api_key="...", timeout=180)  # 3 minutes
```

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

Response time depends on the operation, request complexity, answer length and selected tier. Measure representative requests for your application and configure an appropriate timeout.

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

### User safety context

JSON responses and SSE `completed` events may include optional `metadata.safety`:

```json
{"category":"user_crisis","source":"prior_user","imminent":false,"supportCard":"Full localized support copy"}
```

This marker describes actual current or earlier owned **user** crisis context. Model-output refusal, generic filtering, and classifier outage alone do not create it. `source` is `current_user` or `prior_user`; `imminent` is a boolean. Existing consumers may ignore this optional field.

For a new ordinary question after earlier user distress, the normal answer and receipt are preserved. On a complete answer, `supportCard` contains the existing full localized support copy; show it as a separate nonblocking card alongside the answer. Do not append it to the answer, replace the answer, or infer a charge from this metadata. Current crisis and neutral follow-ups return the full free card in the primary response, with no `supportCard` duplication. Vedika Pro Ultra (`speed: "pro-ultra"`) sends no such card and no `metadata.safety`: the model answers the message itself.

JavaScript reads `response.metadata?.safety`; Python reads `response.safety` (also retained under `response.raw["metadata"]["safety"]`). SSE callers read the same object from the raw `completed` payload. A crisis card returned during conversation-store failure carries `metadata.degradedReason="conversation_memory_unavailable"`; the API does not claim the crisis counter was saved. A neutral request whose conversation authority cannot be read fails with `CONVERSATION_STORE_UNAVAILABLE` and no answer charge.
