"""Asking a question: the whole answer, a stream, or only its token count.

These are methods of ``VedikaClient``. They live here, with the one place that writes the body of
a question, so the client module stays readable.
"""

from __future__ import annotations

from typing import Any, Dict, Iterator, List, Optional, Union

import requests

from ._answer_tools import answer_tool_fields, run_tool_calls
from ._client.transport import _ClientBase
from ._question_files import encode_question_files
from ._sse import iter_sse_data, iter_sse_events
from ._stream import QuestionStream, ask_user_reply_text, guard_stream, read_response_meta
from ._url_safety import _path_segment
from .exceptions import InvalidInputError, NetworkError, TimeoutError, VedikaAPIError
from .models import QuestionResponse

# The options of a question and the names the API gives them. A question, a stream and a token count share them.
_QUESTION_FIELDS = {
    "speed": "speed", "version": "version", "detail": "detail", "max_tokens": "maxTokens", "stop": "stop",
    "seed": "seed", "effort": "effort", "model": "model", "thinking": "thinking", "system": "system",
    "conversation_id": "conversationId",
    "partner_birth_details": "partnerBirthDetails", "include_remedies": "includeRemedies", "category": "category",
    "response_format": "responseFormat", "response_schema": "responseSchema", "web_search": "webSearch",
    "system_prompt": "systemPrompt", "prompt_system": "promptSystem", "thinking_summary": "thinkingSummary",
    "show": "show", "memory_user_id": "memoryUserId", "tool_choice": "tool_choice", "container": "container",
}


def _question_body(question, birth_details, language, *, images=None, attachments=None, tools=None, tool_turn_id=None, tool_results=None, **options):
    """The body of a question. An option left at None is not sent; ``0``, ``False`` and ``""`` are."""
    unknown = sorted(set(options) - set(_QUESTION_FIELDS))
    if unknown:
        raise TypeError(f"unexpected keyword argument {unknown[0]!r}")
    data = {"question": question}
    if language:
        data["language"] = language
    if birth_details is not None:
        data["birthDetails"] = birth_details
    data.update({_QUESTION_FIELDS[name]: value for name, value in options.items() if value is not None})
    if "stop" in data and not isinstance(data["stop"], str):
        data["stop"] = list(data["stop"])
    if images:
        from .palmistry import encode_question_images

        data["images"] = encode_question_images(images)
    if attachments:
        data["attachments"] = encode_question_files(attachments)
    data.update(answer_tool_fields(tools, tool_turn_id, tool_results))
    return data


