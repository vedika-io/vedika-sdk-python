"""Vastu: audits, directions, entrances, elements and the mandala."""

from __future__ import annotations

from typing import Dict, List, Literal, TypedDict, Union

from .shared import VastuBilling, VastuJsonValue, VastuMeta
from .response_data import (  # noqa: F401
    VastuAuspiciousFacingData, VastuBearingZoneData, VastuBrahmasthanProjectionData, VastuDetailedFloorPlanAuditData,
    VastuDirectionCorrectData, VastuDirectionDeclinationData, VastuElementBalanceData, VastuElementDistributionData,
    VastuEntrancePadaData, VastuEntranceRecommendData, VastuFloorPlanAuditData, VastuFloorRulesData,
    VastuFusionChartData, VastuLevelAnalysisData, VastuMandalaProjectionData, VastuObstructionData,
    VastuRemedyComparisonData, VastuSingleRoomAuditData, VastuSunPathData, VastuWallAnalysisData,
)


class _VastuAuditFloorPlanDetailedRequestOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    plotPolygon: List[List[float]]
    bearingDeg: float

class VastuAuditFloorPlanDetailedRequest(_VastuAuditFloorPlanDetailedRequestOptional):
    pass

class _VastuAuditFloorPlanRequestOptional(TypedDict, total=False):
    plan: Dict[str, VastuJsonValue]
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    rooms: List[Dict[str, VastuJsonValue]]
    text: str

class VastuAuditFloorPlanRequest(_VastuAuditFloorPlanRequestOptional):
    pass

class _VastuAuditSingleRoomRequestGeomOptional(TypedDict, total=False):
    merchantCatalogId: str
    headingErrorDeg: float
    positionErrorM: float

