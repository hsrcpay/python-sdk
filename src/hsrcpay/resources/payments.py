from __future__ import annotations

from typing import Any, cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, check_metadata, opts, require, split_account
from ..types import (
    ApplyWalletParams,
    ConfirmedPayment,
    ConfirmPaymentParams,
    CreatePaymentParams,
    ListPaymentsParams,
    Page,
    Payment,
    PaymentTimelineParams,
    RefundPaymentParams,
    RetrievePaymentParams,
)
from .wallets import check_positive


def _create(params: CreatePaymentParams, options: RequestOptions | None) -> Request:
    label = "payments.create params"
    check_metadata(params, label)
    amount = params.get("amount")
    if amount is not None and (not isinstance(amount, int) or isinstance(amount, bool) or amount < 10):
        raise HsrcpayValidationError(label, ["amount: must be an integer of at least 10 (minor units, 10 = 0.10)"])
    preferences = params.get("preferences") or {}
    if preferences.get("capture") == "manual" and (params.get("installments") or 0) > 0:
        raise HsrcpayValidationError(label, ["preferences.capture: capture must be automatic for installment payments"])
    query, body = split_account(params)
    return Request("POST", "/v1/payments", query=query, body=body, options=opts(options))


def _confirm(payment_id: str, params: ConfirmPaymentParams, options: RequestOptions | None) -> Request:
    if "payment_method" not in params:
        raise HsrcpayValidationError("payments.confirm params", ["payment_method: required"])
    path = f"/v1/payments/{path_id(payment_id, 'payment_id')}/confirm"
    return Request("POST", path, body=dict(params), honors_idempotency_key=True, options=opts(options))


def _apply_wallet(payment_id: str, params: ApplyWalletParams, options: RequestOptions | None) -> Request:
    label = "payments.apply_wallet params"
    require(params, label, "wallet_id")
    check_positive(label, amount=params.get("amount"))
    return _action(payment_id, "wallet", options, dict(params))


def _remove_wallet(payment_id: str, options: RequestOptions | None) -> Request:
    return Request("DELETE", f"/v1/payments/{path_id(payment_id, 'payment_id')}/wallet", options=opts(options))


def _refund(payment_id: str, params: RefundPaymentParams, options: RequestOptions | None) -> Request:
    check_positive("payments.refund params", amount=params.get("amount"))
    return _action(payment_id, "refund", options, dict(params))


def _action(payment_id: str, action: str, options: RequestOptions | None, body: Any = None) -> Request:
    return Request(
        "POST", f"/v1/payments/{path_id(payment_id, 'payment_id')}/{action}", body=body, options=opts(options)
    )


class Payments(SyncResource):
    def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreatePaymentParams]) -> Payment:
        return cast(Payment, self._http.data(_create(params, options)))

    def retrieve(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[RetrievePaymentParams]
    ) -> Payment:
        req = Request("GET", f"/v1/payments/{path_id(payment_id, 'payment_id')}", query=params, options=opts(options))
        return cast(Payment, self._http.data(req))

    def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListPaymentsParams]) -> Page[Payment]:
        return cast(
            "Page[Payment]", self._http.page(Request("GET", "/v1/payments", query=params, options=opts(options)))
        )

    def confirm(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[ConfirmPaymentParams]
    ) -> ConfirmedPayment:
        """Attaches a payment method and runs the confirmation. Pass ``options={"idempotency_key": ...}`` to make
        retries safe. A declined card is not an error: ``confirmResult["ok"]`` is ``False``."""
        return cast(ConfirmedPayment, self._http.data(_confirm(payment_id, params, options)))

    def capture(self, payment_id: str, *, options: RequestOptions | None = None) -> Payment:
        """Captures an authorized payment in full."""
        return cast(Payment, self._http.data(_action(payment_id, "capture", options)))

    def cancel(self, payment_id: str, *, options: RequestOptions | None = None) -> Payment:
        """Voids an authorized payment before capture."""
        return cast(Payment, self._http.data(_action(payment_id, "cancel", options)))

    def refund(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[RefundPaymentParams]
    ) -> Payment:
        """Refunds all of a succeeded payment, or ``amount`` of it. Crypto refunds take a ``destination``."""
        return cast(Payment, self._http.data(_refund(payment_id, params, options)))

    def apply_wallet(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[ApplyWalletParams]
    ) -> Payment:
        """Holds an amount of a wallet for the payment; the rest is charged to a payment method on ``confirm``."""
        return cast(Payment, self._http.data(_apply_wallet(payment_id, params, options)))

    def remove_wallet(self, payment_id: str, *, options: RequestOptions | None = None) -> Payment:
        """Frees the held amount; the whole payment is left to charge."""
        return cast(Payment, self._http.data(_remove_wallet(payment_id, options)))

    def accept(self, payment_id: str, *, options: RequestOptions | None = None) -> Payment:
        """Accepts the received funds of a crypto payment in ``REQUIRES_REVIEW``; the payment succeeds."""
        return cast(Payment, self._http.data(_action(payment_id, "accept", options)))

    def methods(self, payment_id: str, *, options: RequestOptions | None = None) -> dict[str, Any]:
        """The methods this payment can be paid with, once per method key."""
        req = Request("GET", f"/v1/payments/{path_id(payment_id, 'payment_id')}/methods", options=opts(options))
        return cast("dict[str, Any]", self._http.data(req))

    def timeline(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[PaymentTimelineParams]
    ) -> dict[str, Any]:
        path = f"/v1/payments/{path_id(payment_id, 'payment_id')}/timeline"
        return cast("dict[str, Any]", self._http.data(Request("GET", path, query=params, options=opts(options))))


