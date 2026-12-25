"""
Vedika Python SDK
Astrology APIs with structured calculations and conversational readings.
"""

from typing import TYPE_CHECKING

from .client import VedikaClient
from .vastu_room_capture import upload_room_capture, merge_room_captures
from .models import (
    BirthDetails,
    QuestionResponse,
    Citation,
    BirthChart,
    DashaResponse,
    CompatibilityResponse,
    YogaResponse,
    DoshaResponse,
    MuhurthaResponse,
    NumerologyResponse,
    StructuredResponse,
    StructuredResponseSection,
    VoiceResponse,
    VoiceBilling,
    # Additional calculation models
    TarotCard,
    TarotReading,
    SpreadInfo,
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
from .exceptions import (
    VedikaAPIError,
    AuthenticationError,
    InvalidInputError,
    RateLimitError,
    DailyLimitError,
    InsufficientCreditsError,
    SubscriptionExpiredError,
    ValidationError,
    NetworkError,
    ServerError,
    ProUltraUnavailableError,
    OutputBudgetExhaustedError,
    QuestionErrorCode,
    PalmErrorCode,
)
from .palmistry import (
    IMAGE_INPUT_ERROR_CODES,
    encode_question_image,
    PalmistryDomain,
    PalmReading,
    PalmAnswer,
    PalmCompatibility,
    PalmWithChart,
    PalmReportPdf,
    PalmDeleteResult,
    PalmHandPhoto,
    PalmHistoryMessage,
    PalmReportBranding,
    PALM_DEFAULT_TIMEOUT,
    encode_palm_image,
    decode_palm_pdf,
)

from ._question_files import ATTACHMENT_INPUT_ERROR_CODES, encode_question_file
from ._stream import (
    AskOption,
    AskQuestion,
    AskUser,
    FinalAnswer,
    QuestionStream,
    RateLimitInfo,
    StreamEvent,
)
from ._version import __version__
__author__ = "Vedika Intelligence"
__email__ = "support@vedika.io"
__url__ = "https://vedika.io"

__all__ = [
    "IMAGE_INPUT_ERROR_CODES",
    "encode_question_image",
    "ATTACHMENT_INPUT_ERROR_CODES",
    "encode_question_file",
    "VedikaClient",
    # Answer stream
    "QuestionStream",
    "StreamEvent",
    "AskUser",
    "AskQuestion",
    "AskOption",
    "FinalAnswer",
    "RateLimitInfo",
    "BirthDetails",
    "QuestionResponse",
    "Citation",
    "BirthChart",
    "DashaResponse",
    "CompatibilityResponse",
    "YogaResponse",
    "DoshaResponse",
    "MuhurthaResponse",
    "NumerologyResponse",
    "StructuredResponse",
    "StructuredResponseSection",
    "VoiceResponse",
    "VoiceBilling",
    # Additional calculation models
    "TarotCard",
    "TarotReading",
    "SpreadInfo",
    "SpreadList",
    "ChineseZodiac",
    "BaZiChart",
    "KuaResult",
    "Hexagram",
    "Crystal",
    "BodyGraph",
    "HDType",
    "MatchResult",
    "DoshaMatchResult",
    "MantraResult",
    "DeityResult",
    "PastLifeResult",
    "DailyBundle",
    "AllDashaResult",
    "HealthResult",
    "CareerResult",
    "normalize_western_relationship",
    # Room scan
    "upload_room_capture",
    "merge_room_captures",
    # Exceptions
    "VedikaAPIError",
    "AuthenticationError",
    "InvalidInputError",
    "RateLimitError",
    "DailyLimitError",
    "InsufficientCreditsError",
    "SubscriptionExpiredError",
    "ValidationError",
    "NetworkError",
    "ServerError",
    "ProUltraUnavailableError",
    "OutputBudgetExhaustedError",
    "QuestionErrorCode",
    "PalmErrorCode",
    # Palm reading
    "PalmistryDomain",
    "PalmReading",
    "PalmAnswer",
    "PalmCompatibility",
    "PalmWithChart",
    "PalmReportPdf",
    "PalmDeleteResult",
    "PalmHandPhoto",
    "PalmHistoryMessage",
    "PalmReportBranding",
    "PALM_DEFAULT_TIMEOUT",
    "encode_palm_image",
    "decode_palm_pdf",
]

# The generated Vastu shapes load on first use, so `import vedika` does not build over 1,000 TypedDicts
# at import time. `from vedika import VastuDrawingSheetRequest` and `vedika.Vastu...` still work.
_LAZY_VASTU = (
    "VastuWorkflowData",
    "VastuRemediationTaskData",
    "VastuRemediationTasksUpsertRequest",
    "VastuRemediationTasksUpsertResponse",
    "VastuRemediationTasksListRequest",
    "VastuRemediationTasksListResponse",
    "VastuRemediationTasksDeleteRequest",
    "VastuRemediationTasksDeleteResponse",
    "VastuRemediationReassessRequest",
    "VastuRemediationReassessResponse",
    "VastuMerchantCatalogUploadRequest",
    "VastuMerchantCatalogUploadResponse",
    "VastuMerchantCatalogGetRequest",
    "VastuMerchantCatalogGetResponse",
    "VastuMerchantCatalogDeleteRequest",
    "VastuMerchantCatalogDeleteResponse",
    "VastuMerchantRemediesRequest",
    "VastuMerchantRemediesResponse",
    "VastuDrawingSheetRequest",
    "VastuDrawingSheetResponse",
    "VastuDrawingSheetData",
    "VastuWorkspaceRequest",
    "VastuWorkspaceResponse",
    "VastuWorkspaceData",
)

if TYPE_CHECKING:
    from .client import (
        VastuWorkflowData, VastuRemediationTaskData,
        VastuRemediationTasksUpsertRequest, VastuRemediationTasksUpsertResponse,
        VastuRemediationTasksListRequest, VastuRemediationTasksListResponse,
        VastuRemediationTasksDeleteRequest, VastuRemediationTasksDeleteResponse,
        VastuRemediationReassessRequest, VastuRemediationReassessResponse,
        VastuMerchantCatalogUploadRequest, VastuMerchantCatalogUploadResponse,
        VastuMerchantCatalogGetRequest, VastuMerchantCatalogGetResponse,
        VastuMerchantCatalogDeleteRequest, VastuMerchantCatalogDeleteResponse,
        VastuMerchantRemediesRequest, VastuMerchantRemediesResponse,
    )
    from .client import VastuDrawingSheetRequest, VastuDrawingSheetResponse, VastuDrawingSheetData, VastuWorkspaceRequest, VastuWorkspaceResponse, VastuWorkspaceData


def __getattr__(name):
    if name in _LAZY_VASTU:
        from . import client

        value = getattr(client, name)
        globals()[name] = value
        return value
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted((set(globals()) | set(_LAZY_VASTU)) - {"TYPE_CHECKING", "__getattr__", "__dir__", "_LAZY_VASTU"})
