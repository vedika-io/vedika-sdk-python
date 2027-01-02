"""Vastu: jobs, plans, scans, audits and scores.

Vastu takes a building (plot polygon, room list, compass zone), never a birth chart.
"""

from __future__ import annotations

import re
from typing import Any, Dict, Iterator, Mapping, Optional, cast

from .._lazy_shapes import _shapes
from .._url_safety import _path_segment
from .vastu_contracts import VastuOperation, _VASTU_UPLOAD_KEY, _vastu_job_id
from .vastu_operation import _VastuOperationCalls


class _VastuCalls(_VastuOperationCalls):
    """Vastu: jobs, plans, scans, audits and scores."""

    def vastu_capture_merge(self, params: _shapes.VastuArCaptureMergeRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuArCaptureMergeResponse:
        return self.vastu_operation(VastuOperation.AR_CAPTURE_MERGE, params, idempotency_key=idempotency_key)

    def vastu_from_survey(self, params: _shapes.VastuPlotFromSurveyRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlotFromSurveyResponse:
        return self.vastu_operation(VastuOperation.PLOT_FROM_SURVEY, params, idempotency_key=idempotency_key)

    def vastu_plan_import_image(self, params: _shapes.VastuPlanImportImageRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanImportImageResponse:
        return cast("_shapes.VastuPlanImportImageResponse", self.vastu("plan/import-image", dict(params), idempotency_key=idempotency_key))

    def vastu_plan_import_pdf(self, params: _shapes.VastuPlanImportPdfRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanImportPdfResponse:
        return cast("_shapes.VastuPlanImportPdfResponse", self.vastu("plan/import-pdf", dict(params), idempotency_key=idempotency_key))

    def vastu_plan_instant_report(self, params: _shapes.VastuPlanInstantReportRequest, *, idempotency_key: str) -> _shapes.VastuPlanInstantReportResponse:
        """A plan file in, the finished Vastu report out.

        The reading and the report are each charged at their own price. Keep ``idempotency_key``
        with the request: sent again with the same key, it returns the same result without a
        second charge. Give the client a ``timeout`` of at least 120 seconds.
        """
        return cast("_shapes.VastuPlanInstantReportResponse", self.vastu("plan/instant-report", dict(params), idempotency_key=idempotency_key))

    def vastu_job_submit(self, request: _shapes.VastuJobsRequest, *, idempotency_key: str) -> _shapes.VastuJobsResponse:
        """Queue 1 to 1,000 assessments and get a ``jobId`` back at once (202).

        ``idempotency_key`` is mandatory and must be retained by the caller.
        Save it with this exact request: after a lost response, submit the same
        body with the same key and the original job comes back
        (``data["replayed"]`` is True) instead of a second paid job. A different
        body under the same key is refused with 409. Each item is charged only
        after it succeeds.
        """
        return cast("_shapes.VastuJobsResponse", self.vastu_operation(
            VastuOperation.JOBS, cast("Mapping[str, _shapes.VastuJsonValue]", request), idempotency_key=idempotency_key
        ))

    def vastu_job_status(self, job_id: str) -> _shapes.VastuJobsIdResponse:
        """Status, per-state counts and billing of a job. Free."""
        return cast("_shapes.VastuJobsIdResponse", self._request(
            "GET", f"/v2/astrology/vastu/jobs/{_vastu_job_id(job_id)}"
        ))

    def vastu_job_results(self, job_id: str, *, cursor: Optional[str] = None) -> _shapes.VastuJobsIdResultsResponse:
        """One page (up to 50) of finished item results, in item order. Free.

        Cursor pagination only: pass the previous page's ``nextCursor``; it is
        None on the last page. See ``vastu_job_result_items`` to walk them all.
        """
        if cursor is not None and (not isinstance(cursor, str) or not cursor or len(cursor) > 32):
            raise ValueError("cursor must be the nextCursor of the previous page (1 to 32 characters)")
        return cast("_shapes.VastuJobsIdResultsResponse", self._request(
            "GET", f"/v2/astrology/vastu/jobs/{_vastu_job_id(job_id)}/results",
            params={"cursor": cursor} if cursor is not None else None,
        ))

    def vastu_job_result_items(self, job_id: str) -> Iterator[_shapes.VastuJobResultItem]:
        """Every finished item of a job, following ``nextCursor`` until it is None.

        Raises:
            ValueError: If the server reuses a cursor, including in a longer cycle.
        """
        cursor: Optional[str] = None
        seen_cursors: set[str] = set()
        while True:
            page = self.vastu_job_results(job_id, cursor=cursor)
            for item in page["data"]["results"]:
                yield item
            following = page["data"]["nextCursor"]
            if not following:
                return
            if following in seen_cursors:
                raise ValueError("The server returned the same results cursor twice")
            seen_cursors.add(following)
            cursor = following

    def vastu_job_cancel(self, job_id: str) -> _shapes.VastuJobsIdCancelResponse:
        """Stop a queued or running job. Items already charged stay charged; the rest are not run. Free."""
        return cast("_shapes.VastuJobsIdCancelResponse", self._request(
            "POST", f"/v2/astrology/vastu/jobs/{_vastu_job_id(job_id)}/cancel"
        ))

    def upload_vastu_report(
        self, data: bytes, *, idempotency_key: str, filename: str = "report.pdf"
    ) -> _shapes.VastuChatUploadData:
        """Upload a report PDF (5 MiB, 40 pages, text layer) to ask questions about it.

        Pass the result to ``ask_vastu_report(question, report_ref={"type":
        "upload", "id": upload["uploadId"]})``. The upload is paid.

        ``idempotency_key`` is mandatory and names this one file permanently:
        after a lost response, call again with the same key and the same file
        and the original upload comes back without a second charge. Use a new
        key for every new file. 1 to 256 visible ASCII characters.
        """
        if not isinstance(idempotency_key, str) or not _VASTU_UPLOAD_KEY.match(idempotency_key):
            raise ValueError("A caller-retained Idempotency-Key of 1 to 256 visible ASCII characters is required")
        if not isinstance(data, (bytes, bytearray, memoryview)) or len(data) == 0:
            raise ValueError("data must be the non-empty bytes of a PDF")
        safe_name = re.sub(r'[\r\n"\\]', "_", filename or "report.pdf")
        return cast("_shapes.VastuChatUploadData", self._request(
            "POST", "/api/v1/vastu/chat/uploads",
            files={"file": (safe_name, bytes(data), "application/pdf")},
            idempotency_key=idempotency_key,
        ))

    def vastu_reference(self, table: str) -> Dict[str, Any]:
        """Get a Vastu reference table (no building/chart input required).

        Args:
            table: Path suffix under reference/, e.g. "reference/mandala/9-zone",
                "reference/mandala/45-devatas", "reference/directions/8",
                "reference/defects/catalog", "reference/remedies/catalog",
                "reference/colors-by-zone", "reference/materials-by-zone",
                "reference/gate-obstructions"
        """
        return self._request("GET", f"/v2/astrology/vastu/{_path_segment('table', table.lstrip('/'), route=True)}")

    def vastu_mandala_project(
        self, scheme: str, params: Dict[str, Any], *, idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Project a mandala onto a plot.

        Args:
            scheme: "9-zone", "81-pada", or "brahmasthan"
            params: Building payload, e.g. {"plotPolygon": [...], "bearingDeg": 0}
            idempotency_key: Optional caller-retained key. Save it to retry the
                same logical call after a lost response without paying twice.
        """
        return self._request(
            "POST", f"/v2/astrology/vastu/mandala/project/{_path_segment('scheme', scheme)}", data=params,
            idempotency_key=idempotency_key,
        )

    def vastu_entrance_pada(
        self, params: _shapes.VastuEntrancePadaRequest, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuEntrancePadaResponse:
        """Door-pada classifier.

        Args:
            params: Building payload, e.g. {"plotPolygon": [...], "doorXY": [...],
                "bearingDeg": 0}
        """
        return self.vastu_operation(VastuOperation.ENTRANCE_PADA, params, idempotency_key=idempotency_key)

    def vastu_entrance_recommend(
        self, params: _shapes.VastuEntranceRecommendRequest, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuEntranceRecommendResponse:
        """Entrance recommendation.

        Args:
            params: Building payload, e.g. {"plot": {...}}
        """
        return self.vastu_operation(VastuOperation.ENTRANCE_RECOMMEND, params, idempotency_key=idempotency_key)

    def vastu_ar_scan_quality(
        self, params: _shapes.VastuArScanQualityRequest, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuArScanQualityResponse:
        """Grade an AR scan before you pay to audit it.

        Returns ``score`` (0-100), ``grade`` (A-F), per-dimension ``dimensions``,
        ``missingData``, ``warnings``, ``reScanSuggestions`` and
        ``acceptForAudit`` -- the one field worth branching on. Call this BEFORE
        an audit or assessment: a scan the grader will not accept produces
        findings nobody should be billed for.

        Every reading is optional, and an ABSENT reading is not a bad one -- the
        grader scores a missing dimension at a neutral 50 and says so in that
        dimension's ``reason``. Do not pass zeros for readings you do not have;
        that grades the scan as failing.

        Args:
            params: Any of ``pointCloudDensity`` (float), ``polygonClosure``
                (bool), ``roomsTagged`` (bool), ``compassConfidence`` (float),
                ``gpsConfidence`` (float), ``scanDurationSec`` (float),
                ``scannedAreaM2`` (float). These names are read verbatim by the
                handler; a misspelling is silently ignored.

        Example:
            >>> q = client.vastu_ar_scan_quality({
            ...     "pointCloudDensity": 850, "polygonClosure": True,
            ...     "roomsTagged": True, "compassConfidence": 0.9,
            ...     "gpsConfidence": 0.85, "scanDurationSec": 240,
            ...     "scannedAreaM2": 60,
            ... })
            >>> if not q["data"]["acceptForAudit"]:
            ...     print(q["data"]["reScanSuggestions"])
        """
        return self.vastu_operation(VastuOperation.AR_SCAN_QUALITY, params, idempotency_key=idempotency_key)

    def vastu_ar_true_north_calibrate(
        self, params: _shapes.VastuArTrueNorthCalibrateRequest, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuArTrueNorthCalibrateResponse:
        """Derive true north from a sun sighting, for a compass you cannot trust.

        Apply the returned ``offsetDeg`` as
        ``trueHeadingDeg = (deviceHeadingDeg + offsetDeg) % 360``.

        ALWAYS check ``reliable`` first. The sun is refused as a reference near
        the horizon and near the zenith (above ~70 degrees elevation), where its
        azimuth moves too fast to fix a heading; there ``reliable`` is False,
        ``reason`` says why, and ``offsetDeg`` must not be used.

        Args:
            params: ``lat``, ``lon``, ``datetime`` (ISO-8601 instant of the
                sighting) and ``deviceHeadingAtSunDeg``. All four required.
                Supply ``deviceHeadingAccuracyDeg`` and ``headingSampleAgeMs``
                for the reported quality gate; otherwise reliable is false.

        Example:
            >>> cal = client.vastu_ar_true_north_calibrate({
            ...     "lat": 28.61, "lon": 77.21,
            ...     "datetime": "2025-12-21T03:30:00Z",
            ...     "deviceHeadingAtSunDeg": 130.0,
            ... })
            >>> if cal["data"]["reliable"]:
            ...     apply_offset(cal["data"]["offsetDeg"])
        """
        return self.vastu_operation(VastuOperation.AR_TRUE_NORTH_CALIBRATE, params, idempotency_key=idempotency_key)

    def vastu_room(
        self, room_type: str, params: Dict[str, Any], *, idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Single-room placement, e.g. vastu_room("kitchen", {"zone": "southeast"}).

        Args:
            room_type: kitchen, bedroom, pooja, toilet, staircase, study, living,
                dining, store, or water-storage
            params: Building/room payload
        """
        return self._request(
            "POST", f"/v2/astrology/vastu/room/{_path_segment('room_type', room_type)}", data=params, idempotency_key=idempotency_key
        )

    def vastu_placement(
        self, feature: str, params: Dict[str, Any], *, idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Site placement, e.g. vastu_placement("borewell", {"zone": "north-east"}).

        Args:
            feature: balcony, borewell, garden, generator-electrical, main-gate,
                overhead-tank, septic-tank, tree, well, or window
            params: Building/site payload
        """
        return self._request(
            "POST", f"/v2/astrology/vastu/placement/{_path_segment('feature', feature)}", data=params, idempotency_key=idempotency_key
        )

    def vastu_audit(
        self, kind: str, params: Dict[str, Any], *, idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Compliance audit.

        Args:
            kind: "single-room", "floor-plan", or "floor-plan-detailed"
            params: Building payload, e.g. {"rooms": [...], "plot": {...}}
        """
        return self._request(
            "POST", f"/v2/astrology/vastu/audit/{_path_segment('kind', kind)}", data=params, idempotency_key=idempotency_key
        )

    def vastu_listing_assessment(
        self, params: Dict[str, Any], *, idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Assess a real-estate listing's Vastu compliance.

        Folds ``score/overall``, the 9-zone reference, ``entrance/pada``, and
        ``ar/scan-quality`` into one buyer-facing verdict with a badge.

        Args:
            params: Must include ``inputSource`` ("seller-supplied" |
                "plan-derived" | "measured") -- it decides the badge and
                confidence ceiling and is never inferred. Only
                "plan-derived" and "measured" listings can ever carry an
                assessed badge; "seller-supplied" input is scored but never
                badge-eligible. Also takes ``rooms``, ``plot``, etc. like
                ``vastu_audit``.

        Returns:
            dict with ``score``, ``confidence``, ``badgeEligibility``
            (``{inputSource, badge, eligible, variant}``), ``findings``,
            ``grade``, and ``confidenceBasis``. Check
            ``badgeEligibility["eligible"]`` before showing a badge to a buyer.
        """
        return self._request(
            "POST", "/v2/astrology/vastu/assessments", data=params, idempotency_key=idempotency_key
        )

    def vastu_compare_versions(self, params: _shapes.VastuCompareVersionsRequest, *, idempotency_key: Optional[str] = None) -> Dict[str, Any]:
        return self._request("POST", "/v2/astrology/vastu/plan/compare-versions", data=params, idempotency_key=idempotency_key)

    def vastu_verify_receipt(self, params: _shapes.VastuReceiptVerifyRequest) -> Dict[str, Any]:
        return self._request("POST", "/v2/astrology/vastu/receipt/verify", data=params)

    def vastu_rule_versions(self) -> Dict[str, Any]:
        return self._request("GET", "/v2/astrology/vastu/rules/versions")

    def vastu_score(
        self, kind: str, params: Dict[str, Any], *, idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Vastu score.

        Args:
            kind: "overall", "zone-wise", or "compliance-index"
            params: Building payload
        """
        return self._request(
            "POST", f"/v2/astrology/vastu/score/{_path_segment('kind', kind)}", data=params, idempotency_key=idempotency_key
        )

    def vastu_plan_import_dxf(self, params: _shapes.VastuPlanImportDxfRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanImportDxfResponse:
        """Paid CAD geometry interchange; inspect needsReview before analysis."""
        return self.vastu_operation(VastuOperation.PLAN_IMPORT_DXF, params, idempotency_key=idempotency_key)

    def vastu_plan_export_dxf(self, params: _shapes.VastuPlanExportDxfRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanExportDxfResponse:
        """Paid CAD geometry interchange; inspect needsReview before analysis."""
        return self.vastu_operation(VastuOperation.PLAN_EXPORT_DXF, params, idempotency_key=idempotency_key)

    def vastu_plan_export_ifc(self, params: _shapes.VastuPlanExportIfcRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanExportIfcResponse:
        return self.vastu_operation(VastuOperation.PLAN_EXPORT_IFC, params, idempotency_key=idempotency_key)

    def vastu_plan_convert_units(self, params: _shapes.VastuPlanConvertUnitsRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanConvertUnitsResponse:
        return self.vastu_operation(VastuOperation.PLAN_CONVERT_UNITS, params, idempotency_key=idempotency_key)

    def vastu_plan_import_ifc(self, params: _shapes.VastuPlanImportIfcRequest, *, idempotency_key: Optional[str] = None) -> _shapes.VastuPlanImportIfcResponse:
        """Paid CAD geometry interchange; inspect needsReview before analysis."""
        return self.vastu_operation(VastuOperation.PLAN_IMPORT_IFC, params, idempotency_key=idempotency_key)

    def vastu_plan_generate(
        self, params: _shapes.VastuPlanGenerateRequest, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuPlanGenerateResponse:
        """Generate up to 3 ranked floor plans from a plot + room programme.

        Args:
            params: Building payload, e.g. {"plot": {...}, "rooms": [...]}
        """
        return self.vastu_operation(VastuOperation.PLAN_GENERATE, params, idempotency_key=idempotency_key)

    def vastu_plan_from_requirements(
        self, params: _shapes.VastuPlanFromRequirementsRequest, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuPlanFromRequirementsResponse:
        """Generate a floor plan from a high-level brief (BHK, bathrooms, parking...).

        Args:
            params: Requirements payload, e.g. {"bhk": 3, "bathrooms": 2, "plot": {...}}
        """
        return self.vastu_operation(VastuOperation.PLAN_FROM_REQUIREMENTS, params, idempotency_key=idempotency_key)

    def vastu_declination(
        self, lat: float, lon: float, date: Optional[str] = None, *, idempotency_key: Optional[str] = None
    ) -> _shapes.VastuDirectionDeclinationResponse:
        """Magnetic declination (true-north correction) for a location. India grid.

        Args:
            lat: Latitude
            lon: Longitude
            date: Optional date (defaults to server's "today")
        """
        params: _shapes.VastuDirectionDeclinationRequest = {"lat": lat, "lon": lon}
        if date is not None:
            params["date"] = date
        return self.vastu_operation(VastuOperation.DIRECTION_DECLINATION, params, idempotency_key=idempotency_key)
