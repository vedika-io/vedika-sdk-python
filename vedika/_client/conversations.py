"""Conversations, memory, usage, batches and questions about a report."""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Union

from .._url_safety import _path_segment
from ..models import QuestionResponse
from .fields import _generation_controls
from .transport import _ClientBase
from .vastu_contracts import _VASTU_UPLOAD_ID


class _ConversationCalls(_ClientBase):
    """Conversations, memory, usage, batches and questions about a report."""

    def ask_vastu_report(
        self,
        question: str,
        report: Optional[Dict[str, Any]] = None,
        *,
        report_ref: Optional[Dict[str, str]] = None,
        plan: Optional[Dict[str, Any]] = None,
        property_id: Optional[str] = None,
        conversation_id: Optional[str] = None,
        language: Optional[str] = None,
        speed: Optional[str] = None,
        version: Optional[str] = None,
        detail: Optional[str] = None,
        max_tokens: Optional[int] = None,
        stop: Optional[Union[str, List[str]]] = None,
        seed: Optional[int] = None,
    ) -> QuestionResponse:
        """
        Ask a question about a Vastu report you already hold, or about a home.

        Pass one of ``report`` (the report body), ``report_ref`` (an uploaded
        report PDF: ``{"type": "upload", "id": upload["uploadId"]}`` from
        ``upload_vastu_report``), ``plan`` (the home itself, as the ``plan`` a
        Vastu call returned; it is checked before the answer) or
        ``property_id`` (a home you saved, with its plan in ``data.plan``).

        Pass the body returned by plan/analyze, plan/report, plan/generate,
        audit or score endpoints (up to 64 KB; drop ``svg``). Birth details are
        not needed. On a follow-up, pass ``conversation_id`` and omit
        ``report``; the conversation's saved report is reused.

        The answer-length controls are the same as on ``ask_question``:
        ``detail`` ("brief", "standard" or "detailed"), ``max_tokens`` (sent as
        ``maxTokens``) and ``stop`` (one string or a list, 8,192 bytes together). Leave
        ``speed``, ``version`` and ``seed`` out: they belong to levels that are
        retired. Each is sent only when you set it; the API refuses an
        unsupported control before billing.

        Returns:
            QuestionResponse whose ``vastu_context`` lists the report rows the
            answer may cite and the ones it did cite.

        Example:
            >>> report = client.vastu("plan/analyze", {...})
            >>> first = client.ask_vastu_report("What should I fix first?", report)
            >>> client.ask_vastu_report("And the kitchen?",
            ...                         conversation_id=first.conversation_id)
        """
        about = [given for given in (report, report_ref, plan, property_id) if given is not None]
        if len(about) > 1:
            raise ValueError("ask_vastu_report takes exactly one of report, report_ref, plan or property_id")
        if report_ref is not None and not (
            isinstance(report_ref, Mapping)
            and report_ref.get("type") == "upload"
            and isinstance(report_ref.get("id"), str)
            and _VASTU_UPLOAD_ID.match(report_ref["id"])
        ):
            raise ValueError('report_ref must be {"type": "upload", "id": "vup_..."} from upload_vastu_report')
        if not about and not conversation_id:
            raise ValueError(
                "ask_vastu_report needs a report, a report_ref, a plan, a property_id or a conversation_id that already holds one"
            )
        data: Dict[str, Any] = {"question": question}
        if language or self.language:
            data["language"] = language or self.language
        if report is not None:
            data["vastuContext"] = {"report": report}
        if report_ref is not None:
            data["vastuContext"] = {"reportRef": {"type": report_ref["type"], "id": report_ref["id"]}}
        if plan is not None:
            data["vastuContext"] = {"plan": plan}
        if property_id is not None:
            data["vastuContext"] = {"propertyId": property_id}
        if conversation_id is not None:
            data["conversationId"] = conversation_id
        data.update(_generation_controls(speed, version, detail, max_tokens, stop, seed))
        result = self._request("POST", "/api/v1/astrology/query", data=data)
        return QuestionResponse.from_dict(result)

    def get_conversations(self, limit: Optional[int] = None, cursor: Optional[str] = None) -> Dict[str, Any]:
        """List recent active conversations, ordered by last activity.

        The server defaults to 10 results. Limit accepts 1..100.
        Pass data.nextCursor to continue, including after an empty page; stop at null.
        data.paginationAvailable=false means the serving backend cannot continue.
        Activity can change between calls; the listing is not a snapshot.
        """
        if limit is not None and (type(limit) is not int or not 1 <= limit <= 100):
            raise ValueError("limit must be an integer between 1 and 100")
        if cursor is not None and (not isinstance(cursor, str) or not 1 <= len(cursor) <= 2048):
            raise ValueError("cursor must be a non-empty string of at most 2048 characters")
        params = {} if limit is None else {"limit": limit}
        if cursor is not None:
            params["cursor"] = cursor
        return self._request("GET", "/api/v1/conversations", params=params or None)

    def get_conversation(self, conversation_id: str) -> Dict[str, Any]:
        """Get one conversation with its messages.

        Args:
            conversation_id: The conversation ID (from ``completed.conversationId``)

        The result carries ``hasSummarizedContext`` when older turns were
        condensed to keep the whole chat in reach.
        """
        from ..exceptions import InvalidInputError

        if not isinstance(conversation_id, str) or not conversation_id or "/" in conversation_id:
            raise InvalidInputError("conversation_id must be a non-empty id")
        return self._request("GET", f"/api/v1/conversations/{_path_segment('conversation_id', conversation_id)}")

    def delete_conversation(self, conversation_id: str) -> None:
        """Delete a conversation.

        Args:
            conversation_id: The conversation ID to delete
        """
        self._request("DELETE", f"/api/v1/conversations/{_path_segment('conversation_id', conversation_id)}")

    def extend_conversation(self, conversation_id: str, hours: int = 24) -> None:
        """Keep a conversation for that many hours more, 1 to 8760. Free.

        One that has already expired is not reopened: the error's code is
        ``CONVERSATION_EXPIRED``.
        """
        self._request(
            "POST",
            f"/api/v1/conversations/{_path_segment('conversation_id', conversation_id)}/extend",
            data={"hours": hours},
        )

    def compact_conversation(self, conversation_id: str) -> Dict[str, Any]:
        """Make the older messages of a long conversation into a summary now. Free.

        The API does it by itself when a conversation needs it. ``reason`` is
        ``compacted``, ``nothing_to_compact``, ``not_available``, ``running`` (the
        summary is still being made) or ``failed``.
        """
        return self._request(
            "POST", f"/api/v1/conversations/{_path_segment('conversation_id', conversation_id)}/compact"
        )

    def get_memory(self, memory_user_id: str) -> Dict[str, Any]:
        """Read what is saved for one of your end users. Free.

        ``memory_user_id`` is the id you send with their questions. Returns
        ``memoryUserId``, ``text`` and ``updatedAt``. A 404 with code
        ``MEMORY_NOT_FOUND`` means nothing is saved.
        """
        return self._request("GET", f"/api/v1/memory/{_path_segment('memory_user_id', memory_user_id)}")

    def replace_memory(self, memory_user_id: str, text: str) -> Dict[str, Any]:
        """Replace what is saved for one of your end users, up to 6,000 characters. Free.

        Cross-chat memory must be on for the key (dashboard, AI defaults).
        """
        return self._request(
            "PUT", f"/api/v1/memory/{_path_segment('memory_user_id', memory_user_id)}", data={"text": text}
        )

    def delete_memory(self, memory_user_id: str) -> Dict[str, Any]:
        """Delete what is saved for one of your end users. Free, and works with memory off too.

        Returns ``memoryUserId`` and ``deleted`` (False when nothing was saved).
        """
        return self._request("DELETE", f"/api/v1/memory/{_path_segment('memory_user_id', memory_user_id)}")

    def get_usage(self) -> Dict[str, Any]:
        """Get wallet usage and balance."""
        return self._request("GET", "/api/v1/usage/wallet")

    def batch_process(
        self,
        queries: list[Dict[str, Any]]
    ) -> list[QuestionResponse]:
        """
        Process multiple queries in batch for efficiency.

        Args:
            queries: List of query dictionaries with 'question' and 'birth_details'

        Returns:
            List of QuestionResponse objects
        """
        results = []
        for query in queries:
            response = self.ask_question(
                question=query["question"],
                birth_details=query["birth_details"],
                language=query.get("language")
            )
            results.append(response)

        return results
