"""Vastu: portfolios, budgets, remedy work, quotes and shop feeds."""

from __future__ import annotations

from typing import Dict, List, Literal, Optional, TypedDict

from .shared import VastuCommerceBilling, VastuJsonValue
from .response_data import (  # noqa: F401
    VastuDrawingSheetData, VastuFeedListingsData, VastuPortfolioAnalyticsData, VastuPortfolioBudgetsGetData,
    VastuPortfolioBudgetsSetData, VastuPortfolioCompareData, VastuPortfolioSearchData, VastuPortfolioUsageData,
    VastuPortfolioUsageExportData, VastuQuoteCalculateData, VastuWorkflowData,
)


class VastuWorkflowBilling(TypedDict):
    charged: str
    currency: Literal["USD"]

class _VastuRemediationTasksUpsertRequestTaskEvidenceItemOptional(TypedDict, total=False):
    photoRef: Optional[str]
    note: Optional[str]

class VastuRemediationTasksUpsertRequestTaskEvidenceItem(_VastuRemediationTasksUpsertRequestTaskEvidenceItemOptional):
    reference: str

class _VastuRemediationTasksUpsertRequestTaskOptional(TypedDict, total=False):
    assignee: Optional[str]
    dueDate: Optional[str]
    evidence: List[VastuRemediationTasksUpsertRequestTaskEvidenceItem]

class VastuRemediationTasksUpsertRequestTask(_VastuRemediationTasksUpsertRequestTaskOptional):
    taskId: str
    reportRef: str
    findingRef: str
    remedyKey: str
    title: str
    status: Literal["pending", "in_progress", "completed", "cancelled"]

class VastuRemediationTasksUpsertRequest(TypedDict):
    expectedRevision: int
    mutationId: str
    propertyId: str
    task: VastuRemediationTasksUpsertRequestTask

class VastuRemediationTasksListRequest(TypedDict):
    propertyId: str

class VastuRemediationTasksDeleteRequest(TypedDict):
    id: str
    confirmId: str

class _VastuRemediationReassessRequestPlanRoomsItemOptional(TypedDict, total=False):
    name: str
    room: str
    roomType: str
    label: str
    zone: str
    direction: str
    x: float
    y: float
    w: float
    h: float
    width: float
    height: float
    polygon: List[VastuJsonValue]
    outline: List[VastuJsonValue]
    area: float
    headingErrorDeg: float
    positionErrorM: float

class VastuRemediationReassessRequestPlanRoomsItem(_VastuRemediationReassessRequestPlanRoomsItemOptional):
    pass

class VastuRemediationReassessRequestPlanImportReview(TypedDict):
    northKnown: bool
    scaleKnown: bool
    analysisReady: bool
    coordinateFrame: Literal["north-up", "drawing-up"]
    units: Literal["m", "drawing-units"]

class _VastuRemediationReassessRequestPlanOptional(TypedDict, total=False):
    plot: Dict[str, VastuJsonValue]
    zoneResolution: Literal[8, 16, 32]
    headingErrorDeg: float
    positionErrorM: float
    importReview: VastuRemediationReassessRequestPlanImportReview
    merchantCatalogId: str

class VastuRemediationReassessRequestPlan(_VastuRemediationReassessRequestPlanOptional):
    rooms: List[VastuRemediationReassessRequestPlanRoomsItem]

class VastuRemediationReassessRequest(TypedDict):
    expectedRevision: int
    mutationId: str
    propertyId: str
    taskId: str
    plan: VastuRemediationReassessRequestPlan

class VastuMerchantCatalogUploadRequest(TypedDict):
    expectedRevision: int
    mutationId: str
    catalogId: str
    format: Literal["csv", "json"]
    content: VastuJsonValue

class VastuMerchantCatalogGetRequest(TypedDict):
    catalogId: str

class VastuMerchantCatalogDeleteRequest(TypedDict):
    id: str
    confirmId: str

