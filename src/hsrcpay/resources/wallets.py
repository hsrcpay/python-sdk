from __future__ import annotations

import builtins
from typing import cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import AsyncHttp, Request, RequestOptions, SyncHttp, path_id
from .._resource import AsyncResource, SyncResource, check_metadata, opts, require, split_account, wire_query
from ..types import (
    CaptureWalletHoldParams,
    CreateWalletHoldParams,
    CreateWalletParams,
    CreditWalletParams,
    DebitWalletParams,
    ListWalletHoldsParams,
    ListWalletsParams,
    ListWalletTransactionsParams,
    Page,
    ReverseWalletTransactionParams,
    TransferWalletCreditsParams,
    UpdateWalletAutoTopUpParams,
    UpdateWalletParams,
    Wallet,
    WalletAutoTopUp,
    WalletGrant,
    WalletHold,
    WalletPeriodParams,
    WalletStatement,
    WalletTransaction,
)


def _path(wallet_id: str, suffix: str = "") -> str:
    return f"/v1/wallets/{path_id(wallet_id, 'wallet_id')}{suffix}"


def _hold(wallet_id: str, hold_id: str, suffix: str = "") -> str:
    return _path(wallet_id, f"/holds/{path_id(hold_id, 'hold_id')}{suffix}")


def check_positive(label: str, **amounts: object) -> None:
    """Refuses a given amount that is not a positive integer; ``None`` means it was not given."""
    issues = [
        f"{key}: must be a positive integer (minor units)"
        for key, value in amounts.items()
        if value is not None and (not isinstance(value, int) or isinstance(value, bool) or value <= 0)
    ]
    if issues:
        raise HsrcpayValidationError(label, issues)


def _create(params: CreateWalletParams, options: RequestOptions | None) -> Request:
    label = "wallets.create params"
    require(params, label, "currency")
    check_metadata(params, label)
    query, body = split_account(params)
    return Request("POST", "/v1/wallets", query=query, body=body, options=opts(options))


def _update(wallet_id: str, params: UpdateWalletParams, options: RequestOptions | None) -> Request:
    check_metadata(params, "wallets.update params")
    return Request("PATCH", _path(wallet_id), body=dict(params), options=opts(options))


def _movement(
    path: str,
    label: str,
    params: CreditWalletParams | DebitWalletParams | TransferWalletCreditsParams | CreateWalletHoldParams,
    options: RequestOptions | None,
) -> Request:
    require(params, label, "amount", "idempotency_key")
    check_positive(label, amount=params["amount"])
    check_metadata(params, label)
    return Request("POST", path, body=dict(params), options=opts(options))


def _redeem(wallet_id: str, code: str, options: RequestOptions | None) -> Request:
    body = {"code": code}
    require(body, "wallets.redeem params", "code")
    return Request("POST", _path(wallet_id, "/redeem"), body=body, options=opts(options))


def _reverse(
    wallet_id: str, transaction_id: str, params: ReverseWalletTransactionParams, options: RequestOptions | None
) -> Request:
    label = "wallets.transactions.reverse params"
    require(params, label, "idempotency_key")
    check_positive(label, amount=params.get("amount"))
    check_metadata(params, label)
    path = _path(wallet_id, f"/transactions/{path_id(transaction_id, 'transaction_id')}/reverse")
    return Request("POST", path, body=dict(params), options=opts(options))


def _capture(wallet_id: str, hold_id: str, params: CaptureWalletHoldParams, options: RequestOptions | None) -> Request:
    check_positive("wallets.holds.capture params", amount=params.get("amount"))
    return Request("POST", _hold(wallet_id, hold_id, "/capture"), body=dict(params), options=opts(options))


def _auto_top_up(wallet_id: str, params: UpdateWalletAutoTopUpParams, options: RequestOptions | None) -> Request:
    label = "wallets.auto_top_up.update params"
    require(params, label, "payment_method_id", "threshold", "amount")
    check_positive(
        label, threshold=params["threshold"], amount=params["amount"], monthly_limit=params.get("monthly_limit")
    )
    return Request("PUT", _path(wallet_id, "/auto-top-up"), body=dict(params), options=opts(options))


class WalletTransactions(SyncResource):
    """The wallet's ledger."""

    def list(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListWalletTransactionsParams]
    ) -> Page[WalletTransaction]:
        """Newest row first."""
        req = Request("GET", _path(wallet_id, "/transactions"), query=wire_query(params), options=opts(options))
        return cast("Page[WalletTransaction]", self._http.page(req))

    def reverse(
        self,
        wallet_id: str,
        transaction_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[ReverseWalletTransactionParams],
    ) -> WalletTransaction:
        """Undoes all or part of a credit, debit or hold capture with a new ledger row. Rows the platform wrote are
        undone by refunding their payment."""
        req = _reverse(wallet_id, transaction_id, params, options)
        return cast(WalletTransaction, self._http.data(req))


