"""Vastu: response data, generated from the public OpenAPI document. Do not edit by hand."""

from __future__ import annotations

from typing import Dict, List, Literal, Optional, TypedDict

from .shared import VastuArScanDimensions, VastuArTrueNorthResultInput, VastuJsonValue

# BEGIN GENERATED VASTU RESPONSE DATA
class _VastuArAnchorRecommendationsDataAnchorsItemOptional(TypedDict, total=False):
    deityClassification: Literal["classical", "convention"]
    deitySource: str

class VastuArAnchorRecommendationsDataAnchorsItem(_VastuArAnchorRecommendationsDataAnchorsItemOptional):
    id: str
    zone: Literal["NW", "N", "NE", "W", "CENTER", "E", "SW", "S", "SE"]
    deity: str
    planPosition: List[float]
    worldPosition: List[float]
    normal: List[float]
    insidePlot: Literal[True]

class VastuArAttestationChallengeDataDeviceAttestation(TypedDict):
    status: Literal["challenge_issued", "not_configured"]
    platform: Literal["ios", "android"]

class _VastuArCaptureMergeDataPairResidualsItemOptional(TypedDict, total=False):
    controlCount: int

class VastuArCaptureMergeDataPairResidualsItem(_VastuArCaptureMergeDataPairResidualsItemOptional):
    rmsResidualM: float
    maxResidualM: float
    fromCaptureId: str
    toCaptureId: str

class VastuArCaptureMergeDataPricing(TypedDict):
    computedPriceUsd: str
    settledChargeUsd: str
    settlement: str

class _VastuArDeityIconsDataIconsItemOptional(TypedDict, total=False):
    deityClassification: Literal["classical", "convention"]
    deitySource: str

class VastuArDeityIconsDataIconsItem(_VastuArDeityIconsDataIconsItemOptional):
    zone: Literal["NW", "N", "NE", "W", "CENTER", "E", "SW", "S", "SE"]
    deity: str
    kind: Literal["typographic-nameplate"]
    png: VastuJsonValue
    svg: VastuJsonValue
    width: int
    height: int

class _VastuArHeatmapRasterDataZonesItemOptional(TypedDict, total=False):
    deityClassification: Literal["classical", "convention"]
    deitySource: str

class VastuArHeatmapRasterDataZonesItem(_VastuArHeatmapRasterDataZonesItemOptional):
    zone: Literal["NW", "N", "NE", "W", "CENTER", "E", "SW", "S", "SE"]
    deity: str
    disturbed: bool
    observed: bool
    roomCount: int

class VastuArHeatmapRasterDataCompleteness(TypedDict):
    status: Literal["partial", "computed_from_supplied_input"]
    computedComponents: List[str]
    missingInputs: List[str]
    projectedCellCount: int
    physicalCoverageVerified: Literal[False]
    note: str

class VastuArHeatmapRasterDataLegendDisturbed(TypedDict):
    color: str
    meaning: str

class VastuArHeatmapRasterDataLegendNeutral(TypedDict):
    color: str
    meaning: str

class VastuArHeatmapRasterDataLegend(TypedDict):
    disturbed: VastuArHeatmapRasterDataLegendDisturbed
    neutral: VastuArHeatmapRasterDataLegendNeutral
    observed: str

class _VastuArRoomCaptureDataCaptureOutlineGeometryOptional(TypedDict, total=False):
    polygon: VastuJsonValue
    holes: List[VastuJsonValue]
    multipolygons: List[VastuJsonValue]

class VastuArRoomCaptureDataCaptureOutlineGeometry(_VastuArRoomCaptureDataCaptureOutlineGeometryOptional):
    pass

class _VastuArRoomCaptureDataCaptureOutlineOptional(TypedDict, total=False):
    geometry: VastuArRoomCaptureDataCaptureOutlineGeometry

class VastuArRoomCaptureDataCaptureOutline(_VastuArRoomCaptureDataCaptureOutlineOptional):
    polygon: List[List[float]]
    source: Literal["traced"]
    width: float
    length: float
    areaM2: float

class _VastuArRoomCaptureDataCaptureOptional(TypedDict, total=False):
    misfitM: float
    units: Literal["m"]
    inputUnits: Literal["m", "ft", "mm", "in", "metres"]

class VastuArRoomCaptureDataCapture(_VastuArRoomCaptureDataCaptureOptional):
    captureId: str
    capturedAtEpoch: int
    device: Dict[str, VastuJsonValue]
    north: Dict[str, VastuJsonValue]
    floorIndex: int
    outline: VastuArRoomCaptureDataCaptureOutline
    originShiftM: List[float]
    roomCount: int
    openingCount: int

class _VastuArRoomCaptureDataRoomsItemGeometryOptional(TypedDict, total=False):
    polygon: VastuJsonValue
    holes: List[VastuJsonValue]
    multipolygons: List[VastuJsonValue]

class VastuArRoomCaptureDataRoomsItemGeometry(_VastuArRoomCaptureDataRoomsItemGeometryOptional):
    pass

class _VastuArRoomCaptureDataRoomsItemOptional(TypedDict, total=False):
    geometry: VastuArRoomCaptureDataRoomsItemGeometry

class VastuArRoomCaptureDataRoomsItem(_VastuArRoomCaptureDataRoomsItemOptional):
    id: str
    label: Optional[str]
    roomType: Optional[str]
    zone: Literal["NW", "N", "NE", "W", "CENTER", "E", "SW", "S", "SE"]
    zoneBasis: str
    areaM2: float
    centroid: List[float]
    heightM: Optional[float]
    openingCount: int
    polygon: List[List[float]]

class VastuArRoomCaptureDataDerivedRequests(TypedDict):
    planAnalyze: VastuJsonValue
    auditFloorPlanDetailed: VastuJsonValue
    scanQuality: VastuJsonValue
    anchorRecommendations: Optional[VastuJsonValue]

class VastuArRoomCaptureDataCompleteness(TypedDict):
    acceptForAudit: bool
    labelledRooms: int
    unlabelledRooms: List[str]
    missing: List[str]
    warnings: List[str]

class VastuArRoomCaptureDataAuditStatus(TypedDict):
    status: Literal["accepted", "provisional"]
    reasons: List[str]

class VastuArScanQualityDataRoomCoverage(TypedDict):
    expectedRoomCount: Optional[int]
    percent: Optional[float]
    status: Literal["complete", "partial", "invalid", "unknown"]
    scope: Literal["caller-declared-room-set"]

class VastuArScanQualityDataReceipt(TypedDict):
    format: Literal["JWS"]
    token: str
    verifyUrl: str
    keyUrl: str

class VastuArTrueNorthDataHeadingQuality(TypedDict):
    accuracyDeg: Optional[float]
    sampleAgeMs: Optional[float]
    maxAccuracyDeg: float
    maxSampleAgeMs: Literal[4000]
    reliable: bool
    basis: str

class VastuArYantraMeshesDataGeometry(TypedDict):
    vertices: int
    triangles: int
    upAxis: str
    northAxis: str
    eastAxis: str
    units: Literal["metres"]

class VastuArZoneTexturesDataCellsItem(TypedDict):
    contentInsetPixels: int
    devata: str
    gltfUvBoundsTopLeft: List[float]
    maskBit: int
    pixelBoundsExclusive: List[int]
    usdUvBoundsBottomLeft: List[float]
    zone: Literal["NW", "N", "NE", "W", "CENTER", "E", "SW", "S", "SE"]

class _VastuArchiveDeleteDataErasureReceiptRemovedItemOptional(TypedDict, total=False):
    recordId: str
    artifactId: str
    artifactHash: str
    versionHash: str
    deleteMarker: bool
    versionCount: int
    deleteMarkerCount: int
    versionsSha256: str

class VastuArchiveDeleteDataErasureReceiptRemovedItem(_VastuArchiveDeleteDataErasureReceiptRemovedItemOptional):
    kind: str

class VastuArchiveDeleteDataErasureReceiptRetainedItem(TypedDict):
    kind: str
    purpose: str

class _VastuArchiveDeleteDataErasureReceiptOptional(TypedDict, total=False):
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]
    revisionId: str
    receiptId: str

class VastuArchiveDeleteDataErasureReceipt(_VastuArchiveDeleteDataErasureReceiptOptional):
    schemaVersion: Literal[1]
    propertyId: str
    status: Literal["completed"]
    scope: Literal["active-property-storage"]
    completedAt: str
    removed: List[VastuArchiveDeleteDataErasureReceiptRemovedItem]
    retained: List[VastuArchiveDeleteDataErasureReceiptRetainedItem]
    backupRetentionDays: int
    backupPolicy: str
    hashAlgorithm: Literal["SHA-256"]
    receiptHash: str
    deletedByAccountHash: str
    deletedAtEpoch: int

class VastuArchiveSummaryDataArchiveTier(TypedDict):
    months: int
    storedBytes: int
    priceCents: int
    setAtEpoch: int
    retainUntilEpoch: int

class VastuArchiveTierDataIds(TypedDict):
    project: str
    building: str
    unit: str
    floor: str
    revision: str

class VastuArchiveTierDataArchiveTier(TypedDict):
    months: int
    storedBytes: int
    priceCents: int
    setAtEpoch: int
    retainUntilEpoch: int

class _VastuAssessmentBatchDataResultsItemResponseDataBadgeEligibilityOptional(TypedDict, total=False):
    confidence: float
    fullBadgeThreshold: float
    minimumConfidence: float

class VastuAssessmentBatchDataResultsItemResponseDataBadgeEligibility(_VastuAssessmentBatchDataResultsItemResponseDataBadgeEligibilityOptional):
    inputSource: Literal["seller-supplied", "plan-derived", "measured"]
    badge: Optional[Literal["plan-derived", "measured"]]
    eligible: bool
    variant: Optional[Literal["standard", "low_confidence"]]
    reason: str

class _VastuAssessmentBatchDataResultsItemResponseDataSourcesItemOptional(TypedDict, total=False):
    tradition: str

class VastuAssessmentBatchDataResultsItemResponseDataSourcesItem(_VastuAssessmentBatchDataResultsItemResponseDataSourcesItemOptional):
    source: str
    scope: str
    verified: bool
    classification: Literal["classical", "convention", "computed"]

class _VastuAssessmentBatchDataResultsItemResponseDataOptional(TypedDict, total=False):
    score: float
    findings: List[Dict[str, VastuJsonValue]]
    maxScore: float
    grade: Optional[str]
    gradeLabel: Optional[str]
    scoreBreakdown: Optional[Dict[str, VastuJsonValue]]
    entrance: Optional[Dict[str, VastuJsonValue]]
    scanQuality: Optional[Dict[str, VastuJsonValue]]
    zoneReference: Optional[Dict[str, VastuJsonValue]]
    sources: List[VastuAssessmentBatchDataResultsItemResponseDataSourcesItem]
    verified: bool
    tradition: str
    reason: str
    requiredConfidence: float
    missingData: List[str]
    reScanSuggestions: List[str]
    charged: bool
    listingId: VastuJsonValue
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    remedySteps: List[VastuRemedySteps]

class VastuAssessmentBatchDataResultsItemResponseData(_VastuAssessmentBatchDataResultsItemResponseDataOptional):
    system: Literal["vastu"]
    method: Literal["listing-assessment"]
    status: Literal["assessed", "insufficient_data"]
    confidence: float
    badgeEligibility: VastuAssessmentBatchDataResultsItemResponseDataBadgeEligibility
    confidenceBasis: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]

class VastuAssessmentBatchDataResultsItemResponseBilling(TypedDict):
    charged: float
    currency: str
    balanceBefore: float
    balanceAfter: float
    endpoint: str
    category: str

class _VastuAssessmentBatchDataResultsItemResponseMetaOptional(TypedDict, total=False):
    source: str
    dataSource: Literal["vedika-ephemeris"]

class VastuAssessmentBatchDataResultsItemResponseMeta(_VastuAssessmentBatchDataResultsItemResponseMetaOptional):
    engine: Literal["vedika-intelligence"]
    version: str

class _VastuAssessmentBatchDataResultsItemResponseOptional(TypedDict, total=False):
    data: VastuAssessmentBatchDataResultsItemResponseData
    error: str
    code: str
    billing: VastuAssessmentBatchDataResultsItemResponseBilling
    meta: VastuAssessmentBatchDataResultsItemResponseMeta

class VastuAssessmentBatchDataResultsItemResponse(_VastuAssessmentBatchDataResultsItemResponseOptional):
    success: bool

class VastuAssessmentBatchDataResultsItem(TypedDict):
    id: str
    status: int
    response: VastuAssessmentBatchDataResultsItemResponse

class VastuAssessmentBatchDataSummary(TypedDict):
    total: int
    succeeded: int
    failed: int

class _VastuAssessmentBadgeEligibilityOptional(TypedDict, total=False):
    confidence: float
    fullBadgeThreshold: float
    minimumConfidence: float

class VastuAssessmentBadgeEligibility(_VastuAssessmentBadgeEligibilityOptional):
    inputSource: Literal["seller-supplied", "plan-derived", "measured"]
    badge: Optional[Literal["plan-derived", "measured"]]
    eligible: bool
    variant: Optional[Literal["standard", "low_confidence"]]
    reason: str

class _VastuAssessmentDataFindingsItemOptional(TypedDict, total=False):
    code: str
    room: Optional[str]
    zone: Optional[str]
    severity: Optional[str]
    detail: Optional[str]
    recommendedZone: Optional[str]
    remedy: Optional[str]
    remedyType: Optional[str]
    remedyClassification: Optional[str]
    remedySource: Optional[str]
    zoneReference: Optional[Dict[str, VastuJsonValue]]
    pada: Optional[Dict[str, VastuJsonValue]]
    missingData: List[VastuJsonValue]
    reScanSuggestions: List[VastuJsonValue]
    classification: str
    verified: bool
    computed: bool
    source: str

class VastuAssessmentDataFindingsItem(_VastuAssessmentDataFindingsItemOptional):
    pass

class _VastuAssessmentDataSourcesItemOptional(TypedDict, total=False):
    tradition: str

class VastuAssessmentDataSourcesItem(_VastuAssessmentDataSourcesItemOptional):
    source: str
    scope: str
    verified: bool
    classification: Literal["classical", "convention", "computed"]

class VastuAssessmentDataNotAssessedItem(TypedDict):
    room: str
    zone: str
    reason: Literal["no placement rule for this space type"]
    graded: Literal[False]

class VastuAssessmentDataReceipt(TypedDict):
    format: Literal["JWS"]
    token: str
    verifyUrl: str
    keyUrl: str

class _VastuBrahmasthanProjectionDataGridFrameOptional(TypedDict, total=False):
    orientation: Literal["north-aligned", "plot-aligned"]
    fittedTo: Literal["plot-bounding-box"]
    rotationDeg: float
    gridBoxArea: float
    plotAreaShareOfGridBox: Optional[float]
    note: str

class VastuBrahmasthanProjectionDataGridFrame(_VastuBrahmasthanProjectionDataGridFrameOptional):
    pass

class _VastuCatalogReferenceDataDefectsItemOptional(TypedDict, total=False):
    labelKey: str
    labelParams: Dict[str, VastuJsonValue]
    code: str
    label: str
    severity: str
    source: str
    classification: str
    verified: bool

class VastuCatalogReferenceDataDefectsItem(_VastuCatalogReferenceDataDefectsItemOptional):
    pass

class _VastuCatalogReferenceDataRemediesItemOptional(TypedDict, total=False):
    remedyKey: str
    remedyParams: Dict[str, VastuJsonValue]
    defectCode: str
    remedy: str
    classification: str
    source: str

class VastuCatalogReferenceDataRemediesItem(_VastuCatalogReferenceDataRemediesItemOptional):
    pass

class _VastuCatalogReferenceDataZoneRemediesItemOptional(TypedDict, total=False):
    zone: str
    remedy: str
    remedyKey: str
    remedyParams: Dict[str, VastuJsonValue]
    classification: str
    source: str

class VastuCatalogReferenceDataZoneRemediesItem(_VastuCatalogReferenceDataZoneRemediesItemOptional):
    pass

