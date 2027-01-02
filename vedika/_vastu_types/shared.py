"""Vastu: what every Vastu shape shares (billing, meta, json values)."""

from __future__ import annotations

from typing import Dict, Literal, Optional, TypedDict

from .._lazy_shapes import VastuJsonValue


class VastuArScanDimension(TypedDict):
    score: Optional[int]
    reason: str
    status: Literal["reported", "unknown"]

class VastuArScanCoverageDimension(VastuArScanDimension):
    basis: Literal["reported-percent", "duration-area-proxy", "unknown"]

class VastuArScanPointCloudDensityDimension(VastuArScanDimension):
    basis: Literal["feature-points", "lidar-depth", "none", "unreported"]

class VastuArScanDimensions(TypedDict):
    pointCloudDensity: VastuArScanPointCloudDensityDimension
    polygonClosure: VastuArScanDimension
    compassConfidence: VastuArScanDimension
    gpsConfidence: VastuArScanDimension
    roomsTagged: VastuArScanDimension
    coverage: VastuArScanCoverageDimension

class VastuArTrueNorthResultInput(TypedDict):
    lat: float
    lon: float
    datetime: str
    deviceHeadingAtSunDeg: float

class _VastuCompareVersionsRequestOptional(TypedDict, total=False):
    operation: str

class VastuCompareVersionsRequest(_VastuCompareVersionsRequestOptional):
    fromVersion: str
    toVersion: str
    input: Dict[str, VastuJsonValue]

class _VastuReceiptVerifyRequestOptional(TypedDict, total=False):
    input: Dict[str, VastuJsonValue]

class VastuReceiptVerifyRequest(_VastuReceiptVerifyRequestOptional):
    token: str

class VastuBilling(TypedDict):
    charged: float
    currency: str
    balanceAfter: float
    endpoint: str
    category: str

class VastuMeta(TypedDict):
    engine: str
    version: str

class _VastuCommerceBillingOptional(TypedDict, total=False):
    charged: float
    currency: str
    balanceBefore: Optional[float]
    balanceAfter: Optional[float]
    category: str
    chargedMillicents: int
    chargedCents: int
    actionCents: int
    meterCents: int
    totalCents: int
    storedBytes: int
    refundedCents: int
    endpoint: str
    refundPending: bool

class VastuCommerceBilling(_VastuCommerceBillingOptional):
    pass
