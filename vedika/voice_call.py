"""Live voice call links, and the request fields of a voice question.

``VedikaClient.create_voice_call`` asks the API for a short-lived live voice call link. Your web
or mobile app joins the call's room with the returned ``url`` and ``token``, and the person in
it talks to Vedika by voice. It lives here, with the helpers ``ask_voice`` shares, so the client
module stays one class.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from ._client.transport import _ClientBase

VOICE_CALL_PATH = "/api/v1/voice/call"
VOICE_PERSONA_HEADER = "x-vedika-voice-persona"


def voice_call_body(
    tier: Optional[str] = None,
    language: Optional[str] = None,
    conversation_id: Optional[str] = None,
    birth: Optional[Dict[str, Any]] = None,
    ttl_seconds: Optional[int] = None,
    agent: Optional[str] = None,
    voice: Optional[str] = None,
    model: Optional[str] = None,
    speed: Optional[float] = None,
    stability: Optional[float] = None,
    volume: Optional[float] = None,
    variables: Optional[Dict[str, str]] = None,
    show: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """The JSON body of a live voice call link request: camelCase keys, unset fields left out.

    The API refuses any field it does not know, so only these are ever sent.
    """
    fields = {
        "tier": tier,
        "language": language,
        "conversationId": conversation_id,
        "birth": birth,
        "ttlSeconds": ttl_seconds,
        "agent": agent,
        "voice": voice,
        "model": model,
        "speed": speed,
        "stability": stability,
        "volume": volume,
        "variables": variables,
        "show": show,
    }
    return {name: value for name, value in fields.items() if value is not None}


def voice_agent_body(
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
    pronunciations: Optional[List[Any]] = None,
    variables: Optional[Dict[str, str]] = None,
    enabled: Optional[bool] = None,
    max_call_seconds: Optional[int] = None,
    finish_answers: Optional[bool] = None,
) -> Dict[str, Any]:
    """The JSON body of a saved agent: camelCase keys, unset settings left out."""
    fields = {
        "identity": identity,
        "name": name,
        "toneDirectives": tone_directives,
        "voice": voice,
        "model": model,
        "speed": speed,
        "stability": stability,
        "volume": volume,
        "firstWords": first_words,
        "finishFirstWords": finish_first_words,
        "patient": patient,
        "hangUpAfterSeconds": hang_up_after_seconds,
        "pronunciations": pronunciations,
        "variables": variables,
        "enabled": enabled,
        "maxCallSeconds": max_call_seconds,
        "finishAnswers": finish_answers,
    }
    return {key: value for key, value in fields.items() if value is not None}


def voice_form_data(
    tier: Optional[str] = None,
    birth_details: Optional[Dict[str, Any]] = None,
    partner_birth_details: Optional[Dict[str, Any]] = None,
    language: Optional[str] = None,
    include_daily_context: Optional[bool] = None,
    allow_general: Optional[bool] = None,
    conversation_id: Optional[str] = None,
) -> Dict[str, Any]:
    """The form fields of a voice question; a field left as ``None`` is not sent."""
    data: Dict[str, Any] = {}
    if tier is not None:
        data["tier"] = tier
    if birth_details is not None:
        data["birthDetails"] = json.dumps(birth_details)
    if partner_birth_details is not None:
        data["partnerBirthDetails"] = json.dumps(partner_birth_details)
    if language is not None:
        data["language"] = language
    if include_daily_context is not None:
        data["includeDailyContext"] = str(bool(include_daily_context)).lower()
    if allow_general is not None:
        data["allow_general"] = str(bool(allow_general)).lower()
    if conversation_id is not None:
        data["conversationId"] = conversation_id
    return data


def voice_headers(persona: Optional[str] = None) -> Dict[str, Any]:
    """Headers of a voice question: no JSON content type (the upload sets its own), plus the persona."""
    headers: Dict[str, Any] = {"Content-Type": None}
    if persona is not None:
        headers[VOICE_PERSONA_HEADER] = persona
    return headers


class VoiceCallMixin(_ClientBase):
    """The live voice call link method of ``VedikaClient``."""

    def create_voice_call(
        self,
        tier: Optional[str] = None,
        language: Optional[str] = None,
        conversation_id: Optional[str] = None,
        birth: Optional[Dict[str, Any]] = None,
        ttl_seconds: Optional[int] = None,
        agent: Optional[str] = None,
        voice: Optional[str] = None,
        model: Optional[str] = None,
        speed: Optional[float] = None,
        stability: Optional[float] = None,
        volume: Optional[float] = None,
        variables: Optional[Dict[str, str]] = None,
        show: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Make a live voice call link.

        Call this from your backend with your API key, and pass the returned ``url`` and
        ``token`` to your web or mobile app, which joins the call's room with them. The person
        in the room talks to Vedika by voice until the link expires. Making a link is free; each
        spoken turn is billed like a voice question. A key may hold 3 live links at once: a
        fourth is refused with 429 ``VOICE_CALL_LIMIT`` until one expires.

        Args:
            tier: Voice tier identifier from the current API catalog (default: the standard tier)
            language: Language code such as ``"hi"`` or ``"en-IN"`` (auto-detected when omitted)
            conversation_id: Continue an existing voice conversation
            birth: Birth details (datetime, latitude, longitude) for chart-bound answers
            ttl_seconds: How long the link works, 60 to 3600 (default 1800)
            agent: Id of a saved agent of your account
            voice: Voice id from ``GET /api/v1/voice/voices``; it names its tier
            model: Speech model id from ``GET /api/v1/voice/models``
            speed: 0.7 to 1.2, 1 is the usual pace; only for a model that offers it
            stability: 0 to 1, lower is livelier and higher is steadier; only for a model that
                offers it
            volume: 0.5 to 2, 1 is the usual loudness; only for a model that offers it
            variables: Your own text for the ``{{name}}`` places of the agent, by name. Needs
                ``agent``
            show: What your app can draw beside an answer: ``"chart"``, ``"card"`` or both. The
                AI draws one when it helps, and the browser client hands it to ``onShown``

        Returns:
            The link: ``url``, ``token``, ``room``, ``expiresAt`` and ``tier``. Treat the token
            as a credential and do not log it.
        """
        body = voice_call_body(
            tier, language, conversation_id, birth, ttl_seconds, agent, voice, model, speed,
            stability, volume, variables, show,
        )
        return self._request("POST", VOICE_CALL_PATH, data=body)
