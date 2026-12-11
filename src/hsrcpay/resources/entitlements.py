from __future__ import annotations

import builtins
import re
from typing import cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import AsyncHttp, Request, RequestOptions, SyncHttp, path_id
from .._resource import AsyncResource, SyncResource, opts, require, split_account
from ..types import (
    AdjustCreditLedgerParams,
    CreateEntitlementGrantParams,
    CreditAdjustment,
    CreditLedgerEntry,
    CustomerEntitlementScopeParams,
    EntitlementCheckParams,
    EntitlementCheckResult,
    EntitlementGrant,
    ListCreditLedgerParams,
    ListEntitlementGrantsParams,
    Page,
    ResolvedEntitlement,
)

_SIGNED_DECIMAL = re.compile(r"^-?\d+(\.\d{1,9})?$")
_LEDGER_KEY = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def _customer(customer_id: str) -> str:
    return f"/v1/customers/{path_id(customer_id, 'customer_id')}"


def _check(params: EntitlementCheckParams, options: RequestOptions | None) -> Request:
    label = "entitlements.check params"
    require(params, label, "lookup_key")
    issues: list[str] = []
    has_id = params.get("customer_id") is not None
    has_reference = params.get("customer_external_reference") is not None
    if has_id == has_reference:
        issues.append("customer_id: provide exactly one of customer_id or customer_external_reference")
    if params.get("consume") is True and not params.get("idempotency_key"):
        issues.append("idempotency_key: required when consume is true")
    if issues:
        raise HsrcpayValidationError(label, issues)
    query, body = split_account(params)
    return Request("POST", "/v1/entitlements/check", query=query, body=body, options=opts(options))


def _create_grant(customer_id: str, params: CreateEntitlementGrantParams, options: RequestOptions | None) -> Request:
    require(params, "customers.entitlements.grants.create params", "feature_id", "value")
    query, body = split_account(params)
    path = f"{_customer(customer_id)}/entitlement-grants"
    return Request("POST", path, query=query, body=body, options=opts(options))


def _adjust(customer_id: str, params: AdjustCreditLedgerParams, options: RequestOptions | None) -> Request:
    label = "customers.entitlements.credit_ledger.adjust params"
    require(params, label, "feature", "amount", "reason", "idempotency_key")
    issues: list[str] = []
    if not _SIGNED_DECIMAL.match(str(params["amount"])):
        issues.append("amount: must be a signed decimal with at most 9 fractional digits")
    if not 3 <= len(params["reason"].strip()) <= 500:
        issues.append("reason: 3 to 500 characters")
    if not _LEDGER_KEY.match(params["idempotency_key"]):
        issues.append("idempotency_key: letters, digits, '_' or '-' (1 to 64 characters)")
    if issues:
        raise HsrcpayValidationError(label, issues)
    query, body = split_account(params)
    path = f"{_customer(customer_id)}/credit-ledger/adjustments"
    return Request("POST", path, query=query, body=body, options=opts(options))


class Entitlements(SyncResource):
    def check(
        self, *, options: RequestOptions | None = None, **params: Unpack[EntitlementCheckParams]
    ) -> EntitlementCheckResult:
        """Whether the customer may use a feature now. ``consume=True`` also records the usage."""
        return cast(EntitlementCheckResult, self._http.data(_check(params, options)))


class AsyncEntitlements(AsyncResource):
    async def check(
        self, *, options: RequestOptions | None = None, **params: Unpack[EntitlementCheckParams]
    ) -> EntitlementCheckResult:
        return cast(EntitlementCheckResult, await self._http.data(_check(params, options)))


