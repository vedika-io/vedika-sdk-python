"""Vastu: single rooms and where things are placed."""

from __future__ import annotations

from typing import List, Literal, TypedDict

from .shared import VastuBilling, VastuMeta
from .response_data import VastuMainGateData, VastuPlacementData, VastuRoomData


class _VastuPlacementBalconyRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuPlacementBalconyRequest(_VastuPlacementBalconyRequestOptional):
    pass

class _VastuPlacementBorewellRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuPlacementBorewellRequest(_VastuPlacementBorewellRequestOptional):
    pass

class _VastuPlacementGardenRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuPlacementGardenRequest(_VastuPlacementGardenRequestOptional):
    pass

class _VastuPlacementGeneratorElectricalRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuPlacementGeneratorElectricalRequest(_VastuPlacementGeneratorElectricalRequestOptional):
    pass

class _VastuPlacementMainGateRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    direction: str
    zone: str
    pada: int

class VastuPlacementMainGateRequest(_VastuPlacementMainGateRequestOptional):
    facing: str

class _VastuPlacementOverheadTankRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuPlacementOverheadTankRequest(_VastuPlacementOverheadTankRequestOptional):
    pass

class _VastuPlacementSepticTankRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuPlacementSepticTankRequest(_VastuPlacementSepticTankRequestOptional):
    pass

class _VastuPlacementTreeRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuPlacementTreeRequest(_VastuPlacementTreeRequestOptional):
    pass

class _VastuPlacementWellRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuPlacementWellRequest(_VastuPlacementWellRequestOptional):
    pass

class _VastuPlacementWindowRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuPlacementWindowRequest(_VastuPlacementWindowRequestOptional):
    pass

class _VastuRoomBedroomRequestOptional(TypedDict, total=False):
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuRoomBedroomRequest(_VastuRoomBedroomRequestOptional):
    pass

class _VastuRoomDiningRequestOptional(TypedDict, total=False):
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuRoomDiningRequest(_VastuRoomDiningRequestOptional):
    pass

class _VastuRoomKitchenRequestOptional(TypedDict, total=False):
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuRoomKitchenRequest(_VastuRoomKitchenRequestOptional):
    pass

class _VastuRoomLivingRequestOptional(TypedDict, total=False):
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuRoomLivingRequest(_VastuRoomLivingRequestOptional):
    pass

class _VastuRoomPoojaRequestOptional(TypedDict, total=False):
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuRoomPoojaRequest(_VastuRoomPoojaRequestOptional):
    pass

class _VastuRoomStaircaseRequestOptional(TypedDict, total=False):
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuRoomStaircaseRequest(_VastuRoomStaircaseRequestOptional):
    pass

class _VastuRoomStoreRequestOptional(TypedDict, total=False):
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuRoomStoreRequest(_VastuRoomStoreRequestOptional):
    pass

class _VastuRoomStudyRequestOptional(TypedDict, total=False):
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuRoomStudyRequest(_VastuRoomStudyRequestOptional):
    pass

class _VastuRoomToiletRequestOptional(TypedDict, total=False):
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuRoomToiletRequest(_VastuRoomToiletRequestOptional):
    pass

class _VastuRoomWaterStorageRequestOptional(TypedDict, total=False):
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    pointXY: List[float]
    plotPolygon: List[List[float]]
    bearingDeg: float
    headingErrorDeg: float
    positionErrorM: float
    zone: str
    direction: str
    proposedZone: str
    proposedDirection: str
    placement: str
    latitude: float
    longitude: float

class VastuRoomWaterStorageRequest(_VastuRoomWaterStorageRequestOptional):
    pass

class VastuPlacementBalconyResponse(TypedDict):
    success: Literal[True]
    data: VastuPlacementData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlacementBorewellResponse(TypedDict):
    success: Literal[True]
    data: VastuPlacementData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlacementGardenResponse(TypedDict):
    success: Literal[True]
    data: VastuPlacementData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlacementGeneratorElectricalResponse(TypedDict):
    success: Literal[True]
    data: VastuPlacementData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlacementMainGateResponse(TypedDict):
    success: Literal[True]
    data: VastuMainGateData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlacementOverheadTankResponse(TypedDict):
    success: Literal[True]
    data: VastuPlacementData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlacementSepticTankResponse(TypedDict):
    success: Literal[True]
    data: VastuPlacementData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlacementTreeResponse(TypedDict):
    success: Literal[True]
    data: VastuPlacementData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlacementWellResponse(TypedDict):
    success: Literal[True]
    data: VastuPlacementData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlacementWindowResponse(TypedDict):
    success: Literal[True]
    data: VastuPlacementData
    billing: VastuBilling
    meta: VastuMeta

class VastuRoomBedroomResponse(TypedDict):
    success: Literal[True]
    data: VastuRoomData
    billing: VastuBilling
    meta: VastuMeta

class VastuRoomDiningResponse(TypedDict):
    success: Literal[True]
    data: VastuRoomData
    billing: VastuBilling
    meta: VastuMeta

class VastuRoomKitchenResponse(TypedDict):
    success: Literal[True]
    data: VastuRoomData
    billing: VastuBilling
    meta: VastuMeta

class VastuRoomLivingResponse(TypedDict):
    success: Literal[True]
    data: VastuRoomData
    billing: VastuBilling
    meta: VastuMeta

class VastuRoomPoojaResponse(TypedDict):
    success: Literal[True]
    data: VastuRoomData
    billing: VastuBilling
    meta: VastuMeta

class VastuRoomStaircaseResponse(TypedDict):
    success: Literal[True]
    data: VastuRoomData
    billing: VastuBilling
    meta: VastuMeta

class VastuRoomStoreResponse(TypedDict):
    success: Literal[True]
    data: VastuRoomData
    billing: VastuBilling
    meta: VastuMeta

class VastuRoomStudyResponse(TypedDict):
    success: Literal[True]
    data: VastuRoomData
    billing: VastuBilling
    meta: VastuMeta

class VastuRoomToiletResponse(TypedDict):
    success: Literal[True]
    data: VastuRoomData
    billing: VastuBilling
    meta: VastuMeta

class VastuRoomWaterStorageResponse(TypedDict):
    success: Literal[True]
    data: VastuRoomData
    billing: VastuBilling
    meta: VastuMeta