class _VastuChatUploadDataBillingOptional(TypedDict, total=False):
    charged: float
    currency: Literal["USD"]
    balanceBefore: Optional[float]
    balanceAfter: Optional[float]
    endpoint: str
    category: str
    chargedMillicents: int
    chargedCents: int
    balanceAfterCents: Optional[int]

class VastuChatUploadDataBilling(_VastuChatUploadDataBillingOptional):
    pass

class VastuCompareVersionsDataChangesItem(TypedDict):
    ruleId: str
    before: VastuJsonValue
    after: VastuJsonValue
    reason: str
    fromReason: Optional[Dict[str, VastuJsonValue]]
    toReason: Optional[Dict[str, VastuJsonValue]]

class _VastuComplianceIndexDataDrivingDefectsItemOptional(TypedDict, total=False):
    room: str
    zone: str
    severity: str
    weight: int
    pointsLost: float
    issue: str
    recommendedZone: Optional[str]
    remedy: Optional[str]
    remedyType: Optional[str]
    remedyClassification: Optional[str]
    remedySource: Optional[str]
    source: str
    verified: bool
    computed: bool
    classification: str
    ruleProvenance: Dict[str, VastuJsonValue]
    tradition: str

class VastuComplianceIndexDataDrivingDefectsItem(_VastuComplianceIndexDataDrivingDefectsItemOptional):
    pass

class VastuComplianceIndexDataScoring(TypedDict):
    version: str
    unit: str
    formula: str
    basis: str
    comparisonBasis: str
    classification: str
    inputPlacementCount: int
    uniquePlacementCount: int
    duplicatePlacementCount: int
    verified: Literal[False]

class VastuComplianceIndexDataNotAssessedItem(TypedDict):
    room: str
    zone: str
    reason: Literal["no placement rule for this space type"]
    graded: Literal[False]

class VastuComplianceIndexDataReceipt(TypedDict):
    format: Literal["JWS"]
    token: str
    verifyUrl: str
    keyUrl: str

class VastuDetailedFloorPlanAuditDataDefectsItemIssueParams(TypedDict):
    roomType: str
    zone: str
    severity: str

class _VastuDetailedFloorPlanAuditDataDefectsItemOptional(TypedDict, total=False):
    issueKey: str
    issueParams: VastuDetailedFloorPlanAuditDataDefectsItemIssueParams
    remedyKey: Optional[str]
    remedyParams: Dict[str, VastuJsonValue]
    room: str
    zone: str
    issue: str
    remedy: str
    severity: str
    classification: str
    recommendedZone: Optional[str]
    source: Optional[str]
    code: Optional[str]
    remedyClassification: Optional[str]
    remedySource: Optional[str]

class VastuDetailedFloorPlanAuditDataDefectsItem(_VastuDetailedFloorPlanAuditDataDefectsItemOptional):
    pass

class _VastuDetailedFloorPlanAuditDataDevataHeatmapItemOptional(TypedDict, total=False):
    zone: str
    deity: str
    deityClassification: str
    deitySource: str
    devatas: List[Dict[str, VastuJsonValue]]
    disturbed: bool

class VastuDetailedFloorPlanAuditDataDevataHeatmapItem(_VastuDetailedFloorPlanAuditDataDevataHeatmapItemOptional):
    pass

class _VastuDetailedFloorPlanAuditDataRemediationOrderItemOptional(TypedDict, total=False):
    actionKey: Optional[str]
    actionParams: Dict[str, VastuJsonValue]
    room: str
    zone: str
    action: str
    severity: str
    source: Optional[str]
    code: Optional[str]
    step: int
    classification: str
    remedyClassification: Optional[str]
    remedySource: Optional[str]

class VastuDetailedFloorPlanAuditDataRemediationOrderItem(_VastuDetailedFloorPlanAuditDataRemediationOrderItemOptional):
    pass

class VastuDetailedFloorPlanAuditDataScoring(TypedDict):
    version: str
    unit: str
    formula: str
    basis: str
    comparisonBasis: str
    classification: str
    inputPlacementCount: int
    uniquePlacementCount: int
    duplicatePlacementCount: int
    verified: Literal[False]

class VastuDetailedFloorPlanAuditDataCompleteness(TypedDict):
    status: Literal["partial", "computed_from_supplied_input"]
    computedComponents: List[str]
    missingInputs: List[str]
    projectedCellCount: int
    physicalCoverageVerified: Literal[False]
    note: str

class VastuDetailedFloorPlanAuditDataNotAssessedItem(TypedDict):
    room: str
    zone: str
    reason: Literal["no placement rule for this space type"]
    graded: Literal[False]

class VastuDetailedFloorPlanAuditDataGradedAsItem(TypedDict):
    roomType: str
    zone: str
    gradedAs: Literal["guest", "study", "bedroom"]
    basis: Literal["modern Vastu consultancy practice proxy"]

class VastuDetailedFloorPlanAuditDataReceipt(TypedDict):
    format: Literal["JWS"]
    token: str
    verifyUrl: str
    keyUrl: str

class _VastuDirectionsReferenceDataDirectionsItemOptional(TypedDict, total=False):
    code: str
    sanskrit: str
    deity: str
    deityClassification: str
    deitySource: str
    element: str
    bearingStart: float
    bearingEnd: float
    verified: bool
    tradition: str
    source: str

class VastuDirectionsReferenceDataDirectionsItem(_VastuDirectionsReferenceDataDirectionsItemOptional):
    pass

class _VastuEntrancePadaDataPadaOptional(TypedDict, total=False):
    tradition: str
    deityRosterName: Optional[str]
    deityNameClassification: Literal["classical", "convention"]
    deityNameSource: str
    deityPlacementClassification: Literal["classical", "convention"]
    deityPlacementSource: str

class VastuEntrancePadaDataPada(_VastuEntrancePadaDataPadaOptional):
    index: int
    deity: str
    quadrant: str
    subIndex: int
    bearingStart: float
    bearingEnd: float
    auspiciousness: str
    source: str

class VastuFloorPlanAuditDataDefectsItemIssueParams(TypedDict):
    roomType: str
    zone: str
    severity: str

class _VastuFloorPlanAuditDataDefectsItemOptional(TypedDict, total=False):
    issueKey: str
    issueParams: VastuFloorPlanAuditDataDefectsItemIssueParams
    remedyKey: Optional[str]
    remedyParams: Dict[str, VastuJsonValue]
    room: str
    zone: str
    issue: str
    remedy: str
    severity: str
    classification: str
    recommendedZone: Optional[str]
    source: Optional[str]
    code: Optional[str]
    remedyClassification: Optional[str]
    remedySource: Optional[str]

class VastuFloorPlanAuditDataDefectsItem(_VastuFloorPlanAuditDataDefectsItemOptional):
    pass

class VastuFloorPlanAuditDataScoring(TypedDict):
    version: str
    unit: str
    formula: str
    basis: str
    comparisonBasis: str
    classification: str
    inputPlacementCount: int
    uniquePlacementCount: int
    duplicatePlacementCount: int
    verified: Literal[False]

class VastuFloorPlanAuditDataTextParse(TypedDict):
    version: str
    transliterations: str
    grammar: str
    coverage: str
    supportedLanguages: List[str]
    roomVocabulary: List[str]
    directionVocabulary: List[str]
    unparsedClauses: List[str]
    parsedClauseCount: int

class VastuFloorPlanAuditDataNotAssessedItem(TypedDict):
    room: str
    zone: str
    reason: Literal["no placement rule for this space type"]
    graded: Literal[False]

class VastuFloorPlanAuditDataGradedAsItem(TypedDict):
    roomType: str
    zone: str
    gradedAs: Literal["guest", "study", "bedroom"]
    basis: Literal["modern Vastu consultancy practice proxy"]

class VastuFloorPlanAuditDataReceipt(TypedDict):
    format: Literal["JWS"]
    token: str
    verifyUrl: str
    keyUrl: str

class _VastuFusionChartDataCautionDirectionsItemOptional(TypedDict, total=False):
    deity: str
    element: str
    ruledBy: str
    strengthPct: float
    avoidUse: List[str]

class VastuFusionChartDataCautionDirectionsItem(_VastuFusionChartDataCautionDirectionsItemOptional):
    direction: str
    rationale: str

class VastuJobStatusDataCounts(TypedDict):
    succeeded: int
    failed: int
    pending: int
    cancelled: int

class VastuJobStatusDataBilling(TypedDict):
    currency: Literal["USD"]
    pricePerItem: float
    maxCharge: float
    charged: float
    basis: str

class _VastuMandalaProjectionDataGridFrameOptional(TypedDict, total=False):
    orientation: Literal["north-aligned", "plot-aligned"]
    fittedTo: Literal["plot-bounding-box"]
    rotationDeg: float
    gridBoxArea: float
    plotAreaShareOfGridBox: Optional[float]
    note: str

class VastuMandalaProjectionDataGridFrame(_VastuMandalaProjectionDataGridFrameOptional):
    pass

class _VastuMandalaReferenceDataZonesItemOptional(TypedDict, total=False):
    remedyKey: str
    remedyParams: Dict[str, VastuJsonValue]
    zone: str
    deity: str
    element: str
    remedy: str
    source: str
    sourceClassification: str
    remedyClassification: str
    remedySource: str
    prescribed: List[str]
    forbidden: List[str]
    verseBackedRooms: List[str]
    verseBackedRoomsSource: str
    deityClassification: str
    deitySource: str
    elementClassification: str
    elementSource: str

class VastuMandalaReferenceDataZonesItem(_VastuMandalaReferenceDataZonesItemOptional):
    pass

class _VastuMandalaReferenceDataCellsItemOptional(TypedDict, total=False):
    id: str
    padaNumber: int
    row: int
    col: int
    zone: str
    isBrahmasthan: bool
    devata: Optional[str]
    devatas: List[str]
    source: str
    devataVerified: bool
    devataNameVerified: bool
    placementClassification: str
    placementSource: str
    polygon: List[List[float]]
    centroid: List[float]
    area: float
    insidePlot: bool

class VastuMandalaReferenceDataCellsItem(_VastuMandalaReferenceDataCellsItemOptional):
    pass

class _VastuMeasurementUncertaintyResultsItemOptional(TypedDict, total=False):
    id: VastuJsonValue
    headingErrorDeg: float
    positionErrorM: float
    method: str

class VastuMeasurementUncertaintyResultsItem(_VastuMeasurementUncertaintyResultsItemOptional):
    pointResult: Dict[str, VastuJsonValue]
    possibleZones: List[str]
    possiblePadas: List[Dict[str, VastuJsonValue]]
    stable: bool
    bearingMarginDeg: Optional[float]

class VastuMeasurementUncertaintyBounds(TypedDict):
    headingErrorDeg: float
    positionErrorM: float

class _VastuOverallScoreDataPlacementsItemOptional(TypedDict, total=False):
    room: str
    zone: str
    severity: str
    weight: int
    merit: float
    demerit: float
    compliant: bool
    recommendedZone: Optional[str]
    issue: str
    remedy: Optional[str]
    remedyType: Optional[str]
    remedyClassification: Optional[str]
    remedySource: Optional[str]
    source: str
    verified: bool
    computed: bool
    classification: str
    ruleProvenance: Dict[str, VastuJsonValue]
    tradition: str

class VastuOverallScoreDataPlacementsItem(_VastuOverallScoreDataPlacementsItemOptional):
    pass

class VastuOverallScoreDataScoring(TypedDict):
    version: str
    unit: str
    formula: str
    basis: str
    comparisonBasis: str
    classification: str
    inputPlacementCount: int
    uniquePlacementCount: int
    duplicatePlacementCount: int
    verified: Literal[False]

class VastuOverallScoreDataNotAssessedItem(TypedDict):
    room: str
    zone: str
    reason: Literal["no placement rule for this space type"]
    graded: Literal[False]

class VastuOverallScoreDataReceipt(TypedDict):
    format: Literal["JWS"]
    token: str
    verifyUrl: str
    keyUrl: str

class _VastuPlanAuditDataRoomByRoomItemMappedItemsItemOptional(TypedDict, total=False):
    link: Optional[str]
    referralRef: Optional[str]

class VastuPlanAuditDataRoomByRoomItemMappedItemsItem(_VastuPlanAuditDataRoomByRoomItemMappedItemsItemOptional):
    remedyKey: str
    itemId: str
    kind: Literal["sku", "service"]
    label: str
    availability: Literal["in_stock", "out_of_stock", "on_request", "unavailable"]

class _VastuPlanAuditDataRoomByRoomItemOptional(TypedDict, total=False):
    room: str
    zone: str
    zoneSource: str
    ideal: Optional[str]
    verdict: str
    severity: str
    defect: Optional[str]
    remedy: Optional[str]
    remedyClassification: Optional[str]
    remedySource: Optional[str]
    source: str
    verified: bool
    computed: bool
    classification: str
    ruleProvenance: Dict[str, VastuJsonValue]
    tradition: str
    statedZone: str
    zoneConflict: Literal[True]
    mappedItems: List[VastuPlanAuditDataRoomByRoomItemMappedItemsItem]
    classifiedAs: str

class VastuPlanAuditDataRoomByRoomItem(_VastuPlanAuditDataRoomByRoomItemOptional):
    pass

class _VastuPlanAuditDataDefectsItemMappedItemsItemOptional(TypedDict, total=False):
    link: Optional[str]
    referralRef: Optional[str]

class VastuPlanAuditDataDefectsItemMappedItemsItem(_VastuPlanAuditDataDefectsItemMappedItemsItemOptional):
    remedyKey: str
    itemId: str
    kind: Literal["sku", "service"]
    label: str
    availability: Literal["in_stock", "out_of_stock", "on_request", "unavailable"]

class _VastuPlanAuditDataDefectsItemOptional(TypedDict, total=False):
    room: str
    zone: str
    severity: str
    issue: str
    remedy: str
    source: str
    verified: bool
    tradition: str
    remedyType: str
    remedyClassification: Optional[str]
    remedySource: Optional[str]
    mappedItems: List[VastuPlanAuditDataDefectsItemMappedItemsItem]

class VastuPlanAuditDataDefectsItem(_VastuPlanAuditDataDefectsItemOptional):
    pass

class _VastuPlanAuditDataRemediesItemMappedItemsItemOptional(TypedDict, total=False):
    link: Optional[str]
    referralRef: Optional[str]

class VastuPlanAuditDataRemediesItemMappedItemsItem(_VastuPlanAuditDataRemediesItemMappedItemsItemOptional):
    remedyKey: str
    itemId: str
    kind: Literal["sku", "service"]
    label: str
    availability: Literal["in_stock", "out_of_stock", "on_request", "unavailable"]

class _VastuPlanAuditDataRemediesItemOptional(TypedDict, total=False):
    priority: int
    room: str
    zone: str
    severity: str
    action: str
    source: str
    verified: bool
    tradition: str
    remedyType: str
    remedyClassification: Optional[str]
    remedySource: Optional[str]
    remedyKey: Optional[str]
    remedyParams: Dict[str, VastuJsonValue]
    mappedItems: List[VastuPlanAuditDataRemediesItemMappedItemsItem]

class VastuPlanAuditDataRemediesItem(_VastuPlanAuditDataRemediesItemOptional):
    pass

class _VastuPlanAuditDataTracedGeometryRegionGeometryOptional(TypedDict, total=False):
    polygon: VastuJsonValue
    holes: List[VastuJsonValue]
    multipolygons: List[VastuJsonValue]

class VastuPlanAuditDataTracedGeometryRegionGeometry(_VastuPlanAuditDataTracedGeometryRegionGeometryOptional):
    pass

class _VastuPlanAuditDataTracedGeometryRegionBrahmasthanOptional(TypedDict, total=False):
    pole: List[float]
    poleInside: bool
    basis: str
    netArea: float

class VastuPlanAuditDataTracedGeometryRegionBrahmasthan(_VastuPlanAuditDataTracedGeometryRegionBrahmasthanOptional):
    pass

class _VastuPlanAuditDataTracedGeometryRegionGridZonesItemOptional(TypedDict, total=False):
    zone: str
    area: float

class VastuPlanAuditDataTracedGeometryRegionGridZonesItem(_VastuPlanAuditDataTracedGeometryRegionGridZonesItemOptional):
    pass

class _VastuPlanAuditDataTracedGeometryRegionSectorsItemOptional(TypedDict, total=False):
    zone: str
    area: float

