"""A spoken question, the price of voice, past calls, saved agents, voices and speech models."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .._url_safety import _path_segment
from ..models import VoiceResponse
from ..voice_call import voice_agent_body, voice_form_data, voice_headers
from ..voice_types import (
    VoiceAgentDeleted,
    VoiceAgentList,
    VoiceAgentReply,
    VoiceCall,
    VoiceCallDeleted,
    VoiceCallPage,
    VoiceList,
    VoiceModelList,
    VoicePronunciation,
)
from .errors import _raise_api_error, _refuse_redirect
from .voice_setup import _VoiceSetupCalls


class _VoiceCalls(_VoiceSetupCalls):
    """The voice calls of the client, apart from the live call link."""

    def ask_voice(
        self,
        audio: Any,
        tier: Optional[str] = None,
        birth_details: Optional[Dict[str, Any]] = None,
        partner_birth_details: Optional[Dict[str, Any]] = None,
        language: Optional[str] = None,
        include_daily_context: Optional[bool] = None,
        allow_general: Optional[bool] = None,
        conversation_id: Optional[str] = None,
        audio_mime: str = "audio/wav",
        persona: Optional[str] = None,
    ) -> VoiceResponse:
        """
        Send a voice query (multipart audio upload).

        Branches on response Content-Type:
        - ``audio/wav``: binary TTS audio, metadata parsed
          from ``X-Vedika-Voice-Meta`` base64 header. Returns a
          VoiceResponse with ``audio=<bytes>`` and ``is_fallback=False``.
        - ``application/json``: TTS failed, text-only fallback. Returns a
          VoiceResponse with ``audio=None``, ``is_fallback=True``, and
          ``response_text=<narrated answer>``.

        Args:
            audio: File-like object, raw bytes, or file path string
            tier: ``vedika-voice-turbo`` or ``vedika-voice-expressive``. Send it
                in new code; omitted, nothing is sent and the legacy price applies.
            birth_details: Required for chart-bound questions unless
                allow_general=True
            partner_birth_details: For synastry / compatibility voice
            language: ISO 639-1 hint (auto-detected when omitted)
            include_daily_context: Deprecated. The server reads the field and nothing uses
                it: the AI agent that answers looks up today's panchang itself when a
                question needs it. It is still sent.
            allow_general: Bypass chart-bound gate for theory Qs
            conversation_id: Continue an existing voice conversation
            audio_mime: MIME type of the audio blob (default audio/wav)
            persona: Voice persona id (the tier's default voice when omitted)

        Returns:
            VoiceResponse
        """
        import base64
        import contextlib
        import json as _json

        with contextlib.ExitStack() as stack:
            # Normalize audio input to (name, fileobj-or-bytes, mime) tuple.
            if hasattr(audio, "read"):
                audio_tuple = ("audio", audio, audio_mime)
            elif isinstance(audio, (bytes, bytearray)):
                audio_tuple = ("audio", bytes(audio), audio_mime)
            elif isinstance(audio, str):
                # File path
                audio_tuple = ("audio", stack.enter_context(open(audio, "rb")), audio_mime)
            else:
                raise ValueError(
                    "audio must be a file-like object, bytes, or a file path string"
                )

            files = {"audio": audio_tuple}
            data = voice_form_data(
                tier, birth_details, partner_birth_details, language,
                include_daily_context, allow_general, conversation_id,
            )

            if self.sandbox:
                self._sandbox_endpoint("/api/v1/voice")
            url = f"{self.base_url}/api/v1/voice"
            # Route through self.session (a _VedikaSession) so redirects are never
            # followed — a top-level requests.post() would follow a 307 and resend
            # the private body to another origin. Content-Type:
            # None drops the session's JSON default so requests sets the multipart
            # boundary; the session still supplies auth headers. The call carries a
            # retry key like every billed call, and is made once, never resent.
            response = self.session.post(
                url,
                files=files,
                data=data,
                headers={**voice_headers(persona), **(self._retry_key_headers() or {})},
                timeout=self.timeout,
            )

            _refuse_redirect(response)
            if response.status_code >= 400:
                _raise_api_error(response, self.api_key)

            content_type = response.headers.get("Content-Type", "")

            if "application/json" in content_type:
                # TTS fallback path
                return VoiceResponse.from_json(response.json())

            # Binary audio path (audio/wav)
            meta_header = response.headers.get("X-Vedika-Voice-Meta")
            meta: Dict[str, Any] = {}
            if meta_header:
                try:
                    meta = _json.loads(base64.b64decode(meta_header).decode("utf-8"))
                except Exception:
                    meta = {}
            return VoiceResponse.from_binary(response.content, meta)

    def get_voice_pricing(self) -> Dict[str, Any]:
        """
        Get voice pricing tiers, rate limits, and language support.

        Gated to Business + Enterprise plans. Returns 403 VOICE_PLAN_REQUIRED
        for lower tiers.
        """
        return self._request("GET", "/api/v1/voice/pricing")

    # Past calls, saved agents, voices and speech models. All are free of charge.

    def list_voice_calls(
        self,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        agent_id: Optional[str] = None,
        key_id: Optional[str] = None,
        language: Optional[str] = None,
        tier: Optional[str] = None,
        end_reason: Optional[str] = None,
        q: Optional[str] = None,
        min_wait_ms: Optional[int] = None,
        interrupted: Optional[bool] = None,
    ) -> VoiceCallPage:
        """
        Your past voice calls, newest first, without their words.

        Read on with ``nextCursor``, sending the same filters, until it is None. A read-only
        key cannot use it (403 ``KEY_SCOPE_DENIED``).

        Args:
            limit: Calls on a page, 1 to 50 (default 20)
            cursor: The ``nextCursor`` of the page before
            from_date: First day, as YYYY-MM-DD (UTC); sent as ``from``
            to_date: Last day, as YYYY-MM-DD (UTC), included; sent as ``to``
            agent_id: Calls of one saved agent; ``"none"`` for calls that named no agent
            key_id: Calls made with one API key
            language: Calls whose last question was in this language, such as ``"hi"``
            tier: ``vedika-voice-turbo`` or ``vedika-voice-expressive``
            end_reason: ``caller-left``, ``idle``, ``link-expired``, ``refused`` or ``failed``
            q: Calls in which either side said these words, in any script
            min_wait_ms: Calls with an answer that took at least this long to begin
            interrupted: True for calls in which the caller spoke over an answer
        """
        params = {
            "limit": limit,
            "cursor": cursor,
            "from": from_date,
            "to": to_date,
            "agentId": agent_id,
            "keyId": key_id,
            "language": language,
            "tier": tier,
            "endReason": end_reason,
            "q": q,
            "minWaitMs": min_wait_ms,
            "interrupted": "1" if interrupted else None,
        }
        params = {name: value for name, value in params.items() if value is not None}
        return self._request("GET", "/api/v1/voice/calls", params=params)

    def get_voice_call(self, call_id: str) -> VoiceCall:
        """One past call with every question and answer. Its id is the ``room`` of its link."""
        return self._request("GET", f"/api/v1/voice/calls/{_path_segment('call_id', call_id)}")

    def delete_voice_call(self, call_id: str) -> VoiceCallDeleted:
        """Delete one past call and its words. A running call cannot be deleted."""
        return self._request("DELETE", f"/api/v1/voice/calls/{_path_segment('call_id', call_id)}")

    def list_voice_agents(self) -> VoiceAgentList:
        """The saved voice agents of your account, and the most it can keep."""
        return self._request("GET", "/api/v1/voice/agents")

    def get_voice_agent(self, agent_id: str) -> VoiceAgentReply:
        """One saved voice agent."""
        return self._request("GET", f"/api/v1/voice/agents/{_path_segment('agent_id', agent_id)}")

    def create_voice_agent(
        self,
        identity: str,
        name: Optional[str] = None,
        tone_directives: Optional[List[str]] = None,
        voice: Optional[str] = None,
        model: Optional[str] = None,
        speed: Optional[float] = None,
        stability: Optional[float] = None,
        volume: Optional[float] = None,
        first_words: Optional[str] = None,
        finish_first_words: Optional[bool] = None,
        patient: Optional[bool] = None,
        hang_up_after_seconds: Optional[int] = None,
        pronunciations: Optional[List[VoicePronunciation]] = None,
        variables: Optional[Dict[str, str]] = None,
        enabled: Optional[bool] = None,
        max_call_seconds: Optional[int] = None,
        finish_answers: Optional[bool] = None,
    ) -> VoiceAgentReply:
        """
        Save a new voice agent. Send its id as ``agent`` to ``create_voice_call``.

        Needs the Business, Enterprise or Flagship plan. A setting left out is not sent.

        It is not sent again after a timeout or a server error, because that could save a
        second agent: look in ``list_voice_agents`` before you try again.

        Args:
            identity: Who the agent is and how it treats people
            name: Up to 80 characters
            tone_directives: Up to 4 short instructions about its manner
            voice: A voice id from ``list_voices``
            model: A speech model id from ``list_voice_models``
            speed: 0.7 to 1.2, only on a model that has it
            stability: 0 to 1, only on a model that has it
            volume: 0.5 to 2, only on a model that has it
            first_words: What it says when a call starts; left out, it waits for the caller
            finish_first_words: The first words are said to the end
            patient: It waits through longer pauses before it answers
            hang_up_after_seconds: Ends a quiet call after this long, 30 to 600 (usual 180)
            max_call_seconds: The longest one call can be, 60 to 3600 seconds
            finish_answers: Everything it says is said to the end, and what is said while it
                speaks is not heard: for a noisy place or a loudspeaker
            pronunciations: Up to 20 of ``{"word": ..., "sayAs": ...}``
            variables: The usual value of each ``{{name}}`` the agent's texts use
            enabled: False: no new call link can name it
        """
        body = voice_agent_body(
            identity, name, tone_directives, voice, model, speed, stability, volume, first_words,
            finish_first_words, patient, hang_up_after_seconds, pronunciations, variables, enabled,
            max_call_seconds, finish_answers,
        )
        return self._request("POST", "/api/v1/voice/agents", data=body)

    def update_voice_agent(
        self,
        agent_id: str,
        identity: str,
        name: Optional[str] = None,
        tone_directives: Optional[List[str]] = None,
        voice: Optional[str] = None,
        model: Optional[str] = None,
        speed: Optional[float] = None,
        stability: Optional[float] = None,
        volume: Optional[float] = None,
        first_words: Optional[str] = None,
        finish_first_words: Optional[bool] = None,
        patient: Optional[bool] = None,
        hang_up_after_seconds: Optional[int] = None,
        pronunciations: Optional[List[VoicePronunciation]] = None,
        variables: Optional[Dict[str, str]] = None,
        enabled: Optional[bool] = None,
        max_call_seconds: Optional[int] = None,
        finish_answers: Optional[bool] = None,
    ) -> VoiceAgentReply:
        """
        Replace a saved agent.

        Send every setting: one left out goes back to its usual value, only ``enabled`` stays
        as it is. The arguments are those of ``create_voice_agent``.
        """
        path = f"/api/v1/voice/agents/{_path_segment('agent_id', agent_id)}"
        body = voice_agent_body(
            identity, name, tone_directives, voice, model, speed, stability, volume, first_words,
            finish_first_words, patient, hang_up_after_seconds, pronunciations, variables, enabled,
            max_call_seconds, finish_answers,
        )
        return self._request("PUT", path, data=body)

    def delete_voice_agent(self, agent_id: str) -> VoiceAgentDeleted:
        """Delete a saved agent. It is taken off a website it answers on, for good."""
        return self._request("DELETE", f"/api/v1/voice/agents/{_path_segment('agent_id', agent_id)}")

    def list_voices(self) -> VoiceList:
        """The voices of both tiers a call can speak with."""
        return self._request("GET", "/api/v1/voice/voices")

    def list_voice_models(self) -> VoiceModelList:
        """The speech models of both tiers, their languages and what can be changed."""
        return self._request("GET", "/api/v1/voice/models")
