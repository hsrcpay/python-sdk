from __future__ import annotations

from typing import cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, check_metadata, opts, require
from ..types import AttachPaymentMethodParams, CreatePaymentMethodParams, ListPaymentMethodsParams, Page, PaymentMethod

_WALLET_FIELDS = frozenset({"brand", "handle", "cashtag"})
_CRYPTO_FIELDS = frozenset({"asset", "network", "payer_address", "refund_address"})


def _path(payment_method_id: str) -> str:
    return f"/v1/payment-methods/{path_id(payment_method_id, 'payment_method_id')}"


def _create(params: CreatePaymentMethodParams, options: RequestOptions | None) -> Request:
    label = "payment_methods.create params"
    kind = params.get("kind")
    if kind == "wallet":
        require(params, label, "brand")
        foreign = sorted(set(params) & _CRYPTO_FIELDS)
    elif kind == "crypto":
        require(params, label, "asset", "network")
        foreign = sorted(set(params) & _WALLET_FIELDS)
    else:
        raise HsrcpayValidationError(label, ['kind: must be "wallet" or "crypto"'])
    if foreign:
        raise HsrcpayValidationError(label, [f"{key}: not allowed for kind {kind}" for key in foreign])
    check_metadata(params, label)
    # ``account_id`` stays in the body on this route.
    return Request("POST", "/v1/payment-methods", body=dict(params), options=opts(options))


def _list(params: ListPaymentMethodsParams, options: RequestOptions | None) -> Request:
    return Request("GET", "/v1/payment-methods", query=params, options=opts(options))


def _attach(payment_method_id: str, params: AttachPaymentMethodParams, options: RequestOptions | None) -> Request:
    require(params, "payment_methods.attach params", "customer_id")
    return Request("POST", f"{_path(payment_method_id)}/attach", body=dict(params), options=opts(options))


class PaymentMethods(SyncResource):
    """Saved payment methods. The method id identifies the account, so ``retrieve``, ``delete``, ``attach`` and
    ``detach`` take no ``account_id``."""

    def create(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreatePaymentMethodParams]
    ) -> PaymentMethod:
        """Creates a wallet or crypto method. Card methods are saved by confirming a payment with ``save: True``."""
        return cast(PaymentMethod, self._http.data(_create(params, options)))

    def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListPaymentMethodsParams]
    ) -> Page[PaymentMethod]:
        return cast("Page[PaymentMethod]", self._http.page(_list(params, options)))

    def retrieve(self, payment_method_id: str, *, options: RequestOptions | None = None) -> PaymentMethod:
        req = Request("GET", _path(payment_method_id), options=opts(options))
        return cast(PaymentMethod, self._http.data(req))

    def delete(self, payment_method_id: str, *, options: RequestOptions | None = None) -> None:
        """Detaches the method from its customer and removes it."""
        self._http.data(Request("DELETE", _path(payment_method_id), options=opts(options)))

    def attach(
        self,
        payment_method_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[AttachPaymentMethodParams],
    ) -> PaymentMethod:
        return cast(PaymentMethod, self._http.data(_attach(payment_method_id, params, options)))

    def detach(self, payment_method_id: str, *, options: RequestOptions | None = None) -> PaymentMethod:
        """Takes the method off its current customer."""
        req = Request("POST", f"{_path(payment_method_id)}/detach", body={}, options=opts(options))
        return cast(PaymentMethod, self._http.data(req))


class AsyncPaymentMethods(AsyncResource):
    async def create(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreatePaymentMethodParams]
    ) -> PaymentMethod:
        return cast(PaymentMethod, await self._http.data(_create(params, options)))

    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListPaymentMethodsParams]
    ) -> Page[PaymentMethod]:
        return cast("Page[PaymentMethod]", await self._http.page(_list(params, options)))

    async def retrieve(self, payment_method_id: str, *, options: RequestOptions | None = None) -> PaymentMethod:
        req = Request("GET", _path(payment_method_id), options=opts(options))
        return cast(PaymentMethod, await self._http.data(req))

    async def delete(self, payment_method_id: str, *, options: RequestOptions | None = None) -> None:
        await self._http.data(Request("DELETE", _path(payment_method_id), options=opts(options)))

    async def attach(
        self,
        payment_method_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[AttachPaymentMethodParams],
    ) -> PaymentMethod:
        return cast(PaymentMethod, await self._http.data(_attach(payment_method_id, params, options)))

    async def detach(self, payment_method_id: str, *, options: RequestOptions | None = None) -> PaymentMethod:
        req = Request("POST", f"{_path(payment_method_id)}/detach", body={}, options=opts(options))
        return cast(PaymentMethod, await self._http.data(req))