class VastuPlanAuditDataTracedGeometryRegionSectorsItem(_VastuPlanAuditDataTracedGeometryRegionSectorsItemOptional):
    pass

class _VastuPlanAuditDataTracedGeometryRegionOptional(TypedDict, total=False):
    geometry: VastuPlanAuditDataTracedGeometryRegionGeometry
    area: float
    centroid: List[float]
    centroidInside: bool
    brahmasthan: VastuPlanAuditDataTracedGeometryRegionBrahmasthan
    gridZones: List[VastuPlanAuditDataTracedGeometryRegionGridZonesItem]
    sectors: List[VastuPlanAuditDataTracedGeometryRegionSectorsItem]

class VastuPlanAuditDataTracedGeometryRegion(_VastuPlanAuditDataTracedGeometryRegionOptional):
    pass

class _VastuPlanAuditDataTracedGeometryOptional(TypedDict, total=False):
    region: VastuPlanAuditDataTracedGeometryRegion

class VastuPlanAuditDataTracedGeometry(_VastuPlanAuditDataTracedGeometryOptional):
    pass

class _VastuPlanAuditDataArtifactOptional(TypedDict, total=False):
    encoding: Literal["base64"]

class VastuPlanAuditDataArtifact(_VastuPlanAuditDataArtifactOptional):
    contentType: Literal["text/html; charset=utf-8", "application/pdf"]
    filename: Literal["vastu-report.html", "vastu-report.pdf"]
    content: str

class VastuPlanAuditDataNotAssessedItem(TypedDict):
    room: str
    zone: str
    reason: Literal["no placement rule for this space type"]
    graded: Literal[False]

class VastuPlanAuditDataReceipt(TypedDict):
    format: Literal["JWS"]
    token: str
    verifyUrl: str
    keyUrl: str

class VastuPlanExportIfcDataStoreysItem(TypedDict):
    level: int
    name: str
    elevationM: float
    roomCount: int

class _VastuPlanGenerateDataFloorsItemOptional(TypedDict, total=False):
    note: str
    compliance: Dict[str, VastuJsonValue]
    placedArea: float
    utilisationPct: Optional[float]
    svg: str

class VastuPlanGenerateDataFloorsItem(_VastuPlanGenerateDataFloorsItemOptional):
    level: int
    label: str
    rooms: List[str]
    roomCount: int
    openTerrace: bool

class _VastuPlanGenerateDataWarningsItemOptional(TypedDict, total=False):
    floor: int
    label: str

class VastuPlanGenerateDataWarningsItem(_VastuPlanGenerateDataWarningsItemOptional):
    code: Literal["storey-open-terrace", "storey-bedroom-without-toilet", "storeys-not-connected"]
    field: str
    message: str

class _VastuPlanGenerateDataPlotRegionGeometryOptional(TypedDict, total=False):
    polygon: VastuJsonValue
    holes: List[VastuJsonValue]
    multipolygons: List[VastuJsonValue]

class VastuPlanGenerateDataPlotRegionGeometry(_VastuPlanGenerateDataPlotRegionGeometryOptional):
    pass

class _VastuPlanGenerateDataPlotRegionBrahmasthanOptional(TypedDict, total=False):
    pole: List[float]
    poleInside: bool
    basis: str
    netArea: float

class VastuPlanGenerateDataPlotRegionBrahmasthan(_VastuPlanGenerateDataPlotRegionBrahmasthanOptional):
    pass

class _VastuPlanGenerateDataPlotRegionGridZonesItemOptional(TypedDict, total=False):
    zone: str
    area: float

class VastuPlanGenerateDataPlotRegionGridZonesItem(_VastuPlanGenerateDataPlotRegionGridZonesItemOptional):
    pass

class _VastuPlanGenerateDataPlotRegionSectorsItemOptional(TypedDict, total=False):
    zone: str
    area: float

class VastuPlanGenerateDataPlotRegionSectorsItem(_VastuPlanGenerateDataPlotRegionSectorsItemOptional):
    pass

class _VastuPlanGenerateDataPlotRegionOptional(TypedDict, total=False):
    geometry: VastuPlanGenerateDataPlotRegionGeometry
    area: float
    centroid: List[float]
    centroidInside: bool
    brahmasthan: VastuPlanGenerateDataPlotRegionBrahmasthan
    gridZones: List[VastuPlanGenerateDataPlotRegionGridZonesItem]
    sectors: List[VastuPlanGenerateDataPlotRegionSectorsItem]

class VastuPlanGenerateDataPlotRegion(_VastuPlanGenerateDataPlotRegionOptional):
    pass

class VastuPlanImportDataPlanPlot(TypedDict):
    polygon: List[List[float]]
    width: Optional[float]
    length: Optional[float]

class VastuPlanImportDataPlanRoomsItem(TypedDict):
    id: str
    name: str
    roomType: str
    label: str
    polygon: List[List[float]]

class VastuPlanImportDataPlanOpeningsItem(TypedDict):
    start: List[float]
    end: List[float]
    kind: Literal["door", "window", "opening"]

class VastuPlanImportDataPlanEntrance(TypedDict):
    start: List[float]
    end: List[float]
    kind: Literal["door", "window", "opening"]

class VastuPlanImportDataPlanImportReview(TypedDict):
    northKnown: bool
    scaleKnown: bool
    analysisReady: bool
    coordinateFrame: Literal["north-up", "drawing-up"]
    units: Literal["m", "drawing-units"]

class _VastuPlanImportDataPlanOptional(TypedDict, total=False):
    units: Literal["m", "drawing-units"]

class VastuPlanImportDataPlan(_VastuPlanImportDataPlanOptional):
    plot: VastuPlanImportDataPlanPlot
    rooms: List[VastuPlanImportDataPlanRoomsItem]
    openings: List[VastuPlanImportDataPlanOpeningsItem]
    entrance: Optional[VastuPlanImportDataPlanEntrance]
    importReview: VastuPlanImportDataPlanImportReview

class VastuPlanImportDataStoreysItemPlanPlot(TypedDict):
    polygon: List[List[float]]
    width: Optional[float]
    length: Optional[float]

class VastuPlanImportDataStoreysItemPlanRoomsItem(TypedDict):
    id: str
    name: str
    roomType: str
    label: str
    polygon: List[List[float]]

class VastuPlanImportDataStoreysItemPlanOpeningsItem(TypedDict):
    start: List[float]
    end: List[float]
    kind: Literal["door", "window", "opening"]

class VastuPlanImportDataStoreysItemPlanEntrance(TypedDict):
    start: List[float]
    end: List[float]
    kind: Literal["door", "window", "opening"]

class VastuPlanImportDataStoreysItemPlanImportReview(TypedDict):
    northKnown: bool
    scaleKnown: bool
    analysisReady: bool
    coordinateFrame: Literal["north-up", "drawing-up"]
    units: Literal["m", "drawing-units"]

class _VastuPlanImportDataStoreysItemPlanOptional(TypedDict, total=False):
    units: Literal["m", "drawing-units"]

class VastuPlanImportDataStoreysItemPlan(_VastuPlanImportDataStoreysItemPlanOptional):
    plot: VastuPlanImportDataStoreysItemPlanPlot
    rooms: List[VastuPlanImportDataStoreysItemPlanRoomsItem]
    openings: List[VastuPlanImportDataStoreysItemPlanOpeningsItem]
    entrance: Optional[VastuPlanImportDataStoreysItemPlanEntrance]
    importReview: VastuPlanImportDataStoreysItemPlanImportReview

class VastuPlanImportDataStoreysItemScale(TypedDict):
    metersPerUnit: Optional[float]
    source: str

class _VastuPlanImportDataStoreysItemNeedsReviewItemOptional(TypedDict, total=False):
    label: str

class VastuPlanImportDataStoreysItemNeedsReviewItem(_VastuPlanImportDataStoreysItemNeedsReviewItemOptional):
    field: str
    reason: str

class VastuPlanImportDataStoreysItem(TypedDict):
    index: int
    label: str
    roomCount: int
    plan: VastuPlanImportDataStoreysItemPlan
    scale: VastuPlanImportDataStoreysItemScale
    needsReview: List[VastuPlanImportDataStoreysItemNeedsReviewItem]
    analysisReady: bool

class VastuPlanImportDataNorth(TypedDict):
    bearingDeg: Optional[float]
    confidence: float
    source: str

class VastuPlanImportDataScale(TypedDict):
    metersPerUnit: Optional[float]
    source: str

class VastuPlanImportDataDimensionsItem(TypedDict):
    text: str
    start: List[float]
    end: List[float]
    confidence: float

class VastuPlanImportDataWarningsItem(TypedDict):
    code: Literal["plot-is-image-frame", "multiple-storeys"]
    message: str

class _VastuPlanImportDataNeedsReviewItemOptional(TypedDict, total=False):
    label: str

class VastuPlanImportDataNeedsReviewItem(_VastuPlanImportDataNeedsReviewItemOptional):
    field: str
    reason: str

class VastuPlanImportDataSourceDocument(TypedDict):
    page: int
    pageCount: int

class VastuPlanImportDataSource(TypedDict):
    method: Literal["vector", "ocr", "vision"]
    document: Optional[VastuPlanImportDataSourceDocument]

class VastuPlanImportDataUsage(TypedDict):
    inputTokens: int
    outputTokens: int
    computeMicros: int
    cpuMicros: int
    deliveryBytes: int

class VastuPlanImportDataPricing(TypedDict):
    currency: Literal["USD"]
    price: str
    unit: Literal["image", "selected-page"]
    walletRounding: str
    computedPrice: str

class _VastuPlanImportDxfDataPlanPlotOptional(TypedDict, total=False):
    polygon: List[List[float]]
    units: str
    facing: str
    area: float

class VastuPlanImportDxfDataPlanPlot(_VastuPlanImportDxfDataPlanPlotOptional):
    width: float
    length: float

class _VastuPlanImportDxfDataPlanRoomsItemOptional(TypedDict, total=False):
    x: float
    y: float
    w: float
    h: float
    area: float
    centre: List[float]
    holes: List[List[List[float]]]
    source: Dict[str, VastuJsonValue]
    labelEntityId: str

class VastuPlanImportDxfDataPlanRoomsItem(_VastuPlanImportDxfDataPlanRoomsItemOptional):
    id: str
    name: str
    polygon: List[List[float]]

class _VastuPlanImportDxfDataPlanOpeningsDoorsItemOptional(TypedDict, total=False):
    centre: List[float]
    source: Dict[str, VastuJsonValue]

class VastuPlanImportDxfDataPlanOpeningsDoorsItem(_VastuPlanImportDxfDataPlanOpeningsDoorsItemOptional):
    id: str
    type: str
    line: List[List[float]]
    width: float

class _VastuPlanImportDxfDataPlanOpeningsWindowsItemOptional(TypedDict, total=False):
    centre: List[float]
    source: Dict[str, VastuJsonValue]

class VastuPlanImportDxfDataPlanOpeningsWindowsItem(_VastuPlanImportDxfDataPlanOpeningsWindowsItemOptional):
    id: str
    type: str
    line: List[List[float]]
    width: float

class _VastuPlanImportDxfDataPlanOpeningsOptional(TypedDict, total=False):
    doors: List[VastuPlanImportDxfDataPlanOpeningsDoorsItem]
    windows: List[VastuPlanImportDxfDataPlanOpeningsWindowsItem]
    units: str

class VastuPlanImportDxfDataPlanOpenings(_VastuPlanImportDxfDataPlanOpeningsOptional):
    pass

class _VastuPlanImportDxfDataPlanOptional(TypedDict, total=False):
    openings: VastuPlanImportDxfDataPlanOpenings
    orientationDeg: float
    cadMetadata: Dict[str, VastuJsonValue]
    canonicalUnits: Literal["m"]
    sourceInputUnits: str

class VastuPlanImportDxfDataPlan(_VastuPlanImportDxfDataPlanOptional):
    plot: VastuPlanImportDxfDataPlanPlot
    rooms: List[VastuPlanImportDxfDataPlanRoomsItem]
    trueNorthDeg: float
    units: str

class _VastuPlanImportDxfDataMappingReportItemOptional(TypedDict, total=False):
    handle: Optional[str]
    stepId: int
    layer: str
    role: str
    planIds: List[str]
    reason: Optional[str]
    parentId: str

class VastuPlanImportDxfDataMappingReportItem(_VastuPlanImportDxfDataMappingReportItemOptional):
    entityId: str
    entityType: str
    status: str

class _VastuPlanImportDxfDataReviewReasonsItemOptional(TypedDict, total=False):
    id: str

class VastuPlanImportDxfDataReviewReasonsItem(_VastuPlanImportDxfDataReviewReasonsItemOptional):
    reason: str

class VastuPlanImportDxfDataStoreysItemBounds(TypedDict):
    minX: float
    minY: float
    maxX: float
    maxY: float

class VastuPlanImportDxfDataStoreysItem(TypedDict):
    index: int
    label: str
    roomCount: int
    bounds: VastuPlanImportDxfDataStoreysItemBounds

class _VastuPlanImportDxfDataWarningsItemOptional(TypedDict, total=False):
    roomId: str
    name: str
    severity: str
    storey: str
    index: int
    suggestedTrueNorthDeg: float

class VastuPlanImportDxfDataWarningsItem(_VastuPlanImportDxfDataWarningsItemOptional):
    code: str
    detail: str

class VastuPlanImportIfcDataBuildingsItem(TypedDict):
    id: str
    name: str

class _VastuPlanImportIfcDataStoreysItemPlanPlotOptional(TypedDict, total=False):
    polygon: List[List[float]]
    units: str

class VastuPlanImportIfcDataStoreysItemPlanPlot(_VastuPlanImportIfcDataStoreysItemPlanPlotOptional):
    width: float
    length: float

class _VastuPlanImportIfcDataStoreysItemPlanRoomsItemOptional(TypedDict, total=False):
    x: float
    y: float
    w: float
    h: float
    area: float
    centre: List[float]
    holes: List[List[List[float]]]
    source: Dict[str, VastuJsonValue]

class VastuPlanImportIfcDataStoreysItemPlanRoomsItem(_VastuPlanImportIfcDataStoreysItemPlanRoomsItemOptional):
    id: str
    name: str
    polygon: List[List[float]]

class _VastuPlanImportIfcDataStoreysItemPlanOpeningsDoorsItemOptional(TypedDict, total=False):
    centre: List[float]
    source: Dict[str, VastuJsonValue]
    name: str
    openingHeight: Optional[float]

class VastuPlanImportIfcDataStoreysItemPlanOpeningsDoorsItem(_VastuPlanImportIfcDataStoreysItemPlanOpeningsDoorsItemOptional):
    id: str
    type: str
    line: List[List[float]]
    width: float

class _VastuPlanImportIfcDataStoreysItemPlanOpeningsWindowsItemOptional(TypedDict, total=False):
    centre: List[float]
    source: Dict[str, VastuJsonValue]
    name: str
    openingHeight: Optional[float]

class VastuPlanImportIfcDataStoreysItemPlanOpeningsWindowsItem(_VastuPlanImportIfcDataStoreysItemPlanOpeningsWindowsItemOptional):
    id: str
    type: str
    line: List[List[float]]
    width: float

class _VastuPlanImportIfcDataStoreysItemPlanOpeningsOptional(TypedDict, total=False):
    doors: List[VastuPlanImportIfcDataStoreysItemPlanOpeningsDoorsItem]
    windows: List[VastuPlanImportIfcDataStoreysItemPlanOpeningsWindowsItem]
    units: str

class VastuPlanImportIfcDataStoreysItemPlanOpenings(_VastuPlanImportIfcDataStoreysItemPlanOpeningsOptional):
    pass

class _VastuPlanImportIfcDataStoreysItemPlanOptional(TypedDict, total=False):
    openings: VastuPlanImportIfcDataStoreysItemPlanOpenings
    orientationDeg: float
    cadMetadata: Dict[str, VastuJsonValue]
    canonicalUnits: Literal["m"]
    sourceInputUnits: str

class VastuPlanImportIfcDataStoreysItemPlan(_VastuPlanImportIfcDataStoreysItemPlanOptional):
    plot: VastuPlanImportIfcDataStoreysItemPlanPlot
    rooms: List[VastuPlanImportIfcDataStoreysItemPlanRoomsItem]
    trueNorthDeg: float
    units: str

