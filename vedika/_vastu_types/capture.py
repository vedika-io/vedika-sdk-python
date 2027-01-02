"""Vastu: room captures, scans, survey points and augmented-reality layers."""

from __future__ import annotations

from typing import Dict, List, Literal, Optional, TypedDict, Union

from .shared import VastuBilling, VastuJsonValue, VastuMeta
from .response_data import (  # noqa: F401
    VastuArAnchorRecommendationsData, VastuArAttestationChallengeData, VastuArCaptureMergeData, VastuArDeityIconsData,
    VastuArHeatmapRasterData, VastuArRoomCaptureData, VastuArScanQualityData, VastuArTrueNorthData,
    VastuArYantraMeshesData, VastuArZoneTexturesData, VastuPlotFromSurveyData, VastuScansDeleteData,
    VastuScansListData, VastuScansRetrieveData, VastuScansSaveData, VastuScansTimelapseData,
)


class _VastuArHeatmapRasterRequestRoomsItemBoundsOptional(TypedDict, total=False):
    headingErrorDeg: float
    positionErrorM: float

class VastuArHeatmapRasterRequestRoomsItem(_VastuArHeatmapRasterRequestRoomsItemBoundsOptional):
    roomType: str
    zone: str

class _VastuArHeatmapRasterRequestOptional(TypedDict, total=False):
    rooms: List[VastuArHeatmapRasterRequestRoomsItem]
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    plotPolygon: List[List[float]]
    bearingDeg: float

class VastuArHeatmapRasterRequest(_VastuArHeatmapRasterRequestOptional):
    pass

class VastuArPlanToWorld(TypedDict):
    units: Literal["metres", "m", "ft", "mm", "in"]
    origin: List[float]
    xAxis: List[float]
    yAxis: List[float]

