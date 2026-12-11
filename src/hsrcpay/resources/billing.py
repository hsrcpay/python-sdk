from __future__ import annotations

import builtins
import re
from typing import Any, cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, opts, require, split_account
from ..types import (
    METER_EVENT_MAX_BATCH_SIZE,
    BillingSettings,
    BillingSettingsScopeParams,
    CreateMeterParams,
    ListMetersParams,
    Meter,
    MeterEvent,
    MeterEventIngestItem,
    MeterEventSummariesParams,
    MeterEventSummary,
    MeterScopeParams,
    Page,
    UpdateBillingSettingsParams,
    UpdateMeterParams,
)

_EVENT_NAME = re.compile(r"^[a-z0-9][a-z0-9_.-]{0,127}$")
_SETTINGS = "/v1/billing/settings"
_METERS = "/v1/billing/meters"


def _meter(meter_id: str) -> str:
    return f"{_METERS}/{path_id(meter_id, 'meter_id')}"


def _create_meter(params: CreateMeterParams, options: RequestOptions | None) -> Request:
    label = "meters.create params"
    require(params, label, "event_name", "display_name", "aggregation")
    if not _EVENT_NAME.match(params["event_name"]):
        raise HsrcpayValidationError(label, ["event_name: lowercase letters, digits, '_', '.' or '-' (1 to 128)"])
    query, body = split_account(params)
    return Request("POST", _METERS, query=query, body=body, options=opts(options))


def _update_meter(meter_id: str, params: UpdateMeterParams, options: RequestOptions | None) -> Request:
    query, body = split_account(params)
    return Request("PATCH", _meter(meter_id), query=query, body=body, options=opts(options))


def _summaries(meter_id: str, params: MeterEventSummariesParams, options: RequestOptions | None) -> Request:
    require(params, "meters.event_summaries params", "customer_id", "start_time", "end_time")
    return Request("GET", f"{_meter(meter_id)}/event-summaries", query=params, options=opts(options))


def _ingest(
    events: builtins.list[MeterEvent] | None,
    event: MeterEvent | None,
    account_id: str | None,
    options: RequestOptions | None,
) -> Request:
    label = "meter_events.ingest params"
    if (events is None) == (event is None):
        raise HsrcpayValidationError(label, ["events: pass either events=[...] or a single event"])
    batch = events if events is not None else [cast(MeterEvent, event)]
    if not 1 <= len(batch) <= METER_EVENT_MAX_BATCH_SIZE:
        raise HsrcpayValidationError(label, [f"events: 1 to {METER_EVENT_MAX_BATCH_SIZE} events"])
    issues = [
        f"events[{index}].{key}: required"
        for index, item in enumerate(batch)
        for key in ("event_name", "payload", "timestamp")
        if item.get(key) is None
    ]
    if issues:
        raise HsrcpayValidationError(label, issues)
    # A single event is sent as the body itself, a batch under ``events``.
    body: Any = {"events": events} if events is not None else dict(cast(MeterEvent, event))
    return Request(
        "POST", "/v1/billing/meter-events", query={"account_id": account_id}, body=body, options=opts(options)
    )


class BillingSettingsResource(SyncResource):
    """Account-wide billing defaults: collection, dunning, trials, renewals, proration, invoices and emails."""

    def retrieve(
        self, *, options: RequestOptions | None = None, **params: Unpack[BillingSettingsScopeParams]
    ) -> BillingSettings:
        return cast(BillingSettings, self._http.data(Request("GET", _SETTINGS, query=params, options=opts(options))))

    def update(
        self, *, options: RequestOptions | None = None, **params: Unpack[UpdateBillingSettingsParams]
    ) -> BillingSettings:
        """Each section is a partial update."""
        query, body = split_account(params)
        req = Request("PATCH", _SETTINGS, query=query, body=body, options=opts(options))
        return cast(BillingSettings, self._http.data(req))


class AsyncBillingSettingsResource(AsyncResource):
    async def retrieve(
        self, *, options: RequestOptions | None = None, **params: Unpack[BillingSettingsScopeParams]
    ) -> BillingSettings:
        req = Request("GET", _SETTINGS, query=params, options=opts(options))
        return cast(BillingSettings, await self._http.data(req))

    async def update(
        self, *, options: RequestOptions | None = None, **params: Unpack[UpdateBillingSettingsParams]
    ) -> BillingSettings:
        query, body = split_account(params)
        req = Request("PATCH", _SETTINGS, query=query, body=body, options=opts(options))
        return cast(BillingSettings, await self._http.data(req))


