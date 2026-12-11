from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import Request, RequestOptions
from .._resource import AsyncResource, SyncResource, opts, require, split_account, wire_query
from ..types import ExportReportParams, PaymentsSummary, PaymentsSummaryParams, ReportExport


def _range(params: Mapping[str, Any], label: str) -> dict[str, Any]:
    issues: list[str] = []
    dates: dict[str, datetime.date] = {}
    for key in ("from_", "to"):
        if key in params:
            try:
                dates[key] = datetime.date.fromisoformat(str(params[key]))
            except ValueError:
                issues.append(f"{key}: must be a YYYY-MM-DD date")
    if not issues and "from_" in dates and "to" in dates and dates["from_"] > dates["to"]:
        issues.append("to: must not be before from_")
    if issues:
        raise HsrcpayValidationError(label, issues)
    return wire_query(params)


def _summary(params: PaymentsSummaryParams, options: RequestOptions | None) -> Request:
    query = _range(params, "reports.payments_summary params")
    return Request("GET", "/v1/reports/payments-summary", query=query, options=opts(options))


def _export(params: ExportReportParams, options: RequestOptions | None) -> Request:
    label = "reports.export params"
    require(params, label, "type")
    query, body = split_account(_range(params, label))
    return Request("POST", "/v1/reports/export", query=query, body=body, options=opts(options))


class Reports(SyncResource):
    def payments_summary(
        self, *, options: RequestOptions | None = None, **params: Unpack[PaymentsSummaryParams]
    ) -> PaymentsSummary:
        """Totals per currency between ``from_`` and ``to`` (``YYYY-MM-DD``, UTC)."""
        return cast(PaymentsSummary, self._http.data(_summary(params, options)))

    def export(self, *, options: RequestOptions | None = None, **params: Unpack[ExportReportParams]) -> ReportExport:
        """Builds a CSV of payments, refunds or disputes; ``content`` holds the file."""
        return cast(ReportExport, self._http.data(_export(params, options)))


class AsyncReports(AsyncResource):
    async def payments_summary(
        self, *, options: RequestOptions | None = None, **params: Unpack[PaymentsSummaryParams]
    ) -> PaymentsSummary:
        return cast(PaymentsSummary, await self._http.data(_summary(params, options)))

    async def export(
        self, *, options: RequestOptions | None = None, **params: Unpack[ExportReportParams]
    ) -> ReportExport:
        return cast(ReportExport, await self._http.data(_export(params, options)))
