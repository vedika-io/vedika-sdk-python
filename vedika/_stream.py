"""Typed events for the Vedika answer stream (``POST /api/v1/astrology/query/stream``).

The stream names every frame. ``ask_user`` is the model asking the person a
question: show it, then send the pick as the next question on the same
``conversation_id`` (there is no resume token). ``tool_use`` is the model calling
your own tools: run them and ask again with the results.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, Iterator, List, Optional, Union

import requests

from .exceptions import NetworkError, TimeoutError, VedikaAPIError

_KNOWN = frozenset(
    {
        "started", "step", "stage_started", "stage_completed", "progress", "safety", "thinking_progress",
        "clause", "thinking_summary", "chart", "card", "file", "answer_limited", "tool_use_delta", "tool_use", "ask_user",
        "completed", "billing_completed", "billing_error", "web_search", "data_sources", "error",
    }
)


@dataclass
class AskOption:
    """One option of an ``ask_user`` question."""

    label: str = ""
    description: Optional[str] = None
    recommended: bool = False
    preview: Optional[str] = None


@dataclass
class AskQuestion:
    """One question of an ask: up to 4 options, none when the person types the answer."""

    id: str = ""
    header: str = ""
    question: str = ""
    multi_select: bool = False
    options: List[AskOption] = field(default_factory=list)


@dataclass
class AskUser:
    """The model's question to the user: 1 to 4 questions."""

    call_id: str = ""
    questions: List[AskQuestion] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Any) -> Optional["AskUser"]:
        """Build from the event data, or ``None`` when it is not a well-formed ask."""
        if not isinstance(data, dict) or not isinstance(data.get("questions"), list):
            return None
        questions: List[AskQuestion] = []
        for q in data["questions"]:
            if not isinstance(q, dict) or not isinstance(q.get("options"), list):
                return None
            options = [
                AskOption(
                    label=str(o.get("label", "")),
                    description=o.get("description"),
                    recommended=bool(o.get("recommended", False)),
                    preview=o.get("preview"),
                )
                for o in q["options"]
                if isinstance(o, dict)
            ]
            questions.append(
                AskQuestion(
                    id=str(q.get("id", "")),
                    header=str(q.get("header", "")),
                    question=str(q.get("question", "")),
                    multi_select=bool(q.get("multi_select", False)),
                    options=options,
                )
            )
        return cls(call_id=str(data.get("call_id", "")), questions=questions)


@dataclass
class StreamEvent:
    """One frame of the answer stream.

    ``type`` is the event name or ``"unknown"`` for a frame this SDK version
    does not know; an unknown frame is never an error. The names are ``started``,
    ``step``, ``stage_started``, ``stage_completed``, ``progress``, ``safety``
    (support text to show at once and keep on screen, in
    ``data["metadata"]["safety"]["supportCard"]``), ``thinking_progress``, ``clause``,
    ``thinking_summary``, ``chart``, ``card``, ``file``, ``answer_limited``, ``tool_use_delta``
    (``id``, ``name`` and ``partialJson``, a tool's input as it is written; run
    calls only from ``tool_use``), ``tool_use``,
    ``ask_user``, ``completed``, ``billing_completed``, ``billing_error``,
    ``web_search``, ``data_sources`` and ``error``. ``data`` is the parsed
    JSON (an :class:`AskUser` for ``ask_user``), or the raw text when the frame
    was not JSON. ``event`` keeps the original name.

    ``text`` is what to print for this event, and empty for an event with nothing
    to print: the next piece of the answer with the space or line break in front
    of it, or the whole answer when it came in one piece. Printing the ``text`` of
    every event prints the answer.
    """

    type: str
    data: Any = None
    event: str = ""
    text: str = ""


@dataclass
class RateLimitInfo:
    """Rate-limit headers of the response that opened the stream."""

    limit: Optional[int] = None
    remaining: Optional[int] = None
    reset: Optional[int] = None
    policy: Optional[str] = None


