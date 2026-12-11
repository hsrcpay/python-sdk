from __future__ import annotations

from typing import cast
from urllib.parse import quote

from .._errors import HsrcpayValidationError
from .._http import Request, RequestOptions
from .._resource import AsyncResource, SyncResource, opts
from ..types import SearchCategory, SearchHit


def _query(text: str, account_id: str, category: SearchCategory, options: RequestOptions | None) -> Request:
    issues: list[str] = []
    if not isinstance(text, str) or len(text) < 3:
        issues.append("query: at least 3 characters")
    if not isinstance(account_id, str) or account_id.strip() == "":
        issues.append("account_id: required")
    if issues:
        raise HsrcpayValidationError("search.query params", issues)
    query = {"account_id": account_id, "category": category}
    return Request("GET", f"/v1/search/{quote(text, safe='')}", query=query, options=opts(options))


class Search(SyncResource):
    def query(
        self, query: str, *, account_id: str, category: SearchCategory, options: RequestOptions | None = None
    ) -> list[SearchHit]:
        """Finds resources of one category by name, email or id. ``query`` needs at least 3 characters."""
        return cast("list[SearchHit]", self._http.data(_query(query, account_id, category, options)))


class AsyncSearch(AsyncResource):
    async def query(
        self, query: str, *, account_id: str, category: SearchCategory, options: RequestOptions | None = None
    ) -> list[SearchHit]:
        return cast("list[SearchHit]", await self._http.data(_query(query, account_id, category, options)))
