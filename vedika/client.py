"""
Vedika API Client
Main client class for interacting with the Vedika Astrology API. Its calls are in _client/, one file per subject.
"""

from __future__ import annotations

# Everything this module has always held can still be imported from here. The names the class below
# does not use are kept for callers that read them from this module.
import os  # noqa: F401
import re  # noqa: F401
import time  # noqa: F401
import uuid  # noqa: F401
from enum import Enum  # noqa: F401
from typing import Dict, Any, Optional, Iterator, List, Mapping, TypedDict, Literal, Union, overload, cast, TYPE_CHECKING  # noqa: F401
import requests  # noqa: F401
from requests.adapters import HTTPAdapter  # noqa: F401

from .models import (  # noqa: F401
    QuestionResponse,
    BirthChart,
    DashaResponse,
    CompatibilityResponse,
    YogaResponse,
    DoshaResponse,
    MuhurthaResponse,
    NumerologyResponse,
    VoiceResponse,
    TarotCard,
    TarotReading,
    SpreadList,
    ChineseZodiac,
    BaZiChart,
    KuaResult,
    Hexagram,
    Crystal,
    BodyGraph,
    HDType,
    MatchResult,
    DoshaMatchResult,
    MantraResult,
    DeityResult,
    PastLifeResult,
    DailyBundle,
    AllDashaResult,
    HealthResult,
    CareerResult,
    normalize_western_relationship,
)
from ._url_safety import _is_loopback_host, _path_segment  # noqa: F401
from .exceptions import (  # noqa: F401
    VedikaAPIError,
    AuthenticationError,
    RateLimitError,
    DailyLimitError,
    InsufficientCreditsError,
    SubscriptionExpiredError,
    ValidationError,
    ProUltraUnavailableError,
    OutputBudgetExhaustedError,
    QuestionErrorCode,
)
from ._client.charts import _ChartCalls
from ._client.conversations import _ConversationCalls
from ._client.errors import (  # noqa: F401
    _NON_RETRYABLE_429_CODES,
    _error_body,
    _error_code,
    _number,
    _raise_api_error,
    _refuse_redirect,
    _retry_after_seconds,
)
from ._client.families import _FamilyCalls
from ._client.fields import _generation_controls, _offset_from_datetime, _v2_list, _v2_payload  # noqa: F401
from ._client.transport import (  # noqa: F401
    _BODY_IDENTITY_SCAN_OPS,
    _HEADER_KEY,
    _IDEMPOTENCY_HEADER_NAMES,
    _NO_IDEMPOTENCY,
    _RETRYABLE_SERVER_STATUSES,
    _RETRY_SAFE_METHODS,
    _VedikaSession,
    _body_retry_key,
    _is_vedika_host,
    _uses_body_identity,
)
from ._client.vastu import _VastuCalls
from ._client.vastu_contracts import (  # noqa: F401
    VastuOperation,
    _VASTU_JOB_ID,
    _VASTU_JOB_PATH,
    _VASTU_OPERATION_CONTRACTS,
    _VASTU_UPLOAD_ID,
    _VASTU_UPLOAD_KEY,
    _is_vastu_get_path,
    _vastu_job_id,
)
from ._client.vastu_property import _VastuPropertyCalls
from ._client.voice import _VoiceCalls
from ._questions import _QuestionMixin
from ._sse import iter_sse_data  # noqa: F401
from .palmistry import PalmistryDomain  # noqa: F401
from .voice_call import VoiceCallMixin, voice_form_data, voice_headers  # noqa: F401
from ._version import __version__  # noqa: F401


if TYPE_CHECKING:
    # Static checkers see every shape; at run time they load on first use.
    from ._vastu_types import *  # noqa: F401,F403


def _load_shapes():
    """Build the generated shapes (once) and put them in this module's namespace."""
    from . import _vastu_types

    shapes = _vastu_types.exported()
    globals().update(shapes)
    return shapes


def __getattr__(name):
    """Lazy export of the generated Vastu shapes (PEP 562): build them on first use, not at import."""
    if name == "__all__":
        # `from vedika.client import *` asks for __all__ before it reads the module's names. Answer
        # with the public names the module had before the shapes moved out, which loads the shapes.
        _load_shapes()
        return [n for n in globals() if not n.startswith("_") and n != "TYPE_CHECKING"]
    if not name.startswith("__") and name.lstrip("_").startswith("Vastu"):
        shapes = _load_shapes()
        if name in shapes:
            return shapes[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

# Names of this file's own making: `dir()` and `import *` leave them out.
_PLUMBING = frozenset({
    "TYPE_CHECKING", "__getattr__", "__dir__", "_load_shapes", "_PLUMBING",
    "_ChartCalls", "_ConversationCalls", "_FamilyCalls", "_VastuCalls", "_VastuPropertyCalls", "_VoiceCalls",
})


def __dir__():
    """The module's names as they were before the shapes moved out (no lazy-loading plumbing)."""
    from . import _vastu_types

    names = set(globals()) | set(_vastu_types.exported())
    return sorted(names - _PLUMBING)


class VedikaClient(_QuestionMixin, VoiceCallMixin, _VastuCalls, _VastuPropertyCalls, _ChartCalls, _FamilyCalls, _ConversationCalls, _VoiceCalls):
    """
    Main client for the Vedika Astrology API.

    Astrology APIs with structured calculations and conversational readings.

    Args:
        api_key: Your Vedika API key (get one at https://vedika.io/dashboard.html)
        base_url: API base URL (default: production URL). Must be a bare
            ``https://api.vedika.io`` origin on its default port,
            or HTTP loopback for local development. Anything else raises
            ``ValueError`` at construction: pointing the client at a host we do
            not operate sends your live API key there on the first request, so
            it is treated as a credential leak rather than a configuration
            choice. To route through your own gateway, proxy server-side and
            keep the key on your server.
        timeout: Request timeout in seconds (default: 660)
        max_retries: Maximum number of retries for failed requests (default: 3)
        cache_enabled: No effect; caching is automatic (default: True)
        language: Default language for responses. Leave it out and the answer
            comes in the question's own language.
        sandbox: Use the free keyless sandbox (default: False). No API key is
            needed and none is ever sent: ``/v2/astrology/...`` calls are sent
            to ``/sandbox/astrology/...`` on the same origin. Calls that have
            no sandbox route (ask_question, streaming, voice, wallet,
            conversations) raise ``ValueError`` instead of being sent.
        max_retry_wait: Longest pause in seconds the client takes between
            retries (default: 60). A rate limit that asks for a longer wait is
            raised as ``RateLimitError`` instead of being slept on.
        allow_insecure_http: Deprecated and inert. It formerly permitted the API
            key to travel in cleartext to a remote host. Passing ``True`` with a
            non-loopback ``base_url`` now raises rather than silently doing
            nothing, so a caller who thinks they opted in is told they did not.

    Example:
        >>> from vedika import VedikaClient
        >>> client = VedikaClient(api_key="vk_live_...")
        >>> response = client.ask_question(
        ...     question="What are my career prospects?",
        ...     birth_details={"datetime": "1990-06-15T14:30:00+05:30", ...}
        ... )
    """

    VASTU_OPERATIONS = tuple(operation.value for operation in VastuOperation)
    VASTU_OPERATION_CONTRACTS = _VASTU_OPERATION_CONTRACTS
