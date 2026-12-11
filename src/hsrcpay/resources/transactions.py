from __future__ import annotations

from typing import cast

from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, opts
from ..types import Transaction


def _retrieve(payment_id: str, options: RequestOptions | None) -> Request:
    return Request("GET", f"/v1/transactions/{path_id(payment_id, 'payment_id')}", options=opts(options))


class Transactions(SyncResource):
    def retrieve(self, payment_id: str, *, options: RequestOptions | None = None) -> Transaction:
        """Looks up by payment id: a transaction is the payment context of one payment."""
        return cast(Transaction, self._http.data(_retrieve(payment_id, options)))


class AsyncTransactions(AsyncResource):
    async def retrieve(self, payment_id: str, *, options: RequestOptions | None = None) -> Transaction:
        return cast(Transaction, await self._http.data(_retrieve(payment_id, options)))
