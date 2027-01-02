"""Vastu: properties, portfolios, archives, remediation and merchant catalogs."""

from __future__ import annotations

from typing import Literal, Optional, cast

from .._lazy_shapes import _shapes
from .vastu_contracts import VastuOperation
from .vastu_operation import _VastuOperationCalls


class _VastuPropertyCalls(_VastuOperationCalls):
    """Vastu: properties, portfolios, archives, remediation and merchant catalogs."""

    def vastu_portfolio_search(self, params: _shapes.VastuPortfolioSearchRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioSearchResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_SEARCH, params, idempotency_key=idempotency_key)

    def vastu_portfolio_compare(self, params: _shapes.VastuPortfolioCompareRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioCompareResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_COMPARE, params, idempotency_key=idempotency_key)

    def vastu_portfolio_analytics(self, params: _shapes.VastuPortfolioAnalyticsRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioAnalyticsResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_ANALYTICS, params, idempotency_key=idempotency_key)

    def vastu_portfolio_usage(self, params: _shapes.VastuPortfolioUsageRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioUsageResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_USAGE, params, idempotency_key=idempotency_key)

    def vastu_portfolio_usage_export(self, params: _shapes.VastuPortfolioUsageExportRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioUsageExportResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_USAGE_EXPORT, params, idempotency_key=idempotency_key)

    def vastu_portfolio_budgets_set(self, params: _shapes.VastuPortfolioBudgetsSetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioBudgetsSetResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_BUDGETS_SET, params, idempotency_key=idempotency_key)

    def vastu_portfolio_budgets_get(self, params: _shapes.VastuPortfolioBudgetsGetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPortfolioBudgetsGetResponse:
        return self.vastu_operation(VastuOperation.PORTFOLIO_BUDGETS_GET, params, idempotency_key=idempotency_key)
    def vastu_drawing_sheet(self, params: _shapes.VastuDrawingSheetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuDrawingSheetResponse:
        return cast("_shapes.VastuDrawingSheetResponse", self._request("POST", "/v2/vastu/report/drawing-sheet", data=dict(params), idempotency_key=idempotency_key))

    def vastu_workspace(self, operation: Literal["properties", "jobs", "get", "list", "reset", "webhook", "report"], params: Optional[_shapes.VastuWorkspaceRequest] = None) -> _shapes.VastuWorkspaceResponse:
        if operation not in ("properties", "jobs", "get", "list", "reset", "webhook", "report"):
            raise ValueError("Unknown workspace operation")
        return cast("_shapes.VastuWorkspaceResponse", self._request("POST", f"/sandbox/v2/vastu/workspace/{operation}", data=dict(params or {})))

    def vastu_properties_create(self, params: _shapes.VastuPropertiesCreateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCreateResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_CREATE, params, idempotency_key=idempotency_key)

    def vastu_properties_update(self, params: _shapes.VastuPropertiesUpdateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesUpdateResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_UPDATE, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_get(self, params: _shapes.VastuPropertiesCollaborationGetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationGetResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_GET, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_invite(self, params: _shapes.VastuPropertiesCollaborationInviteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationInviteResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_INVITE, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_revoke(self, params: _shapes.VastuPropertiesCollaborationRevokeRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationRevokeResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_REVOKE, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_members(self, params: _shapes.VastuPropertiesCollaborationMembersRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationMembersResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_MEMBERS, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_comment(self, params: _shapes.VastuPropertiesCollaborationCommentRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationCommentResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_COMMENT, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_review(self, params: _shapes.VastuPropertiesCollaborationReviewRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationReviewResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_REVIEW, params, idempotency_key=idempotency_key)

    def vastu_properties_collaboration_update(self, params: _shapes.VastuPropertiesCollaborationUpdateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesCollaborationUpdateResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_COLLABORATION_UPDATE, params, idempotency_key=idempotency_key)

    def vastu_properties_activity_list(self, params: _shapes.VastuPropertiesActivityListRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesActivityListResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_ACTIVITY_LIST, params, idempotency_key=idempotency_key)

    def vastu_properties_activity_export(self, params: _shapes.VastuPropertiesActivityExportRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesActivityExportResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_ACTIVITY_EXPORT, params, idempotency_key=idempotency_key)

    def vastu_properties_get(self, params: _shapes.VastuPropertiesGetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesGetResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_GET, params, idempotency_key=idempotency_key)

    def vastu_properties_list(self, params: _shapes.VastuPropertiesListRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesListResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_LIST, params, idempotency_key=idempotency_key)

    def vastu_properties_delete(self, params: _shapes.VastuPropertiesDeleteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesDeleteResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_DELETE, params, idempotency_key=idempotency_key)

    def vastu_properties_link_scan(self, params: _shapes.VastuPropertiesLinkScanRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPropertiesLinkScanResponse:
        return self.vastu_operation(VastuOperation.PROPERTIES_LINK_SCAN, params, idempotency_key=idempotency_key)

    def vastu_archive_tier(self, params: _shapes.VastuArchiveTierRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArchiveTierResponse:
        return self.vastu_operation(VastuOperation.ARCHIVE_TIER, params, idempotency_key=idempotency_key)

    def vastu_archive_export(self, params: _shapes.VastuArchiveExportRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArchiveExportResponse:
        return self.vastu_operation(VastuOperation.ARCHIVE_EXPORT, params, idempotency_key=idempotency_key)

    def vastu_archive_delete(self, params: _shapes.VastuArchiveDeleteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArchiveDeleteResponse:
        return self.vastu_operation(VastuOperation.ARCHIVE_DELETE, params, idempotency_key=idempotency_key)

    def vastu_archive_summary(self, params: _shapes.VastuArchiveSummaryRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArchiveSummaryResponse:
        return self.vastu_operation(VastuOperation.ARCHIVE_SUMMARY, params, idempotency_key=idempotency_key)

    def vastu_feed_listings(self, params: _shapes.VastuFeedListingsRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuFeedListingsResponse:
        return self.vastu_operation(VastuOperation.FEED_LISTINGS, params, idempotency_key=idempotency_key)

    def vastu_quote_calculate(self, params: _shapes.VastuQuoteCalculateRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuQuoteCalculateResponse:
        return self.vastu_operation(VastuOperation.QUOTE_CALCULATE, params, idempotency_key=idempotency_key)

    def vastu_remediation_tasks_upsert(self, params: _shapes.VastuRemediationTasksUpsertRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRemediationTasksUpsertResponse:
        return self.vastu_operation(VastuOperation.REMEDIATION_TASKS_UPSERT, params, idempotency_key=idempotency_key)

    def vastu_remediation_tasks_list(self, params: _shapes.VastuRemediationTasksListRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRemediationTasksListResponse:
        return self.vastu_operation(VastuOperation.REMEDIATION_TASKS_LIST, params, idempotency_key=idempotency_key)

    def vastu_remediation_tasks_delete(self, params: _shapes.VastuRemediationTasksDeleteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRemediationTasksDeleteResponse:
        return self.vastu_operation(VastuOperation.REMEDIATION_TASKS_DELETE, params, idempotency_key=idempotency_key)

    def vastu_remediation_reassess(self, params: _shapes.VastuRemediationReassessRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuRemediationReassessResponse:
        return self.vastu_operation(VastuOperation.REMEDIATION_REASSESS, params, idempotency_key=idempotency_key)

    def vastu_merchant_catalog_upload(self, params: _shapes.VastuMerchantCatalogUploadRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMerchantCatalogUploadResponse:
        return self.vastu_operation(VastuOperation.MERCHANT_CATALOG_UPLOAD, params, idempotency_key=idempotency_key)

    def vastu_merchant_catalog_get(self, params: _shapes.VastuMerchantCatalogGetRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMerchantCatalogGetResponse:
        return self.vastu_operation(VastuOperation.MERCHANT_CATALOG_GET, params, idempotency_key=idempotency_key)

    def vastu_merchant_catalog_delete(self, params: _shapes.VastuMerchantCatalogDeleteRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMerchantCatalogDeleteResponse:
        return self.vastu_operation(VastuOperation.MERCHANT_CATALOG_DELETE, params, idempotency_key=idempotency_key)

    def vastu_merchant_remedies(self, params: _shapes.VastuMerchantRemediesRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuMerchantRemediesResponse:
        return self.vastu_operation(VastuOperation.MERCHANT_REMEDIES, params, idempotency_key=idempotency_key)
