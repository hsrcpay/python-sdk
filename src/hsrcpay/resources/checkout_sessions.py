from __future__ import annotations

import builtins
from typing import Any, cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, check_metadata, opts, split_account
from ..types import (
    CreateCheckoutSessionParams,
    ListCheckoutSessionsParams,
    Page,
    PrepareCheckoutParams,
    UpdateCheckoutSessionParams,
)

CheckoutSession = dict[str, Any]

#: Most wallets one session can offer.
MAX_SESSION_WALLETS = 5


def _create(params: CreateCheckoutSessionParams, options: RequestOptions | None) -> Request:
    label = "checkout_sessions.create params"
    issues: list[str] = []
    if "currency" not in params:
        issues.append("currency: required")
    if "line_items" not in params and ("amount" not in params or "url" not in params):
        issues.append("line_items: provide line_items, or both amount and url")
    if "wallet_ids" in params and not 1 <= len(params["wallet_ids"]) <= MAX_SESSION_WALLETS:
        issues.append(f"wallet_ids: 1 to {MAX_SESSION_WALLETS} wallets")
    if "top_up_wallet_id" in params and ("line_items" in params or "wallet_ids" in params):
        issues.append("top_up_wallet_id: cannot be combined with line_items or wallet_ids")
    if issues:
        raise HsrcpayValidationError(label, issues)
    check_metadata(params, label)
    query, body = split_account(params)
    return Request("POST", "/v1/checkout-sessions", query=query, body=body, options=opts(options))


def _path(session_id: str) -> str:
    return f"/v1/checkout-sessions/{path_id(session_id, 'session_id')}"


def _token_path(token: str) -> str:
    return f"/v1/checkout-sessions/token/{path_id(token, 'token')}"


def _search(q: str, account_id: str, options: RequestOptions | None) -> Request:
    query = {"q": q, "account_id": path_id(account_id, "account_id")}
    return Request("GET", "/v1/checkout-sessions/search", query=query, options=opts(options))


def _update_amount(token: str, amount: int, options: RequestOptions | None) -> Request:
    if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
        raise HsrcpayValidationError("checkout_sessions.update_amount params", ["amount: must be a positive integer"])
    return Request("PATCH", f"{_token_path(token)}/amount", body={"amount": amount}, options=opts(options))


def _use_wallet(token: str, wallet_id: str | None, confirm: bool | None, options: RequestOptions | None) -> Request:
    body: dict[str, Any] = {"wallet_id": wallet_id}
    if confirm is not None:
        body["confirm"] = confirm
    return Request("POST", f"{_token_path(token)}/wallet", body=body, options=opts(options))


class CheckoutSessions(SyncResource):
    """Hosted checkout sessions (secret key)."""

    def create(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreateCheckoutSessionParams]
    ) -> CheckoutSession:
        return cast(CheckoutSession, self._http.data(_create(params, options)))

    def retrieve(self, session_id: str, *, options: RequestOptions | None = None) -> CheckoutSession:
        return cast(CheckoutSession, self._http.data(Request("GET", _path(session_id), options=opts(options))))

    def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListCheckoutSessionsParams]
    ) -> Page[CheckoutSession]:
        req = Request("GET", "/v1/checkout-sessions", query=params, options=opts(options))
        return cast("Page[CheckoutSession]", self._http.page(req))

    def update(
        self, session_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateCheckoutSessionParams]
    ) -> CheckoutSession:
        req = Request("PUT", _path(session_id), body=dict(params), options=opts(options))
        return cast(CheckoutSession, self._http.data(req))

    def expire(self, session_id: str, *, options: RequestOptions | None = None) -> CheckoutSession:
        req = Request("POST", f"{_path(session_id)}/expire", options=opts(options))
        return cast(CheckoutSession, self._http.data(req))

    def search(
        self, *, q: str, account_id: str, options: RequestOptions | None = None
    ) -> builtins.list[CheckoutSession]:
        return cast("builtins.list[CheckoutSession]", self._http.data(_search(q, account_id, options)))


