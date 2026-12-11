from __future__ import annotations

from typing import cast

from typing_extensions import Unpack

from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, opts
from ..types import ListRefundsParams, Page, Refund


def _retrieve(refund_id: str, options: RequestOptions | None) -> Request:
    return Request("GET", f"/v1/refunds/{path_id(refund_id, 'refund_id')}", options=opts(options))


class Refunds(SyncResource):
    """Create a refund with ``payments.refund``; this resource reads them."""

    def retrieve(self, refund_id: str, *, options: RequestOptions | None = None) -> Refund:
        return cast(Refund, self._http.data(_retrieve(refund_id, options)))

    def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListRefundsParams]) -> Page[Refund]:
        return cast("Page[Refund]", self._http.page(Request("GET", "/v1/refunds", query=params, options=opts(options))))


class AsyncRefunds(AsyncResource):
    async def retrieve(self, refund_id: str, *, options: RequestOptions | None = None) -> Refund:
        return cast(Refund, await self._http.data(_retrieve(refund_id, options)))

    async def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListRefundsParams]) -> Page[Refund]:
        req = Request("GET", "/v1/refunds", query=params, options=opts(options))
        return cast("Page[Refund]", await self._http.page(req))
