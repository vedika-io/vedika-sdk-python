"""What a saved voice agent answers from and works with: documents, your system, your own AI."""

from __future__ import annotations

from typing import List, Optional

from .._url_safety import _path_segment
from ..voice_types import (
    VoiceAgentOwnAiReply,
    VoiceAgentTool,
    VoiceAgentToolsReply,
    VoiceAgentTurnedOff,
    VoiceDocumentDeleted,
    VoiceDocumentList,
    VoiceDocumentReply,
    VoiceDocumentText,
    VoiceWebsiteLimitsReply,
)
from .transport import _ClientBase


def _agent_path(agent_id: str) -> str:
    return f"/api/v1/voice/agents/{_path_segment('agent_id', agent_id)}"


def _document_path(agent_id: str, document_id: str) -> str:
    return f"{_agent_path(agent_id)}/documents/{_path_segment('document_id', document_id)}"


def _set(**fields):
    return {name: value for name, value in fields.items() if value is not None}


class _VoiceSetupCalls(_ClientBase):
    """The setup calls of a saved voice agent."""

    def list_voice_agent_documents(self, agent_id: str) -> VoiceDocumentList:
        """The documents of an agent, without their words, and how much room it has."""
        return self._request("GET", f"{_agent_path(agent_id)}/documents")

    def add_voice_agent_document(
        self,
        agent_id: str,
        name: Optional[str] = None,
        text: Optional[str] = None,
        url: Optional[str] = None,
    ) -> VoiceDocumentReply:
        """
        Give an agent a document to look things up in during a call.

        Send ``text`` (with a ``name``) or ``url``, a public https page that is read once. It is
        not sent again after a timeout or a server error, because that could save it twice:
        look in ``list_voice_agent_documents`` before you try again.
        """
        body = _set(name=name, text=text, url=url)
        return self._request("POST", f"{_agent_path(agent_id)}/documents", data=body)

    def get_voice_agent_document(self, agent_id: str, document_id: str) -> VoiceDocumentText:
        """One document with its words."""
        return self._request("GET", _document_path(agent_id, document_id))

    def update_voice_agent_document(
        self,
        agent_id: str,
        document_id: str,
        name: Optional[str] = None,
        text: Optional[str] = None,
        url: Optional[str] = None,
    ) -> VoiceDocumentReply:
        """Write a document again, from ``text`` (with a ``name``) or from ``url``."""
        body = _set(name=name, text=text, url=url)
        return self._request("PUT", _document_path(agent_id, document_id), data=body)

    def delete_voice_agent_document(self, agent_id: str, document_id: str) -> VoiceDocumentDeleted:
        """Delete one document."""
        return self._request("DELETE", _document_path(agent_id, document_id))

    def set_voice_agent_tools(
        self,
        agent_id: str,
        address: str,
        tools: List[VoiceAgentTool],
        new_secret: Optional[bool] = None,
    ) -> VoiceAgentToolsReply:
        """
        Connect your own system: the agent asks your server during a call.

        ``address`` is a public https address. Each tool has a ``name``, a ``description`` of
        when to do it and an ``inputSchema``. The signing ``secret`` comes only with the first
        save, and with ``new_secret=True``. Keep it, and do not log it. If an answer was lost,
        save again with ``new_secret=True``.
        """
        body = _set(address=address, tools=tools, newSecret=new_secret)
        return self._request("PUT", f"{_agent_path(agent_id)}/tools", data=body)

    def turn_off_voice_agent_tools(self, agent_id: str) -> VoiceAgentTurnedOff:
        """Turn your own system off for an agent."""
        return self._request("DELETE", f"{_agent_path(agent_id)}/tools")

    def set_voice_agent_own_ai(
        self, agent_id: str, address: str, new_secret: Optional[bool] = None
    ) -> VoiceAgentOwnAiReply:
        """
        Let your own AI answer an agent's calls.

        The signing ``secret`` comes only with the first save, and with ``new_secret=True``.
        Keep it, and do not log it. If an answer was lost, save again with ``new_secret=True``.
        """
        body = _set(address=address, newSecret=new_secret)
        return self._request("PUT", f"{_agent_path(agent_id)}/own-ai", data=body)

    def turn_off_voice_agent_own_ai(self, agent_id: str) -> VoiceAgentTurnedOff:
        """Turn your own AI off for an agent."""
        return self._request("DELETE", f"{_agent_path(agent_id)}/own-ai")

    def set_voice_agent_website_limits(
        self, agent_id: str, call_seconds: Optional[int] = None, day_minutes: Optional[int] = None
    ) -> VoiceWebsiteLimitsReply:
        """
        Set the limits of an agent's website button; one left out stays as it is.

        ``call_seconds`` (60 to 600) is the longest one call of a visitor; ``day_minutes``
        (1 to 500) is what all visitors may use in a UTC day. The button itself is set up in
        the dashboard (409 ``VOICE_BUTTON_NOT_SET_UP`` before that).
        """
        body = _set(callSeconds=call_seconds, dayMinutes=day_minutes)
        return self._request("PUT", f"{_agent_path(agent_id)}/website-limits", data=body)
