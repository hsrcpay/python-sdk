from __future__ import annotations

import builtins
from typing import Any, cast

from typing_extensions import Unpack

from .._http import AsyncHttp, Request, RequestOptions, SyncHttp, path_id
from .._resource import AsyncResource, SyncResource, opts, split_account
from ..types import (
    CreateWebhookParams,
    ListWebhookDeliveriesParams,
    ListWebhooksParams,
    Page,
    UpdateWebhookParams,
    Webhook,
    WebhookSecret,
)

WebhookDelivery = dict[str, Any]


def _path(webhook_id: str) -> str:
    return f"/v1/webhooks/{path_id(webhook_id, 'webhook_id')}"


def _create(params: CreateWebhookParams, options: RequestOptions | None) -> Request:
    query, body = split_account(params)
    return Request("POST", "/v1/webhooks", query=query, body=body, options=opts(options))


def _delivery_path(delivery_id: str) -> str:
    return f"/v1/webhooks/deliveries/{path_id(delivery_id, 'delivery_id')}"


class WebhookDeliveries(SyncResource):
    def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListWebhookDeliveriesParams]
    ) -> Page[WebhookDelivery]:
        """Newest first. Each delivery embeds its attempt history only on ``retrieve``."""
        req = Request("GET", "/v1/webhooks/deliveries", query=params, options=opts(options))
        return cast("Page[WebhookDelivery]", self._http.page(req))

    def retrieve(self, delivery_id: str, *, options: RequestOptions | None = None) -> WebhookDelivery:
        req = Request("GET", _delivery_path(delivery_id), options=opts(options))
        return cast(WebhookDelivery, self._http.data(req))


class Webhooks(SyncResource):
    def __init__(self, http: SyncHttp) -> None:
        super().__init__(http)
        self.deliveries = WebhookDeliveries(http)

    def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListWebhooksParams]
    ) -> builtins.list[Webhook]:
        return cast(
            "builtins.list[Webhook]",
            self._http.data(Request("GET", "/v1/webhooks", query=params, options=opts(options))),
        )

    def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreateWebhookParams]) -> Webhook:
        """The server generates the signing secret. The reply shows it masked: read it with ``secret(id)``."""
        return cast(Webhook, self._http.data(_create(params, options)))

    def retrieve(self, webhook_id: str, *, options: RequestOptions | None = None) -> Webhook:
        return cast(Webhook, self._http.data(Request("GET", _path(webhook_id), options=opts(options))))

    def update(
        self, webhook_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateWebhookParams]
    ) -> Webhook:
        """Changing ``endpoint`` or ``secret`` takes effect for the next delivery."""
        return cast(
            Webhook, self._http.data(Request("PUT", _path(webhook_id), body=dict(params), options=opts(options)))
        )

    def delete(self, webhook_id: str, *, options: RequestOptions | None = None) -> None:
        """Soft delete. Pending deliveries may be cancelled."""
        self._http.send(Request("DELETE", _path(webhook_id), options=opts(options)))

    def secret(self, webhook_id: str, *, options: RequestOptions | None = None) -> WebhookSecret:
        """Returns the raw signing secret. Store it; do not log it."""
        return cast(
            WebhookSecret, self._http.data(Request("GET", f"{_path(webhook_id)}/secret", options=opts(options)))
        )


class AsyncWebhookDeliveries(AsyncResource):
    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListWebhookDeliveriesParams]
    ) -> Page[WebhookDelivery]:
        req = Request("GET", "/v1/webhooks/deliveries", query=params, options=opts(options))
        return cast("Page[WebhookDelivery]", await self._http.page(req))

    async def retrieve(self, delivery_id: str, *, options: RequestOptions | None = None) -> WebhookDelivery:
        req = Request("GET", _delivery_path(delivery_id), options=opts(options))
        return cast(WebhookDelivery, await self._http.data(req))


class AsyncWebhooks(AsyncResource):
    def __init__(self, http: AsyncHttp) -> None:
        super().__init__(http)
        self.deliveries = AsyncWebhookDeliveries(http)

    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListWebhooksParams]
    ) -> builtins.list[Webhook]:
        req = Request("GET", "/v1/webhooks", query=params, options=opts(options))
        return cast("builtins.list[Webhook]", await self._http.data(req))

    async def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreateWebhookParams]) -> Webhook:
        return cast(Webhook, await self._http.data(_create(params, options)))

    async def retrieve(self, webhook_id: str, *, options: RequestOptions | None = None) -> Webhook:
        return cast(Webhook, await self._http.data(Request("GET", _path(webhook_id), options=opts(options))))

    async def update(
        self, webhook_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateWebhookParams]
    ) -> Webhook:
        req = Request("PUT", _path(webhook_id), body=dict(params), options=opts(options))
        return cast(Webhook, await self._http.data(req))

    async def delete(self, webhook_id: str, *, options: RequestOptions | None = None) -> None:
        await self._http.send(Request("DELETE", _path(webhook_id), options=opts(options)))

    async def secret(self, webhook_id: str, *, options: RequestOptions | None = None) -> WebhookSecret:
        req = Request("GET", f"{_path(webhook_id)}/secret", options=opts(options))
        return cast(WebhookSecret, await self._http.data(req))