@dataclass
class FinalAnswer:
    """What a finished stream amounts to."""

    answer: str = ""
    conversation_id: Optional[str] = None
    #: Set when the model asked the user a question instead of finishing.
    ask_user: Optional[AskUser] = None
    completed: Optional[Dict[str, Any]] = None
    billing: Optional[Dict[str, Any]] = None
    request_id: Optional[str] = None
    #: Set when the model called your tools instead of finishing: ``stopReason``,
    #: ``toolTurnId`` and ``toolUses`` (each ``id``, ``name`` and ``input``, and
    #: ``toolsetName`` for a call of a toolset).
    tool_calls: Optional[Dict[str, Any]] = None
    #: With ``show``: the pictures the turn drew (``type``, ``title``, ``alt``, ``mimeType``, ``dataUrl``).
    charts: List[Dict[str, Any]] = field(default_factory=list)
    #: With ``web_search=True``: ``searches``, ``pagesRead``, ``priceUsd``,
    #: ``usageUncertain``, ``sources`` (each ``url`` and ``title``) and ``results``
    #: (every page the searches returned; ``pageAge`` too when the search knows).
    web_search: Optional[Dict[str, Any]] = None
    #: With ``thinking_summary=True``: a short note on how the model reasoned, when the turn had one.
    thinking_summary: Optional[str] = None
    #: With ``show``: the cards the turn chose to show, each ``tool`` and ``data``.
    cards: List[Dict[str, Any]] = field(default_factory=list)
    #: The finished files the turn made with code or a skill, whatever ``show`` says.
    #: Each has ``format`` "file", ``id``, ``title`` and perhaps ``mimeType`` and
    #: ``sizeBytes``. Read one with ``download_file(id)``; it is stored until deleted.
    files: List[Dict[str, Any]] = field(default_factory=list)
    #: Set when the answer was written at a limit, so it may be less complete. ``reason`` says which.
    answer_limited: Optional[Dict[str, Any]] = None


def parse_stream_event(event: str, data: str) -> StreamEvent:
    """Turn one SSE frame into a typed event."""
    try:
        parsed = json.loads(data)
    except ValueError:
        return StreamEvent(type="unknown", data=data, event=event)
    if event not in _KNOWN:
        return StreamEvent(type="unknown", data=parsed, event=event)
    if event == "ask_user":
        ask = AskUser.from_dict(parsed)
        if ask is None:
            return StreamEvent(type="unknown", data=parsed, event=event)
        return StreamEvent(type="ask_user", data=ask, event=event)
    if event == "tool_use" and not (isinstance(parsed, dict) and isinstance(parsed.get("toolUses"), list)):
        return StreamEvent(type="unknown", data=parsed, event=event)
    return StreamEvent(type=event, data=parsed, event=event)


def _int_header(headers: Any, name: str) -> Optional[int]:
    try:
        return int(float(headers.get(name)))
    except (TypeError, ValueError):
        return None


def read_response_meta(headers: Any):
    """``(request_id, RateLimitInfo or None)`` from a response header mapping."""
    if headers is None:
        return None, None
    request_id = headers.get("x-request-id")
    info = RateLimitInfo(
        limit=_int_header(headers, "x-ratelimit-limit"),
        remaining=_int_header(headers, "x-ratelimit-remaining"),
        reset=_int_header(headers, "x-ratelimit-reset"),
        policy=headers.get("x-ratelimit-policy"),
    )
    has_any = any(v is not None for v in (info.limit, info.remaining, info.reset, info.policy))
    return (request_id if isinstance(request_id, str) else None), (info if has_any else None)


