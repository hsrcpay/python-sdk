from __future__ import annotations

import builtins
from typing import cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import AsyncHttp, Request, RequestOptions, SyncHttp, path_id
from .._resource import AsyncResource, SyncResource, check_metadata, opts, require, split_account
from ..types import (
    CancelSubscriptionChangeParams,
    CancelSubscriptionParams,
    CreateSubscriptionParams,
    ListSubscriptionsParams,
    Page,
    Subscription,
    SubscriptionChange,
    SubscriptionChangeParams,
    SubscriptionChangePreview,
    UpdateSubscriptionParams,
)

#: Most items in one subscription.
MAX_SUBSCRIPTION_ITEMS = 20


def _path(subscription_id: str) -> str:
    return f"/v1/subscriptions/{path_id(subscription_id, 'subscription_id')}"


def _create(params: CreateSubscriptionParams, options: RequestOptions | None) -> Request:
    label = "subscriptions.create params"
    require(params, label, "customer_id", "currency", "items")
    if not 1 <= len(params["items"]) <= MAX_SUBSCRIPTION_ITEMS:
        raise HsrcpayValidationError(label, [f"items: 1 to {MAX_SUBSCRIPTION_ITEMS} items"])
    check_metadata(params, label)
    query, body = split_account(params)
    return Request("POST", "/v1/subscriptions", query=query, body=body, options=opts(options))


def _update(subscription_id: str, params: UpdateSubscriptionParams, options: RequestOptions | None) -> Request:
    check_metadata(params, "subscriptions.update params")
    return Request("PATCH", _path(subscription_id), body={"subscription": dict(params)}, options=opts(options))


def _cancel(subscription_id: str, params: CancelSubscriptionParams, options: RequestOptions | None) -> Request:
    if params.get("cancel_at_period_end") and params.get("prorate"):
        raise HsrcpayValidationError(
            "subscriptions.cancel params", ["prorate: only supported for immediate cancellation"]
        )
    return Request("POST", f"{_path(subscription_id)}/cancel", body={"cancel": dict(params)}, options=opts(options))


def _schedule(
    subscription_id: str, params: SubscriptionChangeParams, preview: bool, options: RequestOptions | None
) -> Request:
    require(params, f"subscriptions.changes.{'preview' if preview else 'schedule'} params", "change_type")
    path = f"{_path(subscription_id)}/changes" + ("/preview" if preview else "")
    return Request("POST", path, body=dict(params), options=opts(options))


def _cancel_change(
    subscription_id: str, change_id: str, params: CancelSubscriptionChangeParams, options: RequestOptions | None
) -> Request:
    path = f"{_path(subscription_id)}/changes/{path_id(change_id, 'change_id')}/cancel"
    return Request("POST", path, body=dict(params), options=opts(options))


class SubscriptionChanges(SyncResource):
    """Plan and quantity changes: replace, add or remove an item, or change a quantity, now or at period end."""

    def list(self, subscription_id: str, *, options: RequestOptions | None = None) -> builtins.list[SubscriptionChange]:
        req = Request("GET", f"{_path(subscription_id)}/changes", options=opts(options))
        return cast("builtins.list[SubscriptionChange]", self._http.data(req))

    def schedule(
        self, subscription_id: str, *, options: RequestOptions | None = None, **params: Unpack[SubscriptionChangeParams]
    ) -> SubscriptionChange:
        return cast(SubscriptionChange, self._http.data(_schedule(subscription_id, params, False, options)))

    def preview(
        self, subscription_id: str, *, options: RequestOptions | None = None, **params: Unpack[SubscriptionChangeParams]
    ) -> SubscriptionChangePreview:
        """What the change would cost now, without changing anything."""
        return cast(SubscriptionChangePreview, self._http.data(_schedule(subscription_id, params, True, options)))

    def cancel(
        self,
        subscription_id: str,
        change_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[CancelSubscriptionChangeParams],
    ) -> SubscriptionChange:
        return cast(SubscriptionChange, self._http.data(_cancel_change(subscription_id, change_id, params, options)))


