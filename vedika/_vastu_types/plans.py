"""Vastu: floor plans and plots, from upload to report."""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, TypedDict, Union

from .shared import VastuBilling, VastuJsonValue, VastuMeta
from .response_data import (  # noqa: F401
    VastuPlanAuditData, VastuPlanConvertUnitsData, VastuPlanExportDxfData, VastuPlanExportIfcData,
    VastuPlanGenerateData, VastuPlanImportData, VastuPlanImportDxfData, VastuPlanImportIfcData,
    VastuPlanInstantReportData, VastuPlanOptimizeData, VastuPlotAyadiData, VastuPlotExtensionsCutsData,
    VastuPlotOrientationData, VastuPlotRatioData, VastuPlotShapeData, VastuPlotSlopeData, VastuRoadOrientationData,
)


class _VastuOptimizationConstraintsWetShaftsItemOptional(TypedDict, total=False):
    roomIds: List[str]
    maxDistanceM: float

class VastuOptimizationConstraintsWetShaftsItem(_VastuOptimizationConstraintsWetShaftsItemOptional):
    id: str
    polygon: List[List[float]]

class _VastuOptimizationConstraintsPlumbingStacksItemOptional(TypedDict, total=False):
    roomIds: List[str]
    maxDistanceM: float

class VastuOptimizationConstraintsPlumbingStacksItem(_VastuOptimizationConstraintsPlumbingStacksItemOptional):
    id: str
    polygon: List[List[float]]

class _VastuOptimizationConstraintsColumnsItemOptional(TypedDict, total=False):
    id: str

class VastuOptimizationConstraintsColumnsItem(_VastuOptimizationConstraintsColumnsItemOptional):
    polygon: List[List[float]]

class _VastuOptimizationConstraintsLoadBearingWallsItemOptional(TypedDict, total=False):
    id: str

class VastuOptimizationConstraintsLoadBearingWallsItem(_VastuOptimizationConstraintsLoadBearingWallsItemOptional):
    polygon: List[List[float]]

class _VastuOptimizationConstraintsOptional(TypedDict, total=False):
    lockedRooms: List[str]
    wetShafts: List[VastuOptimizationConstraintsWetShaftsItem]
    plumbingStacks: List[VastuOptimizationConstraintsPlumbingStacksItem]
    loadBearingWalls: List[VastuOptimizationConstraintsLoadBearingWallsItem]
    columns: List[VastuOptimizationConstraintsColumnsItem]
    minSizes: Dict[str, VastuJsonValue]

class VastuOptimizationConstraints(_VastuOptimizationConstraintsOptional):
    pass

class _VastuPlanAnalyzeRequestOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    merchantCatalogId: str
    rulesVersion: str
    receipt: bool
    propertyId: str
    tenantRef: str
    holes: List[List[List[float]]]
    multipolygons: List[Dict[str, VastuJsonValue]]
    units: Literal["m", "ft", "mm", "in"]
    inputUnits: Literal["m", "ft", "mm", "in"]
    headingErrorDeg: float
    positionErrorM: float
    plot: Dict[str, VastuJsonValue]
    zoneResolution: Literal[8, 16, 32]

class VastuPlanAnalyzeRequest(_VastuPlanAnalyzeRequestOptional):
    pass

class _VastuPlanFromRequirementsRequestOptional(TypedDict, total=False):
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    holes: List[List[List[float]]]
    multipolygons: List[Dict[str, VastuJsonValue]]
    units: Literal["m", "ft", "mm", "in"]
    inputUnits: Literal["m", "ft", "mm", "in"]
    plotPolygon: List[VastuJsonValue]
    headingErrorDeg: float
    positionErrorM: float
    entrance: Dict[str, VastuJsonValue]
    rooms: List[Dict[str, VastuJsonValue]]
    requirements: Dict[str, VastuJsonValue]
    parking: Dict[str, VastuJsonValue]
    staircase: Dict[str, VastuJsonValue]
    lift: Dict[str, VastuJsonValue]
    variants: int
    variantSvg: bool
    includeSvg: bool

class VastuPlanFromRequirementsRequest(_VastuPlanFromRequirementsRequestOptional):
    plot: Dict[str, VastuJsonValue]