class QuestionStream:
    """An open answer stream: iterate it for typed events, or call
    :meth:`final_answer` to read it to the end. Use it as a context manager (or
    call :meth:`close`) to release the connection early; leaving the ``with``
    block, or breaking out of the loop and closing, cancels the request.

    Attributes:
        request_id: the server's ``x-request-id``; quote it to support.
        rate_limit: the rate-limit headers of this call, when sent.
        conversation_id: known once the ``completed`` event has been read.
    """

    def __init__(self, frames: Iterator[tuple], *, response: Any = None, request_id: Optional[str] = None,
                 rate_limit: Optional[RateLimitInfo] = None) -> None:
        self._frames = frames
        self._response = response
        self.request_id = request_id
        self.rate_limit = rate_limit
        self.conversation_id: Optional[str] = None
        self._used = False
        self._clauses: List[str] = []
        self._completed: Optional[Dict[str, Any]] = None
        self._ask: Optional[AskUser] = None
        self._calls: Optional[Dict[str, Any]] = None
        self._charts: List[Dict[str, Any]] = []
        self._cards: List[Dict[str, Any]] = []
        self._files: List[Dict[str, Any]] = []
        self._limited: Optional[Dict[str, Any]] = None
        self._web_search: Optional[Dict[str, Any]] = None
        self._thinking_summary: Optional[str] = None
        self._billing: Optional[Dict[str, Any]] = None

    def __iter__(self) -> Iterator[StreamEvent]:
        if self._used:
            raise RuntimeError("A QuestionStream can be read once")
        self._used = True
        try:
            for event_name, data, _event_id in self._frames:
                event = parse_stream_event(event_name, data)
                self._note(event)
                yield event
        finally:
            self.close()

    def _note(self, event: StreamEvent) -> None:
        if event.type == "clause" and isinstance(event.data, dict) and isinstance(event.data.get("text"), str):
            # The API names the separator only when it is not one space.
            gap = event.data.get("gap")
            if not isinstance(gap, str):
                gap = " " if self._clauses else ""
            event.text = gap + event.data["text"]
            self._clauses.append(event.text)
        elif event.type == "ask_user":
            self._ask = event.data
        elif event.type == "tool_use":
            self._calls = event.data
        elif event.type == "chart" and isinstance(event.data, dict):
            self._charts.append(event.data)
        elif event.type == "card" and isinstance(event.data, dict):
            self._cards.append(event.data)
        elif event.type == "file" and isinstance(event.data, dict):
            self._files.append(event.data)
        elif event.type == "answer_limited" and isinstance(event.data, dict):
            self._limited = event.data
        elif event.type == "web_search" and isinstance(event.data, dict):
            self._web_search = event.data
        elif event.type == "thinking_summary" and isinstance(event.data, dict):
            self._thinking_summary = event.data.get("text")
        elif event.type == "billing_completed" and isinstance(event.data, dict):
            self._billing = event.data
        elif event.type == "completed" and isinstance(event.data, dict):
            self._completed = event.data
            # A short answer comes whole, with no clause before it.
            response = event.data.get("response")
            if not self._clauses and isinstance(response, str):
                event.text = response
            cid = event.data.get("conversationId")
            if isinstance(cid, str):
                self.conversation_id = cid

    def final_answer(self) -> FinalAnswer:
        """Read the stream to the end and return the answer. Raises
        :class:`VedikaAPIError` when the server sent an ``error`` event, or a
        ``billing_error`` event, which takes the answer back, and
        :class:`NetworkError` when the stream ended without a ``completed``
        event (the answer is not complete and the call may have been charged;
        the text so far is on ``partial_answer``)."""
        for event in self:
            if event.type in ("error", "billing_error"):
                d: Dict[str, Any] = event.data if isinstance(event.data, dict) else {}
                if isinstance(d.get("error"), dict):
                    d = {**d, **d["error"], "error": None}
                message = d.get("message") if isinstance(d.get("message"), str) else (
                    d.get("error") if isinstance(d.get("error"), str) else "The stream ended with an error"
                )
                # The server names the HTTP status it would have sent `statusCode`.
                status = d.get("statusCode") if isinstance(d.get("statusCode"), int) else (
                    d.get("status") if isinstance(d.get("status"), int) else None
                )
                if status is None and event.type == "billing_error":
                    status = 402 if d.get("code") == "INSUFFICIENT_BALANCE" else 500
                error = VedikaAPIError(
                    message,
                    status_code=status,
                    code=d.get("code") if isinstance(d.get("code"), str) else None,
                )
                error.request_id = self.request_id
                error.rate_limit = self.rate_limit
                raise error
        if self._completed is None:
            cut = NetworkError("The stream ended before the answer was complete.")
            cut.request_id = self.request_id
            cut.rate_limit = self.rate_limit
            cut.partial_answer = "".join(self._clauses)
            raise cut
        response = self._completed.get("response") if self._completed else None
        return FinalAnswer(
            answer=response if isinstance(response, str) else "".join(self._clauses),
            conversation_id=self.conversation_id,
            ask_user=self._ask,
            completed=self._completed,
            billing=self._billing,
            request_id=self.request_id,
            tool_calls=self._calls,
            charts=self._charts,
            cards=self._cards,
            files=self._files,
            answer_limited=self._limited,
            web_search=self._web_search,
            thinking_summary=self._thinking_summary,
        )

    def close(self) -> None:
        response, self._response = self._response, None
        if response is not None:
            response.close()

    def __enter__(self) -> "QuestionStream":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()


def ask_user_reply_text(picks: Union[str, List[str]]) -> str:
    """The text to send back as the next question for an ask: the picked labels, joined."""
    items = [picks] if isinstance(picks, str) else list(picks)
    labels = [p.strip() for p in items if isinstance(p, str) and p.strip()]
    if not labels:
        raise ValueError("Pick at least one option label")
    return ", ".join(labels)


def _is_read_timeout(exc: BaseException) -> bool:
    from urllib3.exceptions import ReadTimeoutError

    return any(isinstance(arg, ReadTimeoutError) for arg in getattr(exc, "args", ()))


def guard_stream(items: Iterator[Any]) -> Iterator[Any]:
    """Pass ``items`` through; a timeout or dropped connection while reading
    becomes a typed :class:`TimeoutError` or :class:`NetworkError`."""
    try:
        yield from items
    except requests.exceptions.Timeout:
        raise TimeoutError("The stream timed out while reading.", status_code=None) from None
    except (requests.exceptions.ConnectionError, requests.exceptions.ChunkedEncodingError) as exc:
        # requests turns a read timeout in the middle of a body into a ConnectionError.
        if _is_read_timeout(exc):
            raise TimeoutError("The stream timed out while reading.", status_code=None) from None
        raise NetworkError("The connection dropped while reading the stream.") from None


from contextlib import contextmanager


@contextmanager
def attach_response_meta(response: Any):
    """Stamp ``request_id`` and ``rate_limit`` from ``response`` onto any API error raised inside."""
    try:
        yield
    except VedikaAPIError as exc:
        exc.request_id, exc.rate_limit = read_response_meta(getattr(response, "headers", None))
        raise
