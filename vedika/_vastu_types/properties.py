"""Vastu: saved properties, their archive and the shared workspace."""

from __future__ import annotations

from typing import Dict, List, Literal, TypedDict

from .shared import VastuBilling, VastuCommerceBilling, VastuJsonValue
from .response_data import (  # noqa: F401
    VastuArchiveDeleteData, VastuArchiveExportData, VastuArchiveSummaryData, VastuArchiveTierData,
    VastuPropertiesActivityExportData, VastuPropertiesActivityListData, VastuPropertiesCollaborationCommentData,
    VastuPropertiesCollaborationGetData, VastuPropertiesCollaborationInviteData,
    VastuPropertiesCollaborationMembersData, VastuPropertiesCollaborationReviewData,
    VastuPropertiesCollaborationRevokeData, VastuPropertiesCollaborationUpdateData, VastuPropertiesCreateData,
    VastuPropertiesDeleteData, VastuPropertiesGetData, VastuPropertiesLinkScanData, VastuPropertiesListData,
    VastuPropertiesUpdateData, VastuWorkspaceData,
)


class _VastuWorkspaceResponseOptional(TypedDict, total=False):
    billing: Dict[str, VastuJsonValue]

class VastuWorkspaceResponse(_VastuWorkspaceResponseOptional):
    success: bool
    data: VastuWorkspaceData
    mode: Literal["sandbox"]

class _VastuWorkspaceRequestDrawingTitleBlockOptional(TypedDict, total=False):
    drawingNumber: str
    revision: str
    date: str

class VastuWorkspaceRequestDrawingTitleBlock(_VastuWorkspaceRequestDrawingTitleBlockOptional):
    project: str
    architect: str

class _VastuWorkspaceRequestDrawingFieldEvidenceItemOptional(TypedDict, total=False):
    note: str
    roomId: str
    imageDataUrl: str

class VastuWorkspaceRequestDrawingFieldEvidenceItem(_VastuWorkspaceRequestDrawingFieldEvidenceItemOptional):
    label: str

class _VastuWorkspaceRequestDrawingOptional(TypedDict, total=False):
    paperSize: str
    scaleDenominator: int
    format: str
    zoneOverlay: bool
    dimensions: bool
    fieldEvidence: List[VastuWorkspaceRequestDrawingFieldEvidenceItem]

class VastuWorkspaceRequestDrawing(_VastuWorkspaceRequestDrawingOptional):
    plan: Dict[str, VastuJsonValue]
    titleBlock: VastuWorkspaceRequestDrawingTitleBlock

class _VastuWorkspaceRequestOptional(TypedDict, total=False):
    propertyId: str
    jobId: str
    idempotencyKey: str
    title: str
    input: Dict[str, VastuJsonValue]
    outcome: str
    webhookSecret: str
    drawing: VastuWorkspaceRequestDrawing

class VastuWorkspaceRequest(_VastuWorkspaceRequestOptional):
    pass

class VastuPropertiesCreateRequestIds(TypedDict):
    project: str
    building: str
    unit: str
    floor: str
    revision: str

class _VastuPropertiesCreateRequestOptional(TypedDict, total=False):
    tenantRef: str
    propertyId: str
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]
    externalId: str

class VastuPropertiesCreateRequest(_VastuPropertiesCreateRequestOptional):
    ids: VastuPropertiesCreateRequestIds
    title: str
    data: Dict[str, VastuJsonValue]
    retentionDays: int

class VastuPropertiesUpdateRequestIds(TypedDict):
    project: str
    building: str
    unit: str
    floor: str
    revision: str

class _VastuPropertiesUpdateRequestOptional(TypedDict, total=False):
    tenantRef: str
    linkedScanIds: List[str]
    linkedAssessmentIds: List[str]
    externalId: str

class VastuPropertiesUpdateRequest(_VastuPropertiesUpdateRequestOptional):
    propertyId: str
    ids: VastuPropertiesUpdateRequestIds
    title: str
    data: Dict[str, VastuJsonValue]
    retentionDays: int

class _VastuPropertiesCollaborationGetRequestOptional(TypedDict, total=False):
    ownerId: str

class VastuPropertiesCollaborationGetRequest(_VastuPropertiesCollaborationGetRequestOptional):
    propertyId: str

class VastuPropertiesCollaborationGetResponse(TypedDict):
    success: Literal[True]
    data: VastuPropertiesCollaborationGetData
    billing: VastuBilling