class VastuPlanImportIfcDataStoreysItem(TypedDict):
    id: str
    name: str
    buildingId: Optional[str]
    elevationMetres: Optional[float]
    plan: VastuPlanImportIfcDataStoreysItemPlan

class _VastuPlanImportIfcDataMappingReportItemOptional(TypedDict, total=False):
    handle: Optional[str]
    stepId: int
    layer: str
    role: str
    planIds: List[str]
    reason: Optional[str]
    storeyId: Optional[str]

class VastuPlanImportIfcDataMappingReportItem(_VastuPlanImportIfcDataMappingReportItemOptional):
    entityId: str
    entityType: str
    status: str

class _VastuPlanImportIfcDataReviewReasonsItemOptional(TypedDict, total=False):
    id: str

class VastuPlanImportIfcDataReviewReasonsItem(_VastuPlanImportIfcDataReviewReasonsItemOptional):
    reason: str

class VastuPlanInstantReportDataReportNotMade(TypedDict):
    code: Literal["PLAN_NEEDS_REVIEW", "STOREY_NEEDED", "PLAN_LACKS_WHAT_THE_REPORT_NEEDS"]
    message: str
    lookAt: Optional[VastuJsonValue]

class VastuPlanInstantReportDataChargesItem(TypedDict):
    part: Literal["reading", "report"]
    endpoint: str
    charged: str
    chargedMillicents: int
    currency: str

class _VastuPlanOptimizeDataPlotRegionGeometryOptional(TypedDict, total=False):
    polygon: VastuJsonValue
    holes: List[VastuJsonValue]
    multipolygons: List[VastuJsonValue]

class VastuPlanOptimizeDataPlotRegionGeometry(_VastuPlanOptimizeDataPlotRegionGeometryOptional):
    pass

class _VastuPlanOptimizeDataPlotRegionBrahmasthanOptional(TypedDict, total=False):
    pole: List[float]
    poleInside: bool
    basis: str
    netArea: float

class VastuPlanOptimizeDataPlotRegionBrahmasthan(_VastuPlanOptimizeDataPlotRegionBrahmasthanOptional):
    pass

class _VastuPlanOptimizeDataPlotRegionGridZonesItemOptional(TypedDict, total=False):
    zone: str
    area: float

class VastuPlanOptimizeDataPlotRegionGridZonesItem(_VastuPlanOptimizeDataPlotRegionGridZonesItemOptional):
    pass

class _VastuPlanOptimizeDataPlotRegionSectorsItemOptional(TypedDict, total=False):
    zone: str
    area: float

class VastuPlanOptimizeDataPlotRegionSectorsItem(_VastuPlanOptimizeDataPlotRegionSectorsItemOptional):
    pass

class _VastuPlanOptimizeDataPlotRegionOptional(TypedDict, total=False):
    geometry: VastuPlanOptimizeDataPlotRegionGeometry
    area: float
    centroid: List[float]
    centroidInside: bool
    brahmasthan: VastuPlanOptimizeDataPlotRegionBrahmasthan
    gridZones: List[VastuPlanOptimizeDataPlotRegionGridZonesItem]
    sectors: List[VastuPlanOptimizeDataPlotRegionSectorsItem]

class VastuPlanOptimizeDataPlotRegion(_VastuPlanOptimizeDataPlotRegionOptional):
    pass

class VastuPlotAyadiDataInput(TypedDict):
    units: str
    hastaInches: Optional[float]
    birthStar: Optional[str]

class VastuPlotAyadiDataMeasuresLength(TypedDict):
    exact: float
    used: int

class VastuPlotAyadiDataMeasuresWidth(TypedDict):
    exact: float
    used: int

class VastuPlotAyadiDataMeasuresPerimeter(TypedDict):
    exact: float
    used: int

class VastuPlotAyadiDataMeasures(TypedDict):
    unit: Literal["hasta"]
    length: VastuPlotAyadiDataMeasuresLength
    width: VastuPlotAyadiDataMeasuresWidth
    perimeter: VastuPlotAyadiDataMeasuresPerimeter
    rectangle: bool

class _VastuPlotAyadiDataSumsItemOptional(TypedDict, total=False):
    meaning: str
    paksha: str

class VastuPlotAyadiDataSumsItem(_VastuPlotAyadiDataSumsItemOptional):
    key: Literal["gain", "loss", "star", "sign", "weekday", "lunarDay"]
    of: Literal["length", "width", "perimeter"]
    used: int
    multiplier: int
    divisor: int
    remainder: int
    description: str
    source: str

class VastuPlotAyadiDataRulesItem(TypedDict):
    key: Literal["gain", "star", "sign", "weekday", "lunarDay"]
    good: Optional[bool]
    reason: str
    source: str
    verified: bool
    classification: str

class VastuPlotAyadiDataNearbyItem(TypedDict):
    lengthHasta: int
    widthHasta: int
    length: float
    width: float
    units: str

class VastuPlotFromSurveyDataPricing(TypedDict):
    computedPriceUsd: str
    settledChargeUsd: str
    settlement: str

class VastuPortfolioAnalyticsDataAccountCounts(TypedDict):
    propertiesCreated: int
    propertiesAssessed: int
    reportsDelivered: int
    returningProperties: int

class VastuPortfolioAnalyticsDataAccountDailyItemCounts(TypedDict):
    propertiesCreated: int
    propertiesAssessed: int
    reportsDelivered: int
    returningProperties: int

class VastuPortfolioAnalyticsDataAccountDailyItem(TypedDict):
    date: str
    counts: VastuPortfolioAnalyticsDataAccountDailyItemCounts

class VastuPortfolioAnalyticsDataAccount(TypedDict):
    counts: VastuPortfolioAnalyticsDataAccountCounts
    daily: List[VastuPortfolioAnalyticsDataAccountDailyItem]
    returningDefinition: str
    deliveryDefinition: str
    coverage: str

class _VastuPortfolioBudgetsSetDataScopeOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str

class VastuPortfolioBudgetsSetDataScope(_VastuPortfolioBudgetsSetDataScopeOptional):
    pass

class _VastuPortfolioCompareDataPropertiesItemAssessmentOptional(TypedDict, total=False):
    score: int
    grade: str
    inputSource: str
    ruleset: str
    zoneDefects: List[str]
    kind: Literal["assessed", "reportDelivered", "computed"]

class VastuPortfolioCompareDataPropertiesItemAssessment(_VastuPortfolioCompareDataPropertiesItemAssessmentOptional):
    pass

class VastuPortfolioCompareDataPropertiesItem(TypedDict):
    propertyId: str
    title: str
    city: str
    tags: List[str]
    createdAtEpoch: int
    assessment: Optional[VastuPortfolioCompareDataPropertiesItemAssessment]
    assessedAtEpoch: Optional[int]

class _VastuPortfolioSearchDataPropertiesItemAssessmentOptional(TypedDict, total=False):
    score: int
    grade: str
    inputSource: str
    ruleset: str
    zoneDefects: List[str]
    kind: Literal["assessed", "reportDelivered", "computed"]

class VastuPortfolioSearchDataPropertiesItemAssessment(_VastuPortfolioSearchDataPropertiesItemAssessmentOptional):
    pass

class VastuPortfolioSearchDataPropertiesItem(TypedDict):
    propertyId: str
    title: str
    city: str
    tags: List[str]
    createdAtEpoch: int
    assessment: Optional[VastuPortfolioSearchDataPropertiesItemAssessment]
    assessedAtEpoch: Optional[int]

class VastuPortfolioUsageDataGroupsItem(TypedDict):
    propertyId: Optional[str]
    tenantRef: Optional[str]
    calls: int
    chargedUsd: str
    pending: int

class VastuPropertiesActivityExportDataEventsItem(TypedDict):
    sequence: int
    actorId: str
    propertyId: str
    revision: str
    contentHash: str
    action: str
    at: int
    previousHash: str
    hash: str
    details: Dict[str, VastuJsonValue]

class VastuPropertiesActivityListDataEventsItem(TypedDict):
    sequence: int
    actorId: str
    propertyId: str
    revision: str
    contentHash: str
    action: str
    at: int
    previousHash: str
    hash: str
    details: Dict[str, VastuJsonValue]

class VastuPropertiesCollaborationCommentDataComment(TypedDict):
    id: str
    actorId: str
    assessmentId: str
    revision: str
    contentHash: str
    at: int
    text: str

class VastuPropertiesCollaborationGetDataPropertyIds(TypedDict):
    project: str
    building: str
    unit: str
    floor: str
    revision: str

class VastuPropertiesCollaborationGetDataPropertyArchiveTier(TypedDict):
    months: int
    storedBytes: int
    priceCents: int
    setAtEpoch: int
    retainUntilEpoch: int

class VastuPropertiesCollaborationGetDataProperty(TypedDict):
    propertyId: str
    ownerId: str
    ids: VastuPropertiesCollaborationGetDataPropertyIds
    title: str
    data: Dict[str, VastuJsonValue]
    retentionDays: int
    expiresAtEpoch: int
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]
    archiveTier: Optional[VastuPropertiesCollaborationGetDataPropertyArchiveTier]
    externalId: Optional[str]
    createdAtEpoch: int
    updatedAtEpoch: int
    contentHash: str

class VastuPropertiesCollaborationGetDataCommentsItem(TypedDict):
    id: str
    actorId: str
    assessmentId: str
    revision: str
    contentHash: str
    at: int
    text: str

class VastuPropertiesCollaborationGetDataReviewsItem(TypedDict):
    actorId: str
    assessmentId: str
    revision: str
    contentHash: str
    at: int
    decision: Literal["approved", "rejected"]

class VastuPropertiesCollaborationReviewDataReview(TypedDict):
    actorId: str
    assessmentId: str
    revision: str
    contentHash: str
    at: int
    decision: Literal["approved", "rejected"]

class VastuPropertiesCollaborationUpdateDataPropertyIds(TypedDict):
    project: str
    building: str
    unit: str
    floor: str
    revision: str

class VastuPropertiesCollaborationUpdateDataPropertyArchiveTier(TypedDict):
    months: int
    storedBytes: int
    priceCents: int
    setAtEpoch: int
    retainUntilEpoch: int

class VastuPropertiesCollaborationUpdateDataProperty(TypedDict):
    propertyId: str
    ownerId: str
    ids: VastuPropertiesCollaborationUpdateDataPropertyIds
    title: str
    data: Dict[str, VastuJsonValue]
    retentionDays: int
    expiresAtEpoch: int
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]
    archiveTier: Optional[VastuPropertiesCollaborationUpdateDataPropertyArchiveTier]
    externalId: Optional[str]
    createdAtEpoch: int
    updatedAtEpoch: int
    contentHash: str

class VastuPropertiesCreateDataIds(TypedDict):
    project: str
    building: str
    unit: str
    floor: str
    revision: str

class VastuPropertiesCreateDataArchiveTier(TypedDict):
    months: int
    storedBytes: int
    priceCents: int
    setAtEpoch: int
    retainUntilEpoch: int

class _VastuPropertiesDeleteDataErasureReceiptRemovedItemOptional(TypedDict, total=False):
    recordId: str
    artifactId: str
    artifactHash: str
    versionHash: str
    deleteMarker: bool
    versionCount: int
    deleteMarkerCount: int
    versionsSha256: str

class VastuPropertiesDeleteDataErasureReceiptRemovedItem(_VastuPropertiesDeleteDataErasureReceiptRemovedItemOptional):
    kind: str

class VastuPropertiesDeleteDataErasureReceiptRetainedItem(TypedDict):
    kind: str
    purpose: str

class _VastuPropertiesDeleteDataErasureReceiptOptional(TypedDict, total=False):
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]
    revisionId: str
    receiptId: str

class VastuPropertiesDeleteDataErasureReceipt(_VastuPropertiesDeleteDataErasureReceiptOptional):
    schemaVersion: Literal[1]
    propertyId: str
    status: Literal["completed"]
    scope: Literal["active-property-storage"]
    completedAt: str
    removed: List[VastuPropertiesDeleteDataErasureReceiptRemovedItem]
    retained: List[VastuPropertiesDeleteDataErasureReceiptRetainedItem]
    backupRetentionDays: int
    backupPolicy: str
    hashAlgorithm: Literal["SHA-256"]
    receiptHash: str
    deletedByAccountHash: str
    deletedAtEpoch: int

class VastuPropertiesGetDataIds(TypedDict):
    project: str
    building: str
    unit: str
    floor: str
    revision: str

class VastuPropertiesGetDataArchiveTier(TypedDict):
    months: int
    storedBytes: int
    priceCents: int
    setAtEpoch: int
    retainUntilEpoch: int

class VastuPropertiesLinkScanDataIds(TypedDict):
    project: str
    building: str
    unit: str
    floor: str
    revision: str

class VastuPropertiesLinkScanDataArchiveTier(TypedDict):
    months: int
    storedBytes: int
    priceCents: int
    setAtEpoch: int
    retainUntilEpoch: int

class VastuPropertiesListDataPropertiesItemIds(TypedDict):
    project: str
    building: str
    unit: str
    floor: str
    revision: str

class VastuPropertiesListDataPropertiesItemArchiveTier(TypedDict):
    months: int
    storedBytes: int
    priceCents: int
    setAtEpoch: int
    retainUntilEpoch: int

class VastuPropertiesListDataPropertiesItem(TypedDict):
    propertyId: str
    ownerId: str
    ids: VastuPropertiesListDataPropertiesItemIds
    title: str
    data: Dict[str, VastuJsonValue]
    retentionDays: int
    expiresAtEpoch: int
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]
    archiveTier: Optional[VastuPropertiesListDataPropertiesItemArchiveTier]
    externalId: Optional[str]
    createdAtEpoch: int
    updatedAtEpoch: int
    contentHash: str

class VastuPropertiesUpdateDataIds(TypedDict):
    project: str
    building: str
    unit: str
    floor: str
    revision: str

class VastuPropertiesUpdateDataArchiveTier(TypedDict):
    months: int
    storedBytes: int
    priceCents: int
    setAtEpoch: int
    retainUntilEpoch: int

class _VastuQuoteCalculateDataLineItemsItemOptional(TypedDict, total=False):
    slug: str
    label: str
    quantity: int
    baseCostUsd: str
    totalPriceUsd: str
    category: str

class VastuQuoteCalculateDataLineItemsItem(_VastuQuoteCalculateDataLineItemsItemOptional):
    pass

class VastuReceiptVerifyDataReceipt(TypedDict):
    assessmentId: str
    inputHash: str
    resultHash: str
    rulesVersion: str
    score: int
    grade: Optional[str]
    sourceLabels: List[str]
    timestamp: int

class _VastuRemediationTaskDataEvidenceItemOptional(TypedDict, total=False):
    photoRef: Optional[str]
    note: Optional[str]

class VastuRemediationTaskDataEvidenceItem(_VastuRemediationTaskDataEvidenceItemOptional):
    reference: str

class VastuRemediationTaskDataReassessmentLinkRequest(TypedDict):
    propertyId: str

class VastuRemediationTaskDataReassessmentLink(TypedDict):
    operation: str
    method: Literal["POST"]
    request: VastuRemediationTaskDataReassessmentLinkRequest
    resultPointer: str
    propertyId: str
    taskId: str
    assessmentId: str

class _VastuRemedyComparisonDataBeforeDefectsItemOptional(TypedDict, total=False):
    room: str
    zone: str
    issue: str
    severity: str
    remedy: str
    recommendedZone: Optional[str]
    source: str
    classification: str
    remedyClassification: Optional[str]
    remedySource: Optional[str]

class VastuRemedyComparisonDataBeforeDefectsItem(_VastuRemedyComparisonDataBeforeDefectsItemOptional):
    pass

class _VastuRemedyComparisonDataBeforeOptional(TypedDict, total=False):
    score: Optional[int]
    grade: Optional[str]
    defectCount: int
    prescribedCount: int
    defects: List[VastuRemedyComparisonDataBeforeDefectsItem]

class VastuRemedyComparisonDataBefore(_VastuRemedyComparisonDataBeforeOptional):
    pass