class PublicCheckoutSessions(SyncResource):
    """The hosted checkout flow for a publishable key: read, set the amount, prepare."""

    def retrieve_by_token(self, token: str, *, options: RequestOptions | None = None) -> CheckoutSession:
        return cast(CheckoutSession, self._http.data(Request("GET", _token_path(token), options=opts(options))))

    def update_amount(self, token: str, *, amount: int, options: RequestOptions | None = None) -> CheckoutSession:
        """Sets the customer-entered amount of a session in customer-chooses-amount mode."""
        return cast(CheckoutSession, self._http.data(_update_amount(token, amount, options)))

    def prepare(
        self, token: str, *, options: RequestOptions | None = None, **params: Unpack[PrepareCheckoutParams]
    ) -> dict[str, Any]:
        req = Request("POST", f"{_token_path(token)}/prepare", body=dict(params), options=opts(options))
        return cast("dict[str, Any]", self._http.data(req))

    def use_wallet(
        self, token: str, *, wallet_id: str | None, confirm: bool | None = None, options: RequestOptions | None = None
    ) -> CheckoutSession:
        """Pays the session's payment, or a part of it, with an attached wallet. Call it after ``prepare``.
        ``wallet_id=None`` takes the wallet off; ``confirm=True`` pays now with the wallet alone."""
        return cast(CheckoutSession, self._http.data(_use_wallet(token, wallet_id, confirm, options)))


class AsyncCheckoutSessions(AsyncResource):
    async def create(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreateCheckoutSessionParams]
    ) -> CheckoutSession:
        return cast(CheckoutSession, await self._http.data(_create(params, options)))

    async def retrieve(self, session_id: str, *, options: RequestOptions | None = None) -> CheckoutSession:
        return cast(CheckoutSession, await self._http.data(Request("GET", _path(session_id), options=opts(options))))

    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListCheckoutSessionsParams]
    ) -> Page[CheckoutSession]:
        req = Request("GET", "/v1/checkout-sessions", query=params, options=opts(options))
        return cast("Page[CheckoutSession]", await self._http.page(req))

    async def update(
        self, session_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateCheckoutSessionParams]
    ) -> CheckoutSession:
        req = Request("PUT", _path(session_id), body=dict(params), options=opts(options))
        return cast(CheckoutSession, await self._http.data(req))

    async def expire(self, session_id: str, *, options: RequestOptions | None = None) -> CheckoutSession:
        req = Request("POST", f"{_path(session_id)}/expire", options=opts(options))
        return cast(CheckoutSession, await self._http.data(req))

    async def search(
        self, *, q: str, account_id: str, options: RequestOptions | None = None
    ) -> builtins.list[CheckoutSession]:
        return cast("builtins.list[CheckoutSession]", await self._http.data(_search(q, account_id, options)))


class AsyncPublicCheckoutSessions(AsyncResource):
    async def retrieve_by_token(self, token: str, *, options: RequestOptions | None = None) -> CheckoutSession:
        return cast(CheckoutSession, await self._http.data(Request("GET", _token_path(token), options=opts(options))))

    async def update_amount(self, token: str, *, amount: int, options: RequestOptions | None = None) -> CheckoutSession:
        return cast(CheckoutSession, await self._http.data(_update_amount(token, amount, options)))

    async def prepare(
        self, token: str, *, options: RequestOptions | None = None, **params: Unpack[PrepareCheckoutParams]
    ) -> dict[str, Any]:
        req = Request("POST", f"{_token_path(token)}/prepare", body=dict(params), options=opts(options))
        return cast("dict[str, Any]", await self._http.data(req))

    async def use_wallet(
        self, token: str, *, wallet_id: str | None, confirm: bool | None = None, options: RequestOptions | None = None
    ) -> CheckoutSession:
        return cast(CheckoutSession, await self._http.data(_use_wallet(token, wallet_id, confirm, options)))
