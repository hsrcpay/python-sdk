from __future__ import annotations

from typing import Any, cast

from typing_extensions import Unpack

from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, check_metadata, opts, split_account
from ..types import ListPaymentLinksParams, OpenPaymentLinkParams, Page

PaymentLink = dict[str, Any]


def _create(params: dict[str, Any], options: RequestOptions | None) -> Request:
    check_metadata(params, "payment_links.create params")
    query, body = split_account(params)
    return Request("POST", "/v1/payment-links", query=query, body=body, options=opts(options))


def _path(link_id: str) -> str:
    return f"/v1/payment-links/{path_id(link_id, 'payment_link_id')}"


class PaymentLinks(SyncResource):
    """Reusable payment links. ``create`` and ``update`` take the API fields as keyword arguments."""

    def create(self, *, options: RequestOptions | None = None, **params: Any) -> PaymentLink:
        return cast(PaymentLink, self._http.data(_create(params, options)))

    def retrieve(self, payment_link_id: str, *, options: RequestOptions | None = None) -> PaymentLink:
        return cast(PaymentLink, self._http.data(Request("GET", _path(payment_link_id), options=opts(options))))

    def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListPaymentLinksParams]
    ) -> Page[PaymentLink]:
        req = Request("GET", "/v1/payment-links", query=params, options=opts(options))
        return cast("Page[PaymentLink]", self._http.page(req))

    def update(self, payment_link_id: str, *, options: RequestOptions | None = None, **params: Any) -> PaymentLink:
        check_metadata(params, "payment_links.update params")
        req = Request("PATCH", _path(payment_link_id), body=params, options=opts(options))
        return cast(PaymentLink, self._http.data(req))

    def archive(self, payment_link_id: str, *, options: RequestOptions | None = None) -> PaymentLink:
        req = Request("POST", f"{_path(payment_link_id)}/archive", options=opts(options))
        return cast(PaymentLink, self._http.data(req))

    def open(
        self, payment_link_id: str, *, options: RequestOptions | None = None, **params: Unpack[OpenPaymentLinkParams]
    ) -> dict[str, Any]:
        """Opens a checkout session from the link and returns its hosted URL."""
        req = Request("POST", f"{_path(payment_link_id)}/open", body=dict(params), options=opts(options))
        return cast("dict[str, Any]", self._http.data(req))

    def stats(self, payment_link_id: str, *, options: RequestOptions | None = None) -> dict[str, Any]:
        req = Request("GET", f"{_path(payment_link_id)}/stats", options=opts(options))
        return cast("dict[str, Any]", self._http.data(req))


class AsyncPaymentLinks(AsyncResource):
    async def create(self, *, options: RequestOptions | None = None, **params: Any) -> PaymentLink:
        return cast(PaymentLink, await self._http.data(_create(params, options)))

    async def retrieve(self, payment_link_id: str, *, options: RequestOptions | None = None) -> PaymentLink:
        return cast(PaymentLink, await self._http.data(Request("GET", _path(payment_link_id), options=opts(options))))

    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListPaymentLinksParams]
    ) -> Page[PaymentLink]:
        req = Request("GET", "/v1/payment-links", query=params, options=opts(options))
        return cast("Page[PaymentLink]", await self._http.page(req))

    async def update(
        self, payment_link_id: str, *, options: RequestOptions | None = None, **params: Any
    ) -> PaymentLink:
        check_metadata(params, "payment_links.update params")
        req = Request("PATCH", _path(payment_link_id), body=params, options=opts(options))
        return cast(PaymentLink, await self._http.data(req))

    async def archive(self, payment_link_id: str, *, options: RequestOptions | None = None) -> PaymentLink:
        req = Request("POST", f"{_path(payment_link_id)}/archive", options=opts(options))
        return cast(PaymentLink, await self._http.data(req))

    async def open(
        self, payment_link_id: str, *, options: RequestOptions | None = None, **params: Unpack[OpenPaymentLinkParams]
    ) -> dict[str, Any]:
        req = Request("POST", f"{_path(payment_link_id)}/open", body=dict(params), options=opts(options))
        return cast("dict[str, Any]", await self._http.data(req))

    async def stats(self, payment_link_id: str, *, options: RequestOptions | None = None) -> dict[str, Any]:
        req = Request("GET", f"{_path(payment_link_id)}/stats", options=opts(options))
        return cast("dict[str, Any]", await self._http.data(req))