class _VastuRemedyComparisonDataAfterDefectsItemOptional(TypedDict, total=False):
    room: str
    zone: str
    issue: str
    severity: str
    remedy: str
    recommendedZone: Optional[str]
    source: str
    classification: str
    remedyClassification: Optional[str]
    remedySource: Optional[str]

class VastuRemedyComparisonDataAfterDefectsItem(_VastuRemedyComparisonDataAfterDefectsItemOptional):
    pass

class _VastuRemedyComparisonDataAfterOptional(TypedDict, total=False):
    score: Optional[int]
    grade: Optional[str]
    defectCount: int
    prescribedCount: int
    defects: List[VastuRemedyComparisonDataAfterDefectsItem]

class VastuRemedyComparisonDataAfter(_VastuRemedyComparisonDataAfterOptional):
    pass

class VastuRemedyComparisonDataNotAssessedItem(TypedDict):
    room: str
    zone: str
    reason: Literal["no placement rule for this space type"]
    graded: Literal[False]

class _VastuRemedyStepsStepsItemOptional(TypedDict, total=False):
    source: str

class VastuRemedyStepsStepsItem(_VastuRemedyStepsStepsItemOptional):
    step: Literal["weight", "today", "arrange", "custom", "owner", "tenant", "leave"]
    advice: str

class VastuScanStoredDataAuditStatus(TypedDict):
    status: Literal["accepted", "provisional"]
    reasons: List[str]

class VastuScansDeleteDataDeletionReceiptRemovedItem(TypedDict):
    kind: str
    artifactId: str

class _VastuScansDeleteDataDeletionReceiptOptional(TypedDict, total=False):
    scopeNote: str

class VastuScansDeleteDataDeletionReceipt(_VastuScansDeleteDataDeletionReceiptOptional):
    schemaVersion: Literal[1]
    kind: Literal["scan-deletion", "scan-deletion-preview"]
    scanId: str
    scope: Literal["saved-scan-record", "synthetic-scan"]
    removed: List[VastuScansDeleteDataDeletionReceiptRemovedItem]
    deletedByAccountHash: str
    deletedAtEpoch: int
    deletedAt: str
    hashAlgorithm: Literal["SHA-256", "none"]
    receiptId: str
    receiptHash: str

class VastuSingleRoomAuditDataGradedAsItem(TypedDict):
    roomType: str
    zone: str
    gradedAs: Literal["guest", "study", "bedroom"]
    basis: Literal["modern Vastu consultancy practice proxy"]

class _VastuSpecializedAuditDataFindingsItemOptional(TypedDict, total=False):
    room: str
    zone: str
    function: str
    status: str
    severity: str
    idealZones: List[str]
    deity: str
    deityClassification: str
    deitySource: str
    element: str
    elementTradition: str
    waterEffect: Optional[Dict[str, VastuJsonValue]]
    note: str
    verified: bool
    computed: bool
    classification: str
    tradition: str
    source: str

class VastuSpecializedAuditDataFindingsItem(_VastuSpecializedAuditDataFindingsItemOptional):
    pass

class VastuSpecializedAuditDataNotAssessedItem(TypedDict):
    room: str
    zone: str
    reason: Literal["no placement rule for this space type"]
    graded: Literal[False]

class VastuSpecializedAuditDataReceipt(TypedDict):
    format: Literal["JWS"]
    token: str
    verifyUrl: str
    keyUrl: str

class VastuSunPathDataInput(TypedDict):
    lat: float
    lon: float
    date: str

class _VastuWorkflowDataDataItemsItemOptional(TypedDict, total=False):
    link: Optional[str]
    referralRef: Optional[str]

class VastuWorkflowDataDataItemsItem(_VastuWorkflowDataDataItemsItemOptional):
    remedyKey: str
    itemId: str
    kind: Literal["sku", "service"]
    label: str
    availability: Literal["in_stock", "out_of_stock", "on_request", "unavailable"]

class _VastuWorkflowDataDataOptional(TypedDict, total=False):
    propertyId: str
    catalogId: str
    tasks: Dict[str, "VastuRemediationTaskData"]
    items: List[VastuWorkflowDataDataItemsItem]

class VastuWorkflowDataData(_VastuWorkflowDataDataOptional):
    pass

class _VastuWorkflowDataRemediesItemMappedItemsItemOptional(TypedDict, total=False):
    link: Optional[str]
    referralRef: Optional[str]

class VastuWorkflowDataRemediesItemMappedItemsItem(_VastuWorkflowDataRemediesItemMappedItemsItemOptional):
    remedyKey: str
    itemId: str
    kind: Literal["sku", "service"]
    label: str
    availability: Literal["in_stock", "out_of_stock", "on_request", "unavailable"]

class _VastuWorkflowDataRemediesItemOptional(TypedDict, total=False):
    remedyKey: str
    remedy: str
    classification: str
    source: str
    mappedItems: List[VastuWorkflowDataRemediesItemMappedItemsItem]

class VastuWorkflowDataRemediesItem(_VastuWorkflowDataRemediesItemOptional):
    pass

class _VastuZoneWiseScoreDataZonesItemRoomsItemOptional(TypedDict, total=False):
    room: str
    severity: str
    compliant: bool
    issue: str
    remedy: Optional[str]
    remedyType: Optional[str]
    remedyClassification: Optional[str]
    remedySource: Optional[str]
    recommendedZone: Optional[str]

class VastuZoneWiseScoreDataZonesItemRoomsItem(_VastuZoneWiseScoreDataZonesItemRoomsItemOptional):
    pass

class _VastuZoneWiseScoreDataZonesItemOptional(TypedDict, total=False):
    zone: str
    zoneWeight: int
    zoneImportance: str
    score: int
    grade: str
    worstSeverity: str
    rooms: List[VastuZoneWiseScoreDataZonesItemRoomsItem]
    source: str
    verified: bool
    tradition: str

class VastuZoneWiseScoreDataZonesItem(_VastuZoneWiseScoreDataZonesItemOptional):
    pass

class VastuZoneWiseScoreDataScoring(TypedDict):
    version: str
    unit: str
    formula: str
    basis: str
    comparisonBasis: str
    classification: str
    inputPlacementCount: int
    uniquePlacementCount: int
    duplicatePlacementCount: int
    verified: Literal[False]

class VastuZoneWiseScoreDataNotAssessedItem(TypedDict):
    room: str
    zone: str
    reason: Literal["no placement rule for this space type"]
    graded: Literal[False]

class VastuZoneWiseScoreDataReceipt(TypedDict):
    format: Literal["JWS"]
    token: str
    verifyUrl: str
    keyUrl: str

class _VastuArAnchorRecommendationsDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuArAnchorRecommendationsData(_VastuArAnchorRecommendationsDataOptional):
    anchors: List[VastuArAnchorRecommendationsDataAnchorsItem]
    omittedZones: List[Literal["NW", "N", "NE", "W", "CENTER", "E", "SW", "S", "SE"]]
    planToWorld: VastuJsonValue
    bearingDeg: float
    bearingAssumedNorth: Literal[False]
    physicalRegistrationVerified: Literal[False]
    physicalNorthVerified: Literal[False]
    sources: List[str]
    verified: Literal[False]
    provenance: VastuJsonValue
    computed: Literal[True]
    physicalCoverageVerified: Literal[False]
    coordinateNote: str
    omissionNote: str

class _VastuArAttestationChallengeDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuArAttestationChallengeData(_VastuArAttestationChallengeDataOptional):
    challenge: Optional[str]
    expiresAtEpoch: Optional[int]
    ttlSeconds: Optional[Literal[300]]
    singleUse: Literal[True]
    deviceAttestation: VastuArAttestationChallengeDataDeviceAttestation

class _VastuArCaptureMergeDataOptional(TypedDict, total=False):
    pricing: VastuArCaptureMergeDataPricing
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuArCaptureMergeData(_VastuArCaptureMergeDataOptional):
    method: Literal["capture-merge"]
    frame: Dict[str, VastuJsonValue]
    rooms: List[Dict[str, VastuJsonValue]]
    outlines: List[Dict[str, VastuJsonValue]]
    registrations: List[Dict[str, VastuJsonValue]]
    pairResiduals: List[VastuArCaptureMergeDataPairResidualsItem]
    unresolvedAlignmentErrors: List[str]
    floorStack: List[Dict[str, VastuJsonValue]]
    toleranceM: float
    alignmentMethod: str

class _VastuArDeityIconsDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuArDeityIconsData(_VastuArDeityIconsDataOptional):
    icons: List[VastuArDeityIconsDataIconsItem]
    verified: Literal[False]
    provenance: VastuJsonValue

class _VastuArHeatmapRasterDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuArHeatmapRasterData(_VastuArHeatmapRasterDataOptional):
    mask: int
    texture: VastuJsonValue
    maskBitOrder: List[Literal["NW", "N", "NE", "W", "CENTER", "E", "SW", "S", "SE"]]
    zones: List[VastuArHeatmapRasterDataZonesItem]
    observedZones: List[Literal["NW", "N", "NE", "W", "CENTER", "E", "SW", "S", "SE"]]
    unobservedZones: List[Literal["NW", "N", "NE", "W", "CENTER", "E", "SW", "S", "SE"]]
    mandalaProjection: Optional[Dict[str, VastuJsonValue]]
    bearingAssumedNorth: bool
    completeness: VastuArHeatmapRasterDataCompleteness
    sources: List[str]
    physicalCoverageVerified: Literal[False]
    verified: Literal[False]
    provenance: VastuJsonValue
    legend: VastuArHeatmapRasterDataLegend
    computed: Literal[True]

class _VastuArRoomCaptureDataOptional(TypedDict, total=False):
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    auditStatus: VastuArRoomCaptureDataAuditStatus
    remedySteps: List[VastuRemedySteps]

class VastuArRoomCaptureData(_VastuArRoomCaptureDataOptional):
    method: Literal["room-capture"]
    schema: Literal["vedika.roomCapture/1"]
    capture: VastuArRoomCaptureDataCapture
    rooms: List[VastuArRoomCaptureDataRoomsItem]
    derivedRequests: VastuArRoomCaptureDataDerivedRequests
    planAnalysis: VastuJsonValue
    audit: VastuJsonValue
    scanQuality: VastuJsonValue
    anchorRecommendations: Optional[VastuJsonValue]
    completeness: VastuArRoomCaptureDataCompleteness
    sources: List[str]
    verified: Literal[False]
    captureVerification: Literal["unverified-caller-input"]
    attestation: Literal["caller-reported"]
    note: str
    deviceAttestation: VastuJsonValue

class _VastuArScanQualityDataOptional(TypedDict, total=False):
    deviceAttestation: VastuJsonValue
    deviceAttested: Literal[True]
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    receipt: VastuArScanQualityDataReceipt
    gradeStatus: Literal["computed", "accepted", "provisional"]
    gradeReasons: List[str]

class VastuArScanQualityData(_VastuArScanQualityDataOptional):
    grade: Optional[Literal["A", "B", "C", "D", "F"]]
    score: Optional[int]
    missingData: List[str]
    warnings: List[str]
    reScanSuggestions: List[str]
    dimensions: VastuArScanDimensions
    acceptForAudit: bool
    sources: List[str]
    verified: bool
    roomsTaggedCount: Optional[float]
    unreportedDimensions: List[str]
    roomCount: Optional[int]
    roomCoverage: VastuArScanQualityDataRoomCoverage
    scoreScope: Literal["reported-scan-telemetry"]
    evidenceSource: Literal["caller-reported"]
    sensorAttestation: Literal[False]
    limitations: str

class _VastuArTrueNorthDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuArTrueNorthData(_VastuArTrueNorthDataOptional):
    input: VastuArTrueNorthResultInput
    sunAzimuthTrueDeg: float
    solarElevationDeg: float
    offsetDeg: float
    headingCorrection: str
    reliable: bool
    reason: str
    sources: List[str]
    verified: bool
    solarGeometryReliable: bool
    headingQuality: VastuArTrueNorthDataHeadingQuality

class _VastuArYantraMeshesDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuArYantraMeshesData(_VastuArYantraMeshesDataOptional):
    name: str
    format: Literal["gltf", "usdz"]
    asset: VastuJsonValue
    dimensionsMetres: List[float]
    geometry: VastuArYantraMeshesDataGeometry
    ritualDesign: Literal[False]
    remedyEfficacyClaimed: Literal[False]
    verified: Literal[False]
    provenance: VastuJsonValue
    assetId: Literal["nine-zone-mandala"]

class _VastuArZoneTexturesDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuArZoneTexturesData(_VastuArZoneTexturesDataOptional):
    png: VastuJsonValue
    svg: VastuJsonValue
    width: int
    height: int
    cells: List[VastuArZoneTexturesDataCellsItem]
    verified: Literal[False]
    provenance: VastuJsonValue
    pixelBoundsConvention: str
    gltfUvOrigin: str
    usdUvOrigin: str

class _VastuArchiveDeleteDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    erasureStatus: Literal["pending", "completed"]
    erasureReceipt: VastuArchiveDeleteDataErasureReceipt
    retryAfterEpoch: int
    revisionId: str
    replayed: bool
    receiptId: str
    receiptStatus: Literal["pending", "completed"]
    readReceipt: str

class VastuArchiveDeleteData(_VastuArchiveDeleteDataOptional):
    propertyId: str
    deleted: bool
    exportDeleted: bool
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]

class _VastuArchiveExportDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuArchiveExportData(_VastuArchiveExportDataOptional):
    propertyId: str
    downloadUrl: str
    expiresInSeconds: Literal[3600]
    expiresAtEpoch: int
    sizeBytes: int
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]

class _VastuArchiveSummaryDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuArchiveSummaryData(_VastuArchiveSummaryDataOptional):
    propertyId: str
    archiveTier: Optional[VastuArchiveSummaryDataArchiveTier]
    linkedScanCount: int
    linkedAssessmentCount: int
    expiresAtEpoch: int

class _VastuArchiveTierDataOptional(TypedDict, total=False):
    ownerId: str
    ids: VastuArchiveTierDataIds
    title: str
    data: Dict[str, VastuJsonValue]
    retentionDays: int
    expiresAtEpoch: int
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]
    archiveTier: Optional[VastuArchiveTierDataArchiveTier]
    externalId: Optional[str]
    createdAtEpoch: int
    updatedAtEpoch: int
    contentHash: str
    months: int
    storedBytes: int
    meterCents: int
    actionCents: int
    totalCents: int
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuArchiveTierData(_VastuArchiveTierDataOptional):
    propertyId: str

class _VastuAssessmentBatchDataOptional(TypedDict, total=False):
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuAssessmentBatchData(_VastuAssessmentBatchDataOptional):
    results: List[VastuAssessmentBatchDataResultsItem]
    summary: VastuAssessmentBatchDataSummary
    billingBasis: str
    execution: Literal["synchronous"]

class _VastuAssessmentDataOptional(TypedDict, total=False):
    score: float
    findings: List[VastuAssessmentDataFindingsItem]
    maxScore: float
    grade: Optional[str]
    gradeLabel: Optional[str]
    scoreBreakdown: Optional[Dict[str, VastuJsonValue]]
    entrance: Optional[Dict[str, VastuJsonValue]]
    scanQuality: Optional[Dict[str, VastuJsonValue]]
    zoneReference: Optional[Dict[str, VastuJsonValue]]
    sources: List[VastuAssessmentDataSourcesItem]
    verified: bool
    tradition: str
    reason: str
    requiredConfidence: float
    missingData: List[str]
    reScanSuggestions: List[str]
    charged: bool
    listingId: VastuJsonValue
    notAssessed: List[VastuAssessmentDataNotAssessedItem]
    warnings: List[Dict[str, VastuJsonValue]]
    zoneCheck: Dict[str, VastuJsonValue]
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    receipt: VastuAssessmentDataReceipt
    remedySteps: List[VastuRemedySteps]

class VastuAssessmentData(_VastuAssessmentDataOptional):
    system: Literal["vastu"]
    method: Literal["listing-assessment"]
    status: Literal["assessed", "insufficient_data"]
    confidence: float
    badgeEligibility: VastuAssessmentBadgeEligibility
    confidenceBasis: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]

