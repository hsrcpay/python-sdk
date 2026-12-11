from __future__ import annotations

from typing import cast

from typing_extensions import Unpack

from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, opts
from ..types import Charge, ListChargesParams, Page, RetrieveChargeParams


def _retrieve(charge_id: str, params: RetrieveChargeParams, options: RequestOptions | None) -> Request:
    return Request("GET", f"/v1/charges/{path_id(charge_id, 'charge_id')}", query=params, options=opts(options))


def _list(params: ListChargesParams, options: RequestOptions | None) -> Request:
    return Request("GET", "/v1/charges", query=params, options=opts(options))


class Charges(SyncResource):
    """Provider attempts of payments. A payment retried on another provider has several charges."""

    def retrieve(
        self, charge_id: str, *, options: RequestOptions | None = None, **params: Unpack[RetrieveChargeParams]
    ) -> Charge:
        return cast(Charge, self._http.data(_retrieve(charge_id, params, options)))

    def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListChargesParams]) -> Page[Charge]:
        return cast("Page[Charge]", self._http.page(_list(params, options)))


class AsyncCharges(AsyncResource):
    async def retrieve(
        self, charge_id: str, *, options: RequestOptions | None = None, **params: Unpack[RetrieveChargeParams]
    ) -> Charge:
        return cast(Charge, await self._http.data(_retrieve(charge_id, params, options)))

    async def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListChargesParams]) -> Page[Charge]:
        return cast("Page[Charge]", await self._http.page(_list(params, options)))
