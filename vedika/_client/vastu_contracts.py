"""The Vastu operations: their names, and the method, shapes and errors of each."""

from __future__ import annotations

import re
from enum import Enum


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
    PLAN_INSTANT_REPORT = "plan/instant-report"
    PLAN_UPLOAD = "plan/upload"
    PLOT_AYADI = "plot/ayadi"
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
    "remediation/tasks/upsert": {"method": "POST", "requestSchema": "VastuRemediationTasksUpsertRequest", "responseSchema": "VastuRemediationTasksUpsertResponse", "auth": "apiKey", "errors": (400, 401, 402, 403, 404, 405, 409, 410, 413, 415, 503)},
    "remediation/tasks/list": {"method": "POST", "requestSchema": "VastuRemediationTasksListRequest", "responseSchema": "VastuRemediationTasksListResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "remediation/tasks/delete": {"method": "POST", "requestSchema": "VastuRemediationTasksDeleteRequest", "responseSchema": "VastuRemediationTasksDeleteResponse", "auth": "apiKey", "errors": (400, 401, 402, 404, 405, 409, 410, 413, 415, 503)},
    "remediation/reassess": {"method": "POST", "requestSchema": "VastuRemediationReassessRequest", "responseSchema": "VastuRemediationReassessResponse", "auth": "apiKey", "errors": (400, 401, 402, 403, 404, 405, 409, 410, 413, 415, 503)},
    "merchant/catalog/upload": {"method": "POST", "requestSchema": "VastuMerchantCatalogUploadRequest", "responseSchema": "VastuMerchantCatalogUploadResponse", "auth": "apiKey", "errors": (400, 401, 402, 403, 404, 405, 409, 410, 413, 415, 503)},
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
    "properties/create": {"method": "POST", "requestSchema": "VastuPropertiesCreateRequest", "responseSchema": "VastuPropertiesCreateResponse", "auth": "apiKey", "errors": (400, 401, 402, 403, 404, 405, 409, 410, 413, 415, 503)},
    "properties/update": {"method": "POST", "requestSchema": "VastuPropertiesUpdateRequest", "responseSchema": "VastuPropertiesUpdateResponse", "auth": "apiKey", "errors": (400, 401, 402, 403, 404, 405, 409, 410, 413, 415, 503)},
    "properties/collaboration/get": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationGetRequest", "responseSchema": "VastuPropertiesCollaborationGetResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/collaboration/invite": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationInviteRequest", "responseSchema": "VastuPropertiesCollaborationInviteResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 429, 503)},
    "properties/collaboration/revoke": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationRevokeRequest", "responseSchema": "VastuPropertiesCollaborationRevokeResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/collaboration/members": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationMembersRequest", "responseSchema": "VastuPropertiesCollaborationMembersResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/collaboration/comment": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationCommentRequest", "responseSchema": "VastuPropertiesCollaborationCommentResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/collaboration/review": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationReviewRequest", "responseSchema": "VastuPropertiesCollaborationReviewResponse", "auth": "apiKey", "errors": (400, 401, 404, 405, 409, 410, 413, 415, 503)},
    "properties/collaboration/update": {"method": "POST", "requestSchema": "VastuPropertiesCollaborationUpdateRequest", "responseSchema": "VastuPropertiesCollaborationUpdateResponse", "auth": "apiKey", "errors": (400, 401, 403, 404, 405, 409, 410, 413, 415, 503)},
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
    "feed/listings": {"method": "POST", "requestSchema": "VastuFeedListingsRequest", "responseSchema": "VastuFeedListingsResponse", "auth": "apiKey", "errors": (400, 401, 402, 403, 404, 405, 409, 410, 413, 415, 503)},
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
    "plan/instant-report": {"method": "POST", "requestSchema": "VastuPlanInstantReportRequest", "responseSchema": "VastuPlanInstantReportResponse", "auth": "apiKey", "errors": (400, 401, 402, 403, 405, 413, 415, 422, 500, 502, 503)},
    "plan/upload": {"method": "POST", "requestSchema": "VastuPlanUploadRequest", "responseSchema": "VastuPlanUploadResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
    "plot/ayadi": {"method": "POST", "requestSchema": "VastuPlotAyadiRequest", "responseSchema": "VastuPlotAyadiResponse", "auth": "apiKey", "errors": (400, 401, 402, 405, 415, 500)},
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


def _vastu_job_id(job_id):
    if not isinstance(job_id, str) or not _VASTU_JOB_ID.match(job_id):
        raise ValueError("job_id must be the vjob_... id returned when the job was submitted")
    return job_id


def _is_vastu_get_path(path):
    """True for the Vastu paths the server answers over GET, as the operation contracts say."""
    job = _VASTU_JOB_PATH.match(path)
    if job:
        path = "jobs/{id}" + (job.group(2) or "")
    return _VASTU_OPERATION_CONTRACTS.get(path, {}).get("method", "POST") != "POST"
