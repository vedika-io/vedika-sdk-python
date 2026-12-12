# Vedika Python SDK Examples

This directory contains example scripts demonstrating how to use the Vedika Python SDK.

## Setup

1. Install the SDK:
```bash
pip install vedika-sdk
```

2. Set your API key:
```bash
export VEDIKA_API_KEY="vk_live_..."
```

Or create a `.env` file:
```
VEDIKA_API_KEY=vk_live_...
```

## Examples

### Basic Examples

- **`basic_chatbot.py`** - Simple AI astrology chatbot
  - Ask conversational astrology questions
  - Get AI-powered insights
  - Best for: Getting started

- **`birth_chart_analysis.py`** - Complete birth chart generation
  - Generate full Kundali/Horoscope
  - Get planetary positions
  - Best for: Traditional astrology calculations

- **`compatibility_checker.py`** - Marriage compatibility analysis
  - Ashtakoota matching
  - 36-point compatibility scoring
  - Best for: Relationship analysis

### Advanced Examples

- **`dosha_detector.py`** - Comprehensive dosha analysis
  - Kaal Sarp Dosha
  - Mangal Dosha
  - Sade Sati
  - Best for: Identifying astrological doshas

- **`streaming_example.py`** - Real-time streaming responses
- **`ask_user.py`** - Agent mode: answer the model's question and continue the conversation
  - Stream AI responses as they're generated
  - Better user experience
  - Best for: Interactive applications

### Vastu Examples

- **`vastu_audit.py`** - Vastu compliance audit (148 operations)
  - Mandala projection, entrance classification, room placement, scoring
  - Vastu takes a BUILDING (plot polygon, rooms, compass zone), never a birth chart
  - Best for: Architectural / construction Vastu review
- **`room_scan.py`** - Upload a finished room scan and show the floor merge rule (a dry run unless you pass `--live`)
  - Room-capture upload and two-floor merge; the dry run sends nothing
  - Best for: Mobile and AR scan integrations

### Palm Reading

- **`palmistry.py`** - Read a palm photo, ask in Hinglish, save the PDF report and delete the reading
  - Takes the path of a photo; every paid call is charged once
  - Set `VEDIKA_SANDBOX_KEY` instead of `VEDIKA_API_KEY` to run it free against the sandbox
  - Best for: Apps that read palms and keep a follow-up conversation

## Running Examples

```bash
# Basic chatbot
python examples/basic_chatbot.py

# Birth chart analysis
python examples/birth_chart_analysis.py

# Vastu compliance audit
python examples/vastu_audit.py
```

## Get Your API Key

Create an account at https://vedika.io/dashboard.html to get your API key.

## Need Help?

- Documentation: https://vedika.io/docs.html
- Support: support@vedika.io
- GitHub Issues: https://github.com/vedika-io/vedika-sdk-python/issues
