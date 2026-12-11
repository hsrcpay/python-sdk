from __future__ import annotations

import builtins
from collections.abc import Mapping
from typing import Any, cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, check_metadata, opts, require
from ..types import (
    AdjustCustomerCreditParams,
    ApplyCustomerCreditParams,
    CustomerCreditBalance,
    CustomerCreditBalanceParams,
    CustomerCreditTransaction,
    IssueCustomerCreditParams,
    ListCustomerCreditTransactionsParams,
    Page,
)


def _path(customer_id: str, action: str) -> str:
    return f"/v1/customers/{path_id(customer_id, 'customer_id')}/credits/{action}"


def _integer(value: object) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.lstrip("-").isdigit():
        return int(value)
    return None


def _check_amount(params: Mapping[str, Any], key: str, label: str, *, allow_negative: bool) -> None:
    if key not in params:
        return
    amount = _integer(params[key])
    valid = amount is not None and (amount != 0 if allow_negative else amount > 0)
    if not valid:
        rule = "a non-zero integer" if allow_negative else "a positive integer"
        raise HsrcpayValidationError(label, [f"{key}: must be {rule} (minor units)"])


def _issue(customer_id: str, params: IssueCustomerCreditParams, options: RequestOptions | None) -> Request:
    label = "customers.credits.issue params"
    require(params, label, "currency", "amount", "reason")
    _check_amount(params, "amount", label, allow_negative=False)
    check_metadata(params, label)
    return Request("POST", _path(customer_id, "issue"), body=dict(params), options=opts(options))


def _apply(customer_id: str, params: ApplyCustomerCreditParams, options: RequestOptions | None) -> Request:
    label = "customers.credits.apply params"
    require(params, label, "invoice_id")
    _check_amount(params, "max_amount", label, allow_negative=False)
    return Request("POST", _path(customer_id, "apply"), body=dict(params), options=opts(options))


def _adjust(customer_id: str, params: AdjustCustomerCreditParams, options: RequestOptions | None) -> Request:
    label = "customers.credits.adjust params"
    require(params, label, "currency", "amount")
    _check_amount(params, "amount", label, allow_negative=True)
    check_metadata(params, label)
    return Request("POST", _path(customer_id, "adjust"), body=dict(params), options=opts(options))


class CustomerCredits(SyncResource):
    """The customer's credit balance in money, per currency. It pays invoices before the card is charged."""

    def balance(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[CustomerCreditBalanceParams]
    ) -> builtins.list[CustomerCreditBalance]:
        req = Request("GET", _path(customer_id, "balance"), query=params, options=opts(options))
        return cast("builtins.list[CustomerCreditBalance]", self._http.data(req))

    def transactions(
        self,
        customer_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[ListCustomerCreditTransactionsParams],
    ) -> Page[CustomerCreditTransaction]:
        req = Request("GET", _path(customer_id, "transactions"), query=params, options=opts(options))
        return cast("Page[CustomerCreditTransaction]", self._http.page(req))

    def issue(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[IssueCustomerCreditParams]
    ) -> CustomerCreditTransaction:
        return cast(CustomerCreditTransaction, self._http.data(_issue(customer_id, params, options)))

    def apply(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[ApplyCustomerCreditParams]
    ) -> CustomerCreditTransaction:
        """Pays an open invoice from the balance, up to ``max_amount``."""
        return cast(CustomerCreditTransaction, self._http.data(_apply(customer_id, params, options)))

    def adjust(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[AdjustCustomerCreditParams]
    ) -> CustomerCreditTransaction:
        return cast(CustomerCreditTransaction, self._http.data(_adjust(customer_id, params, options)))


class AsyncCustomerCredits(AsyncResource):
    async def balance(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[CustomerCreditBalanceParams]
    ) -> builtins.list[CustomerCreditBalance]:
        req = Request("GET", _path(customer_id, "balance"), query=params, options=opts(options))
        return cast("builtins.list[CustomerCreditBalance]", await self._http.data(req))

    async def transactions(
        self,
        customer_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[ListCustomerCreditTransactionsParams],
    ) -> Page[CustomerCreditTransaction]:
        req = Request("GET", _path(customer_id, "transactions"), query=params, options=opts(options))
        return cast("Page[CustomerCreditTransaction]", await self._http.page(req))

    async def issue(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[IssueCustomerCreditParams]
    ) -> CustomerCreditTransaction:
        return cast(CustomerCreditTransaction, await self._http.data(_issue(customer_id, params, options)))

    async def apply(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[ApplyCustomerCreditParams]
    ) -> CustomerCreditTransaction:
        return cast(CustomerCreditTransaction, await self._http.data(_apply(customer_id, params, options)))

    async def adjust(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[AdjustCustomerCreditParams]
    ) -> CustomerCreditTransaction:
        return cast(CustomerCreditTransaction, await self._http.data(_adjust(customer_id, params, options)))