class AsyncWalletTransactions(AsyncResource):
    """The wallet's ledger."""

    async def list(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListWalletTransactionsParams]
    ) -> Page[WalletTransaction]:
        """Newest row first."""
        req = Request("GET", _path(wallet_id, "/transactions"), query=wire_query(params), options=opts(options))
        return cast("Page[WalletTransaction]", await self._http.page(req))

    async def reverse(
        self,
        wallet_id: str,
        transaction_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[ReverseWalletTransactionParams],
    ) -> WalletTransaction:
        """Undoes all or part of a credit, debit or hold capture with a new ledger row. Rows the platform wrote are
        undone by refunding their payment."""
        req = _reverse(wallet_id, transaction_id, params, options)
        return cast(WalletTransaction, await self._http.data(req))


class WalletGrants(SyncResource):
    """Balance that was given, not paid for."""

    def list(self, wallet_id: str, *, options: RequestOptions | None = None) -> builtins.list[WalletGrant]:
        """The grants with something left, in the order they are spent."""
        req = Request("GET", _path(wallet_id, "/grants"), options=opts(options))
        return cast("builtins.list[WalletGrant]", self._http.data(req))


class AsyncWalletGrants(AsyncResource):
    """Balance that was given, not paid for."""

    async def list(self, wallet_id: str, *, options: RequestOptions | None = None) -> builtins.list[WalletGrant]:
        """The grants with something left, in the order they are spent."""
        req = Request("GET", _path(wallet_id, "/grants"), options=opts(options))
        return cast("builtins.list[WalletGrant]", await self._http.data(req))


class WalletHolds(SyncResource):
    """Reserved balance, captured or released later."""

    def create(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[CreateWalletHoldParams]
    ) -> WalletHold:
        """Reserves a part of the available balance until it is captured, released or expired."""
        req = _movement(_path(wallet_id, "/holds"), "wallets.holds.create params", params, options)
        return cast(WalletHold, self._http.data(req))

    def retrieve(self, wallet_id: str, hold_id: str, *, options: RequestOptions | None = None) -> WalletHold:
        req = Request("GET", _hold(wallet_id, hold_id), options=opts(options))
        return cast(WalletHold, self._http.data(req))

    def list(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListWalletHoldsParams]
    ) -> Page[WalletHold]:
        req = Request("GET", _path(wallet_id, "/holds"), query=params, options=opts(options))
        return cast("Page[WalletHold]", self._http.page(req))

    def capture(
        self,
        wallet_id: str,
        hold_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[CaptureWalletHoldParams],
    ) -> WalletHold:
        """Debits all or part of an open hold and frees the whole hold."""
        req = _capture(wallet_id, hold_id, params, options)
        return cast(WalletHold, self._http.data(req))

    def release(self, wallet_id: str, hold_id: str, *, options: RequestOptions | None = None) -> WalletHold:
        """Frees an open hold without spending it."""
        req = Request("POST", _hold(wallet_id, hold_id, "/release"), options=opts(options))
        return cast(WalletHold, self._http.data(req))


class AsyncWalletHolds(AsyncResource):
    """Reserved balance, captured or released later."""

    async def create(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[CreateWalletHoldParams]
    ) -> WalletHold:
        """Reserves a part of the available balance until it is captured, released or expired."""
        req = _movement(_path(wallet_id, "/holds"), "wallets.holds.create params", params, options)
        return cast(WalletHold, await self._http.data(req))

    async def retrieve(self, wallet_id: str, hold_id: str, *, options: RequestOptions | None = None) -> WalletHold:
        req = Request("GET", _hold(wallet_id, hold_id), options=opts(options))
        return cast(WalletHold, await self._http.data(req))

    async def list(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListWalletHoldsParams]
    ) -> Page[WalletHold]:
        req = Request("GET", _path(wallet_id, "/holds"), query=params, options=opts(options))
        return cast("Page[WalletHold]", await self._http.page(req))

    async def capture(
        self,
        wallet_id: str,
        hold_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[CaptureWalletHoldParams],
    ) -> WalletHold:
        """Debits all or part of an open hold and frees the whole hold."""
        req = _capture(wallet_id, hold_id, params, options)
        return cast(WalletHold, await self._http.data(req))

    async def release(self, wallet_id: str, hold_id: str, *, options: RequestOptions | None = None) -> WalletHold:
        """Frees an open hold without spending it."""
        req = Request("POST", _hold(wallet_id, hold_id, "/release"), options=opts(options))
        return cast(WalletHold, await self._http.data(req))


