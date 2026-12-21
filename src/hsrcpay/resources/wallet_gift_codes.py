from __future__ import annotations

from typing import cast

from typing_extensions import Unpack

from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, check_metadata, opts, require, split_account
from ..types import CreateWalletGiftCodeParams, ListWalletGiftCodesParams, Page, WalletGiftCode
from .wallets import check_positive


def _create(params: CreateWalletGiftCodeParams, options: RequestOptions | None) -> Request:
    label = "wallet_gift_codes.create params"
    require(params, label, "currency", "amount")
    check_positive(label, amount=params["amount"])
    check_metadata(params, label)
    query, body = split_account(params)
    return Request("POST", "/v1/wallet-gift-codes", query=query, body=body, options=opts(options))


class WalletGiftCodes(SyncResource):
    """Single-use codes worth a fixed amount. ``wallets.redeem`` spends one."""

    def create(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreateWalletGiftCodeParams]
    ) -> WalletGiftCode:
        """The whole ``code`` is only in this answer."""
        req = _create(params, options)
        return cast(WalletGiftCode, self._http.data(req))

    def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListWalletGiftCodesParams]
    ) -> Page[WalletGiftCode]:
        req = Request("GET", "/v1/wallet-gift-codes", query=params, options=opts(options))
        return cast("Page[WalletGiftCode]", self._http.page(req))

    def disable(self, gift_code_id: str, *, options: RequestOptions | None = None) -> WalletGiftCode:
        """Switches an unused code off, forever."""
        req = Request(
            "POST", f"/v1/wallet-gift-codes/{path_id(gift_code_id, 'gift_code_id')}/disable", options=opts(options)
        )
        return cast(WalletGiftCode, self._http.data(req))


class AsyncWalletGiftCodes(AsyncResource):
    """Single-use codes worth a fixed amount. ``wallets.redeem`` spends one."""

    async def create(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreateWalletGiftCodeParams]
    ) -> WalletGiftCode:
        """The whole ``code`` is only in this answer."""
        req = _create(params, options)
        return cast(WalletGiftCode, await self._http.data(req))

    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListWalletGiftCodesParams]
    ) -> Page[WalletGiftCode]:
        req = Request("GET", "/v1/wallet-gift-codes", query=params, options=opts(options))
        return cast("Page[WalletGiftCode]", await self._http.page(req))

    async def disable(self, gift_code_id: str, *, options: RequestOptions | None = None) -> WalletGiftCode:
        """Switches an unused code off, forever."""
        req = Request(
            "POST", f"/v1/wallet-gift-codes/{path_id(gift_code_id, 'gift_code_id')}/disable", options=opts(options)
        )
        return cast(WalletGiftCode, await self._http.data(req))