class _VastuAuspiciousFacingDataOptional(TypedDict, total=False):
    input: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]
    method: str
    rationale: str
    system: str
    tradition: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuAuspiciousFacingData(_VastuAuspiciousFacingDataOptional):
    purpose: str
    bestFacing: List[Dict[str, VastuJsonValue]]
    bestZone: List[Dict[str, VastuJsonValue]]
    avoidFacing: List[Dict[str, VastuJsonValue]]
    verifiedPlacement: Optional[Dict[str, VastuJsonValue]]
    zoneComplianceCheck: List[Dict[str, VastuJsonValue]]
    verified: bool

class _VastuBearingZoneDataOptional(TypedDict, total=False):
    deityClassification: str
    deitySource: str
    elementClassification: str
    elementSource: str
    verseBackedRooms: List[str]
    roomRulesClassification: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuBearingZoneData(_VastuBearingZoneDataOptional):
    bearingDeg: float
    zone: str
    deity: str
    element: str
    prescribedRooms: List[str]
    forbiddenRooms: List[str]
    sources: List[str]
    verified: bool

class _VastuBrahmasthanProjectionDataOptional(TypedDict, total=False):
    bearingAssumedNorth: bool
    forbiddenActionsClassification: str
    forbiddenActionsSource: str
    classicalSourceScope: str
    centroidBasis: Literal["plot-area-centroid"]
    centerPolygonCentre: List[float]
    centreBasis: Literal["bounding-box-centre"]
    centreOffset: float
    centreNote: str
    gridFrame: VastuBrahmasthanProjectionDataGridFrame
    inPlotArea: float
    inPlotFraction: float
    shareOfPlotArea: Optional[float]
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuBrahmasthanProjectionData(_VastuBrahmasthanProjectionDataOptional):
    centerPolygon: List[List[float]]
    bufferPolygon: List[List[float]]
    centroid: List[float]
    area: float
    forbiddenActions: List[str]
    classicalSource: str
    sources: List[str]
    verified: bool
    computed: bool
    classification: str

class _VastuCatalogReferenceDataOptional(TypedDict, total=False):
    defectCount: int
    defects: List[VastuCatalogReferenceDataDefectsItem]
    remedyCount: int
    remedies: List[VastuCatalogReferenceDataRemediesItem]
    featureCount: int
    features: List[Dict[str, VastuJsonValue]]
    rangeClassification: Literal["classical"]
    rangeSource: str
    sources: List[str]
    note: str
    meta: Dict[str, VastuJsonValue]
    zoneRemedies: List[VastuCatalogReferenceDataZoneRemediesItem]
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    remedySteps: List[VastuRemedySteps]

class VastuCatalogReferenceData(_VastuCatalogReferenceDataOptional):
    verified: bool
    referenceVersion: str

class _VastuChatUploadDataOptional(TypedDict, total=False):
    pagesSkipped: int
    textTruncated: bool
    replayed: bool
    billing: VastuChatUploadDataBilling
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuChatUploadData(_VastuChatUploadDataOptional):
    success: Literal[True]
    uploadId: str
    pages: int
    charsExtracted: int
    expiresAt: str
    digestSha256: str
    fileSha256: str

class _VastuCompareVersionsDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuCompareVersionsData(_VastuCompareVersionsDataOptional):
    inputHash: str
    operation: str
    fromVersion: str
    toVersion: str
    fromAssessment: Dict[str, VastuJsonValue]
    toAssessment: Dict[str, VastuJsonValue]
    changed: bool
    changes: List[VastuCompareVersionsDataChangesItem]
    retainedVersions: Literal[4]
    scope: str

class _VastuComplianceIndexDataOptional(TypedDict, total=False):
    basis: str
    defectsSummary: Dict[str, VastuJsonValue]
    indexLabel: Optional[str]
    indexScale: List[Dict[str, VastuJsonValue]]
    indexScaleNote: str
    indexType: str
    input: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]
    method: str
    system: str
    tradition: str
    verdict: Optional[str]
    notAssessed: List[VastuComplianceIndexDataNotAssessedItem]
    scoreNote: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    receipt: VastuComplianceIndexDataReceipt
    remedySteps: List[VastuRemedySteps]

class VastuComplianceIndexData(_VastuComplianceIndexDataOptional):
    score: Optional[float]
    complianceIndex: Optional[str]
    drivingDefects: List[VastuComplianceIndexDataDrivingDefectsItem]
    sources: List[Dict[str, VastuJsonValue]]
    verified: bool
    scoring: VastuComplianceIndexDataScoring

class _VastuDetailedFloorPlanAuditDataOptional(TypedDict, total=False):
    bearingAssumedNorth: bool
    gradeScale: Dict[str, VastuJsonValue]
    notAssessed: List[VastuDetailedFloorPlanAuditDataNotAssessedItem]
    gradedAs: List[VastuDetailedFloorPlanAuditDataGradedAsItem]
    scoreNote: str
    merchantCatalogId: str
    merchantCatalogRevision: int
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    receipt: VastuDetailedFloorPlanAuditDataReceipt
    gradeStatus: Literal["computed", "accepted", "provisional"]
    gradeReasons: List[str]
    remedySteps: List[VastuRemedySteps]

class VastuDetailedFloorPlanAuditData(_VastuDetailedFloorPlanAuditDataOptional):
    score: Optional[float]
    grade: Optional[str]
    totalRooms: int
    prescribedCount: int
    defects: List[VastuDetailedFloorPlanAuditDataDefectsItem]
    devataHeatmap: List[VastuDetailedFloorPlanAuditDataDevataHeatmapItem]
    mandalaProjection: Optional[Dict[str, VastuJsonValue]]
    remediationOrder: List[VastuDetailedFloorPlanAuditDataRemediationOrderItem]
    sources: List[str]
    verified: bool
    computed: bool
    classification: str
    scoring: VastuDetailedFloorPlanAuditDataScoring
    completeness: VastuDetailedFloorPlanAuditDataCompleteness

class _VastuDirectionCorrectDataOptional(TypedDict, total=False):
    correctedZoneIsMagnetic: bool
    declinationCoverage: str
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuDirectionCorrectData(_VastuDirectionCorrectDataOptional):
    input: Dict[str, VastuJsonValue]
    magneticBearingDeg: Optional[float]
    declinationDeg: Optional[float]
    trueBearingDeg: Optional[float]
    correctedZone: str
    sources: List[str]
    verified: bool

class _VastuDirectionDeclinationDataOptional(TypedDict, total=False):
    declinationCoverage: str
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuDirectionDeclinationData(_VastuDirectionDeclinationDataOptional):
    lat: float
    lon: float
    date: str
    declinationDeg: Optional[float]
    interpretation: str
    gridEpoch: str
    sources: List[str]
    verified: bool
    computed: bool
    classification: str

class _VastuDirections32ReferenceDataOptional(TypedDict, total=False):
    system: str
    method: str
    padaWidthDeg: float
    auspiciousCount: int
    avoidCount: int
    classicalDoorScheme: Dict[str, VastuJsonValue]
    note: str
    tradition: str
    meta: Dict[str, VastuJsonValue]
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuDirections32ReferenceData(_VastuDirections32ReferenceDataOptional):
    padaCount: int
    padas: List[Dict[str, VastuJsonValue]]
    verified: bool
    referenceVersion: str

class _VastuDirectionsReferenceDataOptional(TypedDict, total=False):
    note: str
    sources: List[str]
    system: str
    method: str
    sectorWidthDeg: float
    meta: Dict[str, VastuJsonValue]
    tradition: str
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuDirectionsReferenceData(_VastuDirectionsReferenceDataOptional):
    directionCount: int
    directions: List[VastuDirectionsReferenceDataDirectionsItem]
    verified: bool
    referenceVersion: str

class _VastuDrawingSheetDataOptional(TypedDict, total=False):
    contentType: str
    pdfBase64: str

class VastuDrawingSheetData(_VastuDrawingSheetDataOptional):
    html: str
    svg: str
    paperSize: Literal["A3", "A2"]
    paperWidthMm: float
    paperHeightMm: float
    scaleDenominator: int
    metresToPaperMm: float
    planWidthMm: float
    planHeightMm: float
    trueNorthDeg: float
    fieldEvidenceCount: int
    inputUnits: Literal["m", "ft", "mm", "in"]
    units: Literal["m"]
    metresPerInputUnit: float

class _VastuElementBalanceDataOptional(TypedDict, total=False):
    meta: Dict[str, VastuJsonValue]
    method: str
    summary: str
    system: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuElementBalanceData(_VastuElementBalanceDataOptional):
    derivedFrom: str
    deficientElements: List[str]
    excessElements: List[str]
    remedies: List[Dict[str, VastuJsonValue]]
    balanced: bool

class _VastuElementDistributionDataOptional(TypedDict, total=False):
    meta: Dict[str, VastuJsonValue]
    method: str
    system: str
    totalRooms: float
    weightingBasis: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuElementDistributionData(_VastuElementDistributionDataOptional):
    elementDistribution: List[Dict[str, VastuJsonValue]]
    idealModel: Dict[str, VastuJsonValue]
    dominantElement: str
    deficientElements: List[str]
    excessElements: List[str]
    zoneBreakdown: List[Dict[str, VastuJsonValue]]

class _VastuEntrancePadaDataOptional(TypedDict, total=False):
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuEntrancePadaData(_VastuEntrancePadaDataOptional):
    doorXY: List[float]
    plotCentroid: List[float]
    rawBearingDeg: float
    trueBearingDeg: float
    pada: VastuEntrancePadaDataPada
    edgeRefined: bool
    sources: List[str]
    verified: bool

class _VastuEntranceRecommendDataOptional(TypedDict, total=False):
    bestEntranceIsUnfavourable: bool
    bestEntranceNote: Optional[str]
    facingCaution: Optional[Dict[str, VastuJsonValue]]
    meta: Dict[str, VastuJsonValue]
    method: str
    poojaPrescribedHere: Optional[Dict[str, VastuJsonValue]]
    prescribedRoomsAtFacing: List[str]
    system: str
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuEntranceRecommendData(_VastuEntranceRecommendDataOptional):
    facing: Dict[str, VastuJsonValue]
    bestEntrancePada: Dict[str, VastuJsonValue]
    recommendedPadas: List[Dict[str, VastuJsonValue]]
    avoidPadas: List[Dict[str, VastuJsonValue]]

class _VastuFeedListingsDataOptional(TypedDict, total=False):
    dryRun: bool
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuFeedListingsData(_VastuFeedListingsDataOptional):
    accepted: int
    rejected: int
    skipped: int
    results: List[Dict[str, VastuJsonValue]]

class _VastuFittingRowOptional(TypedDict, total=False):
    advice: str

class VastuFittingRow(_VastuFittingRowOptional):
    room: Optional[str]
    item: Literal["bedHead", "cook", "toiletSeat", "prayer", "desk"]
    direction: Literal["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    verdict: Literal["good", "fine", "change"]
    goodDirections: List[Literal["N", "NE", "E", "SE", "S", "SW", "W", "NW"]]
    reason: str
    source: str

class _VastuFloorPlanAuditDataOptional(TypedDict, total=False):
    gradeScale: Dict[str, VastuJsonValue]
    textParse: VastuFloorPlanAuditDataTextParse
    notAssessed: List[VastuFloorPlanAuditDataNotAssessedItem]
    gradedAs: List[VastuFloorPlanAuditDataGradedAsItem]
    scoreNote: str
    merchantCatalogId: str
    merchantCatalogRevision: int
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    receipt: VastuFloorPlanAuditDataReceipt
    remedySteps: List[VastuRemedySteps]

class VastuFloorPlanAuditData(_VastuFloorPlanAuditDataOptional):
    score: Optional[float]
    grade: Optional[str]
    totalRooms: int
    prescribedCount: int
    defects: List[VastuFloorPlanAuditDataDefectsItem]
    sources: List[str]
    verified: bool
    computed: bool
    classification: str
    scoring: VastuFloorPlanAuditDataScoring

class _VastuFloorRulesDataOptional(TypedDict, total=False):
    input: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]
    method: str
    principle: str
    system: str
    tradition: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuFloorRulesData(_VastuFloorRulesDataOptional):
    masterBedroomFloor: int
    floorRules: List[Dict[str, VastuJsonValue]]
    sources: List[Dict[str, VastuJsonValue]]
    verified: bool

class _VastuFusionChartDataOptional(TypedDict, total=False):
    meta: Dict[str, VastuJsonValue]
    method: str
    system: str
    tradition: str
    verified: bool
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuFusionChartData(_VastuFusionChartDataOptional):
    ascendant: Dict[str, VastuJsonValue]
    grahaDirections: List[Dict[str, VastuJsonValue]]
    favourableDirections: List[Dict[str, VastuJsonValue]]
    cautionDirections: List[VastuFusionChartDataCautionDirectionsItem]
    methodology: Dict[str, VastuJsonValue]
    summary: str
    sources: List[str]

class _VastuJobResultsDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuJobResultsData(_VastuJobResultsDataOptional):
    jobId: str
    jobStatus: Literal["queued", "running", "completed", "partial", "failed", "cancelled"]
    results: List[VastuJsonValue]
    nextCursor: Optional[str]

class _VastuJobStatusDataOptional(TypedDict, total=False):
    webhookId: Optional[str]
    finishedAt: Optional[int]
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuJobStatusData(_VastuJobStatusDataOptional):
    jobId: str
    status: Literal["queued", "running", "completed", "partial", "failed", "cancelled"]
    operation: Literal["assessments", "plan-analyze", "plan-report"]
    itemCount: int
    counts: VastuJobStatusDataCounts
    billing: VastuJobStatusDataBilling
    cancelRequested: bool
    createdAt: int
    updatedAt: int
    expiresAt: int
    resultsUrl: str

class _VastuJobSubmitDataOptional(TypedDict, total=False):
    preview: List[VastuJsonValue]
    previewNote: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuJobSubmitData(_VastuJobSubmitDataOptional):
    jobId: str
    status: Literal["queued", "running", "completed", "partial", "failed", "cancelled"]
    itemCount: int
    maxCharge: float
    replayed: bool

class _VastuLevelAnalysisDataOptional(TypedDict, total=False):
    idealOrdering: str
    input: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]
    method: str
    principle: str
    system: str
    tradition: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuLevelAnalysisData(_VastuLevelAnalysisDataOptional):
    idealLevels: List[Dict[str, VastuJsonValue]]
    observedAnalysis: Optional[Dict[str, VastuJsonValue]]
    sources: List[Dict[str, VastuJsonValue]]
    verified: bool

class _VastuMainGateDataOptional(TypedDict, total=False):
    facingAffectsPrescribedPadas: bool
    facingNote: str
    padaVerdict: Dict[str, VastuJsonValue]
    feature: str
    meta: Dict[str, VastuJsonValue]
    method: str
    remedyType: str
    system: str
    verified: bool
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuMainGateData(_VastuMainGateDataOptional):
    facing: str
    padaScheme: str
    prescribedPadas: List[int]
    rule: str
    remedy: str
    sources: List[Dict[str, VastuJsonValue]]
    computed: bool
    classification: str

class _VastuMandalaProjectionDataOptional(TypedDict, total=False):
    marma: Dict[str, VastuJsonValue]
    labelledGrid: Dict[str, VastuJsonValue]
    mandalaSvg: str
    bearingAssumedNorth: bool
    classification: str
    computed: bool
    gridFrame: VastuMandalaProjectionDataGridFrame
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuMandalaProjectionData(_VastuMandalaProjectionDataOptional):
    cells: List[Dict[str, VastuJsonValue]]
    plotCentroid: List[float]
    bearingDeg: float
    sources: List[str]
    verified: bool

class _VastuMandalaReferenceDataOptional(TypedDict, total=False):
    zoneCount: int
    zones: List[VastuMandalaReferenceDataZonesItem]
    devataCount: int
    devatas: List[Dict[str, VastuJsonValue]]
    cells: List[VastuMandalaReferenceDataCellsItem]
    padaCount: int
    grid: Dict[str, VastuJsonValue]
    sources: List[str]
    system: str
    method: str
    note: str
    meta: Dict[str, VastuJsonValue]
    bearingDeg: float
    brahmasthanPadas: List[float]
    classBreakdown: Dict[str, VastuJsonValue]
    devataSource: str
    devataVerified: bool
    mandala: str
    plotCentroid: List[float]
    projected: bool
    tradition: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuMandalaReferenceData(_VastuMandalaReferenceDataOptional):
    verified: bool
    referenceVersion: str

