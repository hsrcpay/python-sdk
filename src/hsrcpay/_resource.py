from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ._errors import HsrcpayValidationError
from ._http import AsyncHttp, RequestOptions, SyncHttp
from .types import MAX_METADATA_KEYS


class SyncResource:
    def __init__(self, http: SyncHttp) -> None:
        self._http = http


class AsyncResource:
    def __init__(self, http: AsyncHttp) -> None:
        self._http = http


def opts(options: RequestOptions | None) -> RequestOptions:
    return options if options is not None else RequestOptions()


def split_account(params: Mapping[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Moves ``account_id`` to the query string, where the API reads it on create calls."""
    body = dict(params)
    account_id = body.pop("account_id", None)
    return {"account_id": account_id}, body


def check_metadata(params: Mapping[str, Any], label: str) -> None:
    metadata = params.get("metadata")
    if isinstance(metadata, Mapping) and len(metadata) > MAX_METADATA_KEYS:
        raise HsrcpayValidationError(label, [f"metadata: must not exceed {MAX_METADATA_KEYS} key-value pairs"])


def require(params: Mapping[str, Any], label: str, *keys: str) -> None:
    """Refuses the call before sending when a required parameter is missing."""
    missing = [f"{key}: required" for key in keys if params.get(key) is None]
    if missing:
        raise HsrcpayValidationError(label, missing)


def wire_query(params: Mapping[str, Any], *, lists: tuple[str, ...] = ()) -> dict[str, Any]:
    """Maps Python names to the API's: ``from_`` becomes ``from``, and each key in ``lists`` is sent comma separated."""
    query = dict(params)
    if "from_" in query:
        query["from"] = query.pop("from_")
    for key in lists:
        value = query.get(key)
        if isinstance(value, (list, tuple)):
            query[key] = ",".join(str(item) for item in value)
    return query


def no_retry_by_default(options: RequestOptions | None) -> RequestOptions:
    """For a ``PUT`` that writes a new version on every call: sent once unless ``max_retries`` is passed."""
    merged = RequestOptions(**(options or {}))
    merged.setdefault("max_retries", 0)
    return merged