class WalletAutoTopUps(SyncResource):
    """The automatic top-up of a wallet. A wallet has at most one."""

    def retrieve(self, wallet_id: str, *, options: RequestOptions | None = None) -> WalletAutoTopUp:
        """Answers 404 when the wallet has none."""
        req = Request("GET", _path(wallet_id, "/auto-top-up"), options=opts(options))
        return cast(WalletAutoTopUp, self._http.data(req))

    def update(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateWalletAutoTopUpParams]
    ) -> WalletAutoTopUp:
        """Creates or replaces it and starts a paused one again. A wallet that is already low is topped up now."""
        req = _auto_top_up(wallet_id, params, options)
        return cast(WalletAutoTopUp, self._http.data(req))

    def delete(self, wallet_id: str, *, options: RequestOptions | None = None) -> WalletAutoTopUp:
        """Stops it and returns what was removed. A payment that is already running still fills the wallet."""
        req = Request("DELETE", _path(wallet_id, "/auto-top-up"), options=opts(options))
        return cast(WalletAutoTopUp, self._http.data(req))


class AsyncWalletAutoTopUps(AsyncResource):
    """The automatic top-up of a wallet. A wallet has at most one."""

    async def retrieve(self, wallet_id: str, *, options: RequestOptions | None = None) -> WalletAutoTopUp:
        """Answers 404 when the wallet has none."""
        req = Request("GET", _path(wallet_id, "/auto-top-up"), options=opts(options))
        return cast(WalletAutoTopUp, await self._http.data(req))

    async def update(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateWalletAutoTopUpParams]
    ) -> WalletAutoTopUp:
        """Creates or replaces it and starts a paused one again. A wallet that is already low is topped up now."""
        req = _auto_top_up(wallet_id, params, options)
        return cast(WalletAutoTopUp, await self._http.data(req))

    async def delete(self, wallet_id: str, *, options: RequestOptions | None = None) -> WalletAutoTopUp:
        """Stops it and returns what was removed. A payment that is already running still fills the wallet."""
        req = Request("DELETE", _path(wallet_id, "/auto-top-up"), options=opts(options))
        return cast(WalletAutoTopUp, await self._http.data(req))


class Wallets(SyncResource):
    """A customer's prepaid balance in one currency, spendable only on the account's own payments."""

    def __init__(self, http: SyncHttp) -> None:
        super().__init__(http)
        self.transactions = WalletTransactions(http)
        self.grants = WalletGrants(http)
        self.holds = WalletHolds(http)
        self.auto_top_up = WalletAutoTopUps(http)

    def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreateWalletParams]) -> Wallet:
        """Opens an empty wallet."""
        req = _create(params, options)
        return cast(Wallet, self._http.data(req))

    def retrieve(self, wallet_id: str, *, options: RequestOptions | None = None) -> Wallet:
        req = Request("GET", _path(wallet_id), options=opts(options))
        return cast(Wallet, self._http.data(req))

    def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListWalletsParams]) -> Page[Wallet]:
        """Newest first."""
        req = Request("GET", "/v1/wallets", query=params, options=opts(options))
        return cast("Page[Wallet]", self._http.page(req))

    def update(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateWalletParams]
    ) -> Wallet:
        req = _update(wallet_id, params, options)
        return cast(Wallet, self._http.data(req))

    def freeze(self, wallet_id: str, *, options: RequestOptions | None = None) -> Wallet:
        """Stops debits and new holds. Credits and closing open holds still work."""
        req = Request("POST", _path(wallet_id, "/freeze"), options=opts(options))
        return cast(Wallet, self._http.data(req))

    def unfreeze(self, wallet_id: str, *, options: RequestOptions | None = None) -> Wallet:
        req = Request("POST", _path(wallet_id, "/unfreeze"), options=opts(options))
        return cast(Wallet, self._http.data(req))

    def archive(self, wallet_id: str, *, options: RequestOptions | None = None) -> Wallet:
        """Closes an empty wallet with no open hold that no live subscription pays from. It stays readable."""
        req = Request("POST", _path(wallet_id, "/archive"), options=opts(options))
        return cast(Wallet, self._http.data(req))

    def credit(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[CreditWalletParams]
    ) -> WalletTransaction:
        """Adds to the balance and returns the ledger row."""
        req = _movement(_path(wallet_id, "/credit"), "wallets.credit params", params, options)
        return cast(WalletTransaction, self._http.data(req))

    def debit(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[DebitWalletParams]
    ) -> WalletTransaction:
        """Spends from the available balance. Answers 409 ``wallet_insufficient_balance`` above it."""
        req = _movement(_path(wallet_id, "/debit"), "wallets.debit params", params, options)
        return cast(WalletTransaction, self._http.data(req))

    def redeem(self, wallet_id: str, *, code: str, options: RequestOptions | None = None) -> WalletTransaction:
        """Credits a gift code. A repeat on the same wallet returns the first result."""
        req = _redeem(wallet_id, code, options)
        return cast(WalletTransaction, self._http.data(req))

    def transfer_credits(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[TransferWalletCreditsParams]
    ) -> WalletTransaction:
        """Moves invoice credit of the wallet's customer into the wallet as a ``billing_credit`` grant."""
        req = _movement(_path(wallet_id, "/transfer-credits"), "wallets.transfer_credits params", params, options)
        return cast(WalletTransaction, self._http.data(req))

    def statement(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[WalletPeriodParams]
    ) -> WalletStatement:
        """Opening and closing balance and what moved between them. The wallet's whole life without a period."""
        req = Request("GET", _path(wallet_id, "/statement"), query=wire_query(params), options=opts(options))
        return cast(WalletStatement, self._http.data(req))


