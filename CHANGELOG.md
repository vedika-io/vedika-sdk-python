# Changelog

## [4.5.0] - 2027-01-02

### Added

- An agent that says everything to the end, for a noisy place or a loudspeaker (`finish_answers`).
- Past calls: list them with their filters, read one with its words and delete one (`list_voice_calls`, `get_voice_call`, `delete_voice_call`).
- Saved voice agents: list, read, create, change and delete them (`list_voice_agents`, `get_voice_agent`, `create_voice_agent`, `update_voice_agent`, `delete_voice_agent`).
- The voices and speech models a call can speak with (`list_voices`, `list_voice_models`).
- Set a voice agent up from code: its documents (`add_voice_agent_document` and the calls beside it), your own system (`set_voice_agent_tools`) and your own AI (`set_voice_agent_own_ai`).
- The longest call of an agent (`max_call_seconds`) and the limits of its website button (`set_voice_agent_website_limits`).
- `VastuOperation.PLOT_AYADI`: for a length and a width, the old sums a builder asks for (gain, loss, star, sign, weekday and lunar day), what each says, and the nearest sizes that hold every rule it can judge.
- What the charge of a past call is made of: the answers, hearing the caller and the voice (`chargedParts`).

### Changed

- A call waits up to 11 minutes for its answer by default (it was 2), because an answer that is not streamed can take several minutes at high `effort`. Set `timeout` to wait less.
- Saving a new voice agent or document carries no retry key and is not sent again after a timeout or a server error.
- The client, the Vastu shapes and the reply models are kept in smaller files, one per subject. Every import you use today keeps working.

### Deprecated

- `include_daily_context` on a voice question. The server reads the field and nothing uses it: the AI agent that answers looks up today's panchang itself when a question needs it. It is still accepted and sent.

### Fixed

- The README's samples for Chinese astrology, I Ching, Human Design, mantras, deities, dashas and health print fields the replies have. They printed empty values.
- `SECURITY.md` says what the API stores, and that the SDK uses the proxy named in the environment.

## [4.4.0] - 2026-12-30

### Security

- A `~/.netrc` login for the API's host no longer takes the place of your API key.
- Needs urllib3 2.8.0 or newer.
- The file-saving sample writes into a new folder and never over a file already there.
- `tarot.card_of_the_day()` and `tarot.draw()` fill the card and reading fields from the reply the API sends; they were left empty.
- `daily.bundle()` fills `horoscopes`, `tithi_forecast` and `weekday`.
- The help for `vastu_listing_assessment` names the input sources the API takes.

### Added

- `create_voice_call()` takes `show`, so the AI can draw a chart or a card in a live call, `variables` for the `{{name}}` places of a saved agent, and `stability` and `volume` for the models that offer them.
- `stop` takes a list of as many strings as you need, 8,192 bytes together; it was four of 64 characters. The texts say that a question whose whole output budget goes before any text is always a 400 `OUTPUT_BUDGET_EXHAUSTED`.
- A question takes `container` (skills), sent as you write it, and `download_file(id)` returns the bytes of a file an answer made.
- The 26 Vastu calls that judge a home take `plan`: the home as an earlier call returned it, in place of its rooms and outline. `vastu_job_submit()` sends each flat type of a building once, as `plans`, and each flat says how it stands.
- A room of a plan takes `fittings`: which way the bed, the cook, the toilet seat, the person at prayer and the desk face. The answer says in `fittings` what to keep and what to turn.
- `ask_vastu_report()` takes the home itself: `plan`, as a Vastu call returned it, or `property_id`, a home you saved. It is checked before the answer, so your app makes no call of its own first.
- Vastu answers that name a fault carry `remedySteps`: what to do today, how to arrange the room, what custom adds, what an owner and a tenant can do, and when to leave it as it is. The same fault gets the same steps from every call.
- `run_tools()` asks a question and runs your own tools for it: give each tool a `run(input, call)` function, and the results go back until an answer asks for no tool. `max_iterations` limits the requests; there is no limit by default, so set it when `tool_choice` is `any` or `tool`. A request that stops on your tools costs its tokens and no platform fee; the request that brings the answer carries the fee.
- `model="pro-ultra-max"` on a Pro Ultra question has the stronger of the two models answer it.
- `thinking={"type": "disabled"}` on a Pro Ultra question answers without thinking first, and `effort` also takes `"xhigh"`.
- `web_search["results"]` on an answer: every page the searches returned, also when the answer cites none.
- `finish_reason` can be `"cancelled"`: you stopped the run of the answer, which is then the part already written.

### Changed

- `max_tokens` covers thinking and the written answer together, as the API now counts it. It used to cover the answer alone. A small limit can end before any text is written: leave room for both, or send `thinking` as disabled.
- A finished file the model made with code or a skill comes in `files` as `{"format": "file", "id", "title", "mimeType", "sizeBytes"}`, whatever `show` says, and is stored until you delete it. `show=["file"]` is accepted and changes nothing: the API no longer sends Excel or Word content for your app to build.
- `detail="detailed"` now goes with any `max_tokens`. The API no longer sends `DETAIL_BUDGET_CONFLICT`; the constant stays so that older code still runs.
- The guide and the help text name the two models, Vedika Pro Ultra and Vedika Pro Ultra Max, chosen with `model`. `speed`, `version` and `seed` belong to retired levels: older code keeps working, and Vedika Pro Ultra answers it, at its price.

### Fixed

- `vastu("rules/versions", ...)` and `vastu_operation(VastuOperation.RULES_VERSIONS)` send GET. They sent POST, which the API refuses.
- The text of `get_numerology_v2()` no longer offers `system="chaldean"`, which the API refuses. Ask for the type `"chaldean/name"` or `"chaldean/life-path"`.
- The tests of this repository run for its default branch, on the Python versions the package supports (3.11 to 3.13). Reported and first fixed by @kaulastudies.

## [4.3.1] - 2026-12-28

### Fixed

- `get_birth_chart()` and `BirthDetails` without a `timezone` have the birth time read in the zone of the birth place. It was sent as UTC, so the chart was for another moment.

## [4.3.0] - 2026-12-25

### Changed

- A request now waits 120 seconds by default, not 60. A long Pro Ultra answer that is not streamed may take up to 110 seconds.

### Fixed