class AsyncPayments(AsyncResource):
    async def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreatePaymentParams]) -> Payment:
        return cast(Payment, await self._http.data(_create(params, options)))

    async def retrieve(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[RetrievePaymentParams]
    ) -> Payment:
        req = Request("GET", f"/v1/payments/{path_id(payment_id, 'payment_id')}", query=params, options=opts(options))
        return cast(Payment, await self._http.data(req))

    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListPaymentsParams]
    ) -> Page[Payment]:
        req = Request("GET", "/v1/payments", query=params, options=opts(options))
        return cast("Page[Payment]", await self._http.page(req))

    async def confirm(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[ConfirmPaymentParams]
    ) -> ConfirmedPayment:
        """Attaches a payment method and runs the confirmation. Pass ``options={"idempotency_key": ...}`` to make
        retries safe. A declined card is not an error: ``confirmResult["ok"]`` is ``False``."""
        return cast(ConfirmedPayment, await self._http.data(_confirm(payment_id, params, options)))

    async def capture(self, payment_id: str, *, options: RequestOptions | None = None) -> Payment:
        return cast(Payment, await self._http.data(_action(payment_id, "capture", options)))

    async def cancel(self, payment_id: str, *, options: RequestOptions | None = None) -> Payment:
        return cast(Payment, await self._http.data(_action(payment_id, "cancel", options)))

    async def refund(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[RefundPaymentParams]
    ) -> Payment:
        return cast(Payment, await self._http.data(_refund(payment_id, params, options)))

    async def apply_wallet(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[ApplyWalletParams]
    ) -> Payment:
        return cast(Payment, await self._http.data(_apply_wallet(payment_id, params, options)))

    async def remove_wallet(self, payment_id: str, *, options: RequestOptions | None = None) -> Payment:
        return cast(Payment, await self._http.data(_remove_wallet(payment_id, options)))

    async def accept(self, payment_id: str, *, options: RequestOptions | None = None) -> Payment:
        return cast(Payment, await self._http.data(_action(payment_id, "accept", options)))

    async def methods(self, payment_id: str, *, options: RequestOptions | None = None) -> dict[str, Any]:
        req = Request("GET", f"/v1/payments/{path_id(payment_id, 'payment_id')}/methods", options=opts(options))
        return cast("dict[str, Any]", await self._http.data(req))

    async def timeline(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[PaymentTimelineParams]
    ) -> dict[str, Any]:
        path = f"/v1/payments/{path_id(payment_id, 'payment_id')}/timeline"
        return cast("dict[str, Any]", await self._http.data(Request("GET", path, query=params, options=opts(options))))


class PublicPayments(SyncResource):
    """Payment calls open to a publishable key: read and confirm only. The payment id comes from
    ``checkout_sessions.prepare``."""

    def retrieve(self, payment_id: str, *, options: RequestOptions | None = None) -> Payment:
        req = Request("GET", f"/v1/payments/{path_id(payment_id, 'payment_id')}", options=opts(options))
        return cast(Payment, self._http.data(req))

    def confirm(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[ConfirmPaymentParams]
    ) -> ConfirmedPayment:
        return cast(ConfirmedPayment, self._http.data(_confirm(payment_id, params, options)))

    def methods(self, payment_id: str, *, options: RequestOptions | None = None) -> dict[str, Any]:
        req = Request("GET", f"/v1/payments/{path_id(payment_id, 'payment_id')}/methods", options=opts(options))
        return cast("dict[str, Any]", self._http.data(req))

    def timeline(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[PaymentTimelineParams]
    ) -> dict[str, Any]:
        path = f"/v1/payments/{path_id(payment_id, 'payment_id')}/timeline"
        return cast("dict[str, Any]", self._http.data(Request("GET", path, query=params, options=opts(options))))


class AsyncPublicPayments(AsyncResource):
    async def retrieve(self, payment_id: str, *, options: RequestOptions | None = None) -> Payment:
        req = Request("GET", f"/v1/payments/{path_id(payment_id, 'payment_id')}", options=opts(options))
        return cast(Payment, await self._http.data(req))

    async def confirm(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[ConfirmPaymentParams]
    ) -> ConfirmedPayment:
        return cast(ConfirmedPayment, await self._http.data(_confirm(payment_id, params, options)))

    async def methods(self, payment_id: str, *, options: RequestOptions | None = None) -> dict[str, Any]:
        req = Request("GET", f"/v1/payments/{path_id(payment_id, 'payment_id')}/methods", options=opts(options))
        return cast("dict[str, Any]", await self._http.data(req))

    async def timeline(
        self, payment_id: str, *, options: RequestOptions | None = None, **params: Unpack[PaymentTimelineParams]
    ) -> dict[str, Any]:
        path = f"/v1/payments/{path_id(payment_id, 'payment_id')}/timeline"
        return cast("dict[str, Any]", await self._http.data(Request("GET", path, query=params, options=opts(options))))
