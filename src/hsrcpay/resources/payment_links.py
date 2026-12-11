from __future__ import annotations

from collections.abc import Mapping
from typing import Any, cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, check_metadata, opts, require, split_account
from ..types import (
    CreatePaymentLinkParams,
    ListPaymentLinksParams,
    OpenPaymentLinkParams,
    Page,
    PaymentLink,
    PaymentLinkStats,
    UpdatePaymentLinkParams,
)

_CUSTOMER_INPUT = ("customer_input_min", "customer_input_max", "customer_input_preset")


def _rules(params: Mapping[str, Any], label: str) -> None:
    """The amount fields each ``amount_mode`` allows, checked before sending (as the Node SDK does)."""
    issues: list[str] = []
    mode = params.get("amount_mode")
    has_input = any(key in params for key in _CUSTOMER_INPUT)
    if mode == "FIXED":
        if "fixed_amount" not in params:
            issues.append("fixed_amount: required when amount_mode is FIXED")
        if has_input:
            issues.append("amount_mode: customer_input fields are not allowed when amount_mode is FIXED")
    elif mode == "CUSTOMER_INPUT":
        if "fixed_amount" in params:
            issues.append("fixed_amount: not allowed when amount_mode is CUSTOMER_INPUT")
        if "customer_input_min" not in params and "customer_input_max" not in params:
            issues.append("customer_input_min: customer_input_min or customer_input_max is required")
    elif mode == "LINE_ITEMS" and ("fixed_amount" in params or has_input):
        issues.append("amount_mode: amount fields are not allowed when amount_mode is LINE_ITEMS")
    if params.get("after_completion_type") == "REDIRECT" and not str(params.get("after_completion_url") or "").strip():
        issues.append("after_completion_url: required when after_completion_type is REDIRECT")
    if issues:
        raise HsrcpayValidationError(label, issues)
    check_metadata(params, label)


def _create(params: CreatePaymentLinkParams, options: RequestOptions | None) -> Request:
    label = "payment_links.create params"
    require(params, label, "name", "currency", "amount_mode")
    _rules(params, label)
    query, body = split_account(params)
    return Request("POST", "/v1/payment-links", query=query, body=body, options=opts(options))


def _update(link_id: str, params: UpdatePaymentLinkParams, options: RequestOptions | None) -> Request:
    label = "payment_links.update params"
    if not params:
        raise HsrcpayValidationError(label, ["params: must contain at least one field to update"])
    _rules(params, label)
    return Request("PATCH", _path(link_id), body=dict(params), options=opts(options))


def _path(link_id: str) -> str:
    return f"/v1/payment-links/{path_id(link_id, 'payment_link_id')}"


class PaymentLinks(SyncResource):
    """Reusable payment links. ``create`` and ``update`` take the API fields as keyword arguments."""

    def create(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreatePaymentLinkParams]
    ) -> PaymentLink:
        return cast(PaymentLink, self._http.data(_create(params, options)))

    def retrieve(self, payment_link_id: str, *, options: RequestOptions | None = None) -> PaymentLink:
        return cast(PaymentLink, self._http.data(Request("GET", _path(payment_link_id), options=opts(options))))

    def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListPaymentLinksParams]
    ) -> Page[PaymentLink]:
        req = Request("GET", "/v1/payment-links", query=params, options=opts(options))
        return cast("Page[PaymentLink]", self._http.page(req))

    def update(
        self, payment_link_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdatePaymentLinkParams]
    ) -> PaymentLink:
        return cast(PaymentLink, self._http.data(_update(payment_link_id, params, options)))

    def archive(self, payment_link_id: str, *, options: RequestOptions | None = None) -> PaymentLink:
        req = Request("POST", f"{_path(payment_link_id)}/archive", options=opts(options))
        return cast(PaymentLink, self._http.data(req))

    def open(
        self, payment_link_id: str, *, options: RequestOptions | None = None, **params: Unpack[OpenPaymentLinkParams]
    ) -> dict[str, Any]:
        """Opens a checkout session from the link and returns its hosted URL."""
        req = Request("POST", f"{_path(payment_link_id)}/open", body=dict(params), options=opts(options))
        return cast("dict[str, Any]", self._http.data(req))

    def stats(self, payment_link_id: str, *, options: RequestOptions | None = None) -> PaymentLinkStats:
        req = Request("GET", f"{_path(payment_link_id)}/stats", options=opts(options))
        return cast(PaymentLinkStats, self._http.data(req))


class AsyncPaymentLinks(AsyncResource):
    async def create(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreatePaymentLinkParams]
    ) -> PaymentLink:
        return cast(PaymentLink, await self._http.data(_create(params, options)))

    async def retrieve(self, payment_link_id: str, *, options: RequestOptions | None = None) -> PaymentLink:
        return cast(PaymentLink, await self._http.data(Request("GET", _path(payment_link_id), options=opts(options))))

    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListPaymentLinksParams]
    ) -> Page[PaymentLink]:
        req = Request("GET", "/v1/payment-links", query=params, options=opts(options))
        return cast("Page[PaymentLink]", await self._http.page(req))

    async def update(
        self, payment_link_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdatePaymentLinkParams]
    ) -> PaymentLink:
        return cast(PaymentLink, await self._http.data(_update(payment_link_id, params, options)))

    async def archive(self, payment_link_id: str, *, options: RequestOptions | None = None) -> PaymentLink:
        req = Request("POST", f"{_path(payment_link_id)}/archive", options=opts(options))
        return cast(PaymentLink, await self._http.data(req))

    async def open(
        self, payment_link_id: str, *, options: RequestOptions | None = None, **params: Unpack[OpenPaymentLinkParams]
    ) -> dict[str, Any]:
        req = Request("POST", f"{_path(payment_link_id)}/open", body=dict(params), options=opts(options))
        return cast("dict[str, Any]", await self._http.data(req))

    async def stats(self, payment_link_id: str, *, options: RequestOptions | None = None) -> PaymentLinkStats:
        req = Request("GET", f"{_path(payment_link_id)}/stats", options=opts(options))
        return cast(PaymentLinkStats, await self._http.data(req))
