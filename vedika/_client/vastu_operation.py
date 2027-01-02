"""Any Vastu operation by its route, typed by the route."""

from __future__ import annotations

from typing import Any, Dict, Literal, Mapping, Optional, cast, overload

from .._lazy_shapes import VastuJsonValue, _shapes
from .._url_safety import _path_segment
from .transport import _ClientBase
from .vastu_contracts import VastuOperation, _VASTU_JOB_PATH, _is_vastu_get_path, _vastu_job_id


class _VastuOperationCalls(_ClientBase):
    """Any Vastu operation by its route, typed by the route."""

    def vastu(self, op: str, params: Dict[str, Any], *, idempotency_key: Optional[str] = None) -> Dict[str, Any]:
        """Any Vastu operation by its path suffix under `/v2/astrology/vastu/`.

        Generic escape hatch for the long tail of the 149 operations.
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
        # The method comes from the operation contracts: GET routes (and the one
        # that takes both) go as GET with a query, everything else as POST.
        if _is_vastu_get_path(path):
            return self._request(
                "GET", f"/v2/astrology/vastu/{_path_segment('op', path, route=True)}", params=params, idempotency_key=idempotency_key
            )
        return self._request(
            "POST", f"/v2/astrology/vastu/{_path_segment('op', path, route=True)}", data=params, idempotency_key=idempotency_key
        )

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
    def vastu_operation(self, operation: Literal[VastuOperation.PLOT_AYADI], params: _shapes.VastuPlotAyadiRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlotAyadiResponse: ...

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

    @overload
    def vastu_operation(self, operation: Literal[VastuOperation.AR_CAPTURE_MERGE], params: _shapes.VastuArCaptureMergeRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArCaptureMergeResponse: ...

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
        params: Optional[Mapping[str, VastuJsonValue]] = None,
        *,
        idempotency_key: Optional[str] = None,
    ) -> _shapes.VastuAnyResponse:
        """Call one entry from the exact OpenAPI-derived operation contract map.

        Each overload supplies its operation-specific request and response type.
        """
        if params is None:
            payload: Dict[str, VastuJsonValue] = {}
        elif isinstance(params, Mapping):
            payload = dict(params)
        else:
            raise TypeError("Vastu request body must be a mapping")
        path = operation.value
        if "{id}" in path:
            raise ValueError(f"{path} carries a job id; use vastu_job_status, vastu_job_results or vastu_job_cancel")
        if _is_vastu_get_path(path):
            result = self._request("GET", f"/v2/astrology/vastu/{_path_segment('op', path, route=True)}", params=payload, idempotency_key=idempotency_key)
        else:
            result = self._request("POST", f"/v2/astrology/vastu/{_path_segment('op', path, route=True)}", data=payload, idempotency_key=idempotency_key)
        return cast("_shapes.VastuAnyResponse", result)
