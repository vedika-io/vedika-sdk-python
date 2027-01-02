"""The shapes of the voice calls, saved agents, voices and speech models.

They are plain dicts at run time; these types tell an editor what the keys are.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict


class _VoiceCallRecord(TypedDict):
    id: str
    keyId: str
    agentId: Optional[str]
    tier: str
    voice: str
    model: str
    conversationId: str
    language: Optional[str]
    startedAt: str
    endedAt: Optional[str]
    seconds: Optional[int]
    endReason: Optional[str]
    turnCount: int
    keptUntil: str
    chargedCents: Optional[int]


class VoiceCallSummary(_VoiceCallRecord):
    """A past call as the list shows it, without its words."""

    waitMs: Optional[int]
    longestWaitMs: Optional[int]
    interruptedTurns: int


class VoiceCallTimings(TypedDict, total=False):
    turnEnd: int
    firstWords: int
    firstSound: int


class VoiceChargeParts(TypedDict):
    """What a charge is made of, at the exact prices in US dollars. The wallet moves in whole cents and carries the rest."""

    answerUsd: float
    heardUsd: float
    spokenUsd: float


class _VoiceCallTool(TypedDict):
    name: str


class VoiceCallTool(_VoiceCallTool, total=False):
    """A tool of your own that an answer used."""

    ok: bool


class _VoiceCallTurn(TypedDict):
    at: str
    question: str
    answer: str
    language: str
    waitMs: Optional[int]
    interrupted: bool
    requestId: str
    chargedCents: Optional[int]


class VoiceCallTurn(_VoiceCallTurn, total=False):
    """One question and answer. The keys below are left out when there is nothing to say."""

    questionStartedAt: str
    questionEndedAt: str
    answerStartedAt: str
    answerEndedAt: str
    timings: VoiceCallTimings
    tools: List[VoiceCallTool]
    ownAi: bool
    chargedParts: VoiceChargeParts


class _VoiceCall(_VoiceCallRecord):
    turns: List[VoiceCallTurn]


class VoiceCall(_VoiceCall, total=False):
    """One past call with its words."""

    chargedParts: VoiceChargeParts


class _VoiceCallPage(TypedDict):
    calls: List[VoiceCallSummary]
    nextCursor: Optional[str]


class VoiceCallPage(_VoiceCallPage, total=False):
    """A page of past calls, newest first."""

    searchedUntil: Optional[str]


class VoiceCallDeleted(TypedDict):
    id: str
    deleted: bool


class VoicePronunciation(TypedDict):
    word: str
    sayAs: str


class VoiceAgent(TypedDict):
    """A saved voice agent as the API shows it."""

    id: str
    name: Optional[str]
    identity: str
    toneDirectives: List[str]
    voice: Optional[str]
    model: Optional[str]
    speed: Optional[float]
    stability: Optional[float]
    volume: Optional[float]
    firstWords: Optional[str]
    finishFirstWords: bool
    finishAnswers: bool
    patient: bool
    hangUpAfterSeconds: Optional[int]
    maxCallSeconds: Optional[int]
    pronunciations: List[VoicePronunciation]
    variables: Dict[str, str]
    enabled: bool
    createdAt: Optional[str]
    updatedAt: Optional[str]


class VoiceAgentList(TypedDict):
    success: bool
    agents: List[VoiceAgent]
    limit: int


class _VoiceAgentReply(TypedDict):
    success: bool
    agent: VoiceAgent


class VoiceAgentReply(_VoiceAgentReply, total=False):
    """One saved agent; ``warnings`` comes with a create or a change."""

    warnings: List[str]


class VoiceAgentDeleted(TypedDict):
    success: bool


class CallVoice(TypedDict):
    id: str
    name: str
    gender: str
    style: str
    language: str
    tier: str


class VoiceList(TypedDict):
    success: bool
    voices: List[CallVoice]


class CallSpeechModel(TypedDict):
    id: str
    name: str
    tier: str
    default: bool
    languages: List[str]
    speed: bool
    stability: bool
    volume: bool
    about: str


class VoiceModelList(TypedDict):
    success: bool
    models: List[CallSpeechModel]


class VoiceDocument(TypedDict):
    """A saved document, without its words."""

    documentId: str
    name: str
    chars: int
    source: Optional[str]
    createdAt: str
    updatedAt: str


class _VoiceDocumentWithText(VoiceDocument):
    text: str


class VoiceDocumentLimits(TypedDict):
    documents: int
    documentCharacters: int
    agentCharacters: int


class VoiceDocumentList(TypedDict):
    success: bool
    documents: List[VoiceDocument]
    used: int
    limits: VoiceDocumentLimits


class VoiceDocumentReply(TypedDict):
    success: bool
    document: VoiceDocument


class VoiceDocumentText(TypedDict):
    success: bool
    document: _VoiceDocumentWithText


class VoiceDocumentDeleted(TypedDict):
    success: bool


class _VoiceAgentTool(TypedDict):
    name: str
    inputSchema: Dict[str, Any]


class VoiceAgentTool(_VoiceAgentTool, total=False):
    """One thing your own system can do for an agent."""

    description: str


class VoiceAgentToolsSaved(TypedDict):
    enabled: bool
    address: str
    list: "List[VoiceAgentTool]"


class _VoiceAgentToolsReply(TypedDict):
    success: bool
    tools: VoiceAgentToolsSaved


class VoiceAgentToolsReply(_VoiceAgentToolsReply, total=False):
    """``secret`` is there only on the save that made it: keep it, and do not log it."""

    secret: str


class VoiceAgentOwnAi(TypedDict):
    enabled: bool
    address: str


class _VoiceAgentOwnAiReply(TypedDict):
    success: bool
    ownAi: VoiceAgentOwnAi


class VoiceAgentOwnAiReply(_VoiceAgentOwnAiReply, total=False):
    """``secret`` is there only on the save that made it: keep it, and do not log it."""

    secret: str


class VoiceAgentTurnedOff(TypedDict):
    success: bool
    enabled: bool


class VoiceWebsiteLimits(TypedDict):
    callSeconds: int
    dayMinutes: int


class VoiceWebsiteLimitsReply(TypedDict):
    success: bool
    websiteLimits: VoiceWebsiteLimits