- The reading methods gave back zeros and empty fields although the reply was complete and paid for. They now read the reply the API sends: `get_birth_chart()`, `check_compatibility()`, `detect_yogas()`, `analyze_doshas()`, `get_muhurtha()`, `get_numerology()`, and the readings under `chinese`, `iching`, `crystals`, `human_design`, `matrimony`, `spiritual`, `health` and `career`.
- `get_birth_chart()` uses the `ayanamsa` you ask for. Every chart was drawn with `lahiri`.
- `crystals.by_zodiac()`, `crystals.catalog()`, `spiritual.mantra()` and `matrimony.dosha_cancellation()` no longer fail or come back empty.
- `raw` holds the whole reply on `BirthChart` and `CompatibilityResponse` too.
- `sade_sati.present` is `None` on `analyze_doshas()`, which does not check it. It used to be `False`. Use `get_sade_sati()`.
- `detect_yogas()` finds the Jaimini rajayogas of a chart. The text said "300+ yogas".
- `final_answer()` raises when a stream ends with `billing_error`: the answer could not be paid for, so it is taken back. It used to come back as a cut stream.
- A question no longer carries `language="en"` when you never chose a language, so a Hindi, Hinglish or Tamil question was answered in English. `language` is now sent only when you set it on the client or on the call. Leave it out and the answer comes in the question's own language.

### Added