class AsyncWallets(AsyncResource):
    """A customer's prepaid balance in one currency, spendable only on the account's own payments."""

    def __init__(self, http: AsyncHttp) -> None:
        super().__init__(http)
        self.transactions = AsyncWalletTransactions(http)
        self.grants = AsyncWalletGrants(http)
        self.holds = AsyncWalletHolds(http)
        self.auto_top_up = AsyncWalletAutoTopUps(http)

    async def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreateWalletParams]) -> Wallet:
        """Opens an empty wallet."""
        req = _create(params, options)
        return cast(Wallet, await self._http.data(req))

    async def retrieve(self, wallet_id: str, *, options: RequestOptions | None = None) -> Wallet:
        req = Request("GET", _path(wallet_id), options=opts(options))
        return cast(Wallet, await self._http.data(req))

    async def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListWalletsParams]) -> Page[Wallet]:
        """Newest first."""
        req = Request("GET", "/v1/wallets", query=params, options=opts(options))
        return cast("Page[Wallet]", await self._http.page(req))

    async def update(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateWalletParams]
    ) -> Wallet:
        req = _update(wallet_id, params, options)
        return cast(Wallet, await self._http.data(req))

    async def freeze(self, wallet_id: str, *, options: RequestOptions | None = None) -> Wallet:
        """Stops debits and new holds. Credits and closing open holds still work."""
        req = Request("POST", _path(wallet_id, "/freeze"), options=opts(options))
        return cast(Wallet, await self._http.data(req))

    async def unfreeze(self, wallet_id: str, *, options: RequestOptions | None = None) -> Wallet:
        req = Request("POST", _path(wallet_id, "/unfreeze"), options=opts(options))
        return cast(Wallet, await self._http.data(req))

    async def archive(self, wallet_id: str, *, options: RequestOptions | None = None) -> Wallet:
        """Closes an empty wallet with no open hold that no live subscription pays from. It stays readable."""
        req = Request("POST", _path(wallet_id, "/archive"), options=opts(options))
        return cast(Wallet, await self._http.data(req))

    async def credit(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[CreditWalletParams]
    ) -> WalletTransaction:
        """Adds to the balance and returns the ledger row."""
        req = _movement(_path(wallet_id, "/credit"), "wallets.credit params", params, options)
        return cast(WalletTransaction, await self._http.data(req))

    async def debit(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[DebitWalletParams]
    ) -> WalletTransaction:
        """Spends from the available balance. Answers 409 ``wallet_insufficient_balance`` above it."""
        req = _movement(_path(wallet_id, "/debit"), "wallets.debit params", params, options)
        return cast(WalletTransaction, await self._http.data(req))

    async def redeem(self, wallet_id: str, *, code: str, options: RequestOptions | None = None) -> WalletTransaction:
        """Credits a gift code. A repeat on the same wallet returns the first result."""
        req = _redeem(wallet_id, code, options)
        return cast(WalletTransaction, await self._http.data(req))

    async def transfer_credits(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[TransferWalletCreditsParams]
    ) -> WalletTransaction:
        """Moves invoice credit of the wallet's customer into the wallet as a ``billing_credit`` grant."""
        req = _movement(_path(wallet_id, "/transfer-credits"), "wallets.transfer_credits params", params, options)
        return cast(WalletTransaction, await self._http.data(req))

    async def statement(
        self, wallet_id: str, *, options: RequestOptions | None = None, **params: Unpack[WalletPeriodParams]
    ) -> WalletStatement:
        """Opening and closing balance and what moved between them. The wallet's whole life without a period."""
        req = Request("GET", _path(wallet_id, "/statement"), query=wire_query(params), options=opts(options))
        return cast(WalletStatement, await self._http.data(req))
