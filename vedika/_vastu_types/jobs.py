"""Vastu: assessments and background jobs."""

from __future__ import annotations

from typing import Dict, List, Literal, Optional, TypedDict, Union

from .shared import VastuBilling, VastuJsonValue, VastuMeta
from .response_data import VastuAssessmentBatchData, VastuAssessmentData, VastuJobStatusData
from .plans import VastuPlanAnalyzeRequest, VastuPlanReportRequest


class _VastuAssessmentRoomOptional(TypedDict, total=False):
    direction: str
    polygon: List[List[float]]
    area: float

class VastuAssessmentRoom(_VastuAssessmentRoomOptional):
    roomType: str
    zone: str

class _VastuAssessmentsRequestOptional(TypedDict, total=False):
    plan: Dict[str, VastuJsonValue]
    rulesVersion: str
    receipt: bool
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    rooms: List[VastuAssessmentRoom]
    plotPolygon: List[List[float]]
    doorXY: List[float]
    bearingDeg: float
    confidence: float
    pointCloudDensity: float
    polygonClosure: bool
    roomsTagged: bool
    compassConfidence: float
    gpsConfidence: float
    scanDurationSec: float
    scannedAreaM2: float

class VastuAssessmentsRequest(_VastuAssessmentsRequestOptional):
    inputSource: str

class VastuAssessmentsBatchRequestItemsItem(TypedDict):
    id: str
    assessment: VastuAssessmentsRequest

class _VastuAssessmentsBatchRequestAttribution(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuAssessmentsBatchRequest(_VastuAssessmentsBatchRequestAttribution):
    """One to twenty items with unique IDs; retain the caller key for retries."""
    items: List[VastuAssessmentsBatchRequestItemsItem]

class _VastuAssessmentsResponseOptional(TypedDict, total=False):
    billing: VastuBilling

class VastuAssessmentsResponse(_VastuAssessmentsResponseOptional):
    success: Literal[True]
    data: VastuAssessmentData
    meta: VastuMeta

class VastuAssessmentsBatchResponse(TypedDict):
    success: Literal[True]
    data: VastuAssessmentBatchData

class VastuJobsPlaced(TypedDict, total=False):
    """How a flat stands against its plan: mirrored first, then turned clockwise by 0 up to 360 degrees."""
    mirrored: bool
    turnedDeg: float

class _VastuJobsFlatOptional(TypedDict, total=False):
    placed: VastuJobsPlaced
    inputSource: str

class VastuJobsFlat(_VastuJobsFlatOptional):
    """One flat of a building: ``plan`` is a name under ``plans``, or the plan itself."""
    plan: Union[str, Dict[str, VastuJsonValue]]

class VastuJobsRequestItemsItem(TypedDict):
    id: str
    input: Union[VastuAssessmentsRequest, VastuPlanAnalyzeRequest, VastuPlanReportRequest, VastuJobsFlat]

class _VastuJobsRequestOptional(TypedDict, total=False):
    plans: Dict[str, Dict[str, VastuJsonValue]]
    propertyId: str
    tenantRef: str
    webhookId: str

class VastuJobsRequest(_VastuJobsRequestOptional):
    """Queue 1 to 1,000 assessments. Submit needs a caller-retained Idempotency-Key."""
    operation: Literal["assessments", "plan-analyze", "plan-report"]
    items: List[VastuJobsRequestItemsItem]

class _VastuJobResultItemOptional(TypedDict, total=False):
    artifacts: List[Dict[str, str]]
    code: Optional[str]

class VastuJobResultItem(_VastuJobResultItemOptional):
    """One finished item. ``status`` is the HTTP status the single-item call would have returned."""
    id: str
    index: int
    status: int
    response: Dict[str, VastuJsonValue]

class _VastuJobSubmitResultOptional(TypedDict, total=False):
    preview: List[VastuJobResultItem]
    previewNote: str

class VastuJobSubmitResult(_VastuJobSubmitResultOptional):
    """Submit data with the sandbox preview typed as result items."""
    jobId: str
    status: Literal["queued", "running", "completed", "partial", "failed", "cancelled"]
    itemCount: int
    maxCharge: float
    replayed: bool

class VastuJobResultsPage(TypedDict):
    """One page of results with the items typed."""
    jobId: str
    jobStatus: Literal["queued", "running", "completed", "partial", "failed", "cancelled"]
    results: List[VastuJobResultItem]
    nextCursor: Optional[str]

class VastuJobsResponse(TypedDict):
    success: Literal[True]
    data: VastuJobSubmitResult

class VastuJobsIdResponse(TypedDict):
    success: Literal[True]
    data: VastuJobStatusData

class VastuJobsIdResultsResponse(TypedDict):
    success: Literal[True]
    data: VastuJobResultsPage

class VastuJobsIdCancelResponse(TypedDict):
    success: Literal[True]
    data: VastuJobStatusData
