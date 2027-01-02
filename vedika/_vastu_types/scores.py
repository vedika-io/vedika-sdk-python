"""Vastu: scores, special buildings, good dates and reference tables."""

from __future__ import annotations

from typing import Dict, List, Literal, TypedDict

from .shared import VastuBilling, VastuJsonValue, VastuMeta
from .response_data import (  # noqa: F401
    VastuCatalogReferenceData, VastuComplianceIndexData, VastuDirections32ReferenceData, VastuDirectionsReferenceData,
    VastuMandalaReferenceData, VastuOverallScoreData, VastuSpecializedAuditData, VastuTimingData,
    VastuZoneReferenceData, VastuZoneWiseScoreData,
)


class _VastuScoreComplianceIndexRequestOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    rulesVersion: str
    receipt: bool
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    plot: Dict[str, VastuJsonValue]

class VastuScoreComplianceIndexRequest(_VastuScoreComplianceIndexRequestOptional):
    pass

class _VastuScoreOverallRequestOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    rulesVersion: str
    receipt: bool
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    plot: Dict[str, VastuJsonValue]

class VastuScoreOverallRequest(_VastuScoreOverallRequestOptional):
    pass

class _VastuScoreZoneWiseRequestOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    rulesVersion: str
    receipt: bool
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    plot: Dict[str, VastuJsonValue]

class VastuScoreZoneWiseRequest(_VastuScoreZoneWiseRequestOptional):
    pass

class _VastuSpecializedCommercialRequestOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    facing: str
    buildingFacing: str
    lat: float
    lon: float

class VastuSpecializedCommercialRequest(_VastuSpecializedCommercialRequestOptional):
    pass

class _VastuSpecializedEducationalRequestOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    facing: str
    buildingFacing: str
    lat: float
    lon: float

class VastuSpecializedEducationalRequest(_VastuSpecializedEducationalRequestOptional):
    pass

class _VastuSpecializedFactoryRequestOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    facing: str
    buildingFacing: str
    lat: float
    lon: float

class VastuSpecializedFactoryRequest(_VastuSpecializedFactoryRequestOptional):
    pass

class _VastuSpecializedHospitalRequestOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    facing: str
    buildingFacing: str
    lat: float
    lon: float

class VastuSpecializedHospitalRequest(_VastuSpecializedHospitalRequestOptional):
    pass

class _VastuSpecializedResidentialRequestOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    facing: str
    buildingFacing: str
    lat: float
    lon: float

class VastuSpecializedResidentialRequest(_VastuSpecializedResidentialRequestOptional):
    pass

class _VastuSpecializedRestaurantRequestOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    facing: str
    buildingFacing: str
    lat: float
    lon: float

class VastuSpecializedRestaurantRequest(_VastuSpecializedRestaurantRequestOptional):
    pass

class _VastuSpecializedTempleRequestOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    facing: str
    buildingFacing: str
    lat: float
    lon: float

class VastuSpecializedTempleRequest(_VastuSpecializedTempleRequestOptional):
    pass

class _VastuTimingBhumiPujanRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    datetime: str
    date: str
    time: str
    timezone: str
    windowDays: int

class VastuTimingBhumiPujanRequest(_VastuTimingBhumiPujanRequestOptional):
    latitude: float
    longitude: float

class _VastuTimingConstructionStartRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    datetime: str
    date: str
    time: str
    timezone: str
    windowDays: int

class VastuTimingConstructionStartRequest(_VastuTimingConstructionStartRequestOptional):
    latitude: float
    longitude: float

class _VastuTimingGrihapraveshRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    datetime: str
    date: str
    time: str
    timezone: str
    windowDays: int

class VastuTimingGrihapraveshRequest(_VastuTimingGrihapraveshRequestOptional):
    latitude: float
    longitude: float

class _VastuTimingVastuShantiRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    datetime: str
    date: str
    time: str
    timezone: str
    windowDays: int

class VastuTimingVastuShantiRequest(_VastuTimingVastuShantiRequestOptional):
    latitude: float
    longitude: float

class VastuReferenceColorsByZoneResponse(TypedDict):
    success: Literal[True]
    data: VastuZoneReferenceData
    billing: VastuBilling
    meta: VastuMeta