class AsyncSubscriptionChanges(AsyncResource):
    async def list(
        self, subscription_id: str, *, options: RequestOptions | None = None
    ) -> builtins.list[SubscriptionChange]:
        req = Request("GET", f"{_path(subscription_id)}/changes", options=opts(options))
        return cast("builtins.list[SubscriptionChange]", await self._http.data(req))

    async def schedule(
        self, subscription_id: str, *, options: RequestOptions | None = None, **params: Unpack[SubscriptionChangeParams]
    ) -> SubscriptionChange:
        return cast(SubscriptionChange, await self._http.data(_schedule(subscription_id, params, False, options)))

    async def preview(
        self, subscription_id: str, *, options: RequestOptions | None = None, **params: Unpack[SubscriptionChangeParams]
    ) -> SubscriptionChangePreview:
        return cast(SubscriptionChangePreview, await self._http.data(_schedule(subscription_id, params, True, options)))

    async def cancel(
        self,
        subscription_id: str,
        change_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[CancelSubscriptionChangeParams],
    ) -> SubscriptionChange:
        req = _cancel_change(subscription_id, change_id, params, options)
        return cast(SubscriptionChange, await self._http.data(req))


class Subscriptions(SyncResource):
    def __init__(self, http: SyncHttp) -> None:
        super().__init__(http)
        self.changes = SubscriptionChanges(http)

    def create(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreateSubscriptionParams]
    ) -> Subscription:
        return cast(Subscription, self._http.data(_create(params, options)))

    def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListSubscriptionsParams]
    ) -> Page[Subscription]:
        req = Request("GET", "/v1/subscriptions", query=params, options=opts(options))
        return cast("Page[Subscription]", self._http.page(req))

    def retrieve(self, subscription_id: str, *, options: RequestOptions | None = None) -> Subscription:
        return cast(Subscription, self._http.data(Request("GET", _path(subscription_id), options=opts(options))))

    def update(
        self, subscription_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateSubscriptionParams]
    ) -> Subscription:
        return cast(Subscription, self._http.data(_update(subscription_id, params, options)))

    def cancel(
        self, subscription_id: str, *, options: RequestOptions | None = None, **params: Unpack[CancelSubscriptionParams]
    ) -> Subscription:
        """Cancels now, or at period end with ``cancel_at_period_end=True``."""
        return cast(Subscription, self._http.data(_cancel(subscription_id, params, options)))

    def resume(self, subscription_id: str, *, options: RequestOptions | None = None) -> Subscription:
        """Undoes a cancellation scheduled for period end."""
        req = Request("POST", f"{_path(subscription_id)}/resume", options=opts(options))
        return cast(Subscription, self._http.data(req))


class AsyncSubscriptions(AsyncResource):
    def __init__(self, http: AsyncHttp) -> None:
        super().__init__(http)
        self.changes = AsyncSubscriptionChanges(http)

    async def create(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreateSubscriptionParams]
    ) -> Subscription:
        return cast(Subscription, await self._http.data(_create(params, options)))

    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListSubscriptionsParams]
    ) -> Page[Subscription]:
        req = Request("GET", "/v1/subscriptions", query=params, options=opts(options))
        return cast("Page[Subscription]", await self._http.page(req))

    async def retrieve(self, subscription_id: str, *, options: RequestOptions | None = None) -> Subscription:
        req = Request("GET", _path(subscription_id), options=opts(options))
        return cast(Subscription, await self._http.data(req))

    async def update(
        self, subscription_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateSubscriptionParams]
    ) -> Subscription:
        return cast(Subscription, await self._http.data(_update(subscription_id, params, options)))

    async def cancel(
        self, subscription_id: str, *, options: RequestOptions | None = None, **params: Unpack[CancelSubscriptionParams]
    ) -> Subscription:
        return cast(Subscription, await self._http.data(_cancel(subscription_id, params, options)))

    async def resume(self, subscription_id: str, *, options: RequestOptions | None = None) -> Subscription:
        req = Request("POST", f"{_path(subscription_id)}/resume", options=opts(options))
        return cast(Subscription, await self._http.data(req))