class _VastuPropertiesCollaborationInviteRequestOptional(TypedDict, total=False):
    ownerId: str
    accountId: str
    email: str
    accept: bool

class VastuPropertiesCollaborationInviteRequest(_VastuPropertiesCollaborationInviteRequestOptional):
    propertyId: str
    role: Literal["viewer", "editor", "reviewer"]

class VastuPropertiesCollaborationInviteResponse(TypedDict):
    success: Literal[True]
    data: VastuPropertiesCollaborationInviteData
    billing: VastuBilling

class _VastuPropertiesCollaborationRevokeRequestOptional(TypedDict, total=False):
    ownerId: str
    accountId: str
    invitationId: str

class VastuPropertiesCollaborationRevokeRequest(_VastuPropertiesCollaborationRevokeRequestOptional):
    propertyId: str

class VastuPropertiesCollaborationRevokeResponse(TypedDict):
    success: Literal[True]
    data: VastuPropertiesCollaborationRevokeData
    billing: VastuBilling

class _VastuPropertiesCollaborationMembersRequestOptional(TypedDict, total=False):
    ownerId: str

class VastuPropertiesCollaborationMembersRequest(_VastuPropertiesCollaborationMembersRequestOptional):
    propertyId: str

class VastuPropertiesCollaborationMembersResponse(TypedDict):
    success: Literal[True]
    data: VastuPropertiesCollaborationMembersData
    billing: VastuBilling

class _VastuPropertiesCollaborationCommentRequestOptional(TypedDict, total=False):
    ownerId: str

class VastuPropertiesCollaborationCommentRequest(_VastuPropertiesCollaborationCommentRequestOptional):
    propertyId: str
    assessmentId: str
    revision: str
    expectedContentHash: str
    text: str

class VastuPropertiesCollaborationCommentResponse(TypedDict):
    success: Literal[True]
    data: VastuPropertiesCollaborationCommentData
    billing: VastuBilling

class _VastuPropertiesCollaborationReviewRequestOptional(TypedDict, total=False):
    ownerId: str

class VastuPropertiesCollaborationReviewRequest(_VastuPropertiesCollaborationReviewRequestOptional):
    propertyId: str
    assessmentId: str
    revision: str
    expectedContentHash: str
    decision: Literal["approved", "rejected"]

class VastuPropertiesCollaborationReviewResponse(TypedDict):
    success: Literal[True]
    data: VastuPropertiesCollaborationReviewData
    billing: VastuBilling

class _VastuPropertiesCollaborationUpdateRequestOptional(TypedDict, total=False):
    ownerId: str

class VastuPropertiesCollaborationUpdateRequest(_VastuPropertiesCollaborationUpdateRequestOptional):
    propertyId: str
    revision: str
    expectedContentHash: str
    title: str
    data: Dict[str, VastuJsonValue]

class VastuPropertiesCollaborationUpdateResponse(TypedDict):
    success: Literal[True]
    data: VastuPropertiesCollaborationUpdateData
    billing: VastuBilling

class _VastuPropertiesActivityListRequestOptional(TypedDict, total=False):
    ownerId: str
    cursor: int
    limit: int

class VastuPropertiesActivityListRequest(_VastuPropertiesActivityListRequestOptional):
    propertyId: str

class VastuPropertiesActivityListResponse(TypedDict):
    success: Literal[True]
    data: VastuPropertiesActivityListData
    billing: VastuBilling

class _VastuPropertiesActivityExportRequestOptional(TypedDict, total=False):
    ownerId: str
    cursor: int
    limit: int

class VastuPropertiesActivityExportRequest(_VastuPropertiesActivityExportRequestOptional):
    propertyId: str

class VastuPropertiesActivityExportResponse(TypedDict):
    success: Literal[True]
    data: VastuPropertiesActivityExportData
    billing: VastuBilling

class _VastuPropertiesGetRequestAttribution(TypedDict, total=False):
    tenantRef: str

class VastuPropertiesGetRequest(_VastuPropertiesGetRequestAttribution):
    propertyId: str

class _VastuPropertiesListRequestOptional(TypedDict, total=False):
    propertyId: str
    tenantRef: str
    limit: int
    cursor: str

class VastuPropertiesListRequest(_VastuPropertiesListRequestOptional):
    pass

class _VastuPropertiesDeleteRequestAttribution(TypedDict, total=False):
    tenantRef: str