class _VastuMeasurementUncertaintyOptional(TypedDict, total=False):
    coordinateUnits: Literal["m"]

class VastuMeasurementUncertainty(_VastuMeasurementUncertaintyOptional):
    pointResult: Dict[str, VastuJsonValue]
    results: List[VastuMeasurementUncertaintyResultsItem]
    stable: bool
    bounds: VastuMeasurementUncertaintyBounds
    rulesChanged: Literal[False]

class _VastuObstructionDataOptional(TypedDict, total=False):
    rangeClassification: str
    rangeSource: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuObstructionData(_VastuObstructionDataOptional):
    input: Dict[str, VastuJsonValue]
    matchedFeature: str
    effect: str
    rangeChecked: bool
    inRange: Optional[bool]
    houseHeightMultiples: Optional[float]
    verdict: str
    note: str
    source: str
    sources: List[str]
    verified: bool
    computed: bool
    classification: str

class _VastuOverallScoreDataOptional(TypedDict, total=False):
    basis: str
    formula: str
    gradeLabel: Optional[str]
    indexType: str
    input: Dict[str, VastuJsonValue]
    maxScore: float
    meta: Dict[str, VastuJsonValue]
    method: str
    scoreBreakdown: Dict[str, VastuJsonValue]
    system: str
    tradition: str
    verdict: Optional[str]
    notAssessed: List[VastuOverallScoreDataNotAssessedItem]
    scoreNote: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    receipt: VastuOverallScoreDataReceipt
    remedySteps: List[VastuRemedySteps]

class VastuOverallScoreData(_VastuOverallScoreDataOptional):
    score: Optional[float]
    grade: Optional[str]
    placements: List[VastuOverallScoreDataPlacementsItem]
    sources: List[Dict[str, VastuJsonValue]]
    verified: bool
    scoring: VastuOverallScoreDataScoring

class _VastuPlacementDataOptional(TypedDict, total=False):
    deityClassification: Literal["classical", "convention"]
    deitySource: str
    elementSource: str
    tradition: str
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuPlacementData(_VastuPlacementDataOptional):
    system: str
    method: str
    feature: str
    proposedZone: str
    verdict: str
    severity: str
    idealZones: List[str]
    acceptableZones: List[str]
    forbiddenZones: List[str]
    deity: str
    element: str
    elementVerified: bool
    principle: str
    reason: str
    remedy: Optional[str]
    remedyType: Optional[str]
    sources: List[Dict[str, VastuJsonValue]]
    verified: bool
    meta: Dict[str, VastuJsonValue]

class _VastuPlanAuditDataOptional(TypedDict, total=False):
    printReady: Dict[str, VastuJsonValue]
    tracedGeometry: VastuPlanAuditDataTracedGeometry
    gradeLabel: Optional[str]
    scoreDisclaimer: str
    artifact: VastuPlanAuditDataArtifact
    notAssessed: List[VastuPlanAuditDataNotAssessedItem]
    scoreNote: str
    warnings: List[Dict[str, VastuJsonValue]]
    uncertainty: VastuMeasurementUncertainty
    merchantCatalogId: str
    merchantCatalogRevision: int
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    receipt: VastuPlanAuditDataReceipt
    units: str
    inputUnits: str
    metresPerInputUnit: float
    gradeStatus: Literal["computed", "accepted", "provisional"]
    gradeReasons: List[str]
    directionalScoreStatus: Literal["computed", "needs_facing"]
    directionalScoreMessage: str
    fittings: List[VastuFittingRow]
    remedySteps: List[VastuRemedySteps]

class VastuPlanAuditData(_VastuPlanAuditDataOptional):
    system: str
    method: str
    input: Dict[str, VastuJsonValue]
    facing: Dict[str, VastuJsonValue]
    plotShape: Optional[Dict[str, VastuJsonValue]]
    overallScore: Optional[float]
    grade: Optional[str]
    summary: str
    zoneCompliance: List[Dict[str, VastuJsonValue]]
    roomByRoom: List[VastuPlanAuditDataRoomByRoomItem]
    defects: List[VastuPlanAuditDataDefectsItem]
    remedies: List[VastuPlanAuditDataRemediesItem]
    elementBalance: Dict[str, VastuJsonValue]
    sources: List[str]
    provenance: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]

class _VastuPlanConvertUnitsDataOptional(TypedDict, total=False):
    pricing: Dict[str, VastuJsonValue]
    units: str
    metresPerInputUnit: float

class VastuPlanConvertUnitsData(_VastuPlanConvertUnitsDataOptional):
    plan: Dict[str, VastuJsonValue]
    inputUnits: Literal["m", "ft", "mm", "in"]
    outputUnits: Literal["m", "ft", "mm", "in"]
    scaleFactor: float
    canonicalUnits: Literal["m"]

class _VastuPlanExportDxfDataOptional(TypedDict, total=False):
    pricing: Dict[str, VastuJsonValue]
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    units: str
    inputUnits: str
    metresPerInputUnit: float
    canonicalUnits: Literal["m"]

class VastuPlanExportDxfData(_VastuPlanExportDxfDataOptional):
    dxf: str
    contentType: str
    fileName: str
    version: str
    unitsCode: int
    trueNorthDeg: float
    zones: int
    roomCount: int
    openingCount: int
    dimensionCount: int
    findingCount: int
    needsReview: bool

class _VastuPlanExportIfcDataOptional(TypedDict, total=False):
    units: Literal["m"]
    pricing: Dict[str, VastuJsonValue]
    inputUnits: str
    metresPerInputUnit: float
    storeyCount: int
    storeys: List[VastuPlanExportIfcDataStoreysItem]

class VastuPlanExportIfcData(_VastuPlanExportIfcDataOptional):
    ifc: str
    schema: Literal["IFC4"]
    contentType: str
    fileName: str
    outputUnits: Literal["m", "ft", "mm", "in"]
    roomCount: int
    canonicalUnits: Literal["m"]

class _VastuPlanGenerateDataOptional(TypedDict, total=False):
    svg: str
    architecturalRooms: List[Dict[str, VastuJsonValue]]
    derivedRoomProgramme: List[Dict[str, VastuJsonValue]]
    input: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]
    method: str
    requirements: Dict[str, VastuJsonValue]
    roomProgrammeNote: str
    sources: List[Dict[str, VastuJsonValue]]
    system: str
    variantCount: float
    variantNote: str
    verified: bool
    floors: List[VastuPlanGenerateDataFloorsItem]
    core: Dict[str, VastuJsonValue]
    verticalChecks: List[Dict[str, VastuJsonValue]]
    floorNote: str
    warnings: List[VastuPlanGenerateDataWarningsItem]
    uncertainty: VastuMeasurementUncertainty
    merchantCatalogId: str
    merchantCatalogRevision: int
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    units: str
    inputUnits: str
    metresPerInputUnit: float
    plotRegion: VastuPlanGenerateDataPlotRegion

class VastuPlanGenerateData(_VastuPlanGenerateDataOptional):
    plot: Dict[str, VastuJsonValue]
    entrance: Dict[str, VastuJsonValue]
    rooms: List[Dict[str, VastuJsonValue]]
    mandala: Dict[str, VastuJsonValue]
    compliance: Dict[str, VastuJsonValue]
    openings: Dict[str, VastuJsonValue]
    variants: List[Dict[str, VastuJsonValue]]
    recommendedVariant: str

class _VastuPlanImportDataOptional(TypedDict, total=False):
    storeys: List[VastuPlanImportDataStoreysItem]
    warnings: List[VastuPlanImportDataWarningsItem]
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    units: Literal["m", "drawing-units"]
    inputUnits: Literal["m", "ft", "mm", "in"]
    metresPerInputUnit: float

class VastuPlanImportData(_VastuPlanImportDataOptional):
    plan: VastuPlanImportDataPlan
    north: VastuPlanImportDataNorth
    scale: VastuPlanImportDataScale
    dimensions: List[VastuPlanImportDataDimensionsItem]
    confidence: Dict[str, VastuJsonValue]
    needsReview: List[VastuPlanImportDataNeedsReviewItem]
    analysisReady: bool
    source: VastuPlanImportDataSource
    usage: VastuPlanImportDataUsage
    pricing: VastuPlanImportDataPricing

class _VastuPlanImportDxfDataOptional(TypedDict, total=False):
    pricing: Dict[str, VastuJsonValue]
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    units: str
    inputUnits: str
    metresPerInputUnit: float
    canonicalUnits: Literal["m"]
    storeys: List[VastuPlanImportDxfDataStoreysItem]
    warnings: List[VastuPlanImportDxfDataWarningsItem]

class VastuPlanImportDxfData(_VastuPlanImportDxfDataOptional):
    plan: VastuPlanImportDxfDataPlan
    mappingReport: List[VastuPlanImportDxfDataMappingReportItem]
    needsReview: bool
    reviewReasons: List[VastuPlanImportDxfDataReviewReasonsItem]

class _VastuPlanImportIfcDataOptional(TypedDict, total=False):
    pricing: Dict[str, VastuJsonValue]
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    units: str
    inputUnits: str
    metresPerInputUnit: float
    canonicalUnits: Literal["m"]

class VastuPlanImportIfcData(_VastuPlanImportIfcDataOptional):
    schema: str
    buildings: List[VastuPlanImportIfcDataBuildingsItem]
    storeys: List[VastuPlanImportIfcDataStoreysItem]
    trueNorthDeg: float
    mappingReport: List[VastuPlanImportIfcDataMappingReportItem]
    needsReview: bool
    reviewReasons: List[VastuPlanImportIfcDataReviewReasonsItem]

class _VastuPlanInstantReportDataOptional(TypedDict, total=False):
    reportNotMade: VastuPlanInstantReportDataReportNotMade

class VastuPlanInstantReportData(_VastuPlanInstantReportDataOptional):
    reading: Optional[VastuJsonValue]
    report: Optional[VastuJsonValue]
    charges: List[VastuPlanInstantReportDataChargesItem]

class _VastuPlanOptimizeDataOptional(TypedDict, total=False):
    svg: str
    compliance: Dict[str, VastuJsonValue]
    entrance: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]
    method: str
    openings: Dict[str, VastuJsonValue]
    plot: Dict[str, VastuJsonValue]
    sources: List[Dict[str, VastuJsonValue]]
    system: str
    verified: bool
    uncertainty: VastuMeasurementUncertainty
    unmetConstraints: List[Dict[str, VastuJsonValue]]
    initialConstraintViolations: List[Dict[str, VastuJsonValue]]
    feasible: bool
    search: Dict[str, VastuJsonValue]
    scoring: Dict[str, VastuJsonValue]
    merchantCatalogId: str
    merchantCatalogRevision: int
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    units: str
    inputUnits: str
    metresPerInputUnit: float
    plotRegion: VastuPlanOptimizeDataPlotRegion

class VastuPlanOptimizeData(_VastuPlanOptimizeDataOptional):
    before: Dict[str, VastuJsonValue]
    after: Dict[str, VastuJsonValue]
    improvement: Dict[str, VastuJsonValue]
    moves: List[Dict[str, VastuJsonValue]]
    mandala: Dict[str, VastuJsonValue]

class _VastuPlotAyadiDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    uncertainty: VastuMeasurementUncertainty
    meta: Dict[str, VastuJsonValue]

class VastuPlotAyadiData(_VastuPlotAyadiDataOptional):
    system: str
    method: str
    input: VastuPlotAyadiDataInput
    verdict: Literal["good", "acceptable", "mixed", "defective"]
    auspicious: bool
    guidance: str
    measures: VastuPlotAyadiDataMeasures
    sums: List[VastuPlotAyadiDataSumsItem]
    rules: List[VastuPlotAyadiDataRulesItem]
    failed: List[str]
    nearby: List[VastuPlotAyadiDataNearbyItem]
    notes: List[str]
    sources: List[str]
    verified: bool
    computed: bool
    classification: str

class _VastuPlotExtensionsCutsDataOptional(TypedDict, total=False):
    actualPlotArea: float
    areaEfficiency: float
    idealRectangleArea: float
    input: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]
    method: str
    provenance: Dict[str, VastuJsonValue]
    summary: str
    system: str
    verdict: str
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuPlotExtensionsCutsData(_VastuPlotExtensionsCutsDataOptional):
    directions: List[Dict[str, VastuJsonValue]]
    extensions: List[str]
    cuts: List[str]
    severeCuts: List[str]
    sources: List[str]
    verified: bool

class _VastuPlotFromSurveyDataOptional(TypedDict, total=False):
    pricing: VastuPlotFromSurveyDataPricing
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuPlotFromSurveyData(_VastuPlotFromSurveyDataOptional):
    method: Literal["plot-from-survey"]
    sourceCrs: str
    sourceUnits: str
    coordinateOrder: str
    frame: Dict[str, VastuJsonValue]
    plotPolygon: List[List[float]]
    controlPoints: List[Dict[str, VastuJsonValue]]
    areaM2: float
    gridConvergenceDeg: float
    boundaryGridConvergenceDeg: List[float]
    trueNorthGridBearingDeg: float
    maxDistanceFromOriginM: float

class _VastuPlotOrientationDataOptional(TypedDict, total=False):
    auspicious: bool
    deity: str
    facingSanskrit: str
    gradeProvenance: Dict[str, VastuJsonValue]
    input: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]
    method: str
    note: str
    provenance: Dict[str, VastuJsonValue]
    system: str
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuPlotOrientationData(_VastuPlotOrientationDataOptional):
    facing: str
    grade: str
    doorPadaScheme: Dict[str, VastuJsonValue]
    sources: List[str]
    verified: bool

class _VastuPlotRatioDataOptional(TypedDict, total=False):
    rectangular: Literal[False]
    fillRatio: float
    ratioScope: str
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuPlotRatioData(_VastuPlotRatioDataOptional):
    length: float
    width: float
    units: str
    unitsNote: str
    lengthM: Optional[float]
    widthM: Optional[float]
    ratio: float
    category: str
    acceptable: bool
    remedy: Optional[str]
    classicalSource: str
    sources: List[str]
    verified: bool
    boundingFrame: Literal["longest-edge-aligned"]

class _VastuPlotShapeDataOptional(TypedDict, total=False):
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuPlotShapeData(_VastuPlotShapeDataOptional):
    shape: str
    vertices: int
    area: float
    bboxArea: float
    fillRatio: float
    vastuGrade: str
    notes: str
    classicalSource: str
    sources: List[str]
    verified: bool
    boundingFrame: Literal["longest-edge-aligned"]

class _VastuPlotSlopeDataOptional(TypedDict, total=False):
    verdict: str
    remedy: Optional[str]
    auspicious: bool
    effect: str
    effectProvenance: Dict[str, VastuJsonValue]
    idealRule: str
    idealRuleProvenance: Dict[str, VastuJsonValue]
    input: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]
    method: str
    provenance: Dict[str, VastuJsonValue]
    remedyType: Optional[str]
    system: str
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuPlotSlopeData(_VastuPlotSlopeDataOptional):
    downSlopeDirection: str
    classicalReference: Dict[str, VastuJsonValue]
    sources: List[str]
    verified: bool

class VastuPortfolioAnalyticsData(TypedDict):
    fromEpoch: int
    toEpoch: int
    account: VastuPortfolioAnalyticsDataAccount
    byTag: Dict[str, VastuJsonValue]

class VastuPortfolioBudgetsGetData(TypedDict):
    dimensions: Dict[str, VastuJsonValue]
    period: Literal["lifetime"]

class VastuPortfolioBudgetsSetData(TypedDict):
    scope: VastuPortfolioBudgetsSetDataScope
    capUsd: Optional[str]
    period: Literal["lifetime"]

class VastuPortfolioCompareData(TypedDict):
    properties: List[VastuPortfolioCompareDataPropertiesItem]
    comparableGroups: Dict[str, VastuJsonValue]
    crossRulesetRanking: Literal[False]

class VastuPortfolioSearchData(TypedDict):
    properties: List[VastuPortfolioSearchDataPropertiesItem]
    total: int
    nextCursor: Optional[str]

class VastuPortfolioUsageData(TypedDict):
    fromEpoch: int
    toEpoch: int
    retentionDays: int
    groups: List[VastuPortfolioUsageDataGroupsItem]