class VastuReferenceDefectsCatalogResponse(TypedDict):
    success: Literal[True]
    data: VastuCatalogReferenceData
    billing: VastuBilling
    meta: VastuMeta

class VastuReferenceDirections16Response(TypedDict):
    success: Literal[True]
    data: VastuDirectionsReferenceData
    billing: VastuBilling
    meta: VastuMeta

class VastuReferenceDirections32Response(TypedDict):
    success: Literal[True]
    data: VastuDirections32ReferenceData
    billing: VastuBilling
    meta: VastuMeta

class VastuReferenceDirections8Response(TypedDict):
    success: Literal[True]
    data: VastuDirectionsReferenceData
    billing: VastuBilling
    meta: VastuMeta

class VastuReferenceGateObstructionsResponse(TypedDict):
    success: Literal[True]
    data: VastuCatalogReferenceData
    billing: VastuBilling
    meta: VastuMeta

class VastuReferenceMandala45DevatasResponse(TypedDict):
    success: Literal[True]
    data: VastuMandalaReferenceData
    billing: VastuBilling
    meta: VastuMeta

class VastuReferenceMandala64PadaResponse(TypedDict):
    success: Literal[True]
    data: VastuMandalaReferenceData
    billing: VastuBilling
    meta: VastuMeta

class VastuReferenceMandala9ZoneResponse(TypedDict):
    success: Literal[True]
    data: VastuMandalaReferenceData
    billing: VastuBilling
    meta: VastuMeta

class VastuReferenceMaterialsByZoneResponse(TypedDict):
    success: Literal[True]
    data: VastuZoneReferenceData
    billing: VastuBilling
    meta: VastuMeta

class VastuReferenceRemediesCatalogResponse(TypedDict):
    success: Literal[True]
    data: VastuCatalogReferenceData
    billing: VastuBilling
    meta: VastuMeta

class VastuScoreComplianceIndexResponse(TypedDict):
    success: Literal[True]
    data: VastuComplianceIndexData
    billing: VastuBilling
    meta: VastuMeta

class VastuScoreOverallResponse(TypedDict):
    success: Literal[True]
    data: VastuOverallScoreData
    billing: VastuBilling
    meta: VastuMeta

class VastuScoreZoneWiseResponse(TypedDict):
    success: Literal[True]
    data: VastuZoneWiseScoreData
    billing: VastuBilling
    meta: VastuMeta

class VastuSpecializedCommercialResponse(TypedDict):
    success: Literal[True]
    data: VastuSpecializedAuditData
    billing: VastuBilling
    meta: VastuMeta

class VastuSpecializedEducationalResponse(TypedDict):
    success: Literal[True]
    data: VastuSpecializedAuditData
    billing: VastuBilling
    meta: VastuMeta

class VastuSpecializedFactoryResponse(TypedDict):
    success: Literal[True]
    data: VastuSpecializedAuditData
    billing: VastuBilling
    meta: VastuMeta

class VastuSpecializedHospitalResponse(TypedDict):
    success: Literal[True]
    data: VastuSpecializedAuditData
    billing: VastuBilling
    meta: VastuMeta

class VastuSpecializedResidentialResponse(TypedDict):
    success: Literal[True]
    data: VastuSpecializedAuditData
    billing: VastuBilling
    meta: VastuMeta

class VastuSpecializedRestaurantResponse(TypedDict):
    success: Literal[True]
    data: VastuSpecializedAuditData
    billing: VastuBilling
    meta: VastuMeta

class VastuSpecializedTempleResponse(TypedDict):
    success: Literal[True]
    data: VastuSpecializedAuditData
    billing: VastuBilling
    meta: VastuMeta

class VastuTimingBhumiPujanResponse(TypedDict):
    success: Literal[True]
    data: VastuTimingData
    billing: VastuBilling
    meta: VastuMeta

class VastuTimingConstructionStartResponse(TypedDict):
    success: Literal[True]
    data: VastuTimingData
    billing: VastuBilling
    meta: VastuMeta

class VastuTimingGrihapraveshResponse(TypedDict):
    success: Literal[True]
    data: VastuTimingData
    billing: VastuBilling
    meta: VastuMeta

class VastuTimingVastuShantiResponse(TypedDict):
    success: Literal[True]
    data: VastuTimingData
    billing: VastuBilling
    meta: VastuMeta