class VastuMerchantRemediesRequest(TypedDict):
    catalogId: str
    remedyKeys: List[str]

class VastuRemediationTasksUpsertResponse(TypedDict):
    success: Literal[True]
    data: VastuWorkflowData
    billing: VastuWorkflowBilling
    replayed: bool

class VastuRemediationTasksListResponse(TypedDict):
    success: Literal[True]
    data: VastuWorkflowData
    billing: VastuWorkflowBilling
    replayed: bool

class VastuRemediationTasksDeleteResponse(TypedDict):
    success: Literal[True]
    data: VastuWorkflowData
    billing: VastuWorkflowBilling
    replayed: bool

class VastuRemediationReassessResponse(TypedDict):
    success: Literal[True]
    data: VastuWorkflowData
    billing: VastuWorkflowBilling
    replayed: bool

class VastuMerchantCatalogUploadResponse(TypedDict):
    success: Literal[True]
    data: VastuWorkflowData
    billing: VastuWorkflowBilling
    replayed: bool

class VastuMerchantCatalogGetResponse(TypedDict):
    success: Literal[True]
    data: VastuWorkflowData
    billing: VastuWorkflowBilling
    replayed: bool

class VastuMerchantCatalogDeleteResponse(TypedDict):
    success: Literal[True]
    data: VastuWorkflowData
    billing: VastuWorkflowBilling
    replayed: bool

class VastuMerchantRemediesResponse(TypedDict):
    success: Literal[True]
    data: VastuWorkflowData
    billing: VastuWorkflowBilling
    replayed: bool

class _VastuDrawingSheetRequestTitleBlockOptional(TypedDict, total=False):
    drawingNumber: str
    revision: str
    date: str

class _VastuDrawingSheetResponseOptional(TypedDict, total=False):
    billing: Dict[str, VastuJsonValue]

class VastuDrawingSheetResponse(_VastuDrawingSheetResponseOptional):
    success: bool
    data: VastuDrawingSheetData

class VastuDrawingSheetRequestTitleBlock(_VastuDrawingSheetRequestTitleBlockOptional):
    project: str
    architect: str

class _VastuDrawingSheetRequestFieldEvidenceItemOptional(TypedDict, total=False):
    note: str
    roomId: str
    imageDataUrl: str

class VastuDrawingSheetRequestFieldEvidenceItem(_VastuDrawingSheetRequestFieldEvidenceItemOptional):
    label: str

class _VastuDrawingSheetRequestOptional(TypedDict, total=False):
    paperSize: str
    scaleDenominator: int
    format: str
    zoneOverlay: bool
    dimensions: bool
    fieldEvidence: List[VastuDrawingSheetRequestFieldEvidenceItem]

class VastuDrawingSheetRequest(_VastuDrawingSheetRequestOptional):
    plan: Dict[str, VastuJsonValue]
    titleBlock: VastuDrawingSheetRequestTitleBlock

class VastuFeedListingsRequestRowsItemPlanAsset(TypedDict):
    kind: Literal["url", "uploadId"]
    value: str

class _VastuFeedListingsRequestRowsItemOptional(TypedDict, total=False):
    address: Optional[str]
    city: Optional[str]
    bearingDeg: Optional[float]
    planAsset: Optional[VastuFeedListingsRequestRowsItemPlanAsset]
    retentionDays: int

class VastuFeedListingsRequestRowsItem(_VastuFeedListingsRequestRowsItemOptional):
    externalId: str
    revision: str
    project: str
    building: str
    unit: str
    floor: str
    title: str

class _VastuFeedListingsRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    csv: str
    rows: List[VastuFeedListingsRequestRowsItem]
    dryRun: bool
    skipDuplicates: bool

class VastuFeedListingsRequest(_VastuFeedListingsRequestOptional):
    pass

class _VastuQuoteCalculateRequestOperationsItemOptional(TypedDict, total=False):
    quantity: int
    label: str