- `ask_question()`, `stream_question()` and `ask_question_stream()` take `idempotency_key=`, your own retry key.
- `ask_question_stream()` takes `tools`, `tool_turn_id`, `tool_results` and `tool_choice`, as the other two calls do.
- The computer and browser toolsets go in `tools` with no `name`, and each of their calls carries `toolsetName`.
- `show` on a question also takes `file`. The files come back as `files` on the answer and on `final_answer()`.
- `show` also takes `questions`: up to three next questions for the person to tap, in the answer's language, in the reply as `followUps`.
- A stream names two more events: `file` (the content of a file your app builds) and `tool_use_delta` (a tool's input as it is written).
- `QuestionErrorCode.INVALID_TOOLS` and `QuestionErrorCode.INVALID_TOOL_RESULTS`.
- `attachments` on a question: up to 5 files for a Pro Ultra answer to read, such as an old reading as a PDF. Pass each as `{"data": ..., "media_type": ..., "title": ...}`. `encode_question_file()` and `ATTACHMENT_INPUT_ERROR_CODES` are exported.
- `show` on a question names what your app can show beside a Pro Ultra answer: `chart`, `art` and `card`. The cards come back as `cards` on the answer and on `final_answer()`.
- `memory_user_id` on a question, and `get_memory()`, `replace_memory()` and `delete_memory()` for what is saved for one of your end users.
- `ask_user` and `answer_limited` on the answer of `ask_question()`, and `answer_limited` on `final_answer()`.
- `QuestionErrorCode.ANSWER_DECLINED` and `QuestionErrorCode.INVALID_SHOW`.
- `vastu_plan_instant_report()` reads a floor plan and makes the Vastu report from it in one call (`POST /v2/vastu/plan/instant-report`). It needs an idempotency key you keep, and `report` is empty with the reason beside it when the plan needs a person first.
- `depth="deep"` on a palm reading (`palmistry.read()`) reads the palm more closely, at its own price. With it, `question` is what the person wants to know, and the reading answers it in `answer`, with `based_on`. Add `birth_details` and the answer uses the person's birth chart too; the reading then carries `chart` and `timing`.

### API

- Your own tools (`tools`, `tool_turn_id`, `tool_results`) work on every Pro Ultra question. They were a preview for some keys. A chart is drawn only when the question names it in `show`.
- A palm follow-up question (`palmistry.ask()`) on illness, death or danger is now answered. `status` is `answered`, `not_shown` or `safety`; `declined` is no longer sent.

## [4.2.0] - 2026-12-22

### Added
- `StreamEvent.text`: what to print for an event. Printing it for every event of `stream_question()` prints the whole answer, also when a short answer comes in one piece with no `clause` event.
- `web_search=True` on a question lets a Pro Ultra answer search the web. The pages it used and the price come back as `web_search` on the answer, as a `web_search` event on a stream, and as `web_search` on `final_answer()`.
- `system_prompt` (your own instructions, Enterprise), `prompt_system` (the answer style) and `response_format="json_schema"` with `response_schema` on a question.
- `thinking_summary=True` on a streamed question: a short note on how the model reasoned, as a `thinking_summary` event and on `final_answer()`.
- `get_models()` lists the models with their prices, limits and settings, and `count_tokens()` counts the tokens of a question without asking it. Both are free.
- `ask_question_stream()` and `stream_question()` take every option of `ask_question()`: `system`, `partner_birth_details`, `include_remedies`, `category` and `response_format` were missing.

### Changed
- `stream_question()` now names every event the API documents: `step`, `stage_started`, `safety`, `thinking_progress`, `thinking_summary`, `card`, `answer_limited` and `web_search` used to arrive as `unknown`. If you read one of them through `event.event`, read `event.type` instead.

### Fixed
- The text so far (`partial_answer`) of a stream that broke had no space between its sentences.

## [4.1.1] - 2026-12-19

### API
- The answer stream now sends `step` events (`tool`, `count`, `status`) on ordinary turns, and the final `data_sources` event lists `sources`. `stream_question()` reports `step` as `unknown` for now.

### Fixed
- The README printed a typed price table that was higher than what is charged. It now links to https://vedika.io/pricing.

### Security
- Security update.

## [4.1.0] - 2026-12-16

### Added
- `effort` on a question (`ask_question`, `ask_question_stream`, `stream_question`) sets reasoning depth to `"low"`, `"medium"`, `"high"` or `"max"`. Pro Ultra and Standard on the unified engine accept it, including Standard with `version="2.5"`. Omit it to keep the tier's rule. `fast` and `eco` return 400 `CONTROL_UNSUPPORTED_FOR_TIER` for a valid setting. Unknown values return 400 `INVALID_EFFORT`.
- Agent mode preview (Vedika switches it on per API key): `tools`, `tool_turn_id` and `tool_results` on `ask_question` and `stream_question` let the model call your own tools. The `tool_use` and `chart` stream events are known events, and `FinalAnswer` and `QuestionResponse` carry `tool_calls` and `charts`. On any other key the API ignores the fields.

### Changed
- `ask_voice()` no longer sends a default `tier`: leave it out and no tier field is sent. Pass `tier="vedika-voice-turbo"` or `tier="vedika-voice-expressive"` to choose one.

## [4.0.0] - 2026-11-10

### Changed
- **Breaking:** the minimum supported Python is now 3.11 (`python_requires` is `>=3.11`); Python 3.8 to 3.10 are end-of-life. CI tests the SDK on Python 3.11 and 3.12 and checks that `pip install` works on 3.11 and is refused on 3.10.
- A timeout is now raised as `vedika.exceptions.TimeoutError` and a dropped connection as `NetworkError`, for buffered calls and streams (a failed read in the middle of a stream used to raise a raw `requests` error). Both are `VedikaAPIError`, so `except VedikaAPIError` is unchanged.
- Mistakes the SDK finds before sending (a missing photo, a bad argument) now raise `InvalidInputError`, with code `INVALID_INPUT` and `status_code` of `None` (nothing was sent). It subclasses both `VedikaAPIError` and `ValueError`, so existing `except ValueError` code keeps working, and `except VedikaAPIError` now catches these errors too.
- `PalmErrorCode.INVALID_BIRTH_DETAILS` is the code the server sends for bad birth details; `BIRTH_DETAILS_INVALID` stays as a deprecated alias with the same value.
- `import vedika` no longer builds the 1,000-plus generated Vastu request and response TypedDicts. They moved from `vedika/client.py` to `vedika/_vastu_types.py` and load on first use. `from vedika.client import VastuAssessmentsRequest`, `from vedika.client import *`, `vedika.client.VastuAssessmentsRequest` and `dir(vedika.client)` are unchanged, and type checkers see every name.
- Reading type hints at run time still works with nothing to do first: `typing.get_type_hints(...)` and `inspect.signature(..., eval_str=True)` on any `VedikaClient` method, on `upload_room_capture` and on `merge_room_captures` return the same classes as before (reading a hint builds the shapes).
- Two differences at run time. `vars(vedika.client)` (the module's `__dict__`) holds the Vastu shapes only after the first one has been used; list them with `dir(vedika.client)` and `getattr`. And the unevaluated annotation text changed: `VedikaClient.some_method.__annotations__`, `inspect.signature` without `eval_str`, and `help()` now show `_shapes.VastuAssessmentsRequest` where they showed `VastuAssessmentsRequest`; for `upload_room_capture` and `merge_room_captures` they show that text where they held the classes themselves.

### Added
- `images` on a question (`ask_question`, `stream_question`, `ask_question_stream`): up to 5 photos as bytes, a data URI, base64 or an https URL, with `speed="pro-ultra"`. `encode_question_image` and `IMAGE_INPUT_ERROR_CODES` are exported.
- `stream_question()` opens the answer stream as typed, named events (`started`, `stage_completed`, `progress`, `clause`, `ask_user`, `completed`, `billing_completed`, `billing_error`, `data_sources`, `error`; anything else is `unknown`, never an error), with `request_id` and `rate_limit` from the response headers, `conversation_id` once `completed` arrives, and `final_answer()` to read it to the end. `ask_question_stream()` and `stream_question()` take `conversation_id`.
- `ask_user`: the model's question to the user arrives as a typed `AskUser` (`AskQuestion`, `AskOption`). `reply_to_ask_user(picks, birth_details, conversation_id=...)` sends the pick as the next question on the same conversation.
- `get_conversation(conversation_id)` reads one conversation (it carries `hasSummarizedContext` when older turns were condensed).
- Every `VedikaAPIError` carries `request_id` and `rate_limit` when the server answered.
- A shared wire fixture (`tests/fixtures/ask-user-stream.sse`, identical to the JavaScript copy) and an "Upgrading from 3.x to 4.x" section in the README.
- `stream_question()` and `QuestionStream.final_answer()`: a stream that closes without a `completed` event raises `NetworkError` (the answer is not complete and the call may have been charged; the text so far is on `error.partial_answer`). A read timeout in the middle of a stream raises `TimeoutError`.
- `create_voice_call()` makes a live voice call link (`url`, `token`, `room`, `expiresAt`, `tier`). `ask_voice()` takes `persona` (sent as `x-vedika-voice-persona`).
- `VedikaClient(sandbox=True)` runs the quickstarts against the free keyless sandbox: no API key is required or sent, and `/v2/astrology/...` calls use `/sandbox/astrology/...`.

## [3.3.1] - 2026-11-10

### Fixed
- Streamed answers yield complete SSE event data across network chunks, preserving UTF-8 text and line endings. Multiline and empty data are handled correctly; incomplete events at EOF are discarded.
- `vastu_job_result_items` rejects repeated pagination cursors with `ValueError` before a duplicate request, including longer cycles; empty pages with new cursors continue normally.

## [3.3.0] - 2026-11-03

### Added
- Palm reading, on `client.palmistry`: `read` (one photo, or two photos for both hands, with optional `overlay`), `ask` (follow-up question about a stored reading, in English, Hindi or Hinglish, with `history`), `compatibility`, `with_chart`, `report_pdf`, `report_pdf_bytes` (the PDF as bytes) and `delete_reading` (free).
- Photos can be passed as bytes, a file path (`str` or `pathlib.Path`), an open binary file, a `data:` URI or `{"base64": ...}`; the SDK does the base64 encoding. `encode_palm_image` and `decode_palm_pdf` are exported.
- Result dataclasses (`PalmReading`, `PalmAnswer`, `PalmCompatibility`, `PalmWithChart`, `PalmReportPdf`, `PalmDeleteResult`), each with the full response in `.raw` and the charge in `.billing`; `PalmErrorCode`; and `ValidationError.retake_tips` for the tips that come with a photo that cannot be read.
- Palm calls wait up to 180 seconds by default (or the client `timeout`, if longer); pass `timeout=` to change it for one call. Other methods keep their 60 second default.
- The paid palm calls carry a retry key, made for you or passed as `idempotency_key=`, and are retried after a dropped connection or a 5xx under that one key, so a resend is not charged twice. `delete_reading` is never resent automatically.
- Example: `examples/palmistry.py`.
- `PalmErrorCode` lists every code the palm routes send, including `SANDBOX_KEY_SCOPE` (a sandbox key on a live palm route), `PALM_ASK_UNAVAILABLE`, `ANSWER_CHECK_UNAVAILABLE`, `PALM_READING_INCOMPLETE`, `PALM_COMPARISON_NOT_POSSIBLE`, `CHART_UNAVAILABLE` and the PDF report codes (`NAME_INVALID`, `BRANDING_*`, `BIRTH_DETAILS_INVALID`).
- The README and the palm example show how to try palm free in the sandbox with `client.request`, because the typed methods call the live routes.

### Fixed
- `encode_palm_image` takes a long base64 string passed as plain text for the photo itself, not for a file path, and its error for an unreadable path no longer repeats the text it was given, so a photo cannot end up in a log through a `ValueError` message.

## [3.2.2] - 2026-10-29

### Changed
- Package descriptions and usage documentation describe supported capabilities without claims about other providers.
- Language guidance points to operation and plan coverage in the API reference.
- Response-time guidance describes request and tier dependence rather than promising fixed duration ranges.

## [3.2.1] - 2026-10-24

### Added
- `QuestionErrorCode.STOP_MATCHED_BEFORE_ANSWER`: the 400 the API returns when a `stop` sequence matches before any answer text is written. It is not charged and not retried; compare `e.code` with it. On a stream it arrives as an `error` event.
- Vastu delete responses: optional receipt fields (`receiptId`, `receiptStatus`, `readReceipt`, and `deletionReceipt` on a scan delete) are typed.

### Changed
- Documentation and types: `finish_reason` and `truncated` are on every answer, whatever you sent. On Vedika Pro Ultra a `stop` match reads `stopSequence`; no follow-up text is added after your stop. `detail` on Pro Ultra also sets how much reasoning the model applies before it writes.
- Documentation: a cut-off stream is not charged, the same as a cut-off JSON answer. Its `completed` event carries `degraded` and `degradedReason` as well as `finishReason` and `truncated`. The 3.2.0 text said a stream that had already delivered text could be billed; the API no longer does that, so the docs now say so.

## [3.2.0] - 2026-10-23

### Behaviour change
- Vastu room-placement judgments change in the API with the release that carries rules snapshot `vastu-rules-2026-10-18`. `rulesVersion` then accepts `vastu-rules-2026-10-18` (current), `vastu-rules-2026-10-04` and `vastu-rules-2026-09-23`. `vastu-rules-2026-09-23` is deprecated but stays accepted, with its frozen placement judgments, until its sunset on 2027-01-31; move to `vastu-rules-2026-10-18`. A response that applied it (for a batch, one in which an item was evaluated under it, even if that item was then rejected) carries `Deprecation: @1792281600` (an RFC 9745 date, 2026-10-18), `Sunset: Sun, 31 Jan 2027 00:00:00 GMT` and `Link: <https://vedika.io/changelog>; rel="deprecation"`; other versions carry none. Async job results carry no HTTP headers; read `rulesVersion` in each item result. Unknown version strings still return 400 `Unsupported rulesVersion` before billing. Receipts issued under any of the three stay verifiable. Requests with no `rulesVersion` use `vastu-rules-2026-10-18`.
- Table changes in `vastu-rules-2026-10-18`, all labelled convention (no verse grades these rooms): a living room in the centre is acceptable (the advice to keep the centre clear stays in `guidance`); a dining room has no forbidden zone, and SW, SE and centre are acceptable with advisory notes in `guidance`; a study in the N is ideal. Zones that were defects return no `defect` and no `remedy`. The per-zone `prescribedRooms` and `forbiddenRooms` lists change to match. Update any code or stored expectation that treats those placements as defects, or pins the earlier snapshot ids.
- Table change in `vastu-rules-2026-10-20` (one placement, labelled convention): a staircase in the East is acceptable instead of a moderate defect, with the advice to keep the East open to light as a note in `guidance`; the other eight staircase zones and every other room are unchanged from `vastu-rules-2026-10-18`. Pin `vastu-rules-2026-10-18` to keep the earlier East judgment; no version is deprecated by this change.

### Fixed
- `ask_question` and `ask_vastu_report` send their idempotency key in both `X-Idempotency-Key` and `Idempotency-Key`. The question route names the charge from `Idempotency-Key`, so a resend after a 5xx or a timeout that carried only `X-Idempotency-Key` was not recognised as the same request. Every attempt of one call still carries the one key (the JavaScript SDK already sent both).
- A 429 with body `code` `MONTHLY_SPEND_LIMIT_REACHED` (the account's monthly spend limit) is never retried. It raises `DailyLimitError` (a `RateLimitError`) at once with `code` set, since it clears only in the new month or when the owner raises or removes the limit under Billing.

### Added
- `speed="pro-ultra"` selects the Pro Ultra tier. The `speed` docstrings listed only "standard", "fast" and "eco".
- Answer controls on the AI question routes, as keyword-only arguments of `ask_question`, `ask_vastu_report` and `ask_question_stream`: `version` ("2.5" default or "2", retiring; standard speed only), `detail` ("brief", "standard" or "detailed"), `max_tokens` (an integer output-token limit, sent as `maxTokens`), `stop` (one string, or a list of 1 to 4 strings of 1 to 64 characters) and `seed` (integer, best effort). Each is sent only when you set it, and the API refuses an unsupported control before billing with a coded 400, such as `CONTROL_UNSUPPORTED_FOR_TIER`.
- `ask_question_stream` accepts `speed` and the controls above as keyword-only arguments. The README already showed `speed=` on a stream call, which raised `TypeError`.
  ```python
  answer = client.ask_question(
      question="What are my career prospects this year?",
      birth_details=birth_details,
      speed="pro-ultra",
      detail="brief",
      max_tokens=600,
  )
  ```
- Vastu response types now follow the published OpenAPI: `VastuPlanGenerateData` types `floors[]` and `warnings[]`, `VastuPlanExportIfcData` types `storeyCount` and `storeys[]`, and each assessments-batch result's `response.data` declares `rulesVersion`. Types only; no request or behaviour change.
- `ProUltraUnavailableError`, raised for HTTP 503 `PRO_ULTRA_UNAVAILABLE`: Pro Ultra cannot serve right now. The API refuses before billing, so nothing is charged and no other tier answers in its place. It extends `ServerError` and carries `retry_after`. Other 5xx responses still raise `VedikaAPIError` with `status_code`, as before.
- `OutputBudgetExhaustedError`, raised for HTTP 400 `OUTPUT_BUDGET_EXHAUSTED`: a Pro Ultra question used its whole output budget before any text was written and had no birth chart to answer from. Not charged. It is a `VedikaAPIError`. The client does not raise `max_tokens` for you; do it yourself, or set `detail="brief"`.
- `QuestionErrorCode` holds the `code` strings of the answer controls and tiers (`CONTROL_UNSUPPORTED_FOR_TIER`, `INVALID_DETAIL`, `INVALID_STOP`, `DETAIL_BUDGET_CONFLICT`, `OUTPUT_BUDGET_EXHAUSTED`, `PRO_ULTRA_UNAVAILABLE`, `ECO_UNAVAILABLE`, `VERSION_UNAVAILABLE`), so `e.code` can be compared without retyping them. `ServerError` and the two new errors are importable from `vedika`, and `ServerError` now accepts `code`.
- `QuestionResponse` has `finish_reason`, `truncated`, `degraded` and `degraded_reason`, read from the response `metadata` (`None` when absent). An answer that reaches its output limit is a normal response with `finish_reason="length"`, `truncated=True` and `degraded_reason="budget_truncated"`; it is not charged, and the text may be cut off. A cut-off stream reports `finishReason` and `truncated` on its `completed` event; one that had already delivered text can be billed, and it does not set the `degraded` fields on every route. `raw` still holds the whole payload.
  ```python
  answer = client.ask_question(question=question, birth_details=birth_details, speed="pro-ultra", max_tokens=300)
  if answer.truncated:
      ...  # Not charged. Ask again with a higher max_tokens, or detail="brief".
  ```

### Changed
- Documentation: the docstrings and README now state what the API does with each answer control. `max_tokens` runs from 1 to 4000 (1 to 8192 on "eco"), defaults to 2500 (2000 on "fast", 8192 on "eco") when neither `max_tokens` nor `detail` is set, and a whole number outside the range is clamped, not refused. `stop` and `seed` are taken by "fast", "eco" and standard speed (with no `version` the request is served on version "2") and refused with an explicit `version="2.5"`; "pro-ultra" takes `stop` and refuses `seed`. `finish_reason` is set on every cut-off answer, and otherwise only when the request used `detail`, `stop` or `seed`; a stop-sequence ending reads "complete". `detail="detailed"` with a `max_tokens` below 384 is a 400 `DETAIL_BUDGET_CONFLICT`. A `version` sent with a speed other than standard is a 400 `VALIDATION_ERROR`, not `CONTROL_UNSUPPORTED_FOR_TIER`. The README streaming example now prints each chunk as the string it is (it read `chunk.text`) and no longer says fast mode is unavailable on streaming.

## [3.1.3] - 2026-10-15

### Changed
- Docstrings, comments and this changelog describe server behaviour without naming the technology behind it. No code or API change.

## [3.1.2] - 2026-10-14

3.1.1 was never published to PyPI; the last PyPI release is 3.1.0. This release also carries everything listed under 3.1.1 below.

### Added
- `upload_room_capture(client, capture, ...)` and `merge_room_captures(client, request, idempotency_key=...)`, importable from `vedika`. `upload_room_capture` sends a `vedika.roomCapture/1` capture to `POST /v2/astrology/vastu/ar/room-capture` and refuses, before anything is sent, a capture of another schema or with no tagged room. `merge_room_captures` sends `ar/capture-merge`; the merge is billed, so it requires a caller-retained `idempotency_key` and refuses a missing or malformed one. Both go through `VedikaClient.vastu_operation`, so auth, retries and error mapping are unchanged.
- Response fields the API now returns on Vastu results, as typed dictionaries: `auditStatus` (`accepted` or `provisional`, with `reasons`) on `ar/room-capture` and stored scans; `gradeStatus` and `gradeReasons` on `ar/scan-quality`, the detailed floor-plan audit and the plan audit; `directionalScoreStatus` and `directionalScoreMessage` on the plan audit; and `facing` on the plot of a DXF import plan.

## [3.1.1] - 2026-10-06

### Fixed
- The client no longer attaches an `Idempotency-Key` to every POST. The live API accepts a key only on the operations that list one, and answers `422 IDEMPOTENCY_NOT_SUPPORTED` to a key on any other billed route (and treats a caller-sent `X-Request-Id` as a key). A key is now generated only for those operations (with the header each one documents, `X-Idempotency-Key` for `/api/v1/astrology/query`), or sent unchanged when you pass `idempotency_key=`. If you pass a key to an operation that does not support one, the call is resent once without it. The voice call no longer sends a key either.
- A POST without a key is no longer resent after a 5xx or a timeout, because the first attempt may already have been charged. Calls that carry a key, and GET and DELETE calls, are still retried with exponential backoff.
- 402 raises `InsufficientCreditsError` with `required`, `available`, `deficit` (USD) and `purchase_url` read from the response, and is never retried. Previously the 402 body was reduced to a message.
- 429 is read by its body `code`. `DAILY_LIMIT_EXCEEDED` (and `PLAN_LIMIT_EXCEEDED`) raise the new `DailyLimitError` (a `RateLimitError`) and are never retried. `RATE_LIMIT_EXCEEDED` waits the body `retryAfter` (or `Retry-After`), and any 429 asking for more than `max_retry_wait` (default 60 seconds, new constructor argument) is raised at once instead of slept on. The `x-ratelimit-*` headers are not used. Before, urllib3 retried every 429, slept on an uncapped `Retry-After`, and after the last attempt turned the 429 and 402 responses into a generic "Request failed" error.
- Every exception now carries the API's `code`, and `RateLimitError` carries `retry_after`. The streaming and voice calls raise the same typed errors as the other calls.
- A retried multipart upload sends byte-identical bytes, so the same `Idempotency-Key` is never paired with a different multipart boundary.
- `get_divisional_chart("hora")` and `"D2"` called `/v2/astrology/hora-chart`, which the API does not serve. They now use `/v2/astrology/divisional-chart` with the division number in the body, and accept `"D9"`, `9` and the other supported divisions the same way.
- The API key is sent once, as `Authorization: Bearer`, instead of also in `X-API-Key`.

### Added
- `VedikaClient.request(method, path, json=, params=, idempotency_key=)` calls any API operation with the client's auth, retry and error handling. It accepts only a path on the API origin, never a full URL.
- Remediation, merchant catalog, portfolio, plan compare-versions, receipt verification and rule-version Vastu operations that are in this release's operation inventory. Some of these are not on the live API yet and answer 404 until it serves them.

## [3.1.0] - 2026-10-01

### Added
- Async Vastu jobs: `vastu_job_submit`, `vastu_job_status`, `vastu_job_results` (cursor pagination), `vastu_job_result_items` and `vastu_job_cancel`, with request and response types. Submit requires a caller-retained `idempotency_key`; status and results are GET, cancel is POST. The generic `vastu()` now sends GET for `jobs/{id}` and `jobs/{id}/results`. The operation inventory is 98 logical paths.
- `upload_vastu_report` sends a report PDF to `POST /api/v1/vastu/chat/uploads` as multipart under a required caller-retained key, and `ask_vastu_report` accepts `report_ref={"type": "upload", "id": ...}` alone.
- The named Vastu helpers (`vastu_listing_assessment`, `vastu_score`, `vastu_audit`, `vastu_room`, `vastu_placement`, `vastu_mandala_project`, `vastu_entrance_pada`, `vastu_entrance_recommend`, `vastu_ar_scan_quality`, `vastu_ar_true_north_calibrate`, `vastu_plan_generate`, `vastu_plan_from_requirements`, `vastu_declination`) accept `idempotency_key=`, so a new call after a lost response can reuse the key and never pays twice.

- Vastu `ar/attestation/challenge` operation and the optional `deviceAttestation` request field on `ar/room-capture`, `ar/scan-quality` and `scans/save`, with the `deviceAttestation` status now returned by those operations. The API reports `not_configured` until device attestation is enabled for a platform.

### Fixed
- Redirects are no longer followed. A 307 or 308 used to resend the private request body and the retained `Idempotency-Key` to the redirect target (only the auth headers were stripped). Every request path (ordinary, streaming and voice) now refuses any 3xx with `VedikaAPIError` and sends no second request, matching the Android and Swift SDKs.

## [3.0.11] - 2026-09-24

### Fixed
- Vastu scan calls (`scans/save`, `scans/retrieve`, `scans/list`, `scans/delete`, `scans/timelapse`) no longer send a retry header. The API identifies a scan retry by `scanId` or the body's `requestId` and rejected every scan call that carried an `Idempotency-Key` with `422 IDEMPOTENCY_CONTRACT_UNSUPPORTED`. Passing an idempotency key to a scan call now raises a clear error before anything is sent, and scan calls are still retried on transient failures.

## [3.0.10] - 2026-09-17

- The README no longer describes how the platform is built: removed an internal routing description, an internal build number, an agent count and a pipeline stage name from the documented streaming events.
- The documented streaming event list now matches what the API emits: `started`, `progress`, `stage_completed`, `data_sources`, `billing_completed`, `billing_error`, `completed`, `error`. The previously listed `synthesis` event is not emitted.
- The language section listed 22 languages and omitted six the API serves. It now lists all 29 with their codes. An unrecognised code is not rejected, so the README says to validate it client-side.
- Replaced a stale feature count in the feature list.

## [3.0.9] - 2026-09-17

- Vastu mandala responses changed in the API on 2026-09-17: heatmap and 64-pada devatas follow the numbered squares of Brihat Samhita 53.43-48, and 81-pada cells carry `verseSquare`, with `None` devata fields on the 28 squares the verse leaves unnamed.
- `entrance/pada` results type the devata labels the API now returns on `pada`: `deityRosterName`, `deityNameClassification`, `deityPlacementClassification` and `deityPlacementSource` (all optional).
- `SECURITY.md` lists the key types the API issues: `vk_live_`, `vk_ent_` and the sandbox-only `vk_sandbox_`. `vk_test_` keys are not issued and are rejected.
- The README and `examples/README.md` list only example scripts that exist, and repository links point to `github.com/vedika-io`.
- Removed internal tracking references from a source comment and this changelog.

## [3.0.8] - 2026-09-16

This is the first PyPI release since 3.0.5. It includes everything listed for 3.0.7 below, which was never published to PyPI.

- Added `ask_vastu_report` and `QuestionResponse.vastu_context`: ask questions about a Vastu report without sending birth details.
- Added multi-floor plan types and bounded conversation continuation.
- Public error classes keep their documented contracts.
- The published packages no longer carry internal names.
- Added the `ar/room-capture` Vastu operation (`VastuOperation.AR_ROOM_CAPTURE`) with typed `VastuRoomCapture` requests, `pointCloudDensityBasis` on scan-quality requests, and an optional `capture` on saved-scan snapshots.
- Credentials now use only the official HTTPS API origin or literal loopback HTTP. Custom HTTPS origins and remote HTTP are rejected; the legacy insecure-HTTP option cannot bypass this rule.
- Added typed assessment batches with retained caller idempotency keys, per-item results, HTML report options, and SVG opt-out. All 93 operation responses match recorded server fixtures, including versioned scoring and audit coverage metadata.

- **Compatibility change:** Python 3.10 or later is now required so the SDK can use urllib3 2.7.0 or later, which includes current redirect and decompression fixes. Requests 2.33.0 or later includes credential and archive-helper fixes. Python 3.8 and 3.9 are no longer supported. Both HTTP dependencies are capped below 3.0 pending major-version compatibility testing.
- Package preparation scripts build local artifacts without changing Git or publishing.
- **Behaviour change (Vastu API, 2026-09-17):** score `verdict` strings now describe agreement with the scored placement rules instead of giving building advice. The top-level `verified` field is now `false` on `room/*`, `placement/borewell`, `placement/well`, placement and specialized results when the guidance is later convention; use `placementVerified` and the per-field source labels for verse-backed parts. `reference/mandala/9-zone` labels every row `convention`, and remedies carry `remedyClassification` and `remedySource`. If your code shows `verdict` text or checks `verified`, review it for this change.

All notable changes to the Vedika Python SDK will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [3.0.7] - 2026-09-07

### Security

- **`base_url` must now be a Vedika origin.** Until this release the constructor
  checked the *shape* of `base_url` - scheme, no embedded credentials, bare
  origin with no path or query - but never checked *where* it pointed. A
  perfectly well-formed `base_url="https://attacker.invalid"` satisfied every
  rule, and the first request carried a live `vk_live_*` key in both the
  `Authorization` and `X-API-Key` headers to a host Vedika does not operate.

  The client now refuses any host that is not `vedika.io`, a `*.vedika.io`
  subdomain, or loopback. Matching is on the registrable name, so `notvedika.io`
  and `api.vedika.io.attacker.com` are both rejected; a naive suffix test would
  have accepted the first. The JavaScript SDK already enforced this; Python
  now matches it.

  **If you set `base_url` to your own gateway, this is a breaking change.** It is
  deliberate: proxy Vedika server-side and keep the key on your server.

- **`allow_insecure_http` is now inert.** The only thing it could ever permit was
  a live API key travelling in cleartext to a remote host. Passing `True` with a
  non-loopback `base_url` now raises instead of silently doing nothing, so a
  caller who believes they opted in is told they did not. Loopback HTTP is
  unaffected and still works for local development.

### Note

3.0.6 was tagged in this repository but never published to PyPI. The last
release on PyPI is 3.0.5, which does **not** contain either of the fixes above.

## [3.0.6] - 2026-06-15

### Added (2026-08-11)
- **Full Vastu Shastra surface** — 76 operations across 17 families (mandala projection, entrance, rooms, site placements, compliance audits, scoring, floor-plan generation, reference tables, direction/declination), all under `/v2/astrology/vastu/`. Generic `vastu(op, params)` escape hatch plus named helpers: `vastu_reference()`, `vastu_mandala_project()`, `vastu_entrance_pada()`/`vastu_entrance_recommend()`, `vastu_room()`, `vastu_placement()`, `vastu_audit()`, `vastu_score()`, `vastu_plan_generate()`/`vastu_plan_from_requirements()`, `vastu_declination()`. Verb selection is automatic: `reference/*` and `direction/declination` dispatch GET, everything else POST. Vastu takes a building (plot polygon, rooms, compass zone) — never a birth chart.

### Security (2026-08-11)
- **Fixed cross-origin redirect credential forwarding.** The legacy `X-API-Key` header was still forwarded to a redirect destination even in cases where `requests` correctly strips `Authorization` on a cross-origin or HTTPS→HTTP-downgrade redirect, leaking the key off-origin. The client session now drops `X-API-Key` alongside `Authorization` on any such redirect.
- **Added a `base_url` origin policy.** The API key is now attached only to HTTPS origins by default; a non-loopback `http://` `base_url` is rejected unless the new `allow_insecure_http=True` client option opts in. Loopback (`localhost`, `127.0.0.1`, `::1`) is always allowed for local dev.

### Changed (transition-compat — no breaking changes)
- **Resilient v2-envelope unwrapping for the platform transition.** `_v2_payload()` previously returned any top-level `data` key unconditionally, which could mis-unwrap a bare reading that happened to nest a `data` block, and it only ran on the methods that called it. Two transition-sensitive families bypassed it entirely — `matrimony.unified_match` / `dosha_cancellation` (a verdict/money-sensitive family that, on an enveloped response, silently zeroed the score) and `dasha.current_all` — they now unwrap the envelope like every other v2 domain. Unwrapping is keyed on the canonical envelope markers (`success` / `billing` / `meta`) plus a dict `data`, so `billing` is no longer required.
- **`get_western_relationship()` is now transition-tolerant.** Synastry/composite prose (`interpretation`, per-aspect `orb_quality`/`signifies`) may be absent on some responses while the computed geometry stays parity-exact. The result is normalized so those keys are always present; code reading them never raises `KeyError` from any server version.

### Added
- `normalize_western_relationship()` helper (exported).
- `raw` field on `MatchResult`, `DoshaMatchResult`, and `AllDashaResult` so the full original payload is always retrievable (no field lost to the typed-model shape).

### Notes
- Fully backward-compatible. No breaking changes to existing consumers; method signatures unchanged, models gained only optional fields.

## [2.3.0] - 2026-04-17

### Added
- `response_format="json"` option on `ask_question()` — server returns a `structured_response` object with parsed sections (title, preamble, sections with paragraphs/bullets/numbered). Original markdown `answer` still present. No pricing change.
- New dataclasses: `StructuredResponse`, `StructuredResponseSection`.

## [2.2.2] - 2026-04-17

### Fixed
- **`get_birth_chart()` and `check_compatibility()` were calling 404 endpoints.** Wrong paths shipped in v2.2.0 + v2.2.1. Both methods now hit the correct `/api/v1/chart` and `/api/v1/compatibility` endpoints. **Anyone on v2.2.0 or v2.2.1 should upgrade immediately.**

### Changed
- README cleaned up — removed internal architecture descriptions and provider-name mentions for clearer enterprise positioning.

## [2.2.1] - 2026-04-16 [DEPRECATED — use 2.2.2+]

### Note
- v2.2.1 was bumped briefly during release process; functionally identical to 2.2.0.

## [2.2.0] - 2026-04-16 [DEPRECATED — use 2.2.2+]

### Added
- **Voice AI** — Added `ask_voice()` for voice questions. Historical implementation labels and price estimates are omitted; use the current API catalog for availability and pricing.
- **Speed modes** — `speed='fast'` (1.5–3s, English only, ~700-word cap) or `speed='standard'` (12–18s, all 30 languages, default).
- **Multi-turn conversations** — pass back `conversation_id` from any 200 response to continue the conversation. Default 10 messages per conversation.
- **Voice rate limits documented** — Business: 30 calls/min, 2,000/day. Enterprise: 100/min, 10,000/day.

### Known Issues (fixed in 2.2.2)
- `get_birth_chart()` and `check_compatibility()` call wrong endpoint paths → 404. Fixed in 2.2.2.

## [2.1.0] - 2026-03-15

### Added
- **9 Convenience Methods** — Shorthand methods for the most common V2 operations:
  - `get_panchang_today()` — Today's Panchang with no arguments needed
  - `get_sade_sati()`, `get_chandrashtama()` — Quick dosha checks
  - `get_kundli()`, `get_navamsa()` — Common chart types
  - `get_guna_milan()` — Simplified compatibility matching
  - `get_vimshottari_dasha()` — Default dasha system
  - `get_daily_prediction()` — Daily prediction by rashi name
  - `get_shadbala()` — Planetary strength analysis

### Fixed
- **Timezone documentation** — All docstrings now correctly specify UTC offset format (`"+05:30"`) instead of IANA names (`"Asia/Kolkata"`). IANA names are NOT supported by the API
- **Example code** — `ask_question()` docstring example updated to use UTC offset timezone

---

## [2.0.0] - 2026-03-13

### Added
- **V2 Computation Endpoints** — 20+ new methods for direct access to V2 API (faster, cheaper)
  - `get_birth_chart_v2()`, `get_dasha_v2()`, `get_doshas_v2()`, `get_compatibility_v2()`
  - `get_panchang()`, `get_muhurta_v2()`, `get_divisional_chart()`
  - `get_prediction()`, `get_ashtakavarga()`, `get_varshaphal()`, `get_strength()`
  - `get_numerology_v2()` with 7 calculation types
- **Western Astrology** — 4 new methods
  - `get_western_transits()`, `get_western_progressions()`
  - `get_western_solar_return()`, `get_western_relationship()`
- **Horoscope** — `get_horoscope()` for daily/weekly/monthly, Vedic and Western
- **Conversations** — `get_conversations()`, `delete_conversation()`
- **Usage** — `get_usage()` for wallet balance
- **Enhanced AI Chat** — `ask_question()` now supports system, speed, conversationId, partner_birth_details, include_remedies, category, response_format

### Changed
- Updated User-Agent to `vedika-python-sdk/2.0.0`
- 30 language support (was 22)
- Updated pricing: Starter $12, Pro $60, Business $120, Enterprise $240

---

## [1.3.0] - 2026-01-02

### Added

#### Free Sandbox Environment
- **New sandbox endpoints** - Test all API features without an API key
- `get_sandbox_horoscope()` - Daily/weekly/monthly horoscopes (mock data)
- `get_sandbox_panchang()` - Today's panchang (mock data)
- `sandbox_chat()` - AI chat testing (mock responses)
- `get_sandbox_birth_chart()` - Birth chart generation (mock data)
- Zero cost testing for development and integration

#### New Computational Endpoints (15 new features)
- `get_sade_sati()` - Saturn 7.5 year transit analysis with phases
- `get_chandrashtama()` - Moon 8th house transit detection
- `get_ritu()` - 6 Hindu seasons calculation
- `get_solstice()` - Equinoxes and solstices
- `get_anandadi_yoga()` - Weekday + Nakshatra yoga combinations
- `get_auspicious_yoga()` - 27 yoga classifications
- `get_auspicious_period()` - Good timing recommendations
- `get_inauspicious_period()` - Bad periods to avoid
- `get_gowri_nalla_neram()` - South Indian Choghadiya
- `get_disha_shool()` - Inauspicious direction by weekday
- `get_chandra_bala()` - Moon strength analysis
- `get_tara_bala()` - Nakshatra compatibility scoring
- `get_upagraha_positions()` - Sub-planet positions (Dhuma, Vyatipata, etc.)
- `get_planet_relationships()` - Naisargika Maitri (natural friendships)

#### Enhanced Compatibility Matching
- `get_guna_milan()` - Full 36 Guna (Ashtakoota) matching
  - All 8 Kootas: Varna, Vasya, Tara, Yoni, Graha Maitri, Gana, Bhakoot, Nadi
  - Individual scores + total + recommendation
  - Dosha detection with remedies

### Changed
- **5x faster response times** - Optimized parallel processing (12s vs 60s)
- Improved error messages with actionable suggestions
- Better rate limit handling with automatic retry

### Fixed
- Timezone handling for edge cases
- Connection pooling for high-volume usage

---

## [1.2.0] - 2025-12-26

### Added

#### GraphQL Support
- `graphql_query()` - Execute GraphQL queries against Vedika API
- Full schema introspection support
- Nested query optimization

#### Webhook Integration
- `register_webhook()` - Subscribe to real-time events
- `verify_webhook_signature()` - Validate webhook authenticity
- Supported events: `chart.generated`, `ai.response.complete`, `billing.threshold`

#### Postman Collection
- Official Postman collection published to API Network
- Pre-configured environments (Sandbox/Production)
- One-click import: https://www.postman.com/vedikaai/intelligence-platform

### Changed
- Updated base URL routing for better latency (geo-aware)
- Improved streaming response handling

---

## [1.1.0] - 2025-12-15

### Added

#### Enhanced Muhurta Features
- `get_choghadiya()` - Day/night Choghadiya periods
- `get_hora()` - Planetary hour calculations
- `get_rahu_kaal()` - Rahu Kaal timing
- `get_gulika_kaal()` - Gulika Kaal timing
- `get_yamaghanta()` - Yamaghanta periods
- `get_abhijit_muhurta()` - Most auspicious muhurta
- `get_brahma_muhurta()` - Pre-dawn auspicious time
- `get_durmuhurta()` - Inauspicious muhurta periods

#### Enhanced Dosha Analysis
- `get_mangal_dosha()` - Mars dosha with intensity levels
- `get_kaal_sarp_dosha()` - Kaal Sarp with type classification
- `get_pitru_dosha()` - Ancestral karma indicators
- `get_nadi_dosha()` - Nadi compatibility issues

### Changed
- Improved accuracy for planetary calculations (Vedika Ephemeris precision)
- Better handling of DST transitions

---

## [1.0.0] - 2025-11-08

### Added

#### Core Features
- Initial release of Vedika Python SDK
- `VedikaClient` class for interacting with Vedika Astrology API
- Support for AI-powered conversational astrology queries
- Advanced AI-powered query processing

#### API Methods
- `ask_question()` - Ask conversational astrology questions
- `ask_question_stream()` - Stream responses in real-time
- `get_birth_chart()` - Generate complete birth charts (Kundali)
- `get_dashas()` - Calculate Vimshottari Dasha periods
- `check_compatibility()` - Ashtakoota marriage compatibility matching
- `detect_yogas()` - Detect 300+ astrological yogas
- `analyze_doshas()` - Comprehensive dosha analysis
- `get_muhurtha()` - Find auspicious times for events
- `get_numerology()` - 37 numerology calculations
- `batch_process()` - Process multiple queries efficiently

#### Data Models
- `QuestionResponse` - AI chatbot response model
- `BirthChart` - Complete birth chart with planets and houses
- `DashaResponse` - Mahadasha, Antardasha, and Pratyantardasha periods
- `CompatibilityResponse` - Ashtakoota matching results
- `YogaResponse` - Detected yogas with descriptions
- `DoshaResponse` - Kaal Sarp, Mangal, Sade Sati, Pitra dosha analysis
- `MuhurthaResponse` - Auspicious timing analysis
- `NumerologyResponse` - Numerology calculation results

#### Exception Handling
- `VedikaAPIError` - Base exception for all API errors
- `AuthenticationError` - Invalid API key errors
- `RateLimitError` - Rate limit exceeded errors
- `InsufficientCreditsError` - Insufficient credits errors
- `ValidationError` - Input validation errors
- `TimeoutError` - Request timeout errors
- `ServerError` - Internal server errors
- `NetworkError` - Network connectivity errors

#### Features
- Automatic retry logic with exponential backoff
- Request timeout configuration
- HTTPS-only communication
- Environment variable support for API keys
- 22 language support (including 11 Indian languages)
- Prompt caching for cost savings on repeated queries

#### Documentation
- Comprehensive README with examples
- Detailed API reference documentation
- Google-style docstrings for all public APIs
- Security best practices guide
- Contributing guidelines

#### Development Tools
- Python 3.8+ support
- Type hints for all function signatures
- Black code formatting
- flake8 linting
- mypy type checking
- pytest testing framework

---

# Version History

### Version Numbering

We follow [Semantic Versioning](https://semver.org/):
- **Major version** (1.x.x): Breaking changes
- **Minor version** (x.1.x): New features, backward compatible
- **Patch version** (x.x.1): Bug fixes, backward compatible

### Support Policy

- **Latest major version**: Full support, security updates, bug fixes, new features
- **Previous major version**: Security updates and critical bug fixes for 6 months
- **Older versions**: No support

---

For the complete version history, see: https://github.com/vedika-io/vedika-sdk-python/releases

[1.0.0]: https://github.com/vedika-io/vedika-sdk-python/releases/tag/v1.0.0