class _VastuPlanGenerateRequestOptional(TypedDict, total=False):
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    holes: List[List[List[float]]]
    multipolygons: List[Dict[str, VastuJsonValue]]
    units: Literal["m", "ft", "mm", "in"]
    inputUnits: Literal["m", "ft", "mm", "in"]
    plotPolygon: List[VastuJsonValue]
    headingErrorDeg: float
    positionErrorM: float
    entrance: Dict[str, VastuJsonValue]
    rooms: List[Dict[str, VastuJsonValue]]
    requirements: Dict[str, VastuJsonValue]
    parking: Dict[str, VastuJsonValue]
    staircase: Dict[str, VastuJsonValue]
    lift: Dict[str, VastuJsonValue]
    variants: int
    variantSvg: bool
    includeSvg: bool

class VastuPlanGenerateRequest(_VastuPlanGenerateRequestOptional):
    plot: Dict[str, VastuJsonValue]

class _VastuPlanOptimizeRequestOptional(TypedDict, total=False):
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    holes: List[List[List[float]]]
    multipolygons: List[Dict[str, VastuJsonValue]]
    units: Literal["m", "ft", "mm", "in"]
    inputUnits: Literal["m", "ft", "mm", "in"]
    plotPolygon: List[VastuJsonValue]
    lockedRooms: List[str]
    wetShafts: List[Dict[str, VastuJsonValue]]
    plumbingStacks: List[Dict[str, VastuJsonValue]]
    loadBearingWalls: List[Dict[str, VastuJsonValue]]
    columns: List[Dict[str, VastuJsonValue]]
    minSizes: Dict[str, VastuJsonValue]
    constraints: VastuOptimizationConstraints
    headingErrorDeg: float
    positionErrorM: float
    plot: Dict[str, VastuJsonValue]
    includeSvg: bool

class VastuPlanOptimizeRequest(_VastuPlanOptimizeRequestOptional):
    rooms: List[Dict[str, VastuJsonValue]]

class VastuPlanReportRequestBrand(TypedDict, total=False):
    reportTitle: str
    generatedFor: str

class _VastuPlanReportRequestCompositionCtaBlocksItemOptional(TypedDict, total=False):
    phone: Optional[str]

class VastuPlanReportRequestCompositionCtaBlocksItem(_VastuPlanReportRequestCompositionCtaBlocksItemOptional):
    label: str
    link: str

class _VastuPlanReportRequestCompositionOptional(TypedDict, total=False):
    sections: List[Literal["summary", "facing", "plot-shape", "compliance", "rooms", "zones", "defects", "remedies", "elements", "sources"]]
    intro: Optional[str]
    outro: Optional[str]
    ctaBlocks: List[VastuPlanReportRequestCompositionCtaBlocksItem]

class VastuPlanReportRequestComposition(_VastuPlanReportRequestCompositionOptional):
    pass

class _VastuPlanReportRequestOptional(TypedDict, total=False):
    rooms: List[Dict[str, VastuJsonValue]]
    plan: Dict[str, VastuJsonValue]
    composition: VastuPlanReportRequestComposition
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    holes: List[List[List[float]]]
    multipolygons: List[Dict[str, VastuJsonValue]]
    units: Literal["m", "ft", "mm", "in"]
    inputUnits: Literal["m", "ft", "mm", "in"]
    headingErrorDeg: float
    positionErrorM: float
    plot: Dict[str, VastuJsonValue]
    format: Literal["json", "html", "pdf"]
    brand: VastuPlanReportRequestBrand
    reportTitle: str
    generatedFor: str
    tenantName: str

class VastuPlanReportRequest(_VastuPlanReportRequestOptional):
    pass

class _VastuPlanUploadRequestOptional(TypedDict, total=False):
    plan: Dict[str, VastuJsonValue]
    merchantCatalogId: str
    propertyId: str
    tenantRef: str
    holes: List[List[List[float]]]
    multipolygons: List[Dict[str, VastuJsonValue]]
    units: Literal["m", "ft", "mm", "in"]
    inputUnits: Literal["m", "ft", "mm", "in"]
    headingErrorDeg: float
    positionErrorM: float
    rooms: List[Dict[str, VastuJsonValue]]
    layout: Dict[str, VastuJsonValue]
    asciiGrid: str
    plot: Dict[str, VastuJsonValue]