class VastuQuoteCalculateRequestOperationsItem(_VastuQuoteCalculateRequestOperationsItemOptional):
    op: str

class _VastuQuoteCalculateRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    workflowId: str
    operations: List[VastuQuoteCalculateRequestOperationsItem]
    retentionMonths: int
    retentionStoredBytes: int

class VastuQuoteCalculateRequest(_VastuQuoteCalculateRequestOptional):
    pass

class _VastuFeedListingsResponseOptional(TypedDict, total=False):
    billing: VastuCommerceBilling
    changed: bool
    preview: bool

class VastuFeedListingsResponse(_VastuFeedListingsResponseOptional):
    success: Literal[True]
    data: VastuFeedListingsData

class _VastuQuoteCalculateResponseOptional(TypedDict, total=False):
    billing: VastuCommerceBilling
    changed: bool
    preview: bool

class VastuQuoteCalculateResponse(_VastuQuoteCalculateResponseOptional):
    success: Literal[True]
    data: VastuQuoteCalculateData

class _VastuPortfolioSearchRequestOptional(TypedDict, total=False):
    city: str
    tags: List[str]
    minScore: int
    maxScore: int
    zoneDefects: List[str]
    ruleset: str
    inputSource: str
    sort: str
    limit: int
    cursor: str

class VastuPortfolioSearchRequest(_VastuPortfolioSearchRequestOptional):
    pass

class VastuPortfolioSearchResponse(TypedDict):
    success: bool
    data: VastuPortfolioSearchData
    billing: Dict[str, str]

class _VastuPortfolioCompareRequestOptional(TypedDict, total=False):
    pass

class VastuPortfolioCompareRequest(_VastuPortfolioCompareRequestOptional):
    propertyIds: List[str]

class VastuPortfolioCompareResponse(TypedDict):
    success: bool
    data: VastuPortfolioCompareData
    billing: Dict[str, str]

class _VastuPortfolioAnalyticsRequestOptional(TypedDict, total=False):
    fromEpoch: int
    toEpoch: int
    tag: str
    propertyId: str
    tenantRef: str

class VastuPortfolioAnalyticsRequest(_VastuPortfolioAnalyticsRequestOptional):
    pass

class VastuPortfolioAnalyticsResponse(TypedDict):
    success: bool
    data: VastuPortfolioAnalyticsData
    billing: Dict[str, str]

class _VastuPortfolioUsageRequestOptional(TypedDict, total=False):
    fromEpoch: int
    toEpoch: int
    tag: str
    propertyId: str
    tenantRef: str

class VastuPortfolioUsageRequest(_VastuPortfolioUsageRequestOptional):
    pass

class VastuPortfolioUsageResponse(TypedDict):
    success: bool
    data: VastuPortfolioUsageData
    billing: Dict[str, str]

class _VastuPortfolioUsageExportRequestOptional(TypedDict, total=False):
    fromEpoch: int
    toEpoch: int
    tag: str
    propertyId: str
    tenantRef: str

class VastuPortfolioUsageExportRequest(_VastuPortfolioUsageExportRequestOptional):
    pass

class VastuPortfolioUsageExportResponse(TypedDict):
    success: bool
    data: VastuPortfolioUsageExportData
    billing: Dict[str, str]

class _VastuPortfolioBudgetsSetRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuPortfolioBudgetsSetRequest(_VastuPortfolioBudgetsSetRequestOptional):
    capUsd: Optional[str]

class VastuPortfolioBudgetsSetResponse(TypedDict):
    success: bool
    data: VastuPortfolioBudgetsSetData
    billing: Dict[str, str]

class _VastuPortfolioBudgetsGetRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuPortfolioBudgetsGetRequest(_VastuPortfolioBudgetsGetRequestOptional):
    pass

class VastuPortfolioBudgetsGetResponse(TypedDict):
    success: bool
    data: VastuPortfolioBudgetsGetData
    billing: Dict[str, str]