class EntitlementGrants(SyncResource):
    """Entitlements given to one customer directly, outside a subscription."""

    def list(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListEntitlementGrantsParams]
    ) -> Page[EntitlementGrant]:
        req = Request("GET", f"{_customer(customer_id)}/entitlement-grants", query=params, options=opts(options))
        return cast("Page[EntitlementGrant]", self._http.page(req))

    def create(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[CreateEntitlementGrantParams]
    ) -> EntitlementGrant:
        return cast(EntitlementGrant, self._http.data(_create_grant(customer_id, params, options)))

    def revoke(
        self,
        customer_id: str,
        grant_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[CustomerEntitlementScopeParams],
    ) -> EntitlementGrant:
        path = f"{_customer(customer_id)}/entitlement-grants/{path_id(grant_id, 'grant_id')}"
        return cast(EntitlementGrant, self._http.data(Request("DELETE", path, query=params, options=opts(options))))


class AsyncEntitlementGrants(AsyncResource):
    async def list(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListEntitlementGrantsParams]
    ) -> Page[EntitlementGrant]:
        req = Request("GET", f"{_customer(customer_id)}/entitlement-grants", query=params, options=opts(options))
        return cast("Page[EntitlementGrant]", await self._http.page(req))

    async def create(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[CreateEntitlementGrantParams]
    ) -> EntitlementGrant:
        return cast(EntitlementGrant, await self._http.data(_create_grant(customer_id, params, options)))

    async def revoke(
        self,
        customer_id: str,
        grant_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[CustomerEntitlementScopeParams],
    ) -> EntitlementGrant:
        path = f"{_customer(customer_id)}/entitlement-grants/{path_id(grant_id, 'grant_id')}"
        req = Request("DELETE", path, query=params, options=opts(options))
        return cast(EntitlementGrant, await self._http.data(req))


class CreditLedger(SyncResource):
    """Usage credits of credit features (not money; see ``customers.credits`` for that)."""

    def list(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListCreditLedgerParams]
    ) -> Page[CreditLedgerEntry]:
        req = Request("GET", f"{_customer(customer_id)}/credit-ledger", query=params, options=opts(options))
        return cast("Page[CreditLedgerEntry]", self._http.page(req))

    def adjust(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[AdjustCreditLedgerParams]
    ) -> CreditAdjustment:
        """Adds or removes credits. A repeated ``idempotency_key`` answers ``replayed=True`` and changes nothing."""
        return cast(CreditAdjustment, self._http.data(_adjust(customer_id, params, options)))


class AsyncCreditLedger(AsyncResource):
    async def list(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListCreditLedgerParams]
    ) -> Page[CreditLedgerEntry]:
        req = Request("GET", f"{_customer(customer_id)}/credit-ledger", query=params, options=opts(options))
        return cast("Page[CreditLedgerEntry]", await self._http.page(req))

    async def adjust(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[AdjustCreditLedgerParams]
    ) -> CreditAdjustment:
        return cast(CreditAdjustment, await self._http.data(_adjust(customer_id, params, options)))


class CustomerEntitlements(SyncResource):
    def __init__(self, http: SyncHttp) -> None:
        super().__init__(http)
        self.grants = EntitlementGrants(http)
        self.credit_ledger = CreditLedger(http)

    def active(
        self,
        customer_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[CustomerEntitlementScopeParams],
    ) -> builtins.list[ResolvedEntitlement]:
        """Every feature the customer has now, merged from subscriptions and grants."""
        req = Request("GET", f"{_customer(customer_id)}/active-entitlements", query=params, options=opts(options))
        return cast("builtins.list[ResolvedEntitlement]", self._http.data(req))


class AsyncCustomerEntitlements(AsyncResource):
    def __init__(self, http: AsyncHttp) -> None:
        super().__init__(http)
        self.grants = AsyncEntitlementGrants(http)
        self.credit_ledger = AsyncCreditLedger(http)

    async def active(
        self,
        customer_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[CustomerEntitlementScopeParams],
    ) -> builtins.list[ResolvedEntitlement]:
        req = Request("GET", f"{_customer(customer_id)}/active-entitlements", query=params, options=opts(options))
        return cast("builtins.list[ResolvedEntitlement]", await self._http.data(req))