class VastuPortfolioUsageExportData(TypedDict):
    csv: str
    filename: str
    contentType: str

class VastuPropertiesActivityExportData(TypedDict):
    events: List[VastuPropertiesActivityExportDataEventsItem]
    nextCursor: Optional[int]
    format: Literal["jsonl"]
    content: str

class VastuPropertiesActivityListData(TypedDict):
    events: List[VastuPropertiesActivityListDataEventsItem]
    nextCursor: Optional[int]

class VastuPropertiesCollaborationCommentData(TypedDict):
    comment: VastuPropertiesCollaborationCommentDataComment

class VastuPropertiesCollaborationGetData(TypedDict):
    property: VastuPropertiesCollaborationGetDataProperty
    comments: List[VastuPropertiesCollaborationGetDataCommentsItem]
    reviews: List[VastuPropertiesCollaborationGetDataReviewsItem]

class VastuPropertiesCollaborationInviteData(TypedDict):
    invitationId: str
    status: Literal["pending", "accepted"]

class VastuPropertiesCollaborationMembersData(TypedDict):
    members: Dict[str, VastuJsonValue]

class VastuPropertiesCollaborationReviewData(TypedDict):
    review: VastuPropertiesCollaborationReviewDataReview

class _VastuPropertiesCollaborationRevokeDataOptional(TypedDict, total=False):
    accountId: str
    invitationId: str

class VastuPropertiesCollaborationRevokeData(_VastuPropertiesCollaborationRevokeDataOptional):
    revoked: bool

class VastuPropertiesCollaborationUpdateData(TypedDict):
    property: VastuPropertiesCollaborationUpdateDataProperty

class _VastuPropertiesCreateDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuPropertiesCreateData(_VastuPropertiesCreateDataOptional):
    propertyId: str
    ownerId: str
    ids: VastuPropertiesCreateDataIds
    title: str
    data: Dict[str, VastuJsonValue]
    retentionDays: int
    expiresAtEpoch: int
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]
    archiveTier: Optional[VastuPropertiesCreateDataArchiveTier]
    externalId: Optional[str]
    createdAtEpoch: int
    updatedAtEpoch: int
    contentHash: str

class _VastuPropertiesDeleteDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    erasureStatus: Literal["pending", "completed"]
    erasureReceipt: VastuPropertiesDeleteDataErasureReceipt
    retryAfterEpoch: int
    exportDeleted: bool
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]
    revisionId: str
    replayed: bool
    receiptId: str
    receiptStatus: Literal["pending", "completed"]
    readReceipt: str

class VastuPropertiesDeleteData(_VastuPropertiesDeleteDataOptional):
    propertyId: str
    deleted: bool

class _VastuPropertiesGetDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuPropertiesGetData(_VastuPropertiesGetDataOptional):
    propertyId: str
    ownerId: str
    ids: VastuPropertiesGetDataIds
    title: str
    data: Dict[str, VastuJsonValue]
    retentionDays: int
    expiresAtEpoch: int
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]
    archiveTier: Optional[VastuPropertiesGetDataArchiveTier]
    externalId: Optional[str]
    createdAtEpoch: int
    updatedAtEpoch: int
    contentHash: str

class _VastuPropertiesLinkScanDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuPropertiesLinkScanData(_VastuPropertiesLinkScanDataOptional):
    propertyId: str
    ownerId: str
    ids: VastuPropertiesLinkScanDataIds
    title: str
    data: Dict[str, VastuJsonValue]
    retentionDays: int
    expiresAtEpoch: int
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]
    archiveTier: Optional[VastuPropertiesLinkScanDataArchiveTier]
    externalId: Optional[str]
    createdAtEpoch: int
    updatedAtEpoch: int
    contentHash: str

class _VastuPropertiesListDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuPropertiesListData(_VastuPropertiesListDataOptional):
    properties: List[VastuPropertiesListDataPropertiesItem]
    nextCursor: Optional[str]

class _VastuPropertiesUpdateDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuPropertiesUpdateData(_VastuPropertiesUpdateDataOptional):
    propertyId: str
    ownerId: str
    ids: VastuPropertiesUpdateDataIds
    title: str
    data: Dict[str, VastuJsonValue]
    retentionDays: int
    expiresAtEpoch: int
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]
    archiveTier: Optional[VastuPropertiesUpdateDataArchiveTier]
    externalId: Optional[str]
    createdAtEpoch: int
    updatedAtEpoch: int
    contentHash: str

class _VastuQuoteCalculateDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuQuoteCalculateData(_VastuQuoteCalculateDataOptional):
    workflowId: str
    currency: Literal["USD"]
    subtotal: str
    total: str
    lineItems: List[VastuQuoteCalculateDataLineItemsItem]
    explanation: str

class _VastuReceiptVerifyDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuReceiptVerifyData(_VastuReceiptVerifyDataOptional):
    valid: Literal[True]
    receipt: VastuReceiptVerifyDataReceipt
    inputMatched: Optional[bool]
    charged: Literal[0]

class _VastuRemediationTaskDataOptional(TypedDict, total=False):
    assignee: Optional[str]
    dueDate: Optional[str]
    evidence: List[VastuRemediationTaskDataEvidenceItem]
    createdAt: int
    updatedAt: int
    completedAt: Optional[int]
    reassessment: Dict[str, VastuJsonValue]
    reassessmentLink: VastuRemediationTaskDataReassessmentLink
    history: List[Dict[str, VastuJsonValue]]

class VastuRemediationTaskData(_VastuRemediationTaskDataOptional):
    taskId: str
    reportRef: str
    findingRef: str
    remedyKey: str
    title: str
    status: Literal["pending", "in_progress", "completed", "cancelled"]

class _VastuRemedyComparisonDataOptional(TypedDict, total=False):
    meta: Dict[str, VastuJsonValue]
    method: str
    system: str
    tradition: str
    verified: bool
    notAssessed: List[VastuRemedyComparisonDataNotAssessedItem]
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    remedySteps: List[VastuRemedySteps]

class VastuRemedyComparisonData(_VastuRemedyComparisonDataOptional):
    before: VastuRemedyComparisonDataBefore
    after: VastuRemedyComparisonDataAfter
    scoreDelta: Optional[float]
    scoring: Dict[str, VastuJsonValue]
    verdict: Optional[str]
    remediesApplied: List[Dict[str, VastuJsonValue]]
    roomChanges: List[Dict[str, VastuJsonValue]]
    sources: List[str]

class VastuRemedySteps(TypedDict):
    code: str
    room: Optional[str]
    zone: Literal["NE", "N", "NW", "W", "SW", "S", "SE", "E", "CENTER"]
    steps: List[VastuRemedyStepsStepsItem]
    remedyClassification: Literal["convention"]
    remedySource: str

class _VastuRoadOrientationDataOptional(TypedDict, total=False):
    chaturMukhi: bool
    hasNorthOrEastRoad: bool
    input: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]
    method: str
    provenance: Dict[str, VastuJsonValue]
    summary: str
    system: str
    verdict: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuRoadOrientationData(_VastuRoadOrientationDataOptional):
    roadAnalysis: List[Dict[str, VastuJsonValue]]
    beneficRoads: List[str]
    cautionRoads: List[str]
    veedhiShoola: Dict[str, VastuJsonValue]
    sources: List[str]
    verified: bool

class _VastuRoomDataOptional(TypedDict, total=False):
    storageType: str
    placementVerified: bool
    guidanceClassification: Optional[str]
    uncertainty: VastuMeasurementUncertainty
    roomTypeApplied: Literal["master_bedroom", "bedroom", "guest", "children"]
    roomTypeDefaulted: bool
    roomTypeNote: str
    merchantCatalogId: str
    merchantCatalogRevision: int
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    remedySteps: List[VastuRemedySteps]

class VastuRoomData(_VastuRoomDataOptional):
    system: str
    method: str
    room: str
    placement: Dict[str, VastuJsonValue]
    verdict: str
    severity: str
    idealZones: List[str]
    acceptableZones: List[str]
    forbiddenZones: List[str]
    defect: Optional[Dict[str, VastuJsonValue]]
    remedy: Optional[str]
    remedyType: Optional[str]
    guidance: Optional[str]
    citation: Dict[str, VastuJsonValue]
    verified: bool
    meta: Dict[str, VastuJsonValue]

class _VastuRuleVersionsDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuRuleVersionsData(_VastuRuleVersionsDataOptional):
    currentVersion: str
    retainedVersions: int
    versions: List[str]
    scope: str
    scoringVersion: str

class _VastuScanStoredDataOptional(TypedDict, total=False):
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    auditStatus: VastuScanStoredDataAuditStatus

class VastuScanStoredData(_VastuScanStoredDataOptional):
    schemaVersion: Literal[1]
    propertyId: str
    snapshot: VastuJsonValue
    audit: VastuJsonValue
    scanQuality: Optional[VastuJsonValue]
    captureVerification: Literal["unverified-caller-input"]
    geometryUnits: Literal["metres"]
    assessmentNote: str

class _VastuScansDeleteDataOptional(TypedDict, total=False):
    previewNote: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    propertyId: Optional[str]
    settlement: str
    alreadyDeleted: bool
    receiptId: str
    deletionReceipt: VastuScansDeleteDataDeletionReceipt

class VastuScansDeleteData(_VastuScansDeleteDataOptional):
    scanId: str
    deleted: bool
    deletionScope: str
    persistence: Literal["account-store", "preview-only"]

class _VastuScansListDataOptional(TypedDict, total=False):
    paginationNote: str
    previewNote: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuScansListData(_VastuScansListDataOptional):
    scans: List[VastuJsonValue]
    nextCursor: Optional[str]
    persistence: Literal["account-store", "preview-only"]

class _VastuScansRetrieveDataOptional(TypedDict, total=False):
    previewNote: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    remedySteps: List[VastuRemedySteps]

class VastuScansRetrieveData(_VastuScansRetrieveDataOptional):
    scan: VastuJsonValue
    persistence: Literal["account-store", "preview-only"]

class _VastuScansSaveDataOptional(TypedDict, total=False):
    retentionNote: str
    previewNote: str
    deviceAttestation: VastuJsonValue
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    remedySteps: List[VastuRemedySteps]

class VastuScansSaveData(_VastuScansSaveDataOptional):
    scan: VastuJsonValue
    replayed: bool
    persistence: Literal["account-store", "preview-only"]

class _VastuScansTimelapseDataOptional(TypedDict, total=False):
    previewNote: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuScansTimelapseData(_VastuScansTimelapseDataOptional):
    propertyId: str
    scans: List[VastuJsonValue]
    comparisonNote: str
    physicalChangeVerified: Literal[False]
    persistence: Literal["account-store", "preview-only"]

class _VastuSingleRoomAuditDataOptional(TypedDict, total=False):
    gradedAs: List[VastuSingleRoomAuditDataGradedAsItem]
    remedyKey: Optional[str]
    remedyParams: Dict[str, VastuJsonValue]
    remedyClassification: Optional[str]
    remedySource: Optional[str]
    merchantCatalogId: str
    merchantCatalogRevision: int
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    remedySteps: List[VastuRemedySteps]

class VastuSingleRoomAuditData(_VastuSingleRoomAuditDataOptional):
    input: Dict[str, VastuJsonValue]
    compliance: str
    severity: str
    recommendedZone: Optional[str]
    remedy: str
    sources: List[str]
    verified: bool
    computed: bool
    classification: str

class _VastuSpecializedAuditDataOptional(TypedDict, total=False):
    buildingDirection: Dict[str, VastuJsonValue]
    notAssessed: List[VastuSpecializedAuditDataNotAssessedItem]
    scoreNote: str
    uncertainty: VastuMeasurementUncertainty
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    receipt: VastuSpecializedAuditDataReceipt
    remedySteps: List[VastuRemedySteps]

class VastuSpecializedAuditData(_VastuSpecializedAuditDataOptional):
    system: str
    method: str
    buildingType: str
    score: Optional[float]
    grade: Optional[str]
    scoringBasis: str
    auditedRooms: int
    idealCount: int
    compliantCount: int
    defectCount: int
    findings: List[VastuSpecializedAuditDataFindingsItem]
    remedies: List[Dict[str, VastuJsonValue]]
    unknownRooms: List[Dict[str, VastuJsonValue]]
    sources: List[str]
    provenance: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]

class _VastuSunPathDataOptional(TypedDict, total=False):
    sunriseUtc: str
    sunriseAzimuthDeg: float
    solarNoonUtc: str
    solarNoonAzimuthDeg: float
    solarNoonElevationDeg: float
    sunsetUtc: str
    sunsetAzimuthDeg: float
    declinationDeg: float
    dayStatus: Literal["normal", "polarDay", "polarNight"]
    note: str
    noonUtc: str
    noonElevationDeg: float
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuSunPathData(_VastuSunPathDataOptional):
    input: VastuSunPathDataInput
    arc: List[Dict[str, VastuJsonValue]]
    sources: List[str]
    verified: bool

class _VastuTimingDataOptional(TypedDict, total=False):
    foundationRite: Dict[str, VastuJsonValue]
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuTimingData(_VastuTimingDataOptional):
    system: str
    method: str
    activity: str
    input: Dict[str, VastuJsonValue]
    summary: Dict[str, VastuJsonValue]
    auspiciousDates: List[Dict[str, VastuJsonValue]]
    meta: Dict[str, VastuJsonValue]
    guidance: Dict[str, VastuJsonValue]

class _VastuWallAnalysisDataOptional(TypedDict, total=False):
    idealOrdering: str
    input: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]
    method: str
    principle: str
    system: str
    tradition: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuWallAnalysisData(_VastuWallAnalysisDataOptional):
    idealWalls: List[Dict[str, VastuJsonValue]]
    observedAnalysis: Optional[Dict[str, VastuJsonValue]]
    sources: List[Dict[str, VastuJsonValue]]
    verified: bool

class _VastuWorkflowDataOptional(TypedDict, total=False):
    mutationId: str
    contentHash: str
    expiresAt: int
    updatedAt: int
    deleted: bool
    data: VastuWorkflowDataData
    remedies: List[VastuWorkflowDataRemediesItem]
    merchantCatalogId: str
    merchantCatalogRevision: int

class VastuWorkflowData(_VastuWorkflowDataOptional):
    revision: int

class _VastuWorkspaceDataOptional(TypedDict, total=False):
    record: Dict[str, VastuJsonValue]
    replayed: bool
    records: List[Dict[str, VastuJsonValue]]
    id: str
    title: str
    expiresAt: int
    reset: bool
    deletedRecords: int
    payload: str
    headers: Dict[str, VastuJsonValue]
    deliveryMode: str
    retentionDays: int
    maxRecords: int
    html: str
    svg: str

class VastuWorkspaceData(_VastuWorkspaceDataOptional):
    pass

class _VastuZoneReferenceDataOptional(TypedDict, total=False):
    system: str
    method: str
    note: str
    tradition: str
    meta: Dict[str, VastuJsonValue]
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]

class VastuZoneReferenceData(_VastuZoneReferenceDataOptional):
    zoneCount: int
    zones: List[Dict[str, VastuJsonValue]]
    verified: bool
    referenceVersion: str

class _VastuZoneWiseScoreDataOptional(TypedDict, total=False):
    basis: str
    indexType: str
    input: Dict[str, VastuJsonValue]
    meta: Dict[str, VastuJsonValue]
    method: str
    strongestZone: Optional[str]
    system: str
    tradition: str
    weakestZone: Optional[str]
    zoneWeightingNote: str
    notAssessed: List[VastuZoneWiseScoreDataNotAssessedItem]
    scoreNote: str
    rulesVersion: Literal["vastu-rules-2026-09-23", "vastu-rules-2026-10-04", "vastu-rules-2026-10-18", "vastu-rules-2026-10-20"]
    receipt: VastuZoneWiseScoreDataReceipt
    remedySteps: List[VastuRemedySteps]

class VastuZoneWiseScoreData(_VastuZoneWiseScoreDataOptional):
    zones: List[VastuZoneWiseScoreDataZonesItem]
    sources: List[Dict[str, VastuJsonValue]]
    verified: bool
    overallGrade: Optional[str]
    overallScore: Optional[float]
    scoring: VastuZoneWiseScoreDataScoring