class Meters(SyncResource):
    """Usage meters: they aggregate meter events per customer for metered prices."""

    def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreateMeterParams]) -> Meter:
        return cast(Meter, self._http.data(_create_meter(params, options)))

    def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListMetersParams]) -> Page[Meter]:
        return cast("Page[Meter]", self._http.page(Request("GET", _METERS, query=params, options=opts(options))))

    def retrieve(
        self, meter_id: str, *, options: RequestOptions | None = None, **params: Unpack[MeterScopeParams]
    ) -> Meter:
        return cast(Meter, self._http.data(Request("GET", _meter(meter_id), query=params, options=opts(options))))

    def update(
        self, meter_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateMeterParams]
    ) -> Meter:
        return cast(Meter, self._http.data(_update_meter(meter_id, params, options)))

    def deactivate(
        self, meter_id: str, *, options: RequestOptions | None = None, **params: Unpack[MeterScopeParams]
    ) -> Meter:
        req = Request("POST", f"{_meter(meter_id)}/deactivate", query=params, options=opts(options))
        return cast(Meter, self._http.data(req))

    def reactivate(
        self, meter_id: str, *, options: RequestOptions | None = None, **params: Unpack[MeterScopeParams]
    ) -> Meter:
        req = Request("POST", f"{_meter(meter_id)}/reactivate", query=params, options=opts(options))
        return cast(Meter, self._http.data(req))

    def event_summaries(
        self, meter_id: str, *, options: RequestOptions | None = None, **params: Unpack[MeterEventSummariesParams]
    ) -> builtins.list[MeterEventSummary]:
        """Aggregated usage of one customer between ``start_time`` and ``end_time``."""
        return cast("builtins.list[MeterEventSummary]", self._http.data(_summaries(meter_id, params, options)))


class AsyncMeters(AsyncResource):
    async def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreateMeterParams]) -> Meter:
        return cast(Meter, await self._http.data(_create_meter(params, options)))

    async def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListMetersParams]) -> Page[Meter]:
        req = Request("GET", _METERS, query=params, options=opts(options))
        return cast("Page[Meter]", await self._http.page(req))

    async def retrieve(
        self, meter_id: str, *, options: RequestOptions | None = None, **params: Unpack[MeterScopeParams]
    ) -> Meter:
        req = Request("GET", _meter(meter_id), query=params, options=opts(options))
        return cast(Meter, await self._http.data(req))

    async def update(
        self, meter_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateMeterParams]
    ) -> Meter:
        return cast(Meter, await self._http.data(_update_meter(meter_id, params, options)))

    async def deactivate(
        self, meter_id: str, *, options: RequestOptions | None = None, **params: Unpack[MeterScopeParams]
    ) -> Meter:
        req = Request("POST", f"{_meter(meter_id)}/deactivate", query=params, options=opts(options))
        return cast(Meter, await self._http.data(req))

    async def reactivate(
        self, meter_id: str, *, options: RequestOptions | None = None, **params: Unpack[MeterScopeParams]
    ) -> Meter:
        req = Request("POST", f"{_meter(meter_id)}/reactivate", query=params, options=opts(options))
        return cast(Meter, await self._http.data(req))

    async def event_summaries(
        self, meter_id: str, *, options: RequestOptions | None = None, **params: Unpack[MeterEventSummariesParams]
    ) -> builtins.list[MeterEventSummary]:
        return cast("builtins.list[MeterEventSummary]", await self._http.data(_summaries(meter_id, params, options)))


class MeterEvents(SyncResource):
    def ingest(
        self,
        *,
        events: builtins.list[MeterEvent] | None = None,
        event: MeterEvent | None = None,
        account_id: str | None = None,
        options: RequestOptions | None = None,
    ) -> builtins.list[MeterEventIngestItem]:
        """Sends one ``event`` or a batch of up to 500 ``events``. Each item answers ``accepted``, ``duplicate``
        (same ``identifier`` seen before) or ``invalid``; the call itself succeeds."""
        req = _ingest(events, event, account_id, options)
        return cast("builtins.list[MeterEventIngestItem]", self._http.data(req))


class AsyncMeterEvents(AsyncResource):
    async def ingest(
        self,
        *,
        events: builtins.list[MeterEvent] | None = None,
        event: MeterEvent | None = None,
        account_id: str | None = None,
        options: RequestOptions | None = None,
    ) -> builtins.list[MeterEventIngestItem]:
        req = _ingest(events, event, account_id, options)
        return cast("builtins.list[MeterEventIngestItem]", await self._http.data(req))
