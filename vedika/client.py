"""
Vedika API Client
Main client class for interacting with the Vedika Astrology API.
"""

from __future__ import annotations

import os
import re
import time
import uuid
from enum import Enum
from typing import Dict, Any, Optional, Iterator, List, Mapping, TypedDict, Literal, Union, overload, cast, TYPE_CHECKING  # noqa: F401
import requests
from requests.adapters import HTTPAdapter

from .models import (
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
from .exceptions import (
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
from ._idempotency import certified_headers
from ._sse import iter_sse_data
from .palmistry import PalmistryDomain
from .voice_call import VoiceCallMixin, voice_form_data, voice_headers
from ._version import __version__


if TYPE_CHECKING:
    # Static checkers see every shape; at run time they load on first use.
    from . import _vastu_types as _shapes
    from ._vastu_types import *  # noqa: F401,F403
else:

    class _LazyShapes:
        """What `_shapes` is at run time: `_shapes.VastuX` builds the shapes when it is first read.

        Every annotation in this module names a shape as `_shapes.VastuX`, so evaluating a hint
        (typing.get_type_hints, inspect.signature(eval_str=True)) finds `_shapes` in this
        module's namespace and gets the real class, with no shape used first. A bare `VastuX` would
        raise NameError there: a function's global lookup never reaches the module `__getattr__`.
        """

        def __getattr__(self, name):
            if not name.startswith("__"):
                shapes = _load_shapes()
                if name in shapes:
                    return shapes[name]
            raise AttributeError(f"module 'vedika._vastu_types' has no attribute {name!r}")

    _shapes = _LazyShapes()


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


_PLUMBING = frozenset({"TYPE_CHECKING", "__getattr__", "__dir__", "_LazyShapes", "_shapes", "_load_shapes", "_PLUMBING"})


def __dir__():
    """The module's names as they were before the shapes moved out (no lazy-loading plumbing)."""
    from . import _vastu_types

    names = set(globals()) | set(_vastu_types.exported())
    return sorted(names - _PLUMBING)


class VastuOperation(str, Enum):
    REMEDIATION_TASKS_UPSERT = "remediation/tasks/upsert"
    REMEDIATION_TASKS_LIST = "remediation/tasks/list"
    REMEDIATION_TASKS_DELETE = "remediation/tasks/delete"
    REMEDIATION_REASSESS = "remediation/reassess"
    MERCHANT_CATALOG_UPLOAD = "merchant/catalog/upload"
    MERCHANT_CATALOG_GET = "merchant/catalog/get"
    MERCHANT_CATALOG_DELETE = "merchant/catalog/delete"
    MERCHANT_REMEDIES = "merchant/remedies"

    PLAN_COMPARE_VERSIONS = "plan/compare-versions"
    RECEIPT_VERIFY = "receipt/verify"
    RULES_VERSIONS = "rules/versions"
    PORTFOLIO_SEARCH = "portfolio/search"
    PORTFOLIO_COMPARE = "portfolio/compare"
    PORTFOLIO_ANALYTICS = "portfolio/analytics"
    PORTFOLIO_USAGE = "portfolio/usage"
    PORTFOLIO_USAGE_EXPORT = "portfolio/usage/export"
    PORTFOLIO_BUDGETS_SET = "portfolio/budgets/set"
    PORTFOLIO_BUDGETS_GET = "portfolio/budgets/get"
    DRAWING_SHEET = "report/drawing-sheet"
    PROPERTIES_CREATE = "properties/create"
    PROPERTIES_UPDATE = "properties/update"
    PROPERTIES_COLLABORATION_GET = "properties/collaboration/get"
    PROPERTIES_COLLABORATION_INVITE = "properties/collaboration/invite"
    PROPERTIES_COLLABORATION_REVOKE = "properties/collaboration/revoke"
    PROPERTIES_COLLABORATION_MEMBERS = "properties/collaboration/members"
    PROPERTIES_COLLABORATION_COMMENT = "properties/collaboration/comment"
    PROPERTIES_COLLABORATION_REVIEW = "properties/collaboration/review"
    PROPERTIES_COLLABORATION_UPDATE = "properties/collaboration/update"
    PROPERTIES_ACTIVITY_LIST = "properties/activity/list"
    PROPERTIES_ACTIVITY_EXPORT = "properties/activity/export"
    PROPERTIES_GET = "properties/get"
    PROPERTIES_LIST = "properties/list"
    PROPERTIES_DELETE = "properties/delete"
    PROPERTIES_LINK_SCAN = "properties/link-scan"
    ARCHIVE_TIER = "archive/tier"
    ARCHIVE_EXPORT = "archive/export"
    ARCHIVE_DELETE = "archive/delete"
    ARCHIVE_SUMMARY = "archive/summary"
    FEED_LISTINGS = "feed/listings"
    QUOTE_CALCULATE = "quote/calculate"

    """One member per mounted logical Vastu route; URL aliases are not duplicated."""
    SCANS_TIMELAPSE = "scans/timelapse"
    SCANS_DELETE = "scans/delete"
    SCANS_LIST = "scans/list"
    SCANS_RETRIEVE = "scans/retrieve"
    SCANS_SAVE = "scans/save"
    AR_DEITY_ICONS = "ar/deity-icons"
    AR_CAPTURE_MERGE = "ar/capture-merge"
    PLOT_FROM_SURVEY = "plot/from-survey"
    AR_ROOM_CAPTURE = "ar/room-capture"
    AR_ATTESTATION_CHALLENGE = "ar/attestation/challenge"
    AR_YANTRA_MESHES = "ar/yantra-meshes"
    AR_ZONE_TEXTURES = "ar/zone-textures"
    AR_ANCHOR_RECOMMENDATIONS = "ar/anchor-recommendations"
    AR_HEATMAP_RASTER = "ar/heatmap-raster"
    AR_SCAN_QUALITY = "ar/scan-quality"
    AR_TRUE_NORTH_CALIBRATE = "ar/true-north-calibrate"
    ASSESSMENTS = "assessments"
    ASSESSMENTS_BATCH = "assessments/batch"
    AUDIT_FLOOR_PLAN = "audit/floor-plan"
    AUDIT_FLOOR_PLAN_DETAILED = "audit/floor-plan-detailed"
    AUDIT_SINGLE_ROOM = "audit/single-room"
    COMPARE_BEFORE_AFTER_REMEDY = "compare/before-after-remedy"
    COMPOUND_WALL_ANALYSIS = "compound/wall-analysis"
    DIRECTION_AUSPICIOUS_FACING = "direction/auspicious-facing"
    DIRECTION_CORRECT = "direction/correct"
    DIRECTION_DECLINATION = "direction/declination"
    DIRECTION_SUN_PATH = "direction/sun-path"
    DIRECTION_ZONE_FROM_BEARING = "direction/zone-from-bearing"
    ELEMENTS_BALANCE_SUGGEST = "elements/balance-suggest"
    ELEMENTS_DISTRIBUTION = "elements/distribution"
    ENTRANCE_OBSTRUCTION_CHECK = "entrance/obstruction-check"
    ENTRANCE_PADA = "entrance/pada"
    ENTRANCE_RECOMMEND = "entrance/recommend"
    FLOOR_LEVEL_ANALYSIS = "floor/level-analysis"
    FUSION_CHART = "fusion/chart"
    MANDALA_PROJECT_81_PADA = "mandala/project/81-pada"
    MANDALA_PROJECT_9_ZONE = "mandala/project/9-zone"
    MANDALA_PROJECT_BRAHMASTHAN = "mandala/project/brahmasthan"
    MULTI_STOREY_FLOOR_RULES = "multi-storey/floor-rules"
    PLACEMENT_BALCONY = "placement/balcony"
    PLACEMENT_BOREWELL = "placement/borewell"
    PLACEMENT_GARDEN = "placement/garden"
    PLACEMENT_GENERATOR_ELECTRICAL = "placement/generator-electrical"
    PLACEMENT_MAIN_GATE = "placement/main-gate"
    PLACEMENT_OVERHEAD_TANK = "placement/overhead-tank"
    PLACEMENT_SEPTIC_TANK = "placement/septic-tank"
    PLACEMENT_TREE = "placement/tree"
    PLACEMENT_WELL = "placement/well"
    PLACEMENT_WINDOW = "placement/window"
    PLAN_ANALYZE = "plan/analyze"
    PLAN_FROM_REQUIREMENTS = "plan/from-requirements"
    PLAN_GENERATE = "plan/generate"
    PLAN_OPTIMIZE = "plan/optimize"
    PLAN_REPORT = "plan/report"
    PLAN_IMPORT_DXF = "plan/import-dxf"
    PLAN_EXPORT_DXF = "plan/export-dxf"
    PLAN_EXPORT_IFC = "plan/export-ifc"
    PLAN_CONVERT_UNITS = "plan/convert-units"
    PLAN_IMPORT_IFC = "plan/import-ifc"
    PLAN_IMPORT_IMAGE = "plan/import-image"
    PLAN_IMPORT_PDF = "plan/import-pdf"
    PLAN_UPLOAD = "plan/upload"
    PLOT_EXTENSIONS_CUTS = "plot/extensions-cuts"
    PLOT_ORIENTATION = "plot/orientation"
    PLOT_RATIO = "plot/ratio"
    PLOT_ROAD_ORIENTATION = "plot/road-orientation"
    PLOT_SHAPE = "plot/shape"
    PLOT_SLOPE = "plot/slope"
    REFERENCE_COLORS_BY_ZONE = "reference/colors-by-zone"
    REFERENCE_DEFECTS_CATALOG = "reference/defects/catalog"
    REFERENCE_DIRECTIONS_16 = "reference/directions/16"
    REFERENCE_DIRECTIONS_32 = "reference/directions/32"
    REFERENCE_DIRECTIONS_8 = "reference/directions/8"
    REFERENCE_GATE_OBSTRUCTIONS = "reference/gate-obstructions"
    REFERENCE_MANDALA_45_DEVATAS = "reference/mandala/45-devatas"
    REFERENCE_MANDALA_64_PADA = "reference/mandala/64-pada"
    REFERENCE_MANDALA_9_ZONE = "reference/mandala/9-zone"
    REFERENCE_MATERIALS_BY_ZONE = "reference/materials-by-zone"
    REFERENCE_REMEDIES_CATALOG = "reference/remedies/catalog"
    ROOM_BEDROOM = "room/bedroom"
    ROOM_DINING = "room/dining"
    ROOM_KITCHEN = "room/kitchen"
    ROOM_LIVING = "room/living"
    ROOM_POOJA = "room/pooja"
    ROOM_STAIRCASE = "room/staircase"
    ROOM_STORE_OPERATION = "room/store"
    ROOM_STUDY = "room/study"
    ROOM_TOILET = "room/toilet"
    ROOM_WATER_STORAGE = "room/water-storage"
    SCORE_COMPLIANCE_INDEX = "score/compliance-index"
    SCORE_OVERALL = "score/overall"
    SCORE_ZONE_WISE = "score/zone-wise"
    SPECIALIZED_COMMERCIAL = "specialized/commercial"
    SPECIALIZED_EDUCATIONAL = "specialized/educational"
    SPECIALIZED_FACTORY = "specialized/factory"
    SPECIALIZED_HOSPITAL = "specialized/hospital"
    SPECIALIZED_RESIDENTIAL = "specialized/residential"
    SPECIALIZED_RESTAURANT = "specialized/restaurant"
    SPECIALIZED_TEMPLE = "specialized/temple"
    TIMING_BHUMI_PUJAN = "timing/bhumi-pujan"
    TIMING_CONSTRUCTION_START = "timing/construction-start"
    TIMING_GRIHAPRAVESH = "timing/grihapravesh"
    TIMING_VASTU_SHANTI = "timing/vastu-shanti"
    JOBS = "jobs"
    JOBS_ID = "jobs/{id}"
    JOBS_ID_RESULTS = "jobs/{id}/results"
    JOBS_ID_CANCEL = "jobs/{id}/cancel"

_VASTU_OPERATION_CONTRACTS = {
    "remediation/tasks/upsert": {"method": "POST", "requestSchema": "VastuRemediationTasksUpsertRequest", "responseSchema": "VastuRemediationTasksUpsertResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "remediation/tasks/list": {"method": "POST", "requestSchema": "VastuRemediationTasksListRequest", "responseSchema": "VastuRemediationTasksListResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "remediation/tasks/delete": {"method": "POST", "requestSchema": "VastuRemediationTasksDeleteRequest", "responseSchema": "VastuRemediationTasksDeleteResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "remediation/reassess": {"method": "POST", "requestSchema": "VastuRemediationReassessRequest", "responseSchema": "VastuRemediationReassessResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "merchant/catalog/upload": {"method": "POST", "requestSchema": "VastuMerchantCatalogUploadRequest", "responseSchema": "VastuMerchantCatalogUploadResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "merchant/catalog/get": {"method": "POST", "requestSchema": "VastuMerchantCatalogGetRequest", "responseSchema": "VastuMerchantCatalogGetResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "merchant/catalog/delete": {"method": "POST", "requestSchema": "VastuMerchantCatalogDeleteRequest", "responseSchema": "VastuMerchantCatalogDeleteResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "merchant/remedies": {"method": "POST", "requestSchema": "VastuMerchantRemediesRequest", "responseSchema": "VastuMerchantRemediesResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "portfolio/search": {"method": "POST", "requestSchema": "VastuPortfolioSearchRequest", "responseSchema": "VastuPortfolioSearchResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 422, 503)},
    "portfolio/compare": {"method": "POST", "requestSchema": "VastuPortfolioCompareRequest", "responseSchema": "VastuPortfolioCompareResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 422, 503)},
    "portfolio/analytics": {"method": "POST", "requestSchema": "VastuPortfolioAnalyticsRequest", "responseSchema": "VastuPortfolioAnalyticsResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 422, 503)},
    "portfolio/usage": {"method": "POST", "requestSchema": "VastuPortfolioUsageRequest", "responseSchema": "VastuPortfolioUsageResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 422, 503)},
    "portfolio/usage/export": {"method": "POST", "requestSchema": "VastuPortfolioUsageExportRequest", "responseSchema": "VastuPortfolioUsageExportResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 422, 503)},
    "portfolio/budgets/set": {"method": "POST", "requestSchema": "VastuPortfolioBudgetsSetRequest", "responseSchema": "VastuPortfolioBudgetsSetResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 422, 503)},
    "portfolio/budgets/get": {"method": "POST", "requestSchema": "VastuPortfolioBudgetsGetRequest", "responseSchema": "VastuPortfolioBudgetsGetResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 422, 503)},

    "report/drawing-sheet": {"method": "POST", "requestSchema": "VastuDrawingSheetRequest", "responseSchema": "VastuDrawingSheetResponse", "auth": "apiKey", "errors": (400, 401, 402, 403, 404, 405, 409, 410, 413, 415, 503)},
    "properties/create": {"method": "POST", "requestSchema": "VastuPropertiesCreateRequest", "responseSchema": "VastuPropertiesCreateResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "properties/update": {"method": "POST", "requestSchema": "VastuPropertiesUpdateRequest", "responseSchema": "VastuPropertiesUpdateResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "properties/collaboration/get": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationGetRequest", "responseSchema": "VastuPropertiesCollaborationGetResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/collaboration/invite": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationInviteRequest", "responseSchema": "VastuPropertiesCollaborationInviteResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 429, 503)},
    "properties/collaboration/revoke": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationRevokeRequest", "responseSchema": "VastuPropertiesCollaborationRevokeResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/collaboration/members": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationMembersRequest", "responseSchema": "VastuPropertiesCollaborationMembersResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/collaboration/comment": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationCommentRequest", "responseSchema": "VastuPropertiesCollaborationCommentResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/collaboration/review": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationReviewRequest", "responseSchema": "VastuPropertiesCollaborationReviewResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/collaboration/update": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationUpdateRequest", "responseSchema": "VastuPropertiesCollaborationUpdateResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/activity/list": {"method": "POST", "requestSchema": "VastuPropertiesActivityListRequest", "responseSchema": "VastuPropertiesActivityListResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/activity/export": {"method": "POST", "requestSchema": "VastuPropertiesActivityExportRequest", "responseSchema": "VastuPropertiesActivityExportResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/get": {"method": "POST", "requestSchema": "VastuPropertiesGetRequest", "responseSchema": "VastuPropertiesGetResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/list": {"method": "POST", "requestSchema": "VastuPropertiesListRequest", "responseSchema": "VastuPropertiesListResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/delete": {"method": "POST", "requestSchema": "VastuPropertiesDeleteRequest", "responseSchema": "VastuPropertiesDeleteResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/link-scan": {"method": "POST", "requestSchema": "VastuPropertiesLinkScanRequest", "responseSchema": "VastuPropertiesLinkScanResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "archive/tier": {"method": "POST", "requestSchema": "VastuArchiveTierRequest", "responseSchema": "VastuArchiveTierResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "archive/export": {"method": "POST", "requestSchema": "VastuArchiveExportRequest", "responseSchema": "VastuArchiveExportResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "archive/delete": {"method": "POST", "requestSchema": "VastuArchiveDeleteRequest", "responseSchema": "VastuArchiveDeleteResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "archive/summary": {"method": "POST", "requestSchema": "VastuArchiveSummaryRequest", "responseSchema": "VastuArchiveSummaryResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "feed/listings": {"method": "POST", "requestSchema": "VastuFeedListingsRequest", "responseSchema": "VastuFeedListingsResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "quote/calculate": {"method": "POST", "requestSchema": "VastuQuoteCalculateRequest", "responseSchema": "VastuQuoteCalculateResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},

    "scans/timelapse": {"method": "POST", "requestSchema": "VastuScansTimelapseRequest", "responseSchema": "VastuScansTimelapseResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 422, 503)},
    "scans/delete": {"method": "POST", "requestSchema": "VastuScansDeleteRequest", "responseSchema": "VastuScansDeleteResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "scans/list": {"method": "POST", "requestSchema": "VastuScansListRequest", "responseSchema": "VastuScansListResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 422, 503)},
    "scans/retrieve": {"method": "POST", "requestSchema": "VastuScansRetrieveRequest", "responseSchema": "VastuScansRetrieveResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 422, 503)},
    "scans/save": {"method": "POST", "requestSchema": "VastuScansSaveRequest", "responseSchema": "VastuScansSaveResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 422, 503)},
    "ar/deity-icons": {"method": "POST", "requestSchema": "VastuArDeityIconsRequest", "responseSchema": "VastuArDeityIconsResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "ar/capture-merge": {"method": "POST", "requestSchema": "VastuArCaptureMergeRequest", "responseSchema": "VastuArCaptureMergeResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500, 503)},
    "plot/from-survey": {"method": "POST", "requestSchema": "VastuPlotFromSurveyRequest", "responseSchema": "VastuPlotFromSurveyResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500, 503)},
    "ar/room-capture": {"method": "POST", "requestSchema": "VastuArRoomCaptureRequest", "responseSchema": "VastuArRoomCaptureResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500, 503)},
    "ar/attestation/challenge": {"method": "POST", "requestSchema": "VastuArAttestationChallengeRequest", "responseSchema": "VastuArAttestationChallengeResponse", "auth": "apiKey", "errors": (400, 401, 405, 415, 503)},
    "ar/yantra-meshes": {"method": "POST", "requestSchema": "VastuArYantraMeshesRequest", "responseSchema": "VastuArYantraMeshesResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "ar/zone-textures": {"method": "POST", "requestSchema": "VastuArZoneTexturesRequest", "responseSchema": "VastuArZoneTexturesResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "ar/anchor-recommendations": {"method": "POST", "requestSchema": "VastuArAnchorRecommendationsRequest", "responseSchema": "VastuArAnchorRecommendationsResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "ar/heatmap-raster": {"method": "POST", "requestSchema": "VastuArHeatmapRasterRequest", "responseSchema": "VastuArHeatmapRasterResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "ar/scan-quality": {"method": "POST", "requestSchema": "VastuArScanQualityRequest", "responseSchema": "VastuArScanQualityResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500, 503)},
    "ar/true-north-calibrate": {"method": "POST", "requestSchema": "VastuArTrueNorthCalibrateRequest", "responseSchema": "VastuArTrueNorthCalibrateResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "plan/compare-versions": {"method": "POST", "requestSchema": "VastuCompareVersionsRequest", "responseSchema": "VastuCompareVersionsResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 503)},
    "receipt/verify": {"method": "POST", "requestSchema": "VastuReceiptVerifyRequest", "responseSchema": "VastuReceiptVerifyResponse", "auth": "apiKey", "errors": (400, 401, 405, 415, 503)},
    "rules/versions": {"method": "GET", "requestSchema": None, "responseSchema": "VastuRuleVersionsResponse", "auth": "apiKey", "errors": (400, 401, 405, 503)},
    "assessments": {"method": "POST", "requestSchema": "VastuAssessmentsRequest", "responseSchema": "VastuAssessmentsResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500, 503)},
    "assessments/batch": {"method": "POST", "requestSchema": "VastuAssessmentsBatchRequest", "responseSchema": "VastuAssessmentsBatchResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "jobs": {"method": "POST", "requestSchema": "VastuJobsRequest", "responseSchema": "VastuJobsResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 409, 415, 429, 503)},
    "jobs/{id}": {"method": "GET", "requestSchema": None, "responseSchema": "VastuJobsIdResponse", "auth": "apiKey", "errors": (401, 404, 405, 503)},
    "jobs/{id}/results": {"method": "GET", "requestSchema": None, "responseSchema": "VastuJobsIdResultsResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 410, 503)},
    "jobs/{id}/cancel": {"method": "POST", "requestSchema": None, "responseSchema": "VastuJobsIdCancelResponse", "auth": "apiKey", "errors": (401, 404, 405, 415, 503)},
    "audit/floor-plan": {"method": "POST", "requestSchema": "VastuAuditFloorPlanRequest", "responseSchema": "VastuAuditFloorPlanResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 429, 500)},
    "audit/floor-plan-detailed": {"method": "POST", "requestSchema": "VastuAuditFloorPlanDetailedRequest", "responseSchema": "VastuAuditFloorPlanDetailedResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "audit/single-room": {"method": "POST", "requestSchema": "VastuAuditSingleRoomRequest", "responseSchema": "VastuAuditSingleRoomResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "compare/before-after-remedy": {"method": "POST", "requestSchema": "VastuCompareBeforeAfterRemedyRequest", "responseSchema": "VastuCompareBeforeAfterRemedyResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "compound/wall-analysis": {"method": "POST", "requestSchema": "VastuCompoundWallAnalysisRequest", "responseSchema": "VastuCompoundWallAnalysisResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "direction/auspicious-facing": {"method": "POST", "requestSchema": "VastuDirectionAuspiciousFacingRequest", "responseSchema": "VastuDirectionAuspiciousFacingResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "direction/correct": {"method": "POST", "requestSchema": "VastuDirectionCorrectRequest", "responseSchema": "VastuDirectionCorrectResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "direction/declination": {"method": "GET_OR_POST", "requestSchema": "VastuDirectionDeclinationRequest", "responseSchema": "VastuDirectionDeclinationResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "direction/sun-path": {"method": "POST", "requestSchema": "VastuDirectionSunPathRequest", "responseSchema": "VastuDirectionSunPathResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "direction/zone-from-bearing": {"method": "POST", "requestSchema": "VastuDirectionZoneFromBearingRequest", "responseSchema": "VastuDirectionZoneFromBearingResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "elements/balance-suggest": {"method": "POST", "requestSchema": "VastuElementsBalanceSuggestRequest", "responseSchema": "VastuElementsBalanceSuggestResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "elements/distribution": {"method": "POST", "requestSchema": "VastuElementsDistributionRequest", "responseSchema": "VastuElementsDistributionResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "entrance/obstruction-check": {"method": "POST", "requestSchema": "VastuEntranceObstructionCheckRequest", "responseSchema": "VastuEntranceObstructionCheckResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "entrance/pada": {"method": "POST", "requestSchema": "VastuEntrancePadaRequest", "responseSchema": "VastuEntrancePadaResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "entrance/recommend": {"method": "POST", "requestSchema": "VastuEntranceRecommendRequest", "responseSchema": "VastuEntranceRecommendResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "floor/level-analysis": {"method": "POST", "requestSchema": "VastuFloorLevelAnalysisRequest", "responseSchema": "VastuFloorLevelAnalysisResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "fusion/chart": {"method": "POST", "requestSchema": "VastuFusionChartRequest", "responseSchema": "VastuFusionChartResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "mandala/project/81-pada": {"method": "POST", "requestSchema": "VastuMandalaProject81PadaRequest", "responseSchema": "VastuMandalaProject81PadaResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "mandala/project/9-zone": {"method": "POST", "requestSchema": "VastuMandalaProject9ZoneRequest", "responseSchema": "VastuMandalaProject9ZoneResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "mandala/project/brahmasthan": {"method": "POST", "requestSchema": "VastuMandalaProjectBrahmasthanRequest", "responseSchema": "VastuMandalaProjectBrahmasthanResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "multi-storey/floor-rules": {"method": "POST", "requestSchema": "VastuMultiStoreyFloorRulesRequest", "responseSchema": "VastuMultiStoreyFloorRulesResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "placement/balcony": {"method": "POST", "requestSchema": "VastuPlacementBalconyRequest", "responseSchema": "VastuPlacementBalconyResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "placement/borewell": {"method": "POST", "requestSchema": "VastuPlacementBorewellRequest", "responseSchema": "VastuPlacementBorewellResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "placement/garden": {"method": "POST", "requestSchema": "VastuPlacementGardenRequest", "responseSchema": "VastuPlacementGardenResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "placement/generator-electrical": {"method": "POST", "requestSchema": "VastuPlacementGeneratorElectricalRequest", "responseSchema": "VastuPlacementGeneratorElectricalResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "placement/main-gate": {"method": "POST", "requestSchema": "VastuPlacementMainGateRequest", "responseSchema": "VastuPlacementMainGateResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "placement/overhead-tank": {"method": "POST", "requestSchema": "VastuPlacementOverheadTankRequest", "responseSchema": "VastuPlacementOverheadTankResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "placement/septic-tank": {"method": "POST", "requestSchema": "VastuPlacementSepticTankRequest", "responseSchema": "VastuPlacementSepticTankResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "placement/tree": {"method": "POST", "requestSchema": "VastuPlacementTreeRequest", "responseSchema": "VastuPlacementTreeResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "placement/well": {"method": "POST", "requestSchema": "VastuPlacementWellRequest", "responseSchema": "VastuPlacementWellResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "placement/window": {"method": "POST", "requestSchema": "VastuPlacementWindowRequest", "responseSchema": "VastuPlacementWindowResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "plan/analyze": {"method": "POST", "requestSchema": "VastuPlanAnalyzeRequest", "responseSchema": "VastuPlanAnalyzeResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500, 503)},
    "plan/from-requirements": {"method": "POST", "requestSchema": "VastuPlanFromRequirementsRequest", "responseSchema": "VastuPlanFromRequirementsResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "plan/generate": {"method": "POST", "requestSchema": "VastuPlanGenerateRequest", "responseSchema": "VastuPlanGenerateResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "plan/optimize": {"method": "POST", "requestSchema": "VastuPlanOptimizeRequest", "responseSchema": "VastuPlanOptimizeResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "plan/report": {"method": "POST", "requestSchema": "VastuPlanReportRequest", "responseSchema": "VastuPlanReportResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "plan/import-dxf": {"method": "POST", "requestSchema": "VastuPlanImportDxfRequest", "responseSchema": "VastuPlanImportDxfResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500, 503)},
    "plan/export-dxf": {"method": "POST", "requestSchema": "VastuPlanExportDxfRequest", "responseSchema": "VastuPlanExportDxfResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500, 503)},
    "plan/export-ifc": {"method": "POST", "requestSchema": "VastuPlanExportIfcRequest", "responseSchema": "VastuPlanExportIfcResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500, 503)},
    "plan/convert-units": {"method": "POST", "requestSchema": "VastuPlanConvertUnitsRequest", "responseSchema": "VastuPlanConvertUnitsResponse", "auth": "apiKey", "errors": (400, 401, 405, 415, 500, 503)},
    "plan/import-ifc": {"method": "POST", "requestSchema": "VastuPlanImportIfcRequest", "responseSchema": "VastuPlanImportIfcResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500, 503)},
    "plan/import-image": {"method": "POST", "requestSchema": "VastuPlanImportImageRequest", "responseSchema": "VastuPlanImportImageResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 413, 415, 422, 500, 503)},
    "plan/import-pdf": {"method": "POST", "requestSchema": "VastuPlanImportPdfRequest", "responseSchema": "VastuPlanImportPdfResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 413, 415, 422, 500, 503)},
    "plan/upload": {"method": "POST", "requestSchema": "VastuPlanUploadRequest", "responseSchema": "VastuPlanUploadResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "plot/extensions-cuts": {"method": "POST", "requestSchema": "VastuPlotExtensionsCutsRequest", "responseSchema": "VastuPlotExtensionsCutsResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "plot/orientation": {"method": "POST", "requestSchema": "VastuPlotOrientationRequest", "responseSchema": "VastuPlotOrientationResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "plot/ratio": {"method": "POST", "requestSchema": "VastuPlotRatioRequest", "responseSchema": "VastuPlotRatioResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "plot/road-orientation": {"method": "POST", "requestSchema": "VastuPlotRoadOrientationRequest", "responseSchema": "VastuPlotRoadOrientationResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "plot/shape": {"method": "POST", "requestSchema": "VastuPlotShapeRequest", "responseSchema": "VastuPlotShapeResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "plot/slope": {"method": "POST", "requestSchema": "VastuPlotSlopeRequest", "responseSchema": "VastuPlotSlopeResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "reference/colors-by-zone": {"method": "GET", "requestSchema": None, "responseSchema": "VastuReferenceColorsByZoneResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 500)},
    "reference/defects/catalog": {"method": "GET", "requestSchema": None, "responseSchema": "VastuReferenceDefectsCatalogResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 500)},
    "reference/directions/16": {"method": "GET", "requestSchema": None, "responseSchema": "VastuReferenceDirections16Response", "auth": "apiKey", "errors": (400, 401, 402, 405, 500)},
    "reference/directions/32": {"method": "GET", "requestSchema": None, "responseSchema": "VastuReferenceDirections32Response", "auth": "apiKey", "errors": (400, 401, 402, 405, 500)},
    "reference/directions/8": {"method": "GET", "requestSchema": None, "responseSchema": "VastuReferenceDirections8Response", "auth": "apiKey", "errors": (400, 401, 402, 405, 500)},
    "reference/gate-obstructions": {"method": "GET", "requestSchema": None, "responseSchema": "VastuReferenceGateObstructionsResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 500)},
    "reference/mandala/45-devatas": {"method": "GET", "requestSchema": None, "responseSchema": "VastuReferenceMandala45DevatasResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 500)},
    "reference/mandala/64-pada": {"method": "GET", "requestSchema": None, "responseSchema": "VastuReferenceMandala64PadaResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 500)},
    "reference/mandala/9-zone": {"method": "GET", "requestSchema": None, "responseSchema": "VastuReferenceMandala9ZoneResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 500)},
    "reference/materials-by-zone": {"method": "GET", "requestSchema": None, "responseSchema": "VastuReferenceMaterialsByZoneResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 500)},
    "reference/remedies/catalog": {"method": "GET", "requestSchema": None, "responseSchema": "VastuReferenceRemediesCatalogResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 500)},
    "room/bedroom": {"method": "POST", "requestSchema": "VastuRoomBedroomRequest", "responseSchema": "VastuRoomBedroomResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "room/dining": {"method": "POST", "requestSchema": "VastuRoomDiningRequest", "responseSchema": "VastuRoomDiningResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "room/kitchen": {"method": "POST", "requestSchema": "VastuRoomKitchenRequest", "responseSchema": "VastuRoomKitchenResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "room/living": {"method": "POST", "requestSchema": "VastuRoomLivingRequest", "responseSchema": "VastuRoomLivingResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "room/pooja": {"method": "POST", "requestSchema": "VastuRoomPoojaRequest", "responseSchema": "VastuRoomPoojaResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "room/staircase": {"method": "POST", "requestSchema": "VastuRoomStaircaseRequest", "responseSchema": "VastuRoomStaircaseResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "room/store": {"method": "POST", "requestSchema": "VastuRoomStoreRequest", "responseSchema": "VastuRoomStoreResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "room/study": {"method": "POST", "requestSchema": "VastuRoomStudyRequest", "responseSchema": "VastuRoomStudyResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "room/toilet": {"method": "POST", "requestSchema": "VastuRoomToiletRequest", "responseSchema": "VastuRoomToiletResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "room/water-storage": {"method": "POST", "requestSchema": "VastuRoomWaterStorageRequest", "responseSchema": "VastuRoomWaterStorageResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "score/compliance-index": {"method": "POST", "requestSchema": "VastuScoreComplianceIndexRequest", "responseSchema": "VastuScoreComplianceIndexResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500, 503)},
    "score/overall": {"method": "POST", "requestSchema": "VastuScoreOverallRequest", "responseSchema": "VastuScoreOverallResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500, 503)},
    "score/zone-wise": {"method": "POST", "requestSchema": "VastuScoreZoneWiseRequest", "responseSchema": "VastuScoreZoneWiseResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500, 503)},
    "specialized/commercial": {"method": "POST", "requestSchema": "VastuSpecializedCommercialRequest", "responseSchema": "VastuSpecializedCommercialResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "specialized/educational": {"method": "POST", "requestSchema": "VastuSpecializedEducationalRequest", "responseSchema": "VastuSpecializedEducationalResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "specialized/factory": {"method": "POST", "requestSchema": "VastuSpecializedFactoryRequest", "responseSchema": "VastuSpecializedFactoryResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "specialized/hospital": {"method": "POST", "requestSchema": "VastuSpecializedHospitalRequest", "responseSchema": "VastuSpecializedHospitalResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "specialized/residential": {"method": "POST", "requestSchema": "VastuSpecializedResidentialRequest", "responseSchema": "VastuSpecializedResidentialResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "specialized/restaurant": {"method": "POST", "requestSchema": "VastuSpecializedRestaurantRequest", "responseSchema": "VastuSpecializedRestaurantResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "specialized/temple": {"method": "POST", "requestSchema": "VastuSpecializedTempleRequest", "responseSchema": "VastuSpecializedTempleResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "timing/bhumi-pujan": {"method": "POST", "requestSchema": "VastuTimingBhumiPujanRequest", "responseSchema": "VastuTimingBhumiPujanResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "timing/construction-start": {"method": "POST", "requestSchema": "VastuTimingConstructionStartRequest", "responseSchema": "VastuTimingConstructionStartResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "timing/grihapravesh": {"method": "POST", "requestSchema": "VastuTimingGrihapraveshRequest", "responseSchema": "VastuTimingGrihapraveshResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "timing/vastu-shanti": {"method": "POST", "requestSchema": "VastuTimingVastuShantiRequest", "responseSchema": "VastuTimingVastuShantiResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
}

_VASTU_JOB_ID = re.compile(r"^vjob_[0-9a-f]{32}$")
_VASTU_UPLOAD_ID = re.compile(r"^vup_[0-9a-f]{32}$")
_VASTU_UPLOAD_KEY = re.compile(r"^[!-~]{1,256}$")
# jobs/{id} and jobs/{id}/results are GET; jobs and jobs/{id}/cancel are POST.
_VASTU_JOB_PATH = re.compile(r"^jobs/([^/]+)(/results|/cancel)?$")


def _generation_controls(speed=None, version=None, detail=None, max_tokens=None, stop=None, seed=None):
    """The delivery-tier and answer-length fields of an AI question, as wire fields.

    A field is included only when it is not None (``0`` is a valid ``seed``).
    ``max_tokens`` goes out as ``maxTokens``. The API checks every value and
    refuses an unsupported one before billing, so nothing is validated here.
    """
    fields: Dict[str, Any] = {}
    if speed is not None:
        fields["speed"] = speed
    if version is not None:
        fields["version"] = version
    if detail is not None:
        fields["detail"] = detail
    if max_tokens is not None:
        fields["maxTokens"] = max_tokens
    if stop is not None:
        fields["stop"] = stop if isinstance(stop, str) else list(stop)
    if seed is not None:
        fields["seed"] = seed
    return fields


def _vastu_job_id(job_id):
    if not isinstance(job_id, str) or not _VASTU_JOB_ID.match(job_id):
        raise ValueError("job_id must be the vjob_... id returned when the job was submitted")
    return job_id


def _is_vastu_get_path(path):
    """True for the Vastu paths the server answers over GET."""
    if path.startswith("reference/") or path == "direction/declination":
        return True
    match = _VASTU_JOB_PATH.match(path)
    return bool(match) and match.group(2) in (None, "/results")


def _offset_from_datetime(dt):
    """Extract UTC offset ('+05:30' / 'Z') from an ISO datetime, else None."""
    import re
    m = re.search(r'([+-]\d{2}:?\d{2}|Z)$', dt or '')
    return m.group(1) if m else None

def _v2_payload(result):
    """Unwrap a V2 envelope response ({success, data, billing, meta}) to its
    payload. V2 endpoints (Jun 2026 route migration) wrap the body; the legacy
    typed models predate that. Callers attach the full payload to the returned
    model as `.raw` so no field is ever lost to a model-shape mismatch.

    Server-version tolerance (3.0.6): recognise the envelope by the
    load-bearing ``success`` + ``data`` (object) signature that every server
    version shares, rather than blindly returning any top-level ``data`` key.
    Supported versions share the v2 contract, but ``billing`` may be
    absent (moved into ``meta`` or omitted on free/idempotent paths), so we do
    NOT require it. A bare reading payload that itself happens to carry a
    ``data`` field (without ``success: True``) is now left untouched, which
    fixes the previous over-eager unwrap.
    """
    if isinstance(result, dict) and isinstance(result.get("data"), dict):
        # Treat as an envelope when ANY canonical envelope marker is present.
        # This stays tolerant whether the engine sends success/billing/meta or
        # just success, while not unwrapping a bare reading that incidentally
        # carries a nested `data` block with no envelope markers around it.
        if ("success" in result) or ("billing" in result) or ("meta" in result):
            return result["data"]
    return result


def _is_vedika_host(host):
    """Legacy domain classifier; not the credential-routing authority.

    Since 3.0.8 the constructor requires the exact official API origin.
    Retained for historical compatibility; its broader result cannot
    authorize another Vedika subdomain.

    Matching is on the registrable name, never a bare string suffix.
    ``notvedika.io`` ends with "vedika.io" but is a different site and must be
    rejected; ``api.vedika.io.attacker.com`` merely starts with ours. A trailing
    dot is the absolute form of the same name, so it is normalised away rather
    than rejected."""
    if not host:
        return False
    h = host.strip("[]").lower().rstrip(".")
    return h == "vedika.io" or h.endswith(".vedika.io")


def _is_loopback_host(host):
    """True only for genuine loopback: the literal ``localhost`` or a loopback IP
    (127.0.0.0/8, ::1). A DNS name that merely starts with "127." (e.g.
    ``127.attacker.invalid``) is NOT loopback and must not bypass the policy."""
    if not host:
        return False
    import ipaddress
    host = host.strip("[]")
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


class _VedikaSession(requests.Session):
    """A requests.Session that never follows a redirect.

    Stripping auth headers on a redirect is not enough: a 307 or 308 resends
    the private JSON body, and the retained ``Idempotency-Key``, to whatever
    origin the 3xx names. So every request made through this session is sent
    with ``allow_redirects=False`` (ordinary, streaming and voice alike, since
    all of them go through ``send``), the 3xx comes back as the response, and
    the client turns it into a ``VedikaAPIError``. No second request is made.
    """

    def send(self, request, **kwargs):
        kwargs["allow_redirects"] = False
        return super().send(request, **kwargs)


def _refuse_redirect(response):
    """Raise for any 3xx: it is never followed, so nothing is forwarded."""
    if 300 <= response.status_code < 400:
        raise VedikaAPIError(
            f"Unexpected redirect (HTTP {response.status_code}) not followed; credentials and the "
            "request body were not forwarded. Check base_url.",
            status_code=response.status_code,
        )


_IDEMPOTENCY_HEADER_NAMES = ("idempotency-key", "x-idempotency-key", "x-request-id")
_NO_IDEMPOTENCY = {"Idempotency-Key": None, "X-Idempotency-Key": None, "X-Request-Id": None}
_RETRY_SAFE_METHODS = frozenset(["GET", "HEAD", "OPTIONS", "DELETE", "PUT"])
_RETRYABLE_SERVER_STATUSES = frozenset([500, 502, 503, 504])
# 429 codes that a short wait cannot fix: the allowance resets later, so a retry
# only burns calls. Anything else on a 429 is treated as a per-minute limit.
# MONTHLY_SPEND_LIMIT_REACHED clears only when the UTC month rolls over or the
# account owner raises or removes the limit.
_NON_RETRYABLE_429_CODES = frozenset(
    ["DAILY_LIMIT_EXCEEDED", "PLAN_LIMIT_EXCEEDED", "MONTHLY_SPEND_LIMIT_REACHED"]
)


def _number(value):
    """A finite non-negative float from a JSON number or numeric string, else None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        number = float(value)
    elif isinstance(value, str):
        try:
            number = float(value.strip())
        except ValueError:
            return None
    else:
        return None
    return number if number == number and number not in (float("inf"), float("-inf")) and number >= 0 else None


def _error_body(response):
    try:
        body = response.json()
    except ValueError:
        return {}
    return body if isinstance(body, dict) else {}


def _error_code(body):
    code = body.get("code")
    error = body.get("error")
    if not isinstance(code, str) and isinstance(error, dict):
        code = error.get("code")
    return code if isinstance(code, str) and code else None


def _retry_after_seconds(response, body):
    """Seconds to wait from the 429/503 body ``retryAfter`` or the Retry-After header."""
    value = _number(body.get("retryAfter"))
    if value is None:
        error = body.get("error")
        value = _number(error.get("retryAfter")) if isinstance(error, dict) else None
    if value is None:
        value = _number(response.headers.get("Retry-After"))
    return value


def _raise_api_error(response, api_key):
    """Raise the typed SDK exception for a >= 400 response (never retries).

    The error carries ``request_id`` and ``rate_limit`` from the response
    headers, so a failed call can be quoted to support.
    """
    from ._stream import attach_response_meta

    with attach_response_meta(response):
        status = response.status_code
        body = _error_body(response)
        code = _error_code(body)
        error = body.get("error")
        message = next((value for value in (
            body.get("message"), error,
            error.get("message") if isinstance(error, dict) else None,
        ) if isinstance(value, str) and value.strip()), None)
        # The sandbox client holds no key (api_key is None): redact only a real key.
        if message is not None and isinstance(api_key, str) and api_key:
            message = message.replace(api_key, "[REDACTED]")
        if status == 401:
            raise AuthenticationError("Invalid API key", code=code)
        if status == 402:
            if code == "SUBSCRIPTION_EXPIRED":
                raise SubscriptionExpiredError(message or "Subscription expired", code=code)
            wallet = body.get("wallet")
            if not isinstance(wallet, dict):
                wallet = {}
            purchase_url = body.get("purchaseUrl")
            raise InsufficientCreditsError(
                message or "Payment required",
                code=code,
                required=_number(wallet.get("required")),
                available=_number(wallet.get("available")),
                deficit=_number(wallet.get("deficit")),
                purchase_url=purchase_url if isinstance(purchase_url, str) else None,
            )
        if status == 429:
            retry_after = _retry_after_seconds(response, body)
            if code in _NON_RETRYABLE_429_CODES:
                fallback = "Monthly spend limit reached" if code == "MONTHLY_SPEND_LIMIT_REACHED" else "Daily call limit reached"
                raise DailyLimitError(message or fallback, code=code, retry_after=retry_after)
            raise RateLimitError(message or "Rate limit exceeded. Please wait a moment.", code=code, retry_after=retry_after)
        if status == 422:
            data = body.get("data")
            tips = data.get("retakeTips") if isinstance(data, dict) else None
            raise ValidationError(
                message or "Invalid input",
                code=code,
                retake_tips=[tip for tip in tips if isinstance(tip, str)] if isinstance(tips, list) else None,
            )
        # Pro Ultra's two refusals get their own types. Both are answered before
        # anything is billed, and neither is ever retried with other settings.
        if status == 503 and code == QuestionErrorCode.PRO_ULTRA_UNAVAILABLE:
            raise ProUltraUnavailableError(
                message or "Vedika Pro Ultra is temporarily unavailable",
                code=code,
                retry_after=_retry_after_seconds(response, body),
            )
        if status == 400 and code == QuestionErrorCode.OUTPUT_BUDGET_EXHAUSTED:
            raise OutputBudgetExhaustedError(
                message or "The output budget for this request was used up before an answer was written",
                code=code,
            )
        raise VedikaAPIError(message or "API request failed", status_code=status, code=code)

_BODY_IDENTITY_SCAN_OPS = frozenset({"save", "retrieve", "list", "delete", "timelapse"})


def _uses_body_identity(endpoint):
    """True for the scan operations whose retry identity lives in the JSON body."""
    path = endpoint.split("?", 1)[0]
    for prefix in ("/v2/vastu/scans/", "/v2/astrology/vastu/scans/"):
        if path.startswith(prefix):
            return path[len(prefix):] in _BODY_IDENTITY_SCAN_OPS
    return False


class VedikaClient(VoiceCallMixin):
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
        timeout: Request timeout in seconds (default: 60)
        max_retries: Maximum number of retries for failed requests (default: 3)
        cache_enabled: Enable prompt caching for cost savings (default: True)
        language: Default language for responses (default: "en")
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

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.vedika.io",
        timeout: int = 60,
        max_retries: int = 3,
        cache_enabled: bool = True,
        language: str = "en",
        allow_insecure_http: bool = False,
        max_retry_wait: float = 60.0,
        sandbox: bool = False,
    ):
        self.sandbox = bool(sandbox)
        # The sandbox is keyless: a key passed in or found in the environment
        # is dropped so it can never travel to a free, unauthenticated route.
        self.api_key = None if self.sandbox else (api_key or os.getenv("VEDIKA_API_KEY"))
        if not self.api_key and not self.sandbox:
            raise AuthenticationError(
                "API key is required. Get one at https://vedika.io/dashboard.html"
            )

        self.base_url = base_url.rstrip("/")

        # Validate before creating a session that holds credential headers.
        # The legacy allow_insecure_http argument cannot bypass this policy.
        from urllib.parse import urlparse
        try:
            parsed = urlparse(self.base_url)
            scheme = (parsed.scheme or "").lower()
            host = parsed.hostname
            port = parsed.port
        except ValueError:
            raise ValueError("Invalid base_url") from None
        # Reject embedded credentials / path / query / fragment: the URL
        # "https://api.vedika.io@attacker.invalid" parses with host
        # "attacker.invalid" but reads as api.vedika.io, so the Bearer API key
        # would ride to the attacker on the first request.
        if parsed.username or parsed.password:
            raise ValueError(
                "base_url must not contain embedded credentials (user:pass@host)"
            )
        if (parsed.path and parsed.path != "/") or parsed.query or parsed.fragment:
            raise ValueError(
                "base_url must be a bare origin (scheme://host[:port]) with no "
                "path, query, or fragment"
            )
        official = scheme == "https" and host == "api.vedika.io" and port in (None, 443)
        local = scheme == "http" and _is_loopback_host(host)
        if not (official or local):
            raise ValueError(
                "base_url must use https://api.vedika.io or loopback http://; "
                "custom origins are not allowed"
            )

        # Loopback never leaves the machine, so cleartext is fine there and local
        # development against a stub server keeps working without an escape hatch.
        if not _is_loopback_host(parsed.hostname):
            # Retain the Vedika domain guard beneath the stricter exact-origin
            # gate above. It cannot broaden the accepted destination set.
            if not _is_vedika_host(parsed.hostname):
                raise ValueError(
                    "base_url must be a Vedika origin (vedika.io or a "
                    "*.vedika.io subdomain) or loopback - refusing to send the "
                    "API key to %s://%s. To route requests through your own "
                    "gateway, proxy them server-side and keep the key there."
                    % (scheme, parsed.netloc)
                )
            if scheme != "https":
                raise ValueError(
                    "base_url must be https:// - refusing to send the API key "
                    "to %s in the clear." % parsed.netloc
                )

        # `allow_insecure_http` predates the origin policy above. It could only
        # ever have permitted one thing: the API key, in cleartext, to a remote
        # host. That is a credential leak rather than a configuration
        # preference, so it no longer has anything left to allow. The parameter
        # is still accepted so existing callers do not crash on an unexpected
        # keyword, but passing it where it would have mattered now fails loudly
        # instead of silently doing nothing - a caller who believes they opted
        # in deserves to be told they did not.
        if allow_insecure_http and not _is_loopback_host(parsed.hostname):
            raise ValueError(
                "allow_insecure_http no longer permits sending the API key over "
                "remote cleartext HTTP; it was a credential leak. Use https:// "
                "to a Vedika origin, or proxy server-side and keep the key there."
            )

        self.timeout = timeout
        self.max_retries = max(0, int(max_retries))
        self.max_retry_wait = float(max_retry_wait)
        self.cache_enabled = cache_enabled
        self.language = language

        # _VedikaSession never follows a redirect (see the class docstring).
        # Retries are NOT delegated to urllib3: its status retry swallowed the
        # typed 402/429 errors into a generic RetryError once attempts ran out,
        # slept on a daily-limit 429 and trusted an uncapped Retry-After. `_request`
        # runs the retry policy itself (see `_retry_delay`), so the adapter makes
        # exactly one attempt.
        self.session = _VedikaSession()
        adapter = HTTPAdapter(max_retries=0)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

        # Authorization: Bearer is the documented credential and takes
        # precedence at the API. The key is sent once, not duplicated into
        # X-API-Key as well.
        self.session.headers.update({
            "Content-Type": "application/json",
            "User-Agent": f"vedika-python-sdk/{__version__}"
        })
        if not self.sandbox:
            self.session.headers["Authorization"] = f"Bearer {self.api_key}"

    def _sandbox_endpoint(self, endpoint: str) -> str:
        """Map a production endpoint to its keyless sandbox route, or refuse."""
        if endpoint.startswith("/v2/astrology/"):
            return "/sandbox/astrology/" + endpoint[len("/v2/astrology/"):]
        if endpoint.startswith("/sandbox/"):
            return endpoint
        raise ValueError(
            "This call has no sandbox route (%s). Create the client without "
            "sandbox=True and an API key to use it." % endpoint.split("?", 1)[0]
        )

    def _retry_delay(self, response, attempt, retry_safe):
        """Seconds to wait before retrying this response, or None to give up.

        Policy (decided from the response body ``code``, never from the
        ``x-ratelimit-*`` headers, which describe the per-minute limiter even
        when another limiter refused the call):

        * 401, 402, 4xx other than 429: never retried.
        * 429 ``DAILY_LIMIT_EXCEEDED`` / ``PLAN_LIMIT_EXCEEDED`` /
          ``MONTHLY_SPEND_LIMIT_REACHED``: never retried.
        * any other 429: refused before the call ran, so it is safe to resend.
          Waits the body ``retryAfter`` (or Retry-After), and gives up when
          that exceeds ``max_retry_wait``.
        * 500/502/503/504: retried only when resending cannot charge twice, that
          is GET/DELETE or a call that carries an idempotency key.
        """
        if attempt >= self.max_retries:
            return None
        status = response.status_code
        backoff = min(self.max_retry_wait, 0.5 * (2 ** attempt))
        if status == 429:
            body = _error_body(response)
            if _error_code(body) in _NON_RETRYABLE_429_CODES:
                return None
            wait = _retry_after_seconds(response, body)
            if wait is None:
                return backoff
            return wait if wait <= self.max_retry_wait else None
        if status in _RETRYABLE_SERVER_STATUSES and retry_safe:
            wait = _number(response.headers.get("Retry-After"))
            return min(self.max_retry_wait, wait) if wait is not None else backoff
        return None

    def _request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        *,
        idempotency_key: Optional[str] = None,
        files: Optional[Dict[str, Any]] = None,
        timeout: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Make HTTP request to the API.

        Idempotency: a key is sent only when the caller passes one, or when the
        operation is listed as accepting one (``_idempotency``) and the caller
        set none. Any other operation answers 422 IDEMPOTENCY_NOT_SUPPORTED to a
        key and treats ``X-Request-Id`` as a key too, so none is generated.
        The key is created once per logical call and reused by every retry.
        """
        method = method.upper()
        if self.sandbox:
            endpoint = self._sandbox_endpoint(endpoint)
        url = f"{self.base_url}{endpoint}"
        path = endpoint.split("?", 1)[0]

        batch = path in (
            "/v2/vastu/assessments/batch", "/v2/astrology/vastu/assessments/batch",
            "/v2/vastu/jobs", "/v2/astrology/vastu/jobs",
        )
        if (batch or idempotency_key is not None) and (
            not isinstance(idempotency_key, str) or not idempotency_key.strip()
        ):
            raise ValueError("A nonblank caller-retained Idempotency-Key is required")

        # Scan save/retrieve/list/delete/timelapse carry their retry identity in
        # the body (scanId or requestId); the server answers 422 to any retry
        # header, including one set on the session, so all three are removed.
        body_identity = _uses_body_identity(endpoint)
        header_names = certified_headers(method, path)
        headers: Optional[Dict[str, Any]] = None
        if body_identity:
            if idempotency_key is not None:
                raise ValueError(
                    "Scan operations use scanId or requestId in the body; do not pass an Idempotency-Key"
                )
            headers = dict(_NO_IDEMPOTENCY)
        elif idempotency_key is not None:
            headers = {name: idempotency_key for name in (header_names or ("Idempotency-Key",))}
        elif header_names and not any(
            name.lower() in _IDEMPOTENCY_HEADER_NAMES for name in self.session.headers
        ):
            generated = str(uuid.uuid4())
            headers = {name: generated for name in header_names}

        raw_body = None
        if files is not None:
            # Encode the multipart body ONCE. A retry that let requests encode it
            # again would pick a new boundary, so the same Idempotency-Key would
            # arrive with different bytes and read as a conflicting request.
            raw_body, content_type = requests.models.RequestEncodingMixin._encode_files(files, {})
            headers = {**(headers or {}), "Content-Type": content_type}

        keyed = not body_identity and (
            headers is not None and any(
                name.lower() in _IDEMPOTENCY_HEADER_NAMES and value for name, value in headers.items()
            ) or any(name.lower() in _IDEMPOTENCY_HEADER_NAMES for name in self.session.headers)
        )
        # A POST that carries no key is never resent after a 5xx or a timeout: the
        # first attempt may already have been charged. Scan operations dedupe on
        # the body identity, so they are safe to resend.
        retry_safe = method in _RETRY_SAFE_METHODS or keyed or body_identity
        attempt = 0
        key_dropped = False
        while True:
            try:
                response = self.session.request(
                    method=method,
                    url=url,
                    json=data if raw_body is None else None,
                    data=raw_body,
                    params=params,
                    timeout=self.timeout if timeout is None else timeout,
                    headers=headers,
                )
            except requests.exceptions.RequestException as exc:
                if retry_safe and attempt < self.max_retries:
                    time.sleep(min(self.max_retry_wait, 0.5 * (2 ** attempt)))
                    attempt += 1
                    continue
                from .exceptions import NetworkError, TimeoutError

                if isinstance(exc, requests.exceptions.Timeout):
                    raise TimeoutError(
                        "Request timed out. For complex queries, try increasing timeout.", status_code=None
                    ) from None
                raise NetworkError("Request failed. Check the connection and retry.") from None

            _refuse_redirect(response)
            if response.status_code < 400:
                return response.json()

            body = _error_body(response)
            if (
                response.status_code == 422
                and _error_code(body) == "IDEMPOTENCY_NOT_SUPPORTED"
                and keyed and not key_dropped
            ):
                # Not certified for idempotency and no charge was attempted:
                # resend once without any key. With no key the call is no longer
                # safe to resend on 5xx or timeouts.
                headers = {**(headers or {}), **_NO_IDEMPOTENCY}
                key_dropped = True
                keyed = False
                retry_safe = method in _RETRY_SAFE_METHODS or body_identity
                continue

            delay = self._retry_delay(response, attempt, retry_safe)
            if delay is None:
                _raise_api_error(response, self.api_key)
            time.sleep(delay)
            attempt += 1

    def request(
        self,
        method: str,
        path: str,
        *,
        json: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        idempotency_key: Optional[str] = None,
    ) -> Any:
        """Call any API operation, with the client's auth, retry and error handling.

        Use it for operations that have no named method yet. ``path`` is a path on
        the API origin, for example ``"/v2/astrology/kundli"``; a full URL is
        refused so the API key can only travel to ``base_url``. Returns the
        decoded JSON body, or raises the same typed errors as the named methods.

        Pass ``idempotency_key`` only for operations that document an idempotency
        header; the client sends it unchanged on every retry of this call.
        """
        if not isinstance(path, str) or not path.startswith("/") or path.startswith("//") or "://" in path or "\\" in path:
            raise ValueError("path must be a path on the API origin such as '/v2/astrology/kundli'")
        return self._request(
            method, path, data=json, params=params, idempotency_key=idempotency_key
        )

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
        conversation_id: Optional[str] = None,
        partner_birth_details: Optional[Dict[str, Any]] = None,
        include_remedies: Optional[bool] = None,
        category: Optional[str] = None,
        response_format: Optional[str] = None,
        images: Optional[List[Any]] = None
    ) -> QuestionResponse:
        """
        Ask a conversational astrology question.

        This method sends natural-language questions to the Vedika API.

        Args:
            question: Your astrology question in natural language
            birth_details: Birth information (datetime, latitude, longitude, timezone)
            language: Response language (default: client's default language)
            system: Astrology system — "vedic", "western", or "kp"
            speed: Delivery tier — "standard" (default), "fast", "eco" or
                "pro-ultra". ("quality" was never an accepted value; the API rejects
                it.) An "eco" request on a deploy without the Eco engine fails closed
                with a masked 503 ECO_UNAVAILABLE before any wallet debit, so it is
                never charged.
            version: Standard-tier engine version, "2.5" (default) or "2" (retiring).
                Valid only with speed="standard" (or no speed); with any other
                speed it is a 400 VALIDATION_ERROR. An explicit "2.5" is refused
                ``stop`` and ``seed``; with no ``version``, a request that carries
                one of them is served on version "2".
            detail: Answer length — "brief", "standard" or "detailed".
                "standard" is the same as leaving it out. "detailed" with
                ``max_tokens`` below 384 is a 400 DETAIL_BUDGET_CONFLICT (not on
                "eco").
            max_tokens: Output-token limit for this answer, an integer. Sent as
                ``maxTokens``. It runs from 1 to 4000 (1 to 8192 on "eco"); a
                whole number outside the range is clamped to it, not refused.
                Without ``max_tokens`` and ``detail`` the limit is 2500 (2000 on
                "fast", 8192 on "eco"); with ``detail="brief"`` or "detailed" it
                follows the length that detail asks for (on "eco" it stays 8192).
                The limit includes reasoning on every tier except "pro-ultra",
                where it is the answer budget and reasoning headroom is added on
                top, billed only when used.
            stop: One stop sequence, or a list of 1 to 4, each 1 to 64 characters.
                Taken by "fast", "eco", "pro-ultra" and standard speed (without
                ``version`` it is served on version "2"); an explicit
                ``version="2.5"`` refuses it.
            seed: Integer sampling hint. Best effort, not a guarantee of identical
                output. Taken by "fast", "eco" and standard speed (without
                ``version`` it is served on version "2"); "pro-ultra" and an
                explicit ``version="2.5"`` refuse it with a 400
                CONTROL_UNSUPPORTED_FOR_TIER.
            conversation_id: Continue a previous conversation
            partner_birth_details: Partner's birth details for compatibility queries
            include_remedies: Include BPHS remedies in the response
            category: Query category hint (career, marriage, health, etc.)
            response_format: Response format — "text" or "json"
            images: Up to 5 photos to read with the question, such as a kundli
                chart: bytes, a data URI, base64 or an https URL. Needs
                speed="pro-ultra"; a refused photo is not charged (see
                ``IMAGE_INPUT_ERROR_CODES``).

        The API checks the tier and the answer-length controls (``version``,
        ``detail``, ``max_tokens``, ``stop``, ``seed``) before anything is billed
        and refuses an unsupported one with a coded 400 such as
        ``CONTROL_UNSUPPORTED_FOR_TIER`` (see :class:`QuestionErrorCode`). The
        client passes them through. Each is sent only when you set it. A 400 is
        never retried.

        Pro Ultra has two refusals of its own, neither charged:
        :class:`ProUltraUnavailableError` (503 ``PRO_ULTRA_UNAVAILABLE``: it cannot
        serve right now, and no other tier answers in its place) and
        :class:`OutputBudgetExhaustedError` (400 ``OUTPUT_BUDGET_EXHAUSTED``: the
        output budget went before any text was written and the request had no
        birth chart; retry with a higher ``max_tokens`` or ``detail="brief"``).

        An answer that reaches its output limit is a normal response, not an
        error: ``finish_reason`` is "length", ``truncated`` and ``degraded`` are
        True and ``degraded_reason`` is "budget_truncated". It is not charged, and
        the text may be cut off, so check ``truncated`` before showing it as final.
        Without a cut-off, ``finish_reason`` is set only when the request used
        ``detail``, ``stop`` or ``seed``; a stop-sequence ending reads "complete".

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

            Pro Ultra tier, a short answer capped at 600 output tokens:

            >>> response = client.ask_question(
            ...     question="What are my career prospects this year?",
            ...     birth_details=birth_details,
            ...     speed="pro-ultra",
            ...     detail="brief",
            ...     max_tokens=600
            ... )
        """
        data = {
            "question": question,
            "birthDetails": birth_details,
            "language": language or self.language
        }

        if system is not None:
            data["system"] = system
        data.update(_generation_controls(speed, version, detail, max_tokens, stop, seed))
        if images:
            # Imported here: the client module keeps the names it had.
            from .palmistry import encode_question_images

            data["images"] = encode_question_images(images)
        if conversation_id is not None:
            data["conversationId"] = conversation_id
        if partner_birth_details is not None:
            data["partnerBirthDetails"] = partner_birth_details
        if include_remedies is not None:
            data["includeRemedies"] = include_remedies
        if category is not None:
            data["category"] = category
        if response_format is not None:
            data["responseFormat"] = response_format

        result = self._request("POST", "/api/v1/astrology/query", data=data)
        return QuestionResponse.from_dict(result)

    def ask_vastu_report(
        self,
        question: str,
        report: Optional[Dict[str, Any]] = None,
        *,
        report_ref: Optional[Dict[str, str]] = None,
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
        Ask a question about a Vastu report you already hold.

        Pass either ``report`` (the report body) or ``report_ref`` (an uploaded
        report PDF: ``{"type": "upload", "id": upload["uploadId"]}`` from
        ``upload_vastu_report``), never both.

        Pass the body returned by plan/analyze, plan/report, plan/generate,
        audit or score endpoints (up to 64 KB; drop ``svg``). Birth details are
        not needed. On a follow-up, pass ``conversation_id`` and omit
        ``report``; the conversation's saved report is reused.

        ``speed`` is "standard" (default), "fast", "eco" or "pro-ultra". The
        answer-length controls are the same as on ``ask_question``: ``version``
        ("2.5" or "2"; standard speed only), ``detail`` ("brief", "standard" or
        "detailed"), ``max_tokens`` (sent as ``maxTokens``), ``stop`` (one string
        or a list of 1 to 4) and ``seed``. Each is sent only when you set it; the
        API refuses an unsupported control before billing.

        Returns:
            QuestionResponse whose ``vastu_context`` lists the report rows the
            answer may cite and the ones it did cite.

        Example:
            >>> report = client.vastu("plan/analyze", {...})
            >>> first = client.ask_vastu_report("What should I fix first?", report)
            >>> client.ask_vastu_report("And the kitchen?",
            ...                         conversation_id=first.conversation_id)
        """
        if report is not None and report_ref is not None:
            raise ValueError("ask_vastu_report takes exactly one of report or report_ref, not both")
        if report_ref is not None and not (
            isinstance(report_ref, Mapping)
            and report_ref.get("type") == "upload"
            and isinstance(report_ref.get("id"), str)
            and _VASTU_UPLOAD_ID.match(report_ref["id"])
        ):
            raise ValueError('report_ref must be {"type": "upload", "id": "vup_..."} from upload_vastu_report')
        if report is None and report_ref is None and not conversation_id:
            raise ValueError("ask_vastu_report needs a report, a report_ref or a conversation_id that already holds one")
        data: Dict[str, Any] = {"question": question, "language": language or self.language}
        if report is not None:
            data["vastuContext"] = {"report": report}
        if report_ref is not None:
            data["vastuContext"] = {"reportRef": {"type": report_ref["type"], "id": report_ref["id"]}}
        if conversation_id is not None:
            data["conversationId"] = conversation_id
        data.update(_generation_controls(speed, version, detail, max_tokens, stop, seed))
        result = self._request("POST", "/api/v1/astrology/query", data=data)
        return QuestionResponse.from_dict(result)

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
        images: Optional[List[Any]] = None
    ) -> Iterator[str]:
        """
        Stream conversational astrology question response in real-time.

        For named, typed events (``clause``, ``ask_user``, ``completed``...) use
        :meth:`stream_question`; this method yields raw data strings.

        Args:
            question: Your astrology question
            birth_details: Birth information
            language: Response language
            speed: Delivery tier — "standard" (default), "fast", "eco" or "pro-ultra"
            version: "2.5" (default) or "2" (retiring); standard speed only
            detail: "brief", "standard" or "detailed"
            max_tokens: Output-token limit for this answer (sent as ``maxTokens``)
            stop: One stop sequence, or a list of 1 to 4
            seed: Integer sampling hint, best effort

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
        data = self._stream_body(question, birth_details, language, conversation_id, speed, version, detail, max_tokens, stop, seed, images)

        # Route through self.session (a _VedikaSession) so redirects are never
        # followed — a top-level requests.post() would follow a 307 and resend
        # the private body to another origin.
        with self._post_stream(data) as response:
            _refuse_redirect(response)
            if response.status_code >= 400:
                _raise_api_error(response, self.api_key)
            if response.status_code != 200:
                raise VedikaAPIError(f"Stream request failed: HTTP {response.status_code}", status_code=response.status_code)

            from ._stream import guard_stream

            yield from guard_stream(iter_sse_data(response.iter_content(chunk_size=512)))

    def _stream_body(self, question, birth_details, language, conversation_id, speed, version, detail, max_tokens, stop, seed, images=None):
        if self.sandbox:
            self._sandbox_endpoint("/api/v1/astrology/query/stream")
        data = {
            "question": question,
            "birthDetails": birth_details,
            "language": language or self.language
        }
        if conversation_id is not None:
            data["conversationId"] = conversation_id
        data.update(_generation_controls(speed, version, detail, max_tokens, stop, seed))
        if images:
            # Imported here: the client module keeps the names it had.
            from .palmistry import encode_question_images

            data["images"] = encode_question_images(images)
        return data

    def _post_stream(self, data):
        """Open the stream request; a timeout or a dropped connection becomes a typed error."""
        from .exceptions import NetworkError, TimeoutError

        url = f"{self.base_url}/api/v1/astrology/query/stream"
        try:
            return self.session.post(url, json=data, stream=True, timeout=self.timeout)
        except requests.exceptions.Timeout:
            raise TimeoutError(
                "Request timed out. For complex queries, try increasing timeout.", status_code=None
            ) from None
        except requests.exceptions.RequestException:
            raise NetworkError("Request failed. Check the connection and retry.") from None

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
        images: Optional[List[Any]] = None
    ):
        """Open the answer stream and read it as typed events.

        Returns a :class:`~vedika._stream.QuestionStream`: iterate it for
        named, parsed events (``started``, ``clause``, ``ask_user``,
        ``completed``...; an unknown frame is ``type == "unknown"``, never an
        error), or call ``final_answer()``. It carries ``request_id`` and
        ``rate_limit`` from the response headers. Use it in a ``with`` block, or
        call ``close()``, to cancel and release the connection.

        Example:
            >>> with client.stream_question(question, birth_details) as stream:
            ...     for event in stream:
            ...         if event.type == "clause":
            ...             print(event.data["text"], end="")
            ...         elif event.type == "ask_user":
            ...             show_card(event.data)   # AskUser
            ...     print(stream.conversation_id, stream.request_id)
        """
        from ._stream import QuestionStream, read_response_meta

        data = self._stream_body(question, birth_details, language, conversation_id, speed, version, detail, max_tokens, stop, seed, images)
        cm = self._post_stream(data)
        response = cm.__enter__()
        try:
            _refuse_redirect(response)
            if response.status_code >= 400:
                _raise_api_error(response, self.api_key)
            if response.status_code != 200:
                raise VedikaAPIError(f"Stream request failed: HTTP {response.status_code}", status_code=response.status_code)
        except BaseException:
            cm.__exit__(None, None, None)
            raise
        request_id, rate_limit = read_response_meta(getattr(response, "headers", None))
        from ._sse import iter_sse_events

        from ._stream import guard_stream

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
        from ._stream import ask_user_reply_text
        from .exceptions import InvalidInputError

        if not isinstance(conversation_id, str) or not conversation_id:
            raise InvalidInputError("reply_to_ask_user needs the conversation_id of the turn that asked")
        try:
            question = ask_user_reply_text(picks)
        except ValueError as exc:
            raise InvalidInputError(str(exc)) from None
        return self.stream_question(question, birth_details, language, conversation_id=conversation_id, **controls)

    def get_birth_chart(
        self,
        datetime: str,
        latitude: float,
        longitude: float,
        timezone: str = "UTC",
        ayanamsa: str = "lahiri"
    ) -> BirthChart:
        """
        Generate a complete birth chart.

        Args:
            datetime: Birth datetime in ISO 8601 format
            latitude: Birth location latitude
            longitude: Birth location longitude
            timezone: Timezone (default: "UTC")
            ayanamsa: Ayanamsa system (default: "lahiri")

        Returns:
            BirthChart with planets, houses, and ascendant
        """
        data = {
            "birthDetails": {
                "datetime": datetime,
                "latitude": latitude,
                "longitude": longitude,
                "timezone": timezone
            },
            "ayanamsa": ayanamsa
        }

        result = self._request("POST", "/api/v1/chart", data=data)
        return BirthChart.from_dict(result)

    def get_dashas(
        self,
        birth_details: Dict[str, Any]
    ) -> DashaResponse:
        """
        Get Vimshottari Dasha periods.

        Args:
            birth_details: Birth information

        Returns:
            DashaResponse with mahadashas, antardashas, and pratyantardashas
        """
        result = _v2_payload(self._request("POST", "/v2/astrology/dasha-periods", data=birth_details))
        # Bridge the v2 snake_case period keys to the legacy model shape.
        # v2 nests antar_dasha[] inside each maha period; the legacy model
        # exposes flat mahadashas + the antar/pratyantar of the CURRENT maha
        # (full nesting always available via .raw).
        periods = result.get("maha_dasha") or []
        def _map(d):
            return {
                "planet": d.get("planet", ""),
                "startDate": d.get("start_date", ""),
                "endDate": d.get("end_date", ""),
                "durationYears": d.get("duration_years", 0.0),
            }
        cur = result.get("current_dasha") if isinstance(result.get("current_dasha"), dict) else {}
        cur_maha = cur.get("maha_dasha") or {}
        cur_full = next((p for p in periods if p.get("planet") == cur_maha.get("planet")), {})
        antars = cur_full.get("antar_dasha") or []
        cur_antar = cur.get("antar_dasha") or {}
        cur_antar_full = next((a for a in antars if a.get("planet") == cur_antar.get("planet")), {})
        pratyantars = cur_antar_full.get("pratyantar_dasha") or cur_antar_full.get("pratyantar") or []
        bridged = {
            **result,
            "mahadashas": [_map(d) for d in periods],
            "antardashas": [_map(a) for a in antars],
            "pratyantardashas": [_map(p) for p in pratyantars],
            "currentDasha": cur_maha.get("planet")
                if isinstance(result.get("current_dasha"), dict) else result.get("current_dasha"),
        }
        obj = DashaResponse.from_dict(bridged)
        obj.raw = result
        return obj

    def check_compatibility(
        self,
        person1_details: Dict[str, Any],
        person2_details: Dict[str, Any]
    ) -> CompatibilityResponse:
        """
        Check marriage compatibility using Ashtakoota matching.

        Args:
            person1_details: First person's birth details
            person2_details: Second person's birth details

        Returns:
            CompatibilityResponse with score and analysis
        """
        data = {
            "person1": person1_details,
            "person2": person2_details
        }

        result = self._request("POST", "/api/v1/compatibility", data=data)
        return CompatibilityResponse.from_dict(result)

    def detect_yogas(
        self,
        birth_details: Dict[str, Any]
    ) -> YogaResponse:
        """
        Detect 300+ astrological yogas.

        Args:
            birth_details: Birth information

        Returns:
            YogaResponse with detected yogas and descriptions
        """
        result = _v2_payload(self._request("POST", "/v2/astrology/jaimini/rajayogas", data=birth_details))
        obj = YogaResponse.from_dict(result)
        obj.raw = result
        return obj

    def analyze_doshas(
        self,
        birth_details: Dict[str, Any]
    ) -> DoshaResponse:
        """
        Analyze doshas (Kaal Sarp, Mangal, Sade Sati, etc.).

        Args:
            birth_details: Birth information

        Returns:
            DoshaResponse with dosha analysis and remedies
        """
        result = _v2_payload(self._request("POST", "/v2/astrology/all-doshas", data=birth_details))
        obj = DoshaResponse.from_dict(result)
        obj.raw = result
        return obj

    def get_muhurtha(
        self,
        date: str,
        location: Dict[str, float],
        event_type: str
    ) -> MuhurthaResponse:
        """
        Find auspicious times (Muhurtha) for important events.

        Args:
            date: Date in YYYY-MM-DD format
            location: Location coordinates (latitude, longitude)
            event_type: Type of event (wedding, business, etc.)

        Returns:
            MuhurthaResponse with auspicious and inauspicious times
        """
        data = {
            "date": date,
            "latitude": location.get("latitude") if isinstance(location, dict) else None,
            "longitude": location.get("longitude") if isinstance(location, dict) else None,
            "eventType": event_type
        }

        result = _v2_payload(self._request("POST", "/v2/astrology/muhurta", data=data))
        obj = MuhurthaResponse.from_dict(result)
        obj.raw = result
        return obj

    def get_numerology(
        self,
        name: str,
        birth_date: str
    ) -> NumerologyResponse:
        """
        Get numerology analysis (37 calculations).

        Args:
            name: Full name
            birth_date: Birth date in YYYY-MM-DD format

        Returns:
            NumerologyResponse with life path, expression, and soul urge numbers
        """
        data = {
            "name": name,
            "birthDate": birth_date
        }

        result = _v2_payload(self._request("POST", "/v2/astrology/numerology/complete", data=data))
        obj = NumerologyResponse.from_dict(result)
        obj.raw = result
        return obj

    # ═══════════════════════════════════════════
    # Vastu (98 logical operations, mounted under two public aliases)
    # Mirrors the Flutter SDK's Vastu surface. Vastu takes a BUILDING (plot
    # polygon, room list, compass zone) — NEVER a birth chart. Every path
    # below is pinned to the 82 logical Vastu routes the public API serves.
    # ═══════════════════════════════════════════

    def vastu_plan_import_image(self, params: _shapes.VastuPlanImportImageRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanImportImageResponse:
        return cast("VastuPlanImportImageResponse", self.vastu("plan/import-image", dict(params), idempotency_key=idempotency_key))

    def vastu_plan_import_pdf(self, params: _shapes.VastuPlanImportPdfRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanImportPdfResponse:
        return cast("VastuPlanImportPdfResponse", self.vastu("plan/import-pdf", dict(params), idempotency_key=idempotency_key))

    def vastu(self, op: str, params: Dict[str, Any], *, idempotency_key: Optional[str] = None) -> Dict[str, Any]:
        """Any Vastu operation by its path suffix under `/v2/astrology/vastu/`.

        Generic escape hatch for the long tail of the 82-operation surface.
        Vastu takes a BUILDING (plot polygon, rooms, compass zone), never a
        birth chart.

        Args:
            op: Path suffix, e.g. "score/overall", "room/kitchen",
                "audit/floor-plan". A leading slash is stripped.
            params: Building/plot/room payload (NOT birth_details)

        Example:
            >>> client.vastu("score/overall", {"rooms": [...], "plot": {...}})
        """
        path = op.lstrip("/")
        if path.startswith("jobs/"):
            job = _VASTU_JOB_PATH.match(path)
            if not job:
                raise ValueError("Job paths are jobs/{job_id}, jobs/{job_id}/results and jobs/{job_id}/cancel")
            _vastu_job_id(job.group(1))
        # reference/* tables (11, incl. gate-obstructions) are GET-only
        # (POST -> 405); direction/declination is a GET+POST dual whose
        # verified path is GET-with-query; jobs/{id} and jobs/{id}/results are
        # GET. Everything else is POST. Matches the public API's GET and
        # dual routes and its job routes.
        if _is_vastu_get_path(path):
            return self._request(
                "GET", f"/v2/astrology/vastu/{path}", params=params, idempotency_key=idempotency_key
            )
        return self._request(
            "POST", f"/v2/astrology/vastu/{path}", data=params, idempotency_key=idempotency_key
        )

    def vastu_portfolio_search(self, params: _shapes.VastuPortfolioSearchRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioSearchResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_SEARCH, params, idempotency_key=idempotency_key)

    def vastu_portfolio_compare(self, params: _shapes.VastuPortfolioCompareRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioCompareResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_COMPARE, params, idempotency_key=idempotency_key)

    def vastu_portfolio_analytics(self, params: _shapes.VastuPortfolioAnalyticsRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioAnalyticsResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_ANALYTICS, params, idempotency_key=idempotency_key)

    def vastu_portfolio_usage(self, params: _shapes.VastuPortfolioUsageRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioUsageResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_USAGE, params, idempotency_key=idempotency_key)

    def vastu_portfolio_usage_export(self, params: _shapes.VastuPortfolioUsageExportRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioUsageExportResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_USAGE_EXPORT, params, idempotency_key=idempotency_key)

    def vastu_portfolio_budgets_set(self, params: _shapes.VastuPortfolioBudgetsSetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioBudgetsSetResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_BUDGETS_SET, params, idempotency_key=idempotency_key)

    def vastu_portfolio_budgets_get(self, params: _shapes.VastuPortfolioBudgetsGetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioBudgetsGetResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_BUDGETS_GET, params, idempotency_key=idempotency_key)
    def vastu_drawing_sheet(self, params: _shapes.VastuDrawingSheetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuDrawingSheetResponse:
        return cast("VastuDrawingSheetResponse", self._request("POST", "/v2/vastu/report/drawing-sheet", data=dict(params), idempotency_key=idempotency_key))

    def vastu_workspace(self, operation: Literal["properties", "jobs", "get", "list", "reset", "webhook", "report"], params: Optional[_shapes.VastuWorkspaceRequest] = None) -> _shapes.VastuWorkspaceResponse:
        if operation not in ("properties", "jobs", "get", "list", "reset", "webhook", "report"):
            raise ValueError("Unknown workspace operation")
        return cast("VastuWorkspaceResponse", self._request("POST", f"/sandbox/v2/vastu/workspace/{operation}", data=dict(params or {})))

    def vastu_properties_create(self, params: _shapes.VastuPropertiesCreateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCreateResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_CREATE, params, idempotency_key=idempotency_key)

    def vastu_properties_update(self, params: _shapes.VastuPropertiesUpdateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesUpdateResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_UPDATE, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_get(self, params: _shapes.VastuPropertiesCollaborationGetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationGetResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_GET, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_invite(self, params: _shapes.VastuPropertiesCollaborationInviteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationInviteResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_INVITE, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_revoke(self, params: _shapes.VastuPropertiesCollaborationRevokeRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationRevokeResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_REVOKE, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_members(self, params: _shapes.VastuPropertiesCollaborationMembersRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationMembersResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_MEMBERS, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_comment(self, params: _shapes.VastuPropertiesCollaborationCommentRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationCommentResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_COMMENT, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_review(self, params: _shapes.VastuPropertiesCollaborationReviewRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationReviewResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_REVIEW, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_update(self, params: _shapes.VastuPropertiesCollaborationUpdateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationUpdateResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_UPDATE, params, idempotency_key=idempotency_key)

    def vastu_properties_activity_list(self, params: _shapes.VastuPropertiesActivityListRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesActivityListResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_ACTIVITY_LIST, params, idempotency_key=idempotency_key)

    def vastu_properties_activity_export(self, params: _shapes.VastuPropertiesActivityExportRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesActivityExportResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_ACTIVITY_EXPORT, params, idempotency_key=idempotency_key)

    def vastu_properties_get(self, params: _shapes.VastuPropertiesGetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesGetResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_GET, params, idempotency_key=idempotency_key)

    def vastu_properties_list(self, params: _shapes.VastuPropertiesListRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesListResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_LIST, params, idempotency_key=idempotency_key)

    def vastu_properties_delete(self, params: _shapes.VastuPropertiesDeleteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesDeleteResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_DELETE, params, idempotency_key=idempotency_key)

    def vastu_properties_link_scan(self, params: _shapes.VastuPropertiesLinkScanRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesLinkScanResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_LINK_SCAN, params, idempotency_key=idempotency_key)

    def vastu_archive_tier(self, params: _shapes.VastuArchiveTierRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArchiveTierResponse:
        return self.vastu_operation(VastuOperation.ARCHIVE_TIER, params, idempotency_key=idempotency_key)

    def vastu_archive_export(self, params: _shapes.VastuArchiveExportRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArchiveExportResponse:
        return self.vastu_operation(VastuOperation.ARCHIVE_EXPORT, params, idempotency_key=idempotency_key)

    def vastu_archive_delete(self, params: _shapes.VastuArchiveDeleteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArchiveDeleteResponse:
        return self.vastu_operation(VastuOperation.ARCHIVE_DELETE, params, idempotency_key=idempotency_key)

    def vastu_archive_summary(self, params: _shapes.VastuArchiveSummaryRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArchiveSummaryResponse:
        return self.vastu_operation(VastuOperation.ARCHIVE_SUMMARY, params, idempotency_key=idempotency_key)

    def vastu_feed_listings(self, params: _shapes.VastuFeedListingsRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuFeedListingsResponse:
        return self.vastu_operation(VastuOperation.FEED_LISTINGS, params, idempotency_key=idempotency_key)

    def vastu_quote_calculate(self, params: _shapes.VastuQuoteCalculateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuQuoteCalculateResponse:
        return self.vastu_operation(VastuOperation.QUOTE_CALCULATE, params, idempotency_key=idempotency_key)

    def vastu_remediation_tasks_upsert(self, params: _shapes.VastuRemediationTasksUpsertRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRemediationTasksUpsertResponse:
        return self.vastu_operation(VastuOperation.REMEDIATION_TASKS_UPSERT, params, idempotency_key=idempotency_key)

    def vastu_remediation_tasks_list(self, params: _shapes.VastuRemediationTasksListRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRemediationTasksListResponse:
        return self.vastu_operation(VastuOperation.REMEDIATION_TASKS_LIST, params, idempotency_key=idempotency_key)

    def vastu_remediation_tasks_delete(self, params: _shapes.VastuRemediationTasksDeleteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRemediationTasksDeleteResponse:
        return self.vastu_operation(VastuOperation.REMEDIATION_TASKS_DELETE, params, idempotency_key=idempotency_key)

    def vastu_remediation_reassess(self, params: _shapes.VastuRemediationReassessRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRemediationReassessResponse:
        return self.vastu_operation(VastuOperation.REMEDIATION_REASSESS, params, idempotency_key=idempotency_key)

    def vastu_merchant_catalog_upload(self, params: _shapes.VastuMerchantCatalogUploadRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMerchantCatalogUploadResponse:
        return self.vastu_operation(VastuOperation.MERCHANT_CATALOG_UPLOAD, params, idempotency_key=idempotency_key)

    def vastu_merchant_catalog_get(self, params: _shapes.VastuMerchantCatalogGetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMerchantCatalogGetResponse:
        return self.vastu_operation(VastuOperation.MERCHANT_CATALOG_GET, params, idempotency_key=idempotency_key)

    def vastu_merchant_catalog_delete(self, params: _shapes.VastuMerchantCatalogDeleteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMerchantCatalogDeleteResponse:
        return self.vastu_operation(VastuOperation.MERCHANT_CATALOG_DELETE, params, idempotency_key=idempotency_key)

    def vastu_merchant_remedies(self, params: _shapes.VastuMerchantRemediesRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMerchantRemediesResponse:
        return self.vastu_operation(VastuOperation.MERCHANT_REMEDIES, params, idempotency_key=idempotency_key)

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REMEDIATION_TASKS_UPSERT], params: _shapes.VastuRemediationTasksUpsertRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRemediationTasksUpsertResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REMEDIATION_TASKS_LIST], params: _shapes.VastuRemediationTasksListRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRemediationTasksListResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REMEDIATION_TASKS_DELETE], params: _shapes.VastuRemediationTasksDeleteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRemediationTasksDeleteResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REMEDIATION_REASSESS], params: _shapes.VastuRemediationReassessRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRemediationReassessResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.MERCHANT_CATALOG_UPLOAD], params: _shapes.VastuMerchantCatalogUploadRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMerchantCatalogUploadResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.MERCHANT_CATALOG_GET], params: _shapes.VastuMerchantCatalogGetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMerchantCatalogGetResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.MERCHANT_CATALOG_DELETE], params: _shapes.VastuMerchantCatalogDeleteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMerchantCatalogDeleteResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.MERCHANT_REMEDIES], params: _shapes.VastuMerchantRemediesRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMerchantRemediesResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PORTFOLIO_SEARCH], params: _shapes.VastuPortfolioSearchRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioSearchResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PORTFOLIO_COMPARE], params: _shapes.VastuPortfolioCompareRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioCompareResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PORTFOLIO_ANALYTICS], params: _shapes.VastuPortfolioAnalyticsRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioAnalyticsResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PORTFOLIO_USAGE], params: _shapes.VastuPortfolioUsageRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioUsageResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PORTFOLIO_USAGE_EXPORT], params: _shapes.VastuPortfolioUsageExportRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioUsageExportResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PORTFOLIO_BUDGETS_SET], params: _shapes.VastuPortfolioBudgetsSetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioBudgetsSetResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PORTFOLIO_BUDGETS_GET], params: _shapes.VastuPortfolioBudgetsGetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioBudgetsGetResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.DRAWING_SHEET], params: _shapes.VastuDrawingSheetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuDrawingSheetResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_CREATE], params: _shapes.VastuPropertiesCreateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCreateResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_UPDATE], params: _shapes.VastuPropertiesUpdateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesUpdateResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_COLLABORATION_GET], params: _shapes.VastuPropertiesCollaborationGetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationGetResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_COLLABORATION_INVITE], params: _shapes.VastuPropertiesCollaborationInviteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationInviteResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_COLLABORATION_REVOKE], params: _shapes.VastuPropertiesCollaborationRevokeRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationRevokeResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_COLLABORATION_MEMBERS], params: _shapes.VastuPropertiesCollaborationMembersRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationMembersResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_COLLABORATION_COMMENT], params: _shapes.VastuPropertiesCollaborationCommentRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationCommentResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_COLLABORATION_REVIEW], params: _shapes.VastuPropertiesCollaborationReviewRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationReviewResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_COLLABORATION_UPDATE], params: _shapes.VastuPropertiesCollaborationUpdateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationUpdateResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_ACTIVITY_LIST], params: _shapes.VastuPropertiesActivityListRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesActivityListResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_ACTIVITY_EXPORT], params: _shapes.VastuPropertiesActivityExportRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesActivityExportResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_GET], params: _shapes.VastuPropertiesGetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesGetResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_LIST], params: _shapes.VastuPropertiesListRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesListResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_DELETE], params: _shapes.VastuPropertiesDeleteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesDeleteResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PROPERTIES_LINK_SCAN], params: _shapes.VastuPropertiesLinkScanRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesLinkScanResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ARCHIVE_TIER], params: _shapes.VastuArchiveTierRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArchiveTierResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ARCHIVE_EXPORT], params: _shapes.VastuArchiveExportRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArchiveExportResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ARCHIVE_DELETE], params: _shapes.VastuArchiveDeleteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArchiveDeleteResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ARCHIVE_SUMMARY], params: _shapes.VastuArchiveSummaryRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArchiveSummaryResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.FEED_LISTINGS], params: _shapes.VastuFeedListingsRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuFeedListingsResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.QUOTE_CALCULATE], params: _shapes.VastuQuoteCalculateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuQuoteCalculateResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLOT_SHAPE], params: _shapes.VastuPlotShapeRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlotShapeResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLOT_RATIO], params: _shapes.VastuPlotRatioRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlotRatioResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ENTRANCE_PADA], params: _shapes.VastuEntrancePadaRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuEntrancePadaResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.DIRECTION_CORRECT], params: _shapes.VastuDirectionCorrectRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuDirectionCorrectResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.DIRECTION_DECLINATION], params: _shapes.VastuDirectionDeclinationRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuDirectionDeclinationResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.DIRECTION_ZONE_FROM_BEARING], params: _shapes.VastuDirectionZoneFromBearingRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuDirectionZoneFromBearingResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AUDIT_FLOOR_PLAN], params: _shapes.VastuAuditFloorPlanRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuAuditFloorPlanResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AUDIT_FLOOR_PLAN_DETAILED], params: _shapes.VastuAuditFloorPlanDetailedRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuAuditFloorPlanDetailedResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AUDIT_SINGLE_ROOM], params: _shapes.VastuAuditSingleRoomRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuAuditSingleRoomResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AR_SCAN_QUALITY], params: _shapes.VastuArScanQualityRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArScanQualityResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.MANDALA_PROJECT_9_ZONE], params: _shapes.VastuMandalaProject9ZoneRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMandalaProject9ZoneResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.MANDALA_PROJECT_81_PADA], params: _shapes.VastuMandalaProject81PadaRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMandalaProject81PadaResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.MANDALA_PROJECT_BRAHMASTHAN], params: _shapes.VastuMandalaProjectBrahmasthanRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMandalaProjectBrahmasthanResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REFERENCE_DIRECTIONS_8], params: None = None, *, idempotency_key: Optional[str] = None) -> _shapes.VastuReferenceDirections8Response: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REFERENCE_MANDALA_9_ZONE], params: None = None, *, idempotency_key: Optional[str] = None) -> _shapes.VastuReferenceMandala9ZoneResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REFERENCE_MANDALA_45_DEVATAS], params: None = None, *, idempotency_key: Optional[str] = None) -> _shapes.VastuReferenceMandala45DevatasResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REFERENCE_DEFECTS_CATALOG], params: None = None, *, idempotency_key: Optional[str] = None) -> _shapes.VastuReferenceDefectsCatalogResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REFERENCE_REMEDIES_CATALOG], params: None = None, *, idempotency_key: Optional[str] = None) -> _shapes.VastuReferenceRemediesCatalogResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REFERENCE_DIRECTIONS_16], params: None = None, *, idempotency_key: Optional[str] = None) -> _shapes.VastuReferenceDirections16Response: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REFERENCE_DIRECTIONS_32], params: None = None, *, idempotency_key: Optional[str] = None) -> _shapes.VastuReferenceDirections32Response: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REFERENCE_COLORS_BY_ZONE], params: None = None, *, idempotency_key: Optional[str] = None) -> _shapes.VastuReferenceColorsByZoneResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REFERENCE_MATERIALS_BY_ZONE], params: None = None, *, idempotency_key: Optional[str] = None) -> _shapes.VastuReferenceMaterialsByZoneResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REFERENCE_MANDALA_64_PADA], params: None = None, *, idempotency_key: Optional[str] = None) -> _shapes.VastuReferenceMandala64PadaResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.REFERENCE_GATE_OBSTRUCTIONS], params: None = None, *, idempotency_key: Optional[str] = None) -> _shapes.VastuReferenceGateObstructionsResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ROOM_KITCHEN], params: _shapes.VastuRoomKitchenRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRoomKitchenResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ROOM_BEDROOM], params: _shapes.VastuRoomBedroomRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRoomBedroomResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ROOM_POOJA], params: _shapes.VastuRoomPoojaRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRoomPoojaResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ROOM_TOILET], params: _shapes.VastuRoomToiletRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRoomToiletResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ROOM_STAIRCASE], params: _shapes.VastuRoomStaircaseRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRoomStaircaseResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ROOM_STUDY], params: _shapes.VastuRoomStudyRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRoomStudyResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ROOM_LIVING], params: _shapes.VastuRoomLivingRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRoomLivingResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ROOM_DINING], params: _shapes.VastuRoomDiningRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRoomDiningResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ROOM_STORE_OPERATION], params: _shapes.VastuRoomStoreRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRoomStoreResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ROOM_WATER_STORAGE], params: _shapes.VastuRoomWaterStorageRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRoomWaterStorageResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLACEMENT_BOREWELL], params: _shapes.VastuPlacementBorewellRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlacementBorewellResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLACEMENT_WELL], params: _shapes.VastuPlacementWellRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlacementWellResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLACEMENT_SEPTIC_TANK], params: _shapes.VastuPlacementSepticTankRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlacementSepticTankResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLACEMENT_OVERHEAD_TANK], params: _shapes.VastuPlacementOverheadTankRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlacementOverheadTankResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLACEMENT_TREE], params: _shapes.VastuPlacementTreeRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlacementTreeResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLACEMENT_GARDEN], params: _shapes.VastuPlacementGardenRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlacementGardenResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLACEMENT_BALCONY], params: _shapes.VastuPlacementBalconyRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlacementBalconyResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLACEMENT_WINDOW], params: _shapes.VastuPlacementWindowRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlacementWindowResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLACEMENT_GENERATOR_ELECTRICAL], params: _shapes.VastuPlacementGeneratorElectricalRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlacementGeneratorElectricalResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLACEMENT_MAIN_GATE], params: _shapes.VastuPlacementMainGateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlacementMainGateResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLOT_EXTENSIONS_CUTS], params: _shapes.VastuPlotExtensionsCutsRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlotExtensionsCutsResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLOT_SLOPE], params: _shapes.VastuPlotSlopeRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlotSlopeResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLOT_ORIENTATION], params: _shapes.VastuPlotOrientationRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlotOrientationResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLOT_ROAD_ORIENTATION], params: _shapes.VastuPlotRoadOrientationRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlotRoadOrientationResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ENTRANCE_RECOMMEND], params: _shapes.VastuEntranceRecommendRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuEntranceRecommendResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ELEMENTS_DISTRIBUTION], params: _shapes.VastuElementsDistributionRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuElementsDistributionResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ELEMENTS_BALANCE_SUGGEST], params: _shapes.VastuElementsBalanceSuggestRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuElementsBalanceSuggestResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.DIRECTION_AUSPICIOUS_FACING], params: _shapes.VastuDirectionAuspiciousFacingRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuDirectionAuspiciousFacingResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SCORE_OVERALL], params: _shapes.VastuScoreOverallRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuScoreOverallResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SCORE_ZONE_WISE], params: _shapes.VastuScoreZoneWiseRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuScoreZoneWiseResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SCORE_COMPLIANCE_INDEX], params: _shapes.VastuScoreComplianceIndexRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuScoreComplianceIndexResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.MULTI_STOREY_FLOOR_RULES], params: _shapes.VastuMultiStoreyFloorRulesRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMultiStoreyFloorRulesResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.COMPOUND_WALL_ANALYSIS], params: _shapes.VastuCompoundWallAnalysisRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuCompoundWallAnalysisResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.FLOOR_LEVEL_ANALYSIS], params: _shapes.VastuFloorLevelAnalysisRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuFloorLevelAnalysisResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SPECIALIZED_RESIDENTIAL], params: _shapes.VastuSpecializedResidentialRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuSpecializedResidentialResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SPECIALIZED_COMMERCIAL], params: _shapes.VastuSpecializedCommercialRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuSpecializedCommercialResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SPECIALIZED_TEMPLE], params: _shapes.VastuSpecializedTempleRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuSpecializedTempleResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SPECIALIZED_FACTORY], params: _shapes.VastuSpecializedFactoryRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuSpecializedFactoryResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SPECIALIZED_HOSPITAL], params: _shapes.VastuSpecializedHospitalRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuSpecializedHospitalResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SPECIALIZED_RESTAURANT], params: _shapes.VastuSpecializedRestaurantRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuSpecializedRestaurantResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SPECIALIZED_EDUCATIONAL], params: _shapes.VastuSpecializedEducationalRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuSpecializedEducationalResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.TIMING_BHUMI_PUJAN], params: _shapes.VastuTimingBhumiPujanRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuTimingBhumiPujanResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.TIMING_GRIHAPRAVESH], params: _shapes.VastuTimingGrihapraveshRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuTimingGrihapraveshResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.TIMING_CONSTRUCTION_START], params: _shapes.VastuTimingConstructionStartRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuTimingConstructionStartResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.TIMING_VASTU_SHANTI], params: _shapes.VastuTimingVastuShantiRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuTimingVastuShantiResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLAN_ANALYZE], params: _shapes.VastuPlanAnalyzeRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanAnalyzeResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLAN_IMPORT_DXF], params: _shapes.VastuPlanImportDxfRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanImportDxfResponse: ...
    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLAN_EXPORT_DXF], params: _shapes.VastuPlanExportDxfRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanExportDxfResponse: ...
    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLAN_IMPORT_IFC], params: _shapes.VastuPlanImportIfcRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanImportIfcResponse: ...
    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLAN_UPLOAD], params: _shapes.VastuPlanUploadRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanUploadResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLAN_REPORT], params: _shapes.VastuPlanReportRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanReportResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLAN_GENERATE], params: _shapes.VastuPlanGenerateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanGenerateResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLAN_FROM_REQUIREMENTS], params: _shapes.VastuPlanFromRequirementsRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanFromRequirementsResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLAN_OPTIMIZE], params: _shapes.VastuPlanOptimizeRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanOptimizeResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.FUSION_CHART], params: _shapes.VastuFusionChartRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuFusionChartResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.COMPARE_BEFORE_AFTER_REMEDY], params: _shapes.VastuCompareBeforeAfterRemedyRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuCompareBeforeAfterRemedyResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ENTRANCE_OBSTRUCTION_CHECK], params: _shapes.VastuEntranceObstructionCheckRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuEntranceObstructionCheckResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.DIRECTION_SUN_PATH], params: _shapes.VastuDirectionSunPathRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuDirectionSunPathResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AR_TRUE_NORTH_CALIBRATE], params: _shapes.VastuArTrueNorthCalibrateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArTrueNorthCalibrateResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ASSESSMENTS], params: _shapes.VastuAssessmentsRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuAssessmentsResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.ASSESSMENTS_BATCH], params: _shapes.VastuAssessmentsBatchRequest, *, idempotency_key: str) -> _shapes.VastuAssessmentsBatchResponse: ...
    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.JOBS], params: _shapes.VastuJobsRequest, *, idempotency_key: str) -> _shapes.VastuJobsResponse: ...
    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AR_HEATMAP_RASTER], params: _shapes.VastuArHeatmapRasterRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArHeatmapRasterResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AR_ANCHOR_RECOMMENDATIONS], params: _shapes.VastuArAnchorRecommendationsRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArAnchorRecommendationsResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AR_ZONE_TEXTURES], params: _shapes.VastuArZoneTexturesRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArZoneTexturesResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AR_YANTRA_MESHES], params: _shapes.VastuArYantraMeshesRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArYantraMeshesResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AR_DEITY_ICONS], params: _shapes.VastuArDeityIconsRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArDeityIconsResponse: ...

    def vastu_capture_merge(self, params: _shapes.VastuArCaptureMergeRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArCaptureMergeResponse:
        return self.vastu_operation(VastuOperation.AR_CAPTURE_MERGE, params, idempotency_key=idempotency_key)

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AR_CAPTURE_MERGE], params: _shapes.VastuArCaptureMergeRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArCaptureMergeResponse: ...

    def vastu_from_survey(self, params: _shapes.VastuPlotFromSurveyRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlotFromSurveyResponse:
        return self.vastu_operation(VastuOperation.PLOT_FROM_SURVEY, params, idempotency_key=idempotency_key)

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.PLOT_FROM_SURVEY], params: _shapes.VastuPlotFromSurveyRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlotFromSurveyResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AR_ROOM_CAPTURE], params: _shapes.VastuArRoomCaptureRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArRoomCaptureResponse: ...
    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AR_ATTESTATION_CHALLENGE], params: _shapes.VastuArAttestationChallengeRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArAttestationChallengeResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SCANS_SAVE], params: _shapes.VastuScansSaveRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuScansSaveResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SCANS_RETRIEVE], params: _shapes.VastuScansRetrieveRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuScansRetrieveResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SCANS_LIST], params: _shapes.VastuScansListRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuScansListResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SCANS_DELETE], params: _shapes.VastuScansDeleteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuScansDeleteResponse: ...

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.SCANS_TIMELAPSE], params: _shapes.VastuScansTimelapseRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuScansTimelapseResponse: ...

    def vastu_operation(
        self,
        operation: VastuOperation,
        params: Optional[Mapping[str, _shapes.VastuJsonValue]] = None,
        *,
        idempotency_key: Optional[str] = None,
    ) -> _shapes.VastuAnyResponse:
        """Call one entry from the exact OpenAPI-derived operation contract map.

        Each overload supplies its operation-specific request and response type.
        """
        if params is None:
            payload: Dict[str, _shapes.VastuJsonValue] = {}
        elif isinstance(params, Mapping):
            payload = dict(params)
        else:
            raise TypeError("Vastu request body must be a mapping")
        path = operation.value
        if "{id}" in path:
            raise ValueError(f"{path} carries a job id; use vastu_job_status, vastu_job_results or vastu_job_cancel")
        if _is_vastu_get_path(path):
            result = self._request("GET", f"/v2/astrology/vastu/{path}", params=payload, idempotency_key=idempotency_key)
        else:
            result = self._request("POST", f"/v2/astrology/vastu/{path}", data=payload, idempotency_key=idempotency_key)
        return cast("VastuAnyResponse", result)

    def vastu_job_submit(self, request: _shapes.VastuJobsRequest, *, idempotency_key: str) -> _shapes.VastuJobsResponse:
        """Queue 1 to 1,000 assessments and get a ``jobId`` back at once (202).

        ``idempotency_key`` is mandatory and must be retained by the caller.
        Save it with this exact request: after a lost response, submit the same
        body with the same key and the original job comes back
        (``data["replayed"]`` is True) instead of a second paid job. A different
        body under the same key is refused with 409. Each item is charged only
        after it succeeds.
        """
        return cast("VastuJobsResponse", self.vastu_operation(
            VastuOperation.JOBS, cast("Mapping[str, VastuJsonValue]", request), idempotency_key=idempotency_key
        ))

    def vastu_job_status(self, job_id: str) -> _shapes.VastuJobsIdResponse:
        """Status, per-state counts and billing of a job. Free."""
        return cast("VastuJobsIdResponse", self._request(
            "GET", f"/v2/astrology/vastu/jobs/{_vastu_job_id(job_id)}"
        ))

    def vastu_job_results(self, job_id: str, *, cursor: Optional[str] = None) -> _shapes.VastuJobsIdResultsResponse:
        """One page (up to 50) of finished item results, in item order. Free.

        Cursor pagination only: pass the previous page's ``nextCursor``; it is
        None on the last page. See ``vastu_job_result_items`` to walk them all.
        """
        if cursor is not None and (not isinstance(cursor, str) or not cursor or len(cursor) > 32):
            raise ValueError("cursor must be the nextCursor of the previous page (1 to 32 characters)")
        return cast("VastuJobsIdResultsResponse", self._request(
            "GET", f"/v2/astrology/vastu/jobs/{_vastu_job_id(job_id)}/results",
            params={"cursor": cursor} if cursor is not None else None,
        ))

    def vastu_job_result_items(self, job_id: str) -> Iterator[_shapes.VastuJobResultItem]:
        """Every finished item of a job, following ``nextCursor`` until it is None.

        Raises:
            ValueError: If the server reuses a cursor, including in a longer cycle.
        """
        cursor: Optional[str] = None
        seen_cursors: set[str] = set()
        while True:
            page = self.vastu_job_results(job_id, cursor=cursor)
            for item in page["data"]["results"]:
                yield item
            following = page["data"]["nextCursor"]
            if not following:
                return
            if following in seen_cursors:
                raise ValueError("The server returned the same results cursor twice")
            seen_cursors.add(following)
            cursor = following

    def vastu_job_cancel(self, job_id: str) -> _shapes.VastuJobsIdCancelResponse:
        """Stop a queued or running job. Items already charged stay charged; the rest are not run. Free."""
        return cast("VastuJobsIdCancelResponse", self._request(
            "POST", f"/v2/astrology/vastu/jobs/{_vastu_job_id(job_id)}/cancel"
        ))

    def upload_vastu_report(
        self, data: bytes, *, idempotency_key: str, filename: str = "report.pdf"
    ) -> _shapes.VastuChatUploadData:
        """Upload a report PDF (5 MiB, 40 pages, text layer) to ask questions about it.

        Pass the result to ``ask_vastu_report(question, report_ref={"type":
        "upload", "id": upload["uploadId"]})``. The upload is paid.

        ``idempotency_key`` is mandatory and names this one file permanently:
        after a lost response, call again with the same key and the same file
        and the original upload comes back without a second charge. Use a new
        key for every new file. 1 to 256 visible ASCII characters.
        """
        if not isinstance(idempotency_key, str) or not _VASTU_UPLOAD_KEY.match(idempotency_key):
            raise ValueError("A caller-retained Idempotency-Key of 1 to 256 visible ASCII characters is required")
        if not isinstance(data, (bytes, bytearray, memoryview)) or len(data) == 0:
            raise ValueError("data must be the non-empty bytes of a PDF")
        safe_name = re.sub(r'[\r\n"\\]', "_", filename or "report.pdf")
        return cast("VastuChatUploadData", self._request(
            "POST", "/api/v1/vastu/chat/uploads",
            files={"file": (safe_name, bytes(data), "application/pdf")},
            idempotency_key=idempotency_key,
        ))

    def vastu_reference(self, table: str) -> Dict[str, Any]:
        """Get a Vastu reference table (no building/chart input required).

        Args:
            table: Path suffix under reference/, e.g. "reference/mandala/9-zone",
                "reference/mandala/45-devatas", "reference/directions/8",
                "reference/defects/catalog", "reference/remedies/catalog",
                "reference/colors-by-zone", "reference/materials-by-zone",
                "reference/gate-obstructions"
        """
        return self._request("GET", f"/v2/astrology/vastu/{table.lstrip('/')}")

    def vastu_mandala_project(
        self, scheme: str, params: Dict[str, Any], *, idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Project a mandala onto a plot.

        Args:
            scheme: "9-zone", "81-pada", or "brahmasthan"
            params: Building payload, e.g. {"plotPolygon": [...], "bearingDeg": 0}
            idempotency_key: Optional caller-retained key. Save it to retry the
                same logical call after a lost response without paying twice.
        """
        return self._request(
            "POST", f"/v2/astrology/vastu/mandala/project/{scheme}", data=params,
            idempotency_key=idempotency_key,
        )

    def vastu_entrance_pada(
        self, params: _shapes.VastuEntrancePadaRequest, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuEntrancePadaResponse:
        """Door-pada classifier.

        Args:
            params: Building payload, e.g. {"plotPolygon": [...], "doorXY": [...],
                "bearingDeg": 0}
        """
        return self.vastu_operation(VastuOperation.ENTRANCE_PADA, params, idempotency_key=idempotency_key)

    def vastu_entrance_recommend(
        self, params: _shapes.VastuEntranceRecommendRequest, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuEntranceRecommendResponse:
        """Entrance recommendation.

        Args:
            params: Building payload, e.g. {"plot": {...}}
        """
        return self.vastu_operation(VastuOperation.ENTRANCE_RECOMMEND, params, idempotency_key=idempotency_key)

    def vastu_ar_scan_quality(
        self, params: _shapes.VastuArScanQualityRequest, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuArScanQualityResponse:
        """Grade an AR scan before you pay to audit it.

        Returns ``score`` (0-100), ``grade`` (A-F), per-dimension ``dimensions``,
        ``missingData``, ``warnings``, ``reScanSuggestions`` and
        ``acceptForAudit`` -- the one field worth branching on. Call this BEFORE
        an audit or assessment: a scan the grader will not accept produces
        findings nobody should be billed for.

        Every reading is optional, and an ABSENT reading is not a bad one -- the
        grader scores a missing dimension at a neutral 50 and says so in that
        dimension's ``reason``. Do not pass zeros for readings you do not have;
        that grades the scan as failing.

        Args:
            params: Any of ``pointCloudDensity`` (float), ``polygonClosure``
                (bool), ``roomsTagged`` (bool), ``compassConfidence`` (float),
                ``gpsConfidence`` (float), ``scanDurationSec`` (float),
                ``scannedAreaM2`` (float). These names are read verbatim by the
                handler; a misspelling is silently ignored.

        Example:
            >>> q = client.vastu_ar_scan_quality({
            ...     "pointCloudDensity": 850, "polygonClosure": True,
            ...     "roomsTagged": True, "compassConfidence": 0.9,
            ...     "gpsConfidence": 0.85, "scanDurationSec": 240,
            ...     "scannedAreaM2": 60,
            ... })
            >>> if not q["data"]["acceptForAudit"]:
            ...     print(q["data"]["reScanSuggestions"])
        """
        return self.vastu_operation(VastuOperation.AR_SCAN_QUALITY, params, idempotency_key=idempotency_key)

    def vastu_ar_true_north_calibrate(
        self, params: _shapes.VastuArTrueNorthCalibrateRequest, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuArTrueNorthCalibrateResponse:
        """Derive true north from a sun sighting, for a compass you cannot trust.

        Apply the returned ``offsetDeg`` as
        ``trueHeadingDeg = (deviceHeadingDeg + offsetDeg) % 360``.

        ALWAYS check ``reliable`` first. The sun is refused as a reference near
        the horizon and near the zenith (above ~70 degrees elevation), where its
        azimuth moves too fast to fix a heading; there ``reliable`` is False,
        ``reason`` says why, and ``offsetDeg`` must not be used.

        Args:
            params: ``lat``, ``lon``, ``datetime`` (ISO-8601 instant of the
                sighting) and ``deviceHeadingAtSunDeg``. All four required.
                Supply ``deviceHeadingAccuracyDeg`` and ``headingSampleAgeMs``
                for the reported quality gate; otherwise reliable is false.

        Example:
            >>> cal = client.vastu_ar_true_north_calibrate({
            ...     "lat": 28.61, "lon": 77.21,
            ...     "datetime": "2025-12-21T03:30:00Z",
            ...     "deviceHeadingAtSunDeg": 130.0,
            ... })
            >>> if cal["data"]["reliable"]:
            ...     apply_offset(cal["data"]["offsetDeg"])
        """
        return self.vastu_operation(VastuOperation.AR_TRUE_NORTH_CALIBRATE, params, idempotency_key=idempotency_key)

    def vastu_room(
        self, room_type: str, params: Dict[str, Any], *, idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Single-room placement, e.g. vastu_room("kitchen", {"zone": "southeast"}).

        Args:
            room_type: kitchen, bedroom, pooja, toilet, staircase, study, living,
                dining, store, or water-storage
            params: Building/room payload
        """
        return self._request(
            "POST", f"/v2/astrology/vastu/room/{room_type}", data=params, idempotency_key=idempotency_key
        )

    def vastu_placement(
        self, feature: str, params: Dict[str, Any], *, idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Site placement, e.g. vastu_placement("borewell", {"zone": "north-east"}).

        Args:
            feature: balcony, borewell, garden, generator-electrical, main-gate,
                overhead-tank, septic-tank, tree, well, or window
            params: Building/site payload
        """
        return self._request(
            "POST", f"/v2/astrology/vastu/placement/{feature}", data=params, idempotency_key=idempotency_key
        )

    def vastu_audit(
        self, kind: str, params: Dict[str, Any], *, idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Compliance audit.

        Args:
            kind: "single-room", "floor-plan", or "floor-plan-detailed"
            params: Building payload, e.g. {"rooms": [...], "plot": {...}}
        """
        return self._request(
            "POST", f"/v2/astrology/vastu/audit/{kind}", data=params, idempotency_key=idempotency_key
        )

    def vastu_listing_assessment(
        self, params: Dict[str, Any], *, idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Assess a real-estate listing's Vastu compliance.

        Folds ``score/overall``, the 9-zone reference, ``entrance/pada``, and
        ``ar/scan-quality`` into one buyer-facing verdict with a badge.

        Args:
            params: Must include ``inputSource`` ("seller-typed" |
                "plan-derived" | "ar-measured") -- it decides the badge and
                confidence ceiling and is never inferred. Only
                "plan-derived" and "ar-measured" listings can ever carry an
                assessed badge; "seller-typed" input is scored but never
                badge-eligible. Also takes ``rooms``, ``plot``, etc. like
                ``vastu_audit``.

        Returns:
            dict with ``score``, ``confidence``, ``badgeEligibility``
            (``{inputSource, badge, eligible, variant}``), ``findings``,
            ``grade``, and ``confidenceBasis``. Check
            ``badgeEligibility["eligible"]`` before showing a badge to a buyer.
        """
        return self._request(
            "POST", "/v2/astrology/vastu/assessments", data=params, idempotency_key=idempotency_key
        )

    def vastu_compare_versions(self, params: _shapes.VastuCompareVersionsRequest, *, idempotency_key: Optional[str] = None) -> Dict[str, Any]:
        return self._request("POST", "/v2/astrology/vastu/plan/compare-versions", data=params, idempotency_key=idempotency_key)

    def vastu_verify_receipt(self, params: _shapes.VastuReceiptVerifyRequest) -> Dict[str, Any]:
        return self._request("POST", "/v2/astrology/vastu/receipt/verify", data=params)

    def vastu_rule_versions(self) -> Dict[str, Any]:
        return self._request("GET", "/v2/astrology/vastu/rules/versions")

    def vastu_score(
        self, kind: str, params: Dict[str, Any], *, idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Vastu score.

        Args:
            kind: "overall", "zone-wise", or "compliance-index"
            params: Building payload
        """
        return self._request(
            "POST", f"/v2/astrology/vastu/score/{kind}", data=params, idempotency_key=idempotency_key
        )

    def vastu_plan_import_dxf(self, params: _shapes.VastuPlanImportDxfRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanImportDxfResponse:
        """Paid CAD geometry interchange; inspect needsReview before analysis."""
        return self.vastu_operation(VastuOperation.PLAN_IMPORT_DXF, params, idempotency_key=idempotency_key)

    def vastu_plan_export_dxf(self, params: _shapes.VastuPlanExportDxfRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanExportDxfResponse:
        """Paid CAD geometry interchange; inspect needsReview before analysis."""
        return self.vastu_operation(VastuOperation.PLAN_EXPORT_DXF, params, idempotency_key=idempotency_key)

    def vastu_plan_export_ifc(self, params: _shapes.VastuPlanExportIfcRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanExportIfcResponse:
        return self.vastu_operation(VastuOperation.PLAN_EXPORT_IFC, params, idempotency_key=idempotency_key)

    def vastu_plan_convert_units(self, params: _shapes.VastuPlanConvertUnitsRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanConvertUnitsResponse:
        return self.vastu_operation(VastuOperation.PLAN_CONVERT_UNITS, params, idempotency_key=idempotency_key)

    def vastu_plan_import_ifc(self, params: _shapes.VastuPlanImportIfcRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanImportIfcResponse:
        """Paid CAD geometry interchange; inspect needsReview before analysis."""
        return self.vastu_operation(VastuOperation.PLAN_IMPORT_IFC, params, idempotency_key=idempotency_key)

    def vastu_plan_generate(
        self, params: _shapes.VastuPlanGenerateRequest, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuPlanGenerateResponse:
        """Generate up to 3 ranked floor plans from a plot + room programme.

        Args:
            params: Building payload, e.g. {"plot": {...}, "rooms": [...]}
        """
        return self.vastu_operation(VastuOperation.PLAN_GENERATE, params, idempotency_key=idempotency_key)

    def vastu_plan_from_requirements(
        self, params: _shapes.VastuPlanFromRequirementsRequest, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuPlanFromRequirementsResponse:
        """Generate a floor plan from a high-level brief (BHK, bathrooms, parking...).

        Args:
            params: Requirements payload, e.g. {"bhk": 3, "bathrooms": 2, "plot": {...}}
        """
        return self.vastu_operation(VastuOperation.PLAN_FROM_REQUIREMENTS, params, idempotency_key=idempotency_key)

    def vastu_declination(
        self, lat: float, lon: float, date: Optional[str] = None, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuDirectionDeclinationResponse:
        """Magnetic declination (true-north correction) for a location. India grid.

        Args:
            lat: Latitude
            lon: Longitude
            date: Optional date (defaults to server's "today")
        """
        params: _shapes.VastuDirectionDeclinationRequest = {"lat": lat, "lon": lon}
        if date is not None:
            params["date"] = date
        return self.vastu_operation(VastuOperation.DIRECTION_DECLINATION, params, idempotency_key=idempotency_key)

    # ═══════════════════════════════════════════
    # V2 Vedic Computation Endpoints
    # ═══════════════════════════════════════════

    def get_birth_chart_v2(self, type: str, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get birth chart via V2 endpoint (faster, cheaper).

        Args:
            type: kundli, birth-chart, planet-positions, house-cusps, or ascendant
            birth_details: dict with datetime, latitude, longitude, timezone
        """
        return self._request("POST", f"/v2/astrology/{type}", data=birth_details)

    def get_dasha_v2(self, system: str, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Dasha periods via V2 endpoint.

        Args:
            system: vimshottari-dasha, mahadasha, antardasha, pratyantardasha, or yogini-dasha
            birth_details: dict with datetime, latitude, longitude, timezone
        """
        return self._request("POST", f"/v2/astrology/{system}", data=birth_details)

    def get_doshas_v2(self, type: str, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Dosha analysis via V2 endpoint.

        Args:
            type: mangal-dosha, kaal-sarp-dosha, sade-sati, pitru-dosha, or all-doshas
            birth_details: dict with datetime, latitude, longitude, timezone
        """
        return self._request("POST", f"/v2/astrology/{type}", data=birth_details)

    def get_compatibility_v2(
        self, type: str, male: Dict[str, Any], female: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get compatibility matching via V2 endpoint.

        Args:
            type: guna-milan, kundali-matching, ashtakoot-match, or nakshatra-porutham
            male: dict with datetime, latitude, longitude, timezone
            female: dict with datetime, latitude, longitude, timezone
        """
        return self._request("POST", f"/v2/astrology/{type}", data={"male": male, "female": female})

    def get_panchang(
        self,
        date: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        timezone: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get Panchang (Hindu calendar) data.

        Args:
            date: YYYY-MM-DD format (defaults to today)
            latitude: Location latitude (defaults to Delhi)
            longitude: Location longitude (defaults to Delhi)
            timezone: UTC offset (e.g., "+05:30"). NOT IANA names
        """
        params = {}
        if date: params["date"] = date
        if latitude is not None: params["latitude"] = latitude
        if longitude is not None: params["longitude"] = longitude
        if timezone: params["timezone"] = timezone
        return self._request("GET", "/v2/astrology/panchang", params=params)

    def get_muhurta_v2(
        self,
        type: str,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        timezone: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get Muhurta (auspicious timing) via V2 endpoint.

        Args:
            type: choghadiya, hora, rahu-kaal, abhijit-muhurta, brahma-muhurta, etc.
            latitude: Location latitude
            longitude: Location longitude
            timezone: IANA timezone
        """
        params = {}
        if latitude is not None: params["latitude"] = latitude
        if longitude is not None: params["longitude"] = longitude
        if timezone: params["timezone"] = timezone
        return self._request("GET", f"/v2/astrology/{type}", params=params)

    # Divisional charts the API serves on their own path. Any other division,
    # including D2 (hora), goes through /v2/astrology/divisional-chart.
    _NAMED_DIVISIONAL_CHARTS = frozenset([
        "navamsa", "dashamsa", "saptamsa", "dwadashamsa", "chaturthamsa",
        "shodasamsa", "vimsamsa", "chaturvimsamsa", "bhamsa", "trimsamsa",
        "khavedamsa", "akshavedamsa", "shashtiamsa",
    ])

    def get_divisional_chart(self, chart: Union[str, int], birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get divisional chart (D1-D60).

        Args:
            chart: a chart name (navamsa, dashamsa, saptamsa, dwadashamsa, ...),
                "hora", or a division as ``9``, ``"D9"`` or ``"9"``. Supported
                divisions: 1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60.
            birth_details: dict with datetime, latitude, longitude, timezone
        """
        name = str(chart).strip().lower()
        if name in self._NAMED_DIVISIONAL_CHARTS:
            return self._request("POST", f"/v2/astrology/{name}", data=birth_details)
        if name == "hora":
            name = "d2"
        digits = name[1:] if name.startswith("d") else name
        if not digits.isdigit():
            raise ValueError(f"Unknown divisional chart {chart!r}; use a name such as 'navamsa' or a division such as 9 or 'D9'")
        # The generic endpoint takes the division number in the body.
        return self._request(
            "POST", "/v2/astrology/divisional-chart", data={**birth_details, "division": int(digits)}
        )

    def get_prediction(
        self,
        period: str,
        rashi: Optional[str] = None,
        birth_details: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Get predictions (daily/weekly/monthly/quarterly/yearly).

        Args:
            period: daily, weekly, monthly, quarterly, or yearly
            rashi: Zodiac sign (e.g., aries, taurus)
            birth_details: Alternative to rashi — derives moon sign automatically
        """
        data = {}
        if rashi: data["rashi"] = rashi
        if birth_details: data["birthDetails"] = birth_details
        return self._request("POST", f"/v2/astrology/prediction/{period}", data=data)

    def get_ashtakavarga(self, type: str, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Ashtakavarga analysis.

        Args:
            type: ashtakavarga or sarvashtakavarga
            birth_details: dict with datetime, latitude, longitude, timezone
        """
        return self._request("POST", f"/v2/astrology/{type}", data=birth_details)

    def get_varshaphal(self, birth_details: Dict[str, Any], year: Optional[int] = None) -> Dict[str, Any]:
        """Get Varshaphal (annual horoscope / solar return).

        Args:
            birth_details: dict with datetime, latitude, longitude, timezone
            year: Year for the annual chart (defaults to current year)
        """
        data = {**birth_details}
        if year: data["year"] = year
        return self._request("POST", "/v2/astrology/varshaphal", data=data)

    def get_strength(self, type: str, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get planetary strength analysis.

        Args:
            type: shadbala, chandra-bala, or tara-bala
            birth_details: dict with datetime, latitude, longitude, timezone
        """
        return self._request("POST", f"/v2/astrology/{type}", data=birth_details)

    def get_numerology_v2(
        self,
        type: str,
        name: Optional[str] = None,
        birth_date: Optional[str] = None,
        system: Optional[str] = None,
        year: Optional[int] = None
    ) -> Dict[str, Any]:
        """Get numerology via V2 endpoint.

        Args:
            type: complete, life-path, destiny, personality, soul-urge, personal-year, or compatibility
            name: Full name (required for destiny/personality/soul-urge/complete)
            birth_date: YYYY-MM-DD (required for life-path/personal-year/complete)
            system: pythagorean or chaldean (default pythagorean)
            year: For personal-year calculation
        """
        data = {}
        if name: data["name"] = name
        if birth_date: data["birthDate"] = birth_date
        if system: data["system"] = system
        if year: data["year"] = year
        return self._request("POST", f"/v2/astrology/numerology/{type}", data=data)

    # ═══════════════════════════════════════════
    # Horoscope
    # ═══════════════════════════════════════════

    def get_horoscope(
        self,
        sign: str,
        period: str = "daily",
        system: str = "vedic"
    ) -> Dict[str, Any]:
        """Get horoscope for a zodiac sign.

        Args:
            sign: aries, taurus, gemini, etc.
            period: daily, weekly, or monthly
            system: vedic or western
        """
        base = "/v2/western" if system == "western" else "/v2/astrology"
        # Western only exposes base /horoscope/{sign}; Vedic supports /{period}.
        path = f"{base}/horoscope/{sign}" if (period == "daily" or system == "western") else f"{base}/horoscope/{sign}/{period}"
        return self._request("GET", path)

    # ═══════════════════════════════════════════
    # Western Astrology
    # ═══════════════════════════════════════════

    def get_western_transits(
        self,
        birth_details: Dict[str, Any],
        transit_date_time: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get Western transit chart and aspects.

        Args:
            birth_details: dict with datetime, latitude, longitude, timezone
            transit_date_time: ISO 8601 datetime for transits (defaults to now)
        """
        data = {**birth_details}
        if transit_date_time: data["transitDateTime"] = transit_date_time
        return self._request("POST", "/v2/western/transit-chart", data=data)

    def get_western_progressions(
        self,
        birth_details: Dict[str, Any],
        progression_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get Western secondary progressions.

        Args:
            birth_details: dict with datetime, latitude, longitude, timezone
            progression_date: ISO 8601 date for progressions (defaults to now)
        """
        data = {**birth_details}
        if progression_date: data["progressionDate"] = progression_date
        return self._request("POST", "/v2/western/progressions", data=data)

    def get_western_solar_return(
        self,
        birth_details: Dict[str, Any],
        year: Optional[int] = None
    ) -> Dict[str, Any]:
        """Get Western solar return chart.

        Args:
            birth_details: dict with datetime, latitude, longitude, timezone
            year: Year for solar return (defaults to current year)
        """
        data = {**birth_details}
        if year: data["year"] = year
        return self._request("POST", "/v2/western/solar-return", data=data)

    def get_western_relationship(
        self,
        type: str,
        person1: Dict[str, Any],
        person2: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get Western relationship analysis.

        Args:
            type: synastry, synastry-aspects, composite, or composite-aspects
            person1: dict with datetime, latitude, longitude, timezone
            person2: dict with datetime, latitude, longitude, timezone

        Server-version note (3.0.6): the result is normalized so the
        version-divergent prose keys (``interpretation``, per-aspect
        ``orb_quality`` / ``signifies``) are always present — a server version
        may omit them while the computed geometry stays parity-exact. Code that
        reads those keys never raises a KeyError from any server version. The full
        payload is preserved; only missing keys are backfilled with empty values.
        """
        result = _v2_payload(self._request("POST", f"/v2/western/{type}",
                                            data={"person1": person1, "person2": person2}))
        return normalize_western_relationship(result if isinstance(result, dict) else {})

    # ═══════════════════════════════════════════
    # Convenience Methods (Common Use Cases)
    # ═══════════════════════════════════════════

    def get_panchang_today(self) -> Dict[str, Any]:
        """Get today's panchang (no parameters needed)."""
        return self._request("GET", "/v2/astrology/panchang/today")

    def get_sade_sati(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Sade Sati status for a birth chart."""
        return self.get_doshas_v2("sade-sati", birth_details)

    def get_chandrashtama(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Chandrashtama (Moon transit) periods."""
        return self._request("POST", "/v2/astrology/chandrashtama", data=birth_details)

    def get_kundli(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Kundli (complete birth chart with all details)."""
        return self.get_birth_chart_v2("kundli", birth_details)

    def get_navamsa(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Navamsa (D9) chart."""
        return self.get_divisional_chart("navamsa", birth_details)

    def get_guna_milan(self, male: Dict[str, Any], female: Dict[str, Any]) -> Dict[str, Any]:
        """Get Guna Milan (36-point matching)."""
        return self.get_compatibility_v2("guna-milan", male, female)

    def get_vimshottari_dasha(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Vimshottari Dasha timeline."""
        return self.get_dasha_v2("vimshottari-dasha", birth_details)

    def get_daily_prediction(self, rashi: str) -> Dict[str, Any]:
        """Get daily prediction for a zodiac sign."""
        return self.get_prediction("daily", rashi=rashi)

    def get_shadbala(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        """Get Shadbala (6-fold planetary strength)."""
        return self.get_strength("shadbala", birth_details)

    # ═══════════════════════════════════════════
    # Utility
    # ═══════════════════════════════════════════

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
        from .exceptions import InvalidInputError

        if not isinstance(conversation_id, str) or not conversation_id or "/" in conversation_id:
            raise InvalidInputError("conversation_id must be a non-empty id")
        return self._request("GET", f"/api/v1/conversations/{conversation_id}")

    def delete_conversation(self, conversation_id: str) -> None:
        """Delete a conversation.

        Args:
            conversation_id: The conversation ID to delete
        """
        self._request("DELETE", f"/api/v1/conversations/{conversation_id}")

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

    # ═══════════════════════════════════════════
    # Voice (audio-in → audio-out)
    # typed voice envelope
    # ═══════════════════════════════════════════

    def ask_voice(
        self,
        audio: Any,
        tier: str = "vedika-standard",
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
        - ``audio/wav`` (usual) or ``audio/mpeg`` (backup voice): binary TTS
          audio, metadata parsed from
          ``X-Vedika-Voice-Meta`` base64 header. Returns a VoiceResponse
          with ``audio=<bytes>`` and ``is_fallback=False``.
        - ``application/json``: TTS failed, text-only fallback. Returns a
          VoiceResponse with ``audio=None``, ``is_fallback=True``, and
          ``response_text=<narrated answer>``.

        Args:
            audio: File-like object, raw bytes, or file path string
            tier: Voice tier identifier from the current API catalog.
            birth_details: Required for chart-bound questions unless
                allow_general=True
            partner_birth_details: For synastry / compatibility voice
            language: ISO 639-1 hint (auto-detected when omitted)
            include_daily_context: Inject today's panchang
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
            # boundary; the session still supplies auth headers. /api/v1/voice is
            # not an idempotency-certified operation: a key would be answered with
            # 422, so none is sent. The call is made once and never resent.
            response = self.session.post(
                url,
                files=files,
                data=data,
                headers=voice_headers(persona),
                timeout=self.timeout,
            )

            _refuse_redirect(response)
            if response.status_code >= 400:
                _raise_api_error(response, self.api_key)

            content_type = response.headers.get("Content-Type", "")

            if "application/json" in content_type:
                # TTS fallback path
                return VoiceResponse.from_json(response.json())

            # Binary audio path (audio/wav or audio/mpeg)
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

    # ═══════════════════════════════════════════
    # Extended Domain Sub-Clients
    # ═══════════════════════════════════════════

    @property
    def tarot(self) -> '_TarotDomain':
        """Tarot domain methods."""
        return self._TarotDomain(self)

    @property
    def chinese(self) -> '_ChineseDomain':
        """Chinese astrology domain methods."""
        return self._ChineseDomain(self)

    @property
    def iching(self) -> '_IChingDomain':
        """I Ching domain methods."""
        return self._IChingDomain(self)

    @property
    def crystals(self) -> '_CrystalsDomain':
        """Crystal recommendations domain."""
        return self._CrystalsDomain(self)

    @property
    def human_design(self) -> '_HumanDesignDomain':
        """Human Design domain methods."""
        return self._HumanDesignDomain(self)

    @property
    def matrimony(self) -> '_MatrimonyDomain':
        """Matrimony / advanced matching domain."""
        return self._MatrimonyDomain(self)

    @property
    def spiritual(self) -> '_SpiritualDomain':
        """Spiritual guidance domain."""
        return self._SpiritualDomain(self)

    @property
    def daily(self) -> '_DailyDomain':
        """Daily insights domain."""
        return self._DailyDomain(self)

    @property
    def dasha(self) -> '_DashaDomain':
        """Extended dasha systems domain."""
        return self._DashaDomain(self)

    @property
    def health(self) -> '_HealthDomain':
        """Health astrology domain."""
        return self._HealthDomain(self)

    @property
    def career(self) -> '_CareerDomain':
        """Career astrology domain."""
        return self._CareerDomain(self)

    @property
    def palmistry(self) -> PalmistryDomain:
        """Palm reading: read a photo, ask follow-ups, compare, PDF report, delete."""
        return PalmistryDomain(self)

    # ── Domain inner classes ──

    class _TarotDomain:
        def __init__(self, client: 'VedikaClient'):
            self._c = client

        def card_of_the_day(self) -> TarotCard:
            """Get a single card of the day."""
            _r = _v2_payload(self._c._request("GET", "/v2/tarot/card-of-the-day"))
            _o = TarotCard.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def draw(self, spread: str, question: Optional[str] = None) -> TarotReading:
            """Draw a tarot spread.

            Args:
                spread: Spread type (e.g. "celtic-cross", "three-card", "single")
                question: Optional question for the reading
            """
            data: Dict[str, Any] = {}
            if question:
                data["question"] = question
            _r = _v2_payload(self._c._request("POST", f"/v2/tarot/draw/{spread}", data=data))
            _obj = TarotReading.from_dict(_r)
            _obj.raw = _r
            return _obj

        def spreads(self) -> SpreadList:
            """List available tarot spreads."""
            _r = _v2_payload(self._c._request("GET", "/v2/tarot/spreads"))
            _o = SpreadList.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

    class _ChineseDomain:
        def __init__(self, client: 'VedikaClient'):
            self._c = client

        def zodiac_animal(self, year: int) -> ChineseZodiac:
            """Get Chinese zodiac animal for a year.

            Args:
                year: Year to look up (e.g. 1995)
            """
            _r = _v2_payload(self._c._request("POST", "/v2/chinese/zodiac-animal", data={"year": year}))
            _o = ChineseZodiac.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def bazi(self, birth_details: Dict[str, Any]) -> BaZiChart:
            """Get BaZi (Four Pillars of Destiny) chart.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/chinese/bazi/chart", data=birth_details))
            _obj = BaZiChart.from_dict(_r)
            _obj.raw = _r
            return _obj

        @property
        def feng_shui(self) -> 'VedikaClient._FengShuiDomain':
            return VedikaClient._FengShuiDomain(self._c)

    class _FengShuiDomain:
        def __init__(self, client: 'VedikaClient'):
            self._c = client

        def kua_number(self, birth_year: int, gender: str) -> KuaResult:
            """Calculate personal Kua number.

            Args:
                birth_year: Year of birth
                gender: "male" or "female"
            """
            _r = _v2_payload(self._c._request("POST", "/v2/chinese/feng-shui/kua-number",
                                              data={"birthYear": birth_year, "gender": gender}))
            _obj = KuaResult.from_dict(_r)
            _obj.raw = _r
            return _obj

    class _IChingDomain:
        def __init__(self, client: 'VedikaClient'):
            self._c = client

        def cast(self, question: Optional[str] = None) -> Hexagram:
            """Cast an I Ching hexagram.

            Args:
                question: Optional question to ask the oracle
            """
            data: Dict[str, Any] = {}
            if question:
                data["question"] = question
            _r = _v2_payload(self._c._request("POST", "/v2/iching/cast", data=data))
            _o = Hexagram.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def daily(self) -> Hexagram:
            """Get daily I Ching hexagram."""
            _r = _v2_payload(self._c._request("GET", "/v2/iching/daily"))
            _o = Hexagram.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

    class _CrystalsDomain:
        def __init__(self, client: 'VedikaClient'):
            self._c = client

        def by_zodiac(self, sign: str) -> list:
            """Get crystals recommended for a zodiac sign.

            Args:
                sign: Zodiac sign (e.g. "aries", "taurus")
            """
            result = self._c._request("GET", f"/v2/crystals/by-zodiac/{sign}")
            if isinstance(result, list):
                return [Crystal.from_dict(c) for c in result]
            return [Crystal.from_dict(c) for c in result.get("crystals", result.get("data", []))]

        def catalog(self) -> list:
            """Get full crystal catalog."""
            result = self._c._request("GET", "/v2/crystals/catalog")
            if isinstance(result, list):
                return [Crystal.from_dict(c) for c in result]
            return [Crystal.from_dict(c) for c in result.get("crystals", result.get("data", []))]

    class _HumanDesignDomain:
        def __init__(self, client: 'VedikaClient'):
            self._c = client

        def chart(self, birth_details: Dict[str, Any]) -> BodyGraph:
            """Get full Human Design body graph chart.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/human-design/chart", data=birth_details))
            _o = BodyGraph.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def type(self, birth_details: Dict[str, Any]) -> HDType:
            """Get Human Design type summary.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/human-design/type", data=birth_details))
            _o = HDType.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

    class _MatrimonyDomain:
        def __init__(self, client: 'VedikaClient'):
            self._c = client

        def unified_match(self, person1: Dict[str, Any], person2: Dict[str, Any]) -> MatchResult:
            """Unified match analysis (Vedic + KP combined).

            Args:
                person1: dict with datetime, latitude, longitude, timezone
                person2: dict with datetime, latitude, longitude, timezone
            """
            # Server-version tolerance (3.0.6): unwrap the v2 envelope like every other
            # v2 domain (this path previously parsed the raw envelope, which on an
            # enveloped response silently zeroed the score — a money/verdict-
            # sensitive family). Full payload kept on `.raw`. The matchmaking
            # TOTAL may differ by engine (value divergence, not shape); kootas /
            # doshaAnalysis are passthrough dicts so any server version parses cleanly.
            _r = _v2_payload(self._c._request("POST", "/v2/matrimony/unified-match",
                                              data={"person1": person1, "person2": person2}))
            _o = MatchResult.from_dict(_r)
            _o.raw = _r
            return _o

        def dosha_cancellation(self, person1: Dict[str, Any], person2: Dict[str, Any]) -> DoshaMatchResult:
            """Check dosha cancellation between two charts.

            Args:
                person1: dict with datetime, latitude, longitude, timezone
                person2: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/matrimony/dosha-cancellation",
                                              data={"person1": person1, "person2": person2}))
            _o = DoshaMatchResult.from_dict(_r)
            _o.raw = _r
            return _o

    class _SpiritualDomain:
        def __init__(self, client: 'VedikaClient'):
            self._c = client

        def mantra(self, birth_details: Dict[str, Any]) -> MantraResult:
            """Get personalized mantra recommendation.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/spiritual/mantra", data=birth_details))
            _o = MantraResult.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def deity(self, birth_details: Dict[str, Any]) -> DeityResult:
            """Get recommended deity for worship.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/spiritual/deity", data=birth_details))
            _o = DeityResult.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def past_life(self, birth_details: Dict[str, Any]) -> PastLifeResult:
            """Get past life karmic indicators.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/spiritual/past-life", data=birth_details))
            _o = PastLifeResult.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

    class _DailyDomain:
        def __init__(self, client: 'VedikaClient'):
            self._c = client

        def bundle(self) -> DailyBundle:
            """Get comprehensive daily bundle (horoscope + panchang + tarot + mantra)."""
            _r = _v2_payload(self._c._request("GET", "/v2/daily/bundle"))
            _o = DailyBundle.from_dict(_r)
            try: _o.raw = _r
            except Exception: pass
            return _o

        def horoscope(self, sign: str) -> Dict[str, Any]:
            """Get daily horoscope for a zodiac sign.

            Args:
                sign: Zodiac sign (e.g. "aries", "taurus")
            """
            return self._c._request("GET", f"/v2/astrology/horoscope/{sign}")

    class _DashaDomain:
        def __init__(self, client: 'VedikaClient'):
            self._c = client

        def ashtottari(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
            """Get Ashtottari Dasha periods (108-year cycle).

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            return self._c._request("POST", "/v2/astrology/ashtottari-dasha", data=birth_details)

        def chara(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
            """Get Chara (Jaimini) Dasha periods.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            return self._c._request("POST", "/v2/astrology/chara-dasha", data=birth_details)

        def current_all(self, birth_details: Dict[str, Any]) -> AllDashaResult:
            """Get current periods from ALL dasha systems at once.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            # Server-version tolerance (3.0.6): unwrap the v2 envelope before parsing
            # (was parsing the raw envelope). Each system block is a passthrough
            # dict, so a missing optional system from any server version never crashes.
            _r = _v2_payload(self._c._request("POST", "/v2/astrology/dasha/current-all", data=birth_details))
            _o = AllDashaResult.from_dict(_r)
            _o.raw = _r
            return _o

    class _HealthDomain:
        def __init__(self, client: 'VedikaClient'):
            self._c = client

        def analysis(self, birth_details: Dict[str, Any]) -> HealthResult:
            """Get health analysis from birth chart.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/health/vulnerabilities", data={
                "dateOfBirth": str(birth_details.get("datetime", ""))[:10],
                "timeOfBirth": str(birth_details.get("datetime", ""))[11:16],
                "latitude": birth_details.get("latitude"),
                "longitude": birth_details.get("longitude"),
                "timezone": birth_details.get("timezone") or _offset_from_datetime(str(birth_details.get("datetime", ""))),
            }))
            _obj = HealthResult.from_dict(_r)
            _obj.raw = _r
            return _obj

    class _CareerDomain:
        def __init__(self, client: 'VedikaClient'):
            self._c = client

        def analysis(self, birth_details: Dict[str, Any]) -> CareerResult:
            """Get career analysis from birth chart.

            Args:
                birth_details: dict with datetime, latitude, longitude, timezone
            """
            _r = _v2_payload(self._c._request("POST", "/v2/career/suitable", data={
                "dateOfBirth": str(birth_details.get("datetime", ""))[:10],
                "timeOfBirth": str(birth_details.get("datetime", ""))[11:16],
                "latitude": birth_details.get("latitude"),
                "longitude": birth_details.get("longitude"),
                "timezone": birth_details.get("timezone") or _offset_from_datetime(str(birth_details.get("datetime", ""))),
            }))
            _obj = CareerResult.from_dict(_r)
            _obj.raw = _r
            return _obj

    def __repr__(self) -> str:
        return f"VedikaClient(api_key={'***' + self.api_key[-4:] if self.api_key else 'None'})"