class _VastuAuditSingleRoomRequestAttribution(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuAuditSingleRoomRequest(_VastuAuditSingleRoomRequestGeomOptional):
    roomType: str
    zone: str

class _VastuCompareBeforeAfterRemedyRequestOptional(TypedDict, total=False):
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    rooms: List[Dict[str, VastuJsonValue]]
    text: str

class VastuCompareBeforeAfterRemedyRequest(_VastuCompareBeforeAfterRemedyRequestOptional):
    remedies: List[Dict[str, VastuJsonValue]]

class _VastuCompoundWallAnalysisRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    walls: Union[List[Dict[str, VastuJsonValue]], Dict[str, VastuJsonValue]]

class VastuCompoundWallAnalysisRequest(_VastuCompoundWallAnalysisRequestOptional):
    pass

class _VastuDirectionAuspiciousFacingRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    occupant: str

class VastuDirectionAuspiciousFacingRequest(_VastuDirectionAuspiciousFacingRequestOptional):
    purpose: str

class _VastuDirectionCorrectRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    date: str

class VastuDirectionCorrectRequest(_VastuDirectionCorrectRequestOptional):
    direction: str
    lat: float
    lon: float

class _VastuDirectionDeclinationRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    date: str

class VastuDirectionDeclinationRequest(_VastuDirectionDeclinationRequestOptional):
    lat: float
    lon: float

class _VastuDirectionSunPathRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    date: str

class VastuDirectionSunPathRequest(_VastuDirectionSunPathRequestOptional):
    lat: float
    lon: float

class _VastuDirectionZoneFromBearingRequestGeomOptional(TypedDict, total=False):
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float

class _VastuDirectionZoneFromBearingRequestAttribution(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuDirectionZoneFromBearingRequest(_VastuDirectionZoneFromBearingRequestGeomOptional):
    bearingDeg: float

class _VastuElementsBalanceSuggestRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    distribution: Dict[str, VastuJsonValue]
    deficient: List[str]
    excess: List[str]

class VastuElementsBalanceSuggestRequest(_VastuElementsBalanceSuggestRequestOptional):
    pass

class _VastuElementsDistributionRequestGeomOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    headingErrorDeg: float
    positionErrorM: float

class _VastuElementsDistributionRequestAttribution(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuElementsDistributionRequest(_VastuElementsDistributionRequestGeomOptional):
    pass

class _VastuEntranceObstructionCheckRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    houseHeightMeters: float
    distanceMeters: float

class VastuEntranceObstructionCheckRequest(_VastuEntranceObstructionCheckRequestOptional):
    feature: str

class _VastuEntrancePadaRequestOptional(TypedDict, total=False):
    doorXY: List[float]
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    plotPolygon: List[List[float]]
    headingErrorDeg: float
    positionErrorM: float
    bearingDeg: float

class VastuEntrancePadaRequest(_VastuEntrancePadaRequestOptional):
    pass

class _VastuEntranceRecommendRequestGeomOptional(TypedDict, total=False):
    headingErrorDeg: float
    positionErrorM: float

class _VastuEntranceRecommendRequestAttribution(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuEntranceRecommendRequest(_VastuEntranceRecommendRequestGeomOptional):
    facing: str

class _VastuFloorLevelAnalysisRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    levels: Union[List[Dict[str, VastuJsonValue]], Dict[str, VastuJsonValue]]

class VastuFloorLevelAnalysisRequest(_VastuFloorLevelAnalysisRequestOptional):
    pass

class _VastuFusionChartRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    timezone: str
    facing: str

class VastuFusionChartRequest(_VastuFusionChartRequestOptional):
    datetime: str
    latitude: float
    longitude: float

class _VastuMandalaProject81PadaRequestOptional(TypedDict, total=False):
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    plotPolygon: List[List[float]]
    headingErrorDeg: float
    positionErrorM: float
    bearingDeg: float
    doorXY: List[float]

class VastuMandalaProject81PadaRequest(_VastuMandalaProject81PadaRequestOptional):
    pass

class _VastuMandalaProject9ZoneRequestOptional(TypedDict, total=False):
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    plotPolygon: List[List[float]]
    headingErrorDeg: float
    positionErrorM: float
    bearingDeg: float
    doorXY: List[float]

class VastuMandalaProject9ZoneRequest(_VastuMandalaProject9ZoneRequestOptional):
    pass

class _VastuMandalaProjectBrahmasthanRequestOptional(TypedDict, total=False):
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    plotPolygon: List[List[float]]
    headingErrorDeg: float
    positionErrorM: float
    bearingDeg: float
    doorXY: List[float]

class VastuMandalaProjectBrahmasthanRequest(_VastuMandalaProjectBrahmasthanRequestOptional):
    pass

class _VastuMultiStoreyFloorRulesRequestAttribution(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuMultiStoreyFloorRulesRequest(_VastuMultiStoreyFloorRulesRequestAttribution):
    floors: int

class VastuAuditFloorPlanResponse(TypedDict):
    success: Literal[True]
    data: VastuFloorPlanAuditData
    billing: VastuBilling
    meta: VastuMeta

class VastuAuditFloorPlanDetailedResponse(TypedDict):
    success: Literal[True]
    data: VastuDetailedFloorPlanAuditData
    billing: VastuBilling
    meta: VastuMeta

class VastuAuditSingleRoomResponse(TypedDict):
    success: Literal[True]
    data: VastuSingleRoomAuditData
    billing: VastuBilling
    meta: VastuMeta

class VastuCompareBeforeAfterRemedyResponse(TypedDict):
    success: Literal[True]
    data: VastuRemedyComparisonData
    billing: VastuBilling
    meta: VastuMeta

class VastuCompoundWallAnalysisResponse(TypedDict):
    success: Literal[True]
    data: VastuWallAnalysisData
    billing: VastuBilling
    meta: VastuMeta

class VastuDirectionAuspiciousFacingResponse(TypedDict):
    success: Literal[True]
    data: VastuAuspiciousFacingData
    billing: VastuBilling
    meta: VastuMeta

class VastuDirectionCorrectResponse(TypedDict):
    success: Literal[True]
    data: VastuDirectionCorrectData
    billing: VastuBilling
    meta: VastuMeta

class VastuDirectionDeclinationResponse(TypedDict):
    success: Literal[True]
    data: VastuDirectionDeclinationData
    billing: VastuBilling
    meta: VastuMeta

class VastuDirectionSunPathResponse(TypedDict):
    success: Literal[True]
    data: VastuSunPathData
    billing: VastuBilling
    meta: VastuMeta

class VastuDirectionZoneFromBearingResponse(TypedDict):
    success: Literal[True]
    data: VastuBearingZoneData
    billing: VastuBilling
    meta: VastuMeta

class VastuElementsBalanceSuggestResponse(TypedDict):
    success: Literal[True]
    data: VastuElementBalanceData
    billing: VastuBilling
    meta: VastuMeta

class VastuElementsDistributionResponse(TypedDict):
    success: Literal[True]
    data: VastuElementDistributionData
    billing: VastuBilling
    meta: VastuMeta

class VastuEntranceObstructionCheckResponse(TypedDict):
    success: Literal[True]
    data: VastuObstructionData
    billing: VastuBilling
    meta: VastuMeta

class VastuEntrancePadaResponse(TypedDict):
    success: Literal[True]
    data: VastuEntrancePadaData
    billing: VastuBilling
    meta: VastuMeta

class VastuEntranceRecommendResponse(TypedDict):
    success: Literal[True]
    data: VastuEntranceRecommendData
    billing: VastuBilling
    meta: VastuMeta

class VastuFloorLevelAnalysisResponse(TypedDict):
    success: Literal[True]
    data: VastuLevelAnalysisData
    billing: VastuBilling
    meta: VastuMeta

class VastuFusionChartResponse(TypedDict):
    success: Literal[True]
    data: VastuFusionChartData
    billing: VastuBilling
    meta: VastuMeta

class VastuMandalaProject81PadaResponse(TypedDict):
    success: Literal[True]
    data: VastuMandalaProjectionData
    billing: VastuBilling
    meta: VastuMeta

class VastuMandalaProject9ZoneResponse(TypedDict):
    success: Literal[True]
    data: VastuMandalaProjectionData
    billing: VastuBilling
    meta: VastuMeta

class VastuMandalaProjectBrahmasthanResponse(TypedDict):
    success: Literal[True]
    data: VastuBrahmasthanProjectionData
    billing: VastuBilling
    meta: VastuMeta

class VastuMultiStoreyFloorRulesResponse(TypedDict):
    success: Literal[True]
    data: VastuFloorRulesData
    billing: VastuBilling
    meta: VastuMeta