class _QuestionMixin(_ClientBase):
    """The question methods of ``VedikaClient``."""

    def ask_question(
        self,
        question: str,
        birth_details: Dict[str, Any],
        language: Optional[str] = None,
        *,
        system: Optional[str] = None,
        speed: Optional[str] = None,
        version: Optional[str] = None,
        detail: Optional[str] = None,
        max_tokens: Optional[int] = None,
        stop: Optional[Union[str, List[str]]] = None,
        seed: Optional[int] = None,
        effort: Optional[str] = None,
        model: Optional[str] = None,
        thinking: Optional[Dict[str, str]] = None,
        conversation_id: Optional[str] = None,
        partner_birth_details: Optional[Dict[str, Any]] = None,
        include_remedies: Optional[bool] = None,
        category: Optional[str] = None,
        response_format: Optional[str] = None,
        response_schema: Optional[Dict[str, Any]] = None,
        web_search: Optional[bool] = None,
        system_prompt: Optional[str] = None,
        prompt_system: Optional[str] = None,
        images: Optional[List[Any]] = None,
        attachments: Optional[List[dict]] = None,
        show: Optional[List[str]] = None,
        memory_user_id: Optional[str] = None,
        tools: Optional[List[dict]] = None, tool_turn_id: Optional[str] = None, tool_results: Optional[List[dict]] = None,
        tool_choice: Optional[dict] = None,
        container: Optional[Union[str, Dict[str, Any]]] = None,
        idempotency_key: Optional[str] = None
    ) -> QuestionResponse:
        """
        Ask a conversational astrology question.

        This method sends natural-language questions to the Vedika API.

        Args:
            question: Your astrology question in natural language
            birth_details: Birth information (datetime, latitude, longitude, timezone)
            language: Response language (default: the client's). Leave both out and
                the answer comes in the question's own language.
            system: Astrology system — "vedic", "western", or "kp"
            speed: Leave it out and choose with ``model``. It chose between levels
                that are retired: "standard", "fast" and "eco" are still accepted
                and answered by Vedika Pro Ultra, at its price, and "pro-ultra"
                names it.
            version: Leave it out. "2" and "2.5" are retired and answered by Vedika
                Pro Ultra. Sent together with ``speed="pro-ultra"``, or with another
                value, it returns 400 VALIDATION_ERROR before billing.
            detail: Answer length — "brief", "standard" or "detailed".
                "standard" is the same as leaving it out.
            max_tokens: The most tokens the model may write, its thinking included: an
                integer from 1 to 128,000, sent as ``maxTokens``. A whole number outside
                the range is clamped to it, not refused. Left out, the written answer has
                8,192 and thinking has room of its own. Thinking is billed as output.
            stop: One stop sequence, or a list of as many as you need: none empty,
                8,192 bytes together.
            seed: Leave it out: it has no effect. Sent together with
                ``speed="pro-ultra"`` it returns 400 CONTROL_UNSUPPORTED_FOR_TIER.
            effort: How deeply it thinks: "low", "medium", "high", "xhigh" or "max".
                Left out, it is "medium" whatever ``detail`` is. Unknown values return 400
                INVALID_EFFORT before billing. Higher effort can take longer and use
                more tokens, at the model's rates.
            model: Which model of the AI Agent answers.
                Left out, it is "pro-ultra". "pro-ultra-max" is the stronger model
                and costs more. Another value returns 400 INVALID_MODEL before
                billing.
            thinking: ``{"type": "disabled"}`` answers
                without thinking first; ``{"type": "adaptive"}`` is the same as
                leaving it out. Off with ``effort`` "xhigh" or "max", or on
                "pro-ultra-max", returns 400 INVALID_THINKING before billing.
            conversation_id: Continue a previous conversation
            partner_birth_details: Partner's birth details for compatibility queries
            include_remedies: Include BPHS remedies in the response
            category: Query category hint (career, marriage, health, etc.)
            response_format: Response format — "text", "markdown", "json" or
                "json_schema" (with ``response_schema``)
            response_schema: The JSON Schema the answer must follow. Needed with
                ``response_format="json_schema"``.
            web_search: True lets the answer search the web and read pages, such
                as a link in the question; the model decides on each turn whether
                a search helps. Each search costs USD 0.02, at most 5 for one
                answer. The pages come back as ``web_search`` on the answer.
            system_prompt: Your own instructions for the assistant (Enterprise).
                Leave it out to use the default saved on your key or account; an
                empty string skips that default.
            prompt_system: Another way to choose the chart system: "vedic",
                "western", "kp" or "vastu". ``system`` wins over it. "numerology",
                "faith" and "general" are accepted and change nothing.
            images: Up to 600 photos, 10 MB each as base64, such as a kundli
                chart: bytes, a data URI, base64 or an https URL. A refused photo is not charged (see
                ``IMAGE_INPUT_ERROR_CODES``).
            attachments: Files to read with the question, such as an old
                reading as a PDF, each
                ``{"data": ..., "media_type": "application/pdf", "title": ...}``.
                See :func:`vedika.encode_question_file`.
                A refused file is not charged (see
                ``ATTACHMENT_INPUT_ERROR_CODES``).
            show: What your app can show beside the answer: "chart" (a drawn
                birth, transit or dasha chart), "art" (a drawn planet or sign),
                "card" (the result of one calculation) and "questions" (up to three
                next questions to tap, as ``followUps``). The model makes one only
                when you name it here and it helps the answer. Charts come back as
                ``charts`` and cards as ``cards``. "file" is accepted and changes
                nothing: a finished file the model made with code or a skill is in
                ``files`` whatever ``show`` says.
            memory_user_id: Your own id for the end user, up to 128 characters.
                With cross-chat memory on for the key, the answer can use what is
                saved for this id. Ignored when memory is off.
            idempotency_key: Your own retry key, sent as ``Idempotency-Key``. The
                same key with the same question within 6 hours gives back the
                first answer, free of charge.
            tool_choice: Which tool the model may or must call, in the model
                API's own shape, such as ``{"type": "auto"}``.
            container: The skills for this question, sent as you write them:
                ``{"skills": [{"skill_id": "pdf"}]}``. Finished files come back in
                ``files``, each with ``format`` "file", ``id``, ``title`` and
                perhaps ``mimeType`` and ``sizeBytes``. Read one with
                :meth:`download_file`; it is stored until you delete it.
            tools, tool_turn_id, tool_results: Your own tools, which the model
                calls when it needs them; see
                ``vedika._answer_tools``.

        The API checks the generation controls (``detail``, ``max_tokens``,
        ``stop``, ``effort``, ``thinking``) before anything is billed
        and refuses an unsupported one with a coded 400 such as
        ``INVALID_STOP`` (see :class:`QuestionErrorCode`). The
        client passes them through. Each is sent only when you set it. A 400 is
        never retried.

        Two refusals have an error class of their own, and neither is charged:
        :class:`ProUltraUnavailableError` (503 ``PRO_ULTRA_UNAVAILABLE``: it cannot
        serve right now) and
        :class:`OutputBudgetExhaustedError` (400 ``OUTPUT_BUDGET_EXHAUSTED``: the
        output budget went before any text was written; retry with a higher
        ``max_tokens`` or ``detail="brief"``).

        An answer that reaches its output limit is a normal response, not an
        error: ``finish_reason`` is "length", ``truncated`` and ``degraded`` are
        True and ``degraded_reason`` is "budget_truncated". It is not charged, and
        the text may be cut off, so check ``truncated`` before showing it as final.
        Every answer carries ``finish_reason``: "complete" when it finished,
        "stopSequence" when it ended at one of your ``stop`` strings.

        Returns:
            QuestionResponse with answer, confidence, and metadata

        Example:
            >>> response = client.ask_question(
            ...     question="What are my career prospects this year?",
            ...     birth_details={
            ...         "datetime": "1990-06-15T14:30:00+05:30",
            ...         "latitude": 28.6139,
            ...         "longitude": 77.2090,
            ...         "timezone": "+05:30"
            ...     },
            ...     language="en",
            ...     system="vedic",
            ...     include_remedies=True
            ... )
            >>> print(response.answer)

            A short answer capped at 600 output tokens:

            >>> response = client.ask_question(
            ...     question="What are my career prospects this year?",
            ...     birth_details=birth_details,
            ...     detail="brief",
            ...     max_tokens=4096
            ... )

            Let the answer search the web, and show the pages it used:

            >>> response = client.ask_question(
            ...     question="What time does the Kashi Vishwanath temple open today?",
            ...     birth_details=birth_details,
            ...     web_search=True
            ... )
            >>> for page in (response.web_search or {}).get("sources", []):
            ...     print(page["title"], page["url"])
        """
        data = _question_body(
            question, birth_details, language or self.language, system=system,
            speed=speed, version=version, detail=detail, max_tokens=max_tokens, stop=stop, seed=seed, effort=effort,
            model=model, thinking=thinking,
            conversation_id=conversation_id, partner_birth_details=partner_birth_details, include_remedies=include_remedies,
            category=category, response_format=response_format, response_schema=response_schema, web_search=web_search,
            system_prompt=system_prompt, prompt_system=prompt_system, images=images,
            attachments=attachments, show=show, memory_user_id=memory_user_id,
            tools=tools, tool_turn_id=tool_turn_id, tool_results=tool_results, tool_choice=tool_choice,
            container=container,
        )
        result = self._request("POST", "/api/v1/astrology/query", data=data, idempotency_key=idempotency_key)
        return QuestionResponse.from_dict(result)

    def run_tools(
        self,
        question: str,
        birth_details: Dict[str, Any],
        language: Optional[str] = None,
        *,
        tools: List[dict],
        max_iterations: Optional[int] = None,
        idempotency_key: Optional[str] = None,
        **options: Any,
    ) -> QuestionResponse:
        """
        Ask a question and run your own tools for it: each call of the model goes
        to the tool's ``run(input, call)``, and the results go back with the same
        question, until an answer asks for no tool. A request that stops on your
        tools costs its tokens and no platform fee; the request that brings the
        answer carries the fee.

        There is no limit on rounds by default. ``tool_choice`` is sent with every
        round, so with "any" or "tool" you must set ``max_iterations``: without it
        the loop does not end, and each round is paid.

        Args:
            tools: Your tools, each a dict as for ``ask_question`` with a ``run``
                function. ``input`` is what the model wrote: check it. Return text,
                content blocks or a dict; a list is read as content blocks. A function that raises, and a call with
                no function, go back to the model as a failed result.
            max_iterations: The most requests to make. When the last one still
                asks for tools, its answer comes back with ``tool_calls`` and those
                calls are not run. Left out, there is no limit.
            idempotency_key: The retry key of the first request; each later one has
                a key of its own.

        The other arguments are those of ``ask_question``.

        Example:
            >>> answer = client.run_tools(
            ...     "Which of my saved dates suits a house move?",
            ...     birth_details,
            ...     tools=[{"name": "saved_dates", "inputSchema": {"type": "object"},
            ...             "run": lambda inputs, call: {"dates": load_saved_dates()}}],
            ... )
        """
        tools = list(tools)
        answer = self.ask_question(
            question, birth_details, language, tools=tools, idempotency_key=idempotency_key, **options
        )
        made = 1
        while (answer.tool_calls or {}).get("toolUses") and (max_iterations is None or made < max_iterations):
            options["tool_turn_id"] = answer.tool_calls["toolTurnId"]
            options["tool_results"] = run_tool_calls(tools, answer.tool_calls["toolUses"])
            # The caller's key names the first request only: this one gets a key of its own.
            answer = self.ask_question(question, birth_details, language, tools=tools, **options)
            made += 1
        return answer

    def ask_question_stream(
        self,
        question: str,
        birth_details: Dict[str, Any],
        language: Optional[str] = None,
        *,
        conversation_id: Optional[str] = None,
        speed: Optional[str] = None,
        version: Optional[str] = None,
        detail: Optional[str] = None,
        max_tokens: Optional[int] = None,
        stop: Optional[Union[str, List[str]]] = None,
        seed: Optional[int] = None,
        effort: Optional[str] = None,
        model: Optional[str] = None,
        thinking: Optional[Dict[str, str]] = None,
        system: Optional[str] = None,
        partner_birth_details: Optional[Dict[str, Any]] = None,
        include_remedies: Optional[bool] = None,
        category: Optional[str] = None,
        response_format: Optional[str] = None,
        response_schema: Optional[Dict[str, Any]] = None,
        web_search: Optional[bool] = None,
        system_prompt: Optional[str] = None,
        prompt_system: Optional[str] = None,
        thinking_summary: Optional[bool] = None,
        images: Optional[List[Any]] = None,
        attachments: Optional[List[dict]] = None,
        show: Optional[List[str]] = None,
        memory_user_id: Optional[str] = None,
        tools: Optional[List[dict]] = None, tool_turn_id: Optional[str] = None, tool_results: Optional[List[dict]] = None,
        tool_choice: Optional[dict] = None,
        container: Optional[Union[str, Dict[str, Any]]] = None,
        idempotency_key: Optional[str] = None
    ) -> Iterator[str]:
        """
        Stream conversational astrology question response in real-time.

        For named, typed events (``clause``, ``ask_user``, ``completed``...) use
        :meth:`stream_question`; this method yields raw data strings.

        Args:
            question: Your astrology question
            birth_details: Birth information
            language: Response language
            speed: Leave it out and choose with ``model``; see ``ask_question``
            version: Leave it out; see ``ask_question``
            detail: "brief", "standard" or "detailed"
            max_tokens: Output-token limit for this answer (sent as ``maxTokens``)
            stop: One stop sequence, or a list of as many as you need: none empty,
                8,192 bytes together
            seed: Leave it out: it has no effect
            effort: "low", "medium", "high", "xhigh" or "max"; "medium" when left out
            thinking_summary: True adds a short note on how the model reasoned, as a
                ``thinking_summary`` event, though not on every turn.

        Every other option is the same as on :meth:`ask_question`.

        The API checks these controls before billing and refuses an unsupported
        one with a coded 400, or Pro Ultra with a 503 ``PRO_ULTRA_UNAVAILABLE``
        (:class:`ProUltraUnavailableError`), before the first chunk. Each control is
        sent only when you set it, and a stream is never retried. The
        ``completed`` event is JSON whose ``metadata`` carries
        ``finishReason`` and ``truncated``, and ``degraded`` and
        ``degradedReason`` on a cut-off answer. A cut-off stream is not charged
        either; the text it already delivered stays with you.

        Yields:
            Complete SSE event data strings. Multiline data is joined with
            newlines; incomplete events at EOF are discarded.

        Example:
            >>> for chunk in client.ask_question_stream(
            ...     question="What are my career prospects?",
            ...     birth_details=birth_info
            ... ):
            ...     print(chunk, end="", flush=True)
        """
        data = self._stream_body(
            question, birth_details, language, system=system, thinking_summary=thinking_summary,
            speed=speed, version=version, detail=detail, max_tokens=max_tokens, stop=stop, seed=seed, effort=effort,
            model=model, thinking=thinking,
            conversation_id=conversation_id, partner_birth_details=partner_birth_details, include_remedies=include_remedies,
            category=category, response_format=response_format, response_schema=response_schema, web_search=web_search,
            system_prompt=system_prompt, prompt_system=prompt_system, images=images,
            attachments=attachments, show=show, memory_user_id=memory_user_id,
            tools=tools, tool_turn_id=tool_turn_id, tool_results=tool_results, tool_choice=tool_choice,
            container=container,
        )

        # Route through self.session (a _VedikaSession) so redirects are never
        # followed — a top-level requests.post() would follow a 307 and resend
        # the private body to another origin.
        with self._post_stream(data, idempotency_key) as response:
            self._check_stream(response)

            yield from guard_stream(iter_sse_data(response.iter_content(chunk_size=512)))

    def _stream_body(self, question, birth_details, language, **options):
        if self.sandbox:
            self._sandbox_endpoint("/api/v1/astrology/query/stream")
        return _question_body(question, birth_details, language or self.language, **options)

    def _post_stream(self, data, idempotency_key=None):
        """Open the stream request; a timeout or a dropped connection becomes a typed error."""
        url = f"{self.base_url}/api/v1/astrology/query/stream"
        if idempotency_key is None:
            headers = self._retry_key_headers(data)
        elif isinstance(idempotency_key, str) and idempotency_key.strip():
            headers = {"Idempotency-Key": idempotency_key}
        else:
            raise ValueError("A nonblank caller-retained Idempotency-Key is required")
        try:
            return self.session.post(url, json=data, headers=headers, stream=True, timeout=self.timeout)
        except requests.exceptions.Timeout:
            raise TimeoutError(
                "Request timed out. For complex queries, try increasing timeout.", status_code=None
            ) from None
        except requests.exceptions.RequestException:
            raise NetworkError("Request failed. Check the connection and retry.") from None

    def _check_stream(self, response):
        """Raise when the stream did not open."""
        from .client import _raise_api_error, _refuse_redirect

        _refuse_redirect(response)
        if response.status_code >= 400:
            _raise_api_error(response, self.api_key)
        if response.status_code != 200:
            raise VedikaAPIError(f"Stream request failed: HTTP {response.status_code}", status_code=response.status_code)

    def stream_question(
        self,
        question: str,
        birth_details: Dict[str, Any],
        language: Optional[str] = None,
        *,
        conversation_id: Optional[str] = None,
        speed: Optional[str] = None,
        version: Optional[str] = None,
        detail: Optional[str] = None,
        max_tokens: Optional[int] = None,
        stop: Optional[Union[str, List[str]]] = None,
        seed: Optional[int] = None,
        effort: Optional[str] = None,
        model: Optional[str] = None,
        thinking: Optional[Dict[str, str]] = None,
        system: Optional[str] = None,
        partner_birth_details: Optional[Dict[str, Any]] = None,
        include_remedies: Optional[bool] = None,
        category: Optional[str] = None,
        response_format: Optional[str] = None,
        response_schema: Optional[Dict[str, Any]] = None,
        web_search: Optional[bool] = None,
        system_prompt: Optional[str] = None,
        prompt_system: Optional[str] = None,
        thinking_summary: Optional[bool] = None,
        images: Optional[List[Any]] = None,
        attachments: Optional[List[dict]] = None,
        show: Optional[List[str]] = None,
        memory_user_id: Optional[str] = None,
        tools: Optional[List[dict]] = None, tool_turn_id: Optional[str] = None, tool_results: Optional[List[dict]] = None,
        tool_choice: Optional[dict] = None,
        container: Optional[Union[str, Dict[str, Any]]] = None,
        idempotency_key: Optional[str] = None
    ):
        """Open the answer stream and read it as typed events.

        Returns a :class:`~vedika._stream.QuestionStream`: iterate it for
        named, parsed events (``started``, ``clause``, ``ask_user``,
        ``completed``...; an unknown frame is ``type == "unknown"``, never an
        error), or call ``final_answer()``. It takes every option of
        :meth:`ask_question`, and ``thinking_summary=True`` for a short note on
        how the model reasoned. It carries ``request_id`` and
        ``rate_limit`` from the response headers. Use it in a ``with`` block, or
        call ``close()``, to cancel and release the connection.

        Example:
            >>> with client.stream_question(question, birth_details) as stream:
            ...     for event in stream:
            ...         print(event.text, end="", flush=True)
            ...         if event.type == "ask_user":
            ...             show_card(event.data)   # AskUser
            ...     print(stream.conversation_id, stream.request_id)
        """
        data = self._stream_body(
            question, birth_details, language, system=system, thinking_summary=thinking_summary,
            speed=speed, version=version, detail=detail, max_tokens=max_tokens, stop=stop, seed=seed, effort=effort,
            model=model, thinking=thinking,
            conversation_id=conversation_id, partner_birth_details=partner_birth_details, include_remedies=include_remedies,
            category=category, response_format=response_format, response_schema=response_schema, web_search=web_search,
            system_prompt=system_prompt, prompt_system=prompt_system, images=images,
            attachments=attachments, show=show, memory_user_id=memory_user_id,
            tools=tools, tool_turn_id=tool_turn_id, tool_results=tool_results, tool_choice=tool_choice,
            container=container,
        )
        cm = self._post_stream(data, idempotency_key)
        response = cm.__enter__()
        try:
            self._check_stream(response)
        except BaseException:
            cm.__exit__(None, None, None)
            raise
        request_id, rate_limit = read_response_meta(getattr(response, "headers", None))
        frames = guard_stream(iter_sse_events(response.iter_content(chunk_size=512)))
        return QuestionStream(frames, response=response, request_id=request_id, rate_limit=rate_limit)

    def reply_to_ask_user(
        self,
        picks: Union[str, List[str]],
        birth_details: Dict[str, Any],
        *,
        conversation_id: str,
        language: Optional[str] = None,
        **controls: Any
    ):
        """Answer an ``ask_user`` question.

        Sends the picked label(s) as the next question on the same
        conversation. The server keeps no pending state, so this is an ordinary
        next turn. A pick that is not one of the offered labels is the user's
        own words ("Other") and is sent as typed. Returns a
        :class:`~vedika._stream.QuestionStream`.
        """
        if not isinstance(conversation_id, str) or not conversation_id:
            raise InvalidInputError("reply_to_ask_user needs the conversation_id of the turn that asked")
        try:
            question = ask_user_reply_text(picks)
        except ValueError as exc:
            raise InvalidInputError(str(exc)) from None
        return self.stream_question(question, birth_details, language, conversation_id=conversation_id, **controls)

    def get_models(self) -> Dict[str, Any]:
        """List the models with their prices, limits and settings. Free.

        Returns ``{"models": [...], "limits": {...}}``. Each model has ``id``,
        ``name``, ``speed`` (the value that picks it), ``available``, the prices
        ``inputUsdPerMillion``, ``cachedInputUsdPerMillion``,
        ``cacheWriteUsdPerMillion`` and ``outputUsdPerMillion``,
        ``maxOutputTokens``, ``defaultOutputTokens`` and ``supports``.

        Example:
            >>> for model in client.get_models()["models"]:
            ...     print(model["name"], model.get("inputUsdPerMillion"))
        """
        return self._request("GET", "/api/v1/models")

    def download_file(self, file_id: str) -> bytes:
        """The bytes of a file an answer made, by the ``id`` it has in ``files``."""
        return self._request("GET", f"/v1/files/{_path_segment('file_id', file_id)}/content", raw=True)

    def count_tokens(
        self,
        question: str,
        birth_details: Optional[Dict[str, Any]] = None,
        language: Optional[str] = None,
        **options: Any
    ) -> Dict[str, Any]:
        """Count the tokens of a question without asking it. Free.

        Takes the options of :meth:`ask_question` and counts the question with
        its instructions, photos and saved conversation. The birth chart joins
        only when the answer is written, so the bill shows more.

        Returns ``{"inputTokens": ..., "savedChatMessages": ...}``.

        Example:
            >>> client.count_tokens("How is my career?")["inputTokens"]
        """
        data = _question_body(question, birth_details, language or self.language, **options)
        return self._request("POST", "/api/v1/models/count-tokens", data=data)