class _VastuArAnchorRecommendationsRequestAttribution(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuArAnchorRecommendationsRequest(_VastuArAnchorRecommendationsRequestAttribution):
    plotPolygon: List[List[float]]
    bearingDeg: float
    planToWorld: VastuArPlanToWorld

class _VastuArZoneTexturesRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    zone: Literal["NW", "N", "NE", "W", "CENTER", "E", "SW", "S", "SE"]

class VastuArZoneTexturesRequest(_VastuArZoneTexturesRequestOptional):
    pass

class _VastuArYantraMeshesRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    format: Literal["gltf", "usdz"]

class VastuArYantraMeshesRequest(_VastuArYantraMeshesRequestOptional):
    model: Literal["nine-zone-mandala"]

class _VastuArDeityIconsRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    zone: Literal["NW", "N", "NE", "W", "CENTER", "E", "SW", "S", "SE"]

class VastuArDeityIconsRequest(_VastuArDeityIconsRequestOptional):
    pass

class VastuRoomCaptureDevice(TypedDict):
    platform: Literal["ios", "android", "web"]
    method: Literal["roomplan", "arkit-raycast", "arcore-hit", "webxr-hit", "manual-trace"]
    depth: Literal["lidar", "arcore-depth", "none"]

class _VastuRoomCaptureFrameNorthOptional(TypedDict, total=False):
    declinationDeg: Optional[float]
    yawSpreadDeg: Optional[float]

class VastuRoomCaptureFrameNorth(_VastuRoomCaptureFrameNorthOptional):
    referenceFrame: Literal["true", "manual", "magnetic"]
    headingSource: str
    declinationProvenance: Literal["live", "manual", "native", "fixture", "unset"]
    yawSamples: int
    compassConfidence: float

class _VastuRoomCaptureFrameOptional(TypedDict, total=False):
    units: str
    planToWorld: Optional[VastuArPlanToWorld]

class VastuRoomCaptureFrame(_VastuRoomCaptureFrameOptional):
    units: Literal["metres", "m", "ft", "mm", "in"]
    axes: Literal["+X east,+Y true north"]
    north: VastuRoomCaptureFrameNorth

class _VastuRoomCaptureOutlineOptional(TypedDict, total=False):
    polygon: List[List[float]]
    holes: List[List[List[float]]]
    multipolygons: List[Dict[str, VastuJsonValue]]

class VastuRoomCaptureOutline(_VastuRoomCaptureOutlineOptional):
    source: Literal["traced"]

class _VastuRoomCaptureRoomsItemOpeningsItemOptional(TypedDict, total=False):
    heightM: Optional[float]

class VastuRoomCaptureRoomsItemOpeningsItem(_VastuRoomCaptureRoomsItemOpeningsItemOptional):
    kind: Literal["door", "window", "opening"]
    centerXY: List[float]
    widthM: float
    confidence: Literal["low", "medium", "high"]

class _VastuRoomCaptureRoomsItemOptional(TypedDict, total=False):
    holes: List[List[List[float]]]
    multipolygons: List[Dict[str, VastuJsonValue]]
    id: str
    headingErrorDeg: float
    positionErrorM: float
    heightM: Optional[float]
    openings: List[VastuRoomCaptureRoomsItemOpeningsItem]

class VastuRoomCaptureRoomsItem(_VastuRoomCaptureRoomsItemOptional):
    id: str
    label: Optional[str]
    labelSource: Literal["user", "roomplan-section", "none"]
    polygon: List[List[float]]
    areaM2: float
    floorIndex: int

class _VastuRoomCaptureQualityOptional(TypedDict, total=False):
    closureGapM: Optional[float]
    pointCloudDensity: Optional[float]
    coveragePercent: Optional[float]
    scanDurationSec: Optional[float]
    scannedAreaM2: Optional[float]
    expectedRoomCount: Optional[int]
    gpsConfidence: Optional[float]

class VastuRoomCaptureQuality(_VastuRoomCaptureQualityOptional):
    polygonClosure: bool
    pointCloudDensityBasis: Literal["feature-points", "lidar-depth", "none"]
    roomCount: int
    roomsTagged: int

class VastuRoomCapture(TypedDict):
    schema: Literal["vedika.roomCapture/1"]
    captureId: str
    capturedAtEpoch: int
    device: VastuRoomCaptureDevice
    frame: VastuRoomCaptureFrame
    outline: VastuRoomCaptureOutline
    rooms: List[VastuRoomCaptureRoomsItem]
    quality: VastuRoomCaptureQuality
    attestation: Literal["caller-reported"]

class _VastuDeviceAttestationOptional(TypedDict, total=False):
    keyId: str
    attestationObject: str
    assertion: str
    integrityToken: str

class VastuDeviceAttestation(_VastuDeviceAttestationOptional):
    """Optional native-app device attestation proof; see ``ar/attestation/challenge``."""
    platform: Literal["ios", "android"]
    challenge: str

class _VastuArAttestationChallengeRequestAttribution(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuArAttestationChallengeRequest(_VastuArAttestationChallengeRequestAttribution):
    platform: Literal["ios", "android"]

class VastuArCaptureMergeRequestLinksItemControlPointsItem(TypedDict):
    fromXY: List[float]
    toXY: List[float]

class VastuArCaptureMergeRequestLinksItemSharedDoorsItem(TypedDict):
    fromXY: List[float]
    toXY: List[float]

class VastuArCaptureMergeRequestFloorsItem(TypedDict):
    floorIndex: int
    elevationM: float
    originXY: List[float]
    bearingDeg: float

class VastuArCaptureMergeRequestCapturesItem(TypedDict):
    id: str
    floorIndex: int
    payload: VastuRoomCapture

class _VastuArCaptureMergeRequestLinksItemOptional(TypedDict, total=False):
    controlPoints: List[VastuArCaptureMergeRequestLinksItemControlPointsItem]
    sharedDoors: List[VastuArCaptureMergeRequestLinksItemSharedDoorsItem]

class VastuArCaptureMergeRequestLinksItem(_VastuArCaptureMergeRequestLinksItemOptional):
    fromCaptureId: str
    toCaptureId: str

class VastuPlotFromSurveyRequestControlPointsItem(TypedDict):
    id: str
    xy: List[float]

class _VastuArCaptureMergeRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    maxChargeUsd: str

class VastuArCaptureMergeRequest(_VastuArCaptureMergeRequestOptional):
    captures: List[VastuArCaptureMergeRequestCapturesItem]
    links: List[VastuArCaptureMergeRequestLinksItem]
    floors: List[VastuArCaptureMergeRequestFloorsItem]
    toleranceM: float

class _VastuPlotFromSurveyRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    maxChargeUsd: str
    units: str
    controlPoints: List[VastuPlotFromSurveyRequestControlPointsItem]
    origin: List[float]

class VastuPlotFromSurveyRequest(_VastuPlotFromSurveyRequestOptional):
    crs: str
    units: str
    boundary: List[List[float]]

class _VastuArRoomCaptureRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    zoneResolution: Literal[8, 16, 32]
    deviceAttestation: VastuDeviceAttestation

class VastuArRoomCaptureRequest(_VastuArRoomCaptureRequestOptional):
    capture: VastuRoomCapture

class VastuScanSnapshotRoomsItem(TypedDict):
    roomType: str
    zone: str

class _VastuScanTelemetryOptional(TypedDict, total=False):
    roomCount: int
    expectedRoomCount: int

class VastuScanTelemetry(_VastuScanTelemetryOptional):
    pointCloudDensity: float
    polygonClosure: bool
    compassConfidence: float
    gpsConfidence: float
    roomsTagged: int
    scanDurationSec: float
    scannedAreaM2: float

class _VastuScanSnapshotOptional(TypedDict, total=False):
    rooms: List[VastuScanSnapshotRoomsItem]
    plotPolygon: List[List[float]]
    bearingDeg: float
    telemetry: VastuScanTelemetry
    capture: VastuRoomCapture

class VastuScanSnapshot(_VastuScanSnapshotOptional):
    inputSource: Literal["self-reported", "plan-derived", "device-reported"]

class _VastuScansSaveRequestOptional(TypedDict, total=False):
    tenantRef: str
    deviceAttestation: VastuDeviceAttestation

class VastuScansSaveRequest(_VastuScansSaveRequestOptional):
    scanId: str
    propertyId: str
    title: str
    retentionDays: int
    snapshot: VastuScanSnapshot

class _VastuScansRetrieveRequestAttribution(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuScansRetrieveRequest(_VastuScansRetrieveRequestAttribution):
    requestId: str
    scanId: str

class _VastuScansListRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    cursor: Optional[str]

class VastuScansListRequest(_VastuScansListRequestOptional):
    requestId: str
    limit: int

class _VastuScansDeleteRequestAttribution(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuScansDeleteRequest(_VastuScansDeleteRequestAttribution):
    scanId: str

class _VastuScansTimelapseRequestAttribution(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuScansTimelapseRequest(_VastuScansTimelapseRequestAttribution):
    requestId: str
    scanIds: List[str]

class _VastuArScanQualityRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    pointCloudDensity: float
    polygonClosure: bool
    roomsTagged: Union[int, bool]
    compassConfidence: float
    gpsConfidence: float
    scanDurationSec: float
    scannedAreaM2: float
    roomCount: int
    expectedRoomCount: int
    pointCloudDensityPerM2: float
    polygonClosed: bool
    coveragePercent: float
    pointCloudDensityBasis: Optional[Literal["feature-points", "lidar-depth", "none"]]
    deviceAttestation: VastuDeviceAttestation

class VastuArScanQualityRequest(_VastuArScanQualityRequestOptional):
    pass

class _VastuArTrueNorthCalibrateRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    deviceHeadingAccuracyDeg: float
    headingSampleAgeMs: float

class VastuArTrueNorthCalibrateRequest(_VastuArTrueNorthCalibrateRequestOptional):
    lat: float
    lon: float
    datetime: str
    deviceHeadingAtSunDeg: float

class VastuArScanQualityResponse(TypedDict):
    success: Literal[True]
    data: VastuArScanQualityData
    billing: VastuBilling
    meta: VastuMeta

class VastuArTrueNorthCalibrateResponse(TypedDict):
    success: Literal[True]
    data: VastuArTrueNorthData
    billing: VastuBilling
    meta: VastuMeta

class VastuArHeatmapRasterResponse(TypedDict):
    success: Literal[True]
    data: VastuArHeatmapRasterData
    billing: VastuBilling
    meta: VastuMeta

class VastuArAnchorRecommendationsResponse(TypedDict):
    success: Literal[True]
    data: VastuArAnchorRecommendationsData
    billing: VastuBilling
    meta: VastuMeta

class VastuArCaptureMergeResponse(TypedDict):
    success: bool
    data: VastuArCaptureMergeData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlotFromSurveyResponse(TypedDict):
    success: bool
    data: VastuPlotFromSurveyData
    billing: VastuBilling
    meta: VastuMeta

class VastuArRoomCaptureResponse(TypedDict):
    success: Literal[True]
    data: VastuArRoomCaptureData
    billing: VastuBilling
    meta: VastuMeta

class VastuArZoneTexturesResponse(TypedDict):
    success: Literal[True]
    data: VastuArZoneTexturesData
    billing: VastuBilling
    meta: VastuMeta

class VastuArYantraMeshesResponse(TypedDict):
    success: Literal[True]
    data: VastuArYantraMeshesData
    billing: VastuBilling
    meta: VastuMeta

class VastuArDeityIconsResponse(TypedDict):
    success: Literal[True]
    data: VastuArDeityIconsData
    billing: VastuBilling
    meta: VastuMeta

class _VastuScansSaveResponseOptional(TypedDict, total=False):
    billing: Optional[VastuBilling]
    meta: VastuMeta

class VastuScansSaveResponse(_VastuScansSaveResponseOptional):
    success: Literal[True]
    data: VastuScansSaveData

class _VastuScansRetrieveResponseOptional(TypedDict, total=False):
    billing: Optional[VastuBilling]
    meta: VastuMeta

class VastuScansRetrieveResponse(_VastuScansRetrieveResponseOptional):
    success: Literal[True]
    data: VastuScansRetrieveData

class _VastuScansListResponseOptional(TypedDict, total=False):
    billing: Optional[VastuBilling]
    meta: VastuMeta

class VastuScansListResponse(_VastuScansListResponseOptional):
    success: Literal[True]
    data: VastuScansListData

class _VastuArAttestationChallengeResponseOptional(TypedDict, total=False):
    billing: Optional[VastuBilling]
    meta: VastuMeta

class VastuArAttestationChallengeResponse(_VastuArAttestationChallengeResponseOptional):
    success: Literal[True]
    data: VastuArAttestationChallengeData

class _VastuScansDeleteResponseOptional(TypedDict, total=False):
    billing: Optional[VastuBilling]
    meta: VastuMeta

class VastuScansDeleteResponse(_VastuScansDeleteResponseOptional):
    success: Literal[True]
    data: VastuScansDeleteData

class _VastuScansTimelapseResponseOptional(TypedDict, total=False):
    billing: Optional[VastuBilling]
    meta: VastuMeta

class VastuScansTimelapseResponse(_VastuScansTimelapseResponseOptional):
    success: Literal[True]
    data: VastuScansTimelapseData