class VastuPropertiesDeleteRequest(_VastuPropertiesDeleteRequestAttribution):
    propertyId: str

class _VastuPropertiesLinkScanRequestOptional(TypedDict, total=False):
    tenantRef: str
    addScanIds: List[str]
    addAssessmentIds: List[str]
    replace: bool

class VastuPropertiesLinkScanRequest(_VastuPropertiesLinkScanRequestOptional):
    propertyId: str

class _VastuArchiveTierRequestOptional(TypedDict, total=False):
    tenantRef: str
    preview: bool

class VastuArchiveTierRequest(_VastuArchiveTierRequestOptional):
    propertyId: str
    months: int

class _VastuArchiveExportRequestAttribution(TypedDict, total=False):
    tenantRef: str

class VastuArchiveExportRequest(_VastuArchiveExportRequestAttribution):
    propertyId: str

class _VastuArchiveDeleteRequestAttribution(TypedDict, total=False):
    tenantRef: str

class VastuArchiveDeleteRequest(_VastuArchiveDeleteRequestAttribution):
    propertyId: str
    confirmPropertyId: str

class _VastuArchiveSummaryRequestAttribution(TypedDict, total=False):
    tenantRef: str

class VastuArchiveSummaryRequest(_VastuArchiveSummaryRequestAttribution):
    propertyId: str

class _VastuPropertiesCreateResponseOptional(TypedDict, total=False):
    billing: VastuCommerceBilling
    changed: bool
    preview: bool

class VastuPropertiesCreateResponse(_VastuPropertiesCreateResponseOptional):
    success: Literal[True]
    data: VastuPropertiesCreateData

class _VastuPropertiesUpdateResponseOptional(TypedDict, total=False):
    billing: VastuCommerceBilling
    changed: bool
    preview: bool

class VastuPropertiesUpdateResponse(_VastuPropertiesUpdateResponseOptional):
    success: Literal[True]
    data: VastuPropertiesUpdateData

class _VastuPropertiesGetResponseOptional(TypedDict, total=False):
    billing: VastuCommerceBilling
    changed: bool
    preview: bool

class VastuPropertiesGetResponse(_VastuPropertiesGetResponseOptional):
    success: Literal[True]
    data: VastuPropertiesGetData

class _VastuPropertiesListResponseOptional(TypedDict, total=False):
    billing: VastuCommerceBilling
    changed: bool
    preview: bool

class VastuPropertiesListResponse(_VastuPropertiesListResponseOptional):
    success: Literal[True]
    data: VastuPropertiesListData

class _VastuPropertiesDeleteResponseOptional(TypedDict, total=False):
    billing: VastuCommerceBilling
    changed: bool
    preview: bool

class VastuPropertiesDeleteResponse(_VastuPropertiesDeleteResponseOptional):
    success: Literal[True]
    data: VastuPropertiesDeleteData

class _VastuPropertiesLinkScanResponseOptional(TypedDict, total=False):
    billing: VastuCommerceBilling
    changed: bool
    preview: bool

class VastuPropertiesLinkScanResponse(_VastuPropertiesLinkScanResponseOptional):
    success: Literal[True]
    data: VastuPropertiesLinkScanData

class _VastuArchiveTierResponseOptional(TypedDict, total=False):
    billing: VastuCommerceBilling
    changed: bool
    preview: bool

class VastuArchiveTierResponse(_VastuArchiveTierResponseOptional):
    success: Literal[True]
    data: VastuArchiveTierData

class _VastuArchiveExportResponseOptional(TypedDict, total=False):
    billing: VastuCommerceBilling
    changed: bool
    preview: bool

class VastuArchiveExportResponse(_VastuArchiveExportResponseOptional):
    success: Literal[True]
    data: VastuArchiveExportData

class _VastuArchiveDeleteResponseOptional(TypedDict, total=False):
    billing: VastuCommerceBilling
    changed: bool
    preview: bool

class VastuArchiveDeleteResponse(_VastuArchiveDeleteResponseOptional):
    success: Literal[True]
    data: VastuArchiveDeleteData

class _VastuArchiveSummaryResponseOptional(TypedDict, total=False):
    billing: VastuCommerceBilling
    changed: bool
    preview: bool

class VastuArchiveSummaryResponse(_VastuArchiveSummaryResponseOptional):
    success: Literal[True]
    data: VastuArchiveSummaryData