class _VastuPlanImportOptions(TypedDict, total=False):
    units: Literal["m", "ft", "mm", "in"]
    inputUnits: Literal["m", "ft", "mm", "in"]
    scaleInputUnitsPerUnit: float
    northBearingDeg: float
    scaleMetersPerUnit: float

class _VastuPlanImportImageRequestAttribution(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuPlanImportImageRequest(_VastuPlanImportOptions):
    fileBase64: str

class _VastuPlanImportPdfRequestAttribution(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuPlanImportPdfRequest(VastuPlanImportImageRequest):
    page: int

class VastuPlanUploadRequest(_VastuPlanUploadRequestOptional):
    pass

class _VastuPlotExtensionsCutsRequestOptional(TypedDict, total=False):
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    plotPolygon: List[List[float]]
    length: float
    width: float

class VastuPlotExtensionsCutsRequest(_VastuPlotExtensionsCutsRequestOptional):
    pass

class _VastuPlotOrientationRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    facingBearingDeg: float
    bearingDeg: float

class VastuPlotOrientationRequest(_VastuPlotOrientationRequestOptional):
    pass

class _VastuPlotAyadiRequestOptional(TypedDict, total=False):
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    length: float
    width: float
    plotPolygon: List[List[float]]
    units: Literal["m", "ft", "in", "mm", "hasta"]
    hastaInches: float
    birthStar: Union[str, int]

class VastuPlotAyadiRequest(_VastuPlotAyadiRequestOptional):
    pass

class _VastuPlotRatioRequestOptional(TypedDict, total=False):
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    plotPolygon: List[List[float]]
    headingErrorDeg: float
    positionErrorM: float
    bearingDeg: float
    doorXY: List[float]

class VastuPlotRatioRequest(_VastuPlotRatioRequestOptional):
    pass

class _VastuPlotRoadOrientationRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    roads: List[str]
    roadSides: List[str]
    veedhiShoola: str
    tPointFrom: str
    roadThrustFrom: str

class VastuPlotRoadOrientationRequest(_VastuPlotRoadOrientationRequestOptional):
    pass

class _VastuPlotShapeRequestOptional(TypedDict, total=False):
    plan: Dict[str, VastuJsonValue]
    propertyId: str
    tenantRef: str
    plotPolygon: List[List[float]]
    headingErrorDeg: float
    positionErrorM: float
    bearingDeg: float
    doorXY: List[float]

class VastuPlotShapeRequest(_VastuPlotShapeRequestOptional):
    pass

class _VastuPlotSlopeRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    headingErrorDeg: float
    positionErrorM: float
    slopeDirection: str
    lowSide: str
    lowCorner: str
    slopeBearingDeg: float

class VastuPlotSlopeRequest(_VastuPlotSlopeRequestOptional):
    pass

class VastuPlanAnalyzeResponse(TypedDict):
    success: Literal[True]
    data: VastuPlanAuditData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlanFromRequirementsResponse(TypedDict):
    success: Literal[True]
    data: VastuPlanGenerateData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlanGenerateResponse(TypedDict):
    success: Literal[True]
    data: VastuPlanGenerateData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlanOptimizeResponse(TypedDict):
    success: Literal[True]
    data: VastuPlanOptimizeData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlanReportResponse(TypedDict):
    success: Literal[True]
    data: VastuPlanAuditData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlanImportImageResponse(TypedDict):
    success: bool
    data: VastuPlanImportData
    billing: Dict[str, Any]
    meta: Dict[str, Any]

VastuPlanImportPdfResponse = VastuPlanImportImageResponse

class VastuPlanUploadResponse(TypedDict):
    success: Literal[True]
    data: VastuPlanAuditData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlotExtensionsCutsResponse(TypedDict):
    success: Literal[True]
    data: VastuPlotExtensionsCutsData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlotOrientationResponse(TypedDict):
    success: Literal[True]
    data: VastuPlotOrientationData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlotAyadiResponse(TypedDict):
    success: Literal[True]
    data: VastuPlotAyadiData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlotRatioResponse(TypedDict):
    success: Literal[True]
    data: VastuPlotRatioData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlotRoadOrientationResponse(TypedDict):
    success: Literal[True]
    data: VastuRoadOrientationData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlotShapeResponse(TypedDict):
    success: Literal[True]
    data: VastuPlotShapeData
    billing: VastuBilling
    meta: VastuMeta

class VastuPlotSlopeResponse(TypedDict):
    success: Literal[True]
    data: VastuPlotSlopeData
    billing: VastuBilling
    meta: VastuMeta

class _VastuPlanImportDxfRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    holes: List[List[List[float]]]
    multipolygons: List[Dict[str, VastuJsonValue]]
    units: Literal["m", "ft", "mm", "in"]
    inputUnits: Literal["m", "ft", "mm", "in"]
    maxChargeUsd: str
    fileName: str
    contentType: str
    trueNorthDeg: float
    unitsOverride: int
    layerRoles: Dict[str, str]

class VastuPlanImportDxfRequest(_VastuPlanImportDxfRequestOptional):
    dxf: str

class VastuPlanImportDxfResponse(TypedDict):
    success: Literal[True]
    data: VastuPlanImportDxfData
    billing: VastuBilling
    meta: VastuMeta

class _VastuPlanExportIfcRequestOptional(TypedDict, total=False):
    holes: List[List[List[float]]]
    multipolygons: List[Dict[str, VastuJsonValue]]
    units: Literal["m", "ft", "mm", "in"]
    inputUnits: Literal["m", "ft", "mm", "in"]
    outputUnits: Literal["m", "ft", "mm", "in"]
    maxChargeUsd: str

class VastuPlanExportIfcRequest(_VastuPlanExportIfcRequestOptional):
    plan: Dict[str, VastuJsonValue]

class VastuPlanConvertUnitsRequest(TypedDict):
    plan: Dict[str, VastuJsonValue]
    inputUnits: Literal["m", "ft", "mm", "in"]
    outputUnits: Literal["m", "ft", "mm", "in"]

class VastuPlanExportIfcResponse(TypedDict):
    success: Literal[True]
    data: VastuPlanExportIfcData
    billing: VastuBilling

class VastuPlanConvertUnitsResponse(TypedDict):
    success: Literal[True]
    data: VastuPlanConvertUnitsData
    billing: VastuBilling

class _VastuPlanExportDxfRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    holes: List[List[List[float]]]
    multipolygons: List[Dict[str, VastuJsonValue]]
    units: Literal["m", "ft", "mm", "in"]
    inputUnits: Literal["m", "ft", "mm", "in"]
    outputUnits: Literal["m", "ft", "mm", "in"]
    maxChargeUsd: str
    analysis: Dict[str, VastuJsonValue]
    zones: Literal[8, 16, 32]
    unitsCode: int
    trueNorthDeg: float

class VastuPlanExportDxfRequest(_VastuPlanExportDxfRequestOptional):
    plan: Dict[str, VastuJsonValue]

class VastuPlanExportDxfResponse(TypedDict):
    success: Literal[True]
    data: VastuPlanExportDxfData
    billing: VastuBilling
    meta: VastuMeta

class _VastuPlanImportIfcRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    holes: List[List[List[float]]]
    multipolygons: List[Dict[str, VastuJsonValue]]
    units: Literal["m", "ft", "mm", "in"]
    inputUnits: Literal["m", "ft", "mm", "in"]
    maxChargeUsd: str
    trueNorthDeg: float

class VastuPlanImportIfcRequest(_VastuPlanImportIfcRequestOptional):
    ifc: str

class VastuPlanImportIfcResponse(TypedDict):
    success: Literal[True]
    data: VastuPlanImportIfcData
    billing: VastuBilling
    meta: VastuMeta

class _VastuPlanInstantReportRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    storey: Union[str, int]

class VastuPlanInstantReportRequest(_VastuPlanInstantReportRequestOptional):
    format: Literal["image", "pdf", "dxf", "ifc"]
    plan: Union[VastuPlanImportImageRequest, VastuPlanImportPdfRequest, VastuPlanImportDxfRequest, VastuPlanImportIfcRequest]
    report: Dict[str, VastuJsonValue]

class VastuPlanInstantReportResponse(TypedDict):
    success: Literal[True]
    data: VastuPlanInstantReportData
    billing: VastuBilling
    meta: VastuMeta
