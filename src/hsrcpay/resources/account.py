from __future__ import annotations

import builtins
from typing import cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import AsyncHttp, Request, RequestOptions, SyncHttp, path_id
from .._resource import AsyncResource, SyncResource, check_metadata, opts, require, wire_query
from ..types import (
    SENSITIVE_SETTING_KEYS,
    Account,
    AccountActivityEvent,
    AccountActivityPage,
    AccountSettings,
    ListAccountActivityParams,
    ListSettingsAuditParams,
    SettingsAuditEntry,
    UpdateAccountParams,
    UpdateAccountSettingsParams,
)


def _path(account_id: str) -> str:
    return f"/v1/accounts/{path_id(account_id, 'account_id')}"


def _update(account_id: str, params: UpdateAccountParams, options: RequestOptions | None) -> Request:
    check_metadata(params, "account.update params")
    return Request("PUT", _path(account_id), body=dict(params), options=opts(options))


def _update_settings(account_id: str, params: UpdateAccountSettingsParams, options: RequestOptions | None) -> Request:
    label = "account.settings.update params"
    require(params, label, "changes")
    sensitive = [key for key in params["changes"] if key in SENSITIVE_SETTING_KEYS]
    if sensitive:
        raise HsrcpayValidationError(
            label, [f"changes.{key}: sensitive and cannot be changed with a secret key" for key in sorted(sensitive)]
        )
    return Request("PATCH", f"{_path(account_id)}/settings", body=dict(params), options=opts(options))


def _activity(account_id: str, params: ListAccountActivityParams, options: RequestOptions | None) -> Request:
    query = wire_query(params, lists=("actor_type",))
    return Request("GET", f"{_path(account_id)}/activity", query=query, options=opts(options))


class AccountSettingsResource(SyncResource):
    def retrieve(self, account_id: str, *, options: RequestOptions | None = None) -> AccountSettings:
        req = Request("GET", f"{_path(account_id)}/settings", options=opts(options))
        return cast(AccountSettings, self._http.data(req))

    def update(
        self, account_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateAccountSettingsParams]
    ) -> AccountSettings:
        """Pass ``expected`` with the ``updated_at`` you read to refuse a concurrent change (409)."""
        return cast(AccountSettings, self._http.data(_update_settings(account_id, params, options)))

    def audit(
        self, account_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListSettingsAuditParams]
    ) -> builtins.list[SettingsAuditEntry]:
        req = Request("GET", f"{_path(account_id)}/settings/audit", query=params, options=opts(options))
        return cast("builtins.list[SettingsAuditEntry]", self._http.data(req))


class AsyncAccountSettingsResource(AsyncResource):
    async def retrieve(self, account_id: str, *, options: RequestOptions | None = None) -> AccountSettings:
        req = Request("GET", f"{_path(account_id)}/settings", options=opts(options))
        return cast(AccountSettings, await self._http.data(req))

    async def update(
        self, account_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateAccountSettingsParams]
    ) -> AccountSettings:
        return cast(AccountSettings, await self._http.data(_update_settings(account_id, params, options)))

    async def audit(
        self, account_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListSettingsAuditParams]
    ) -> builtins.list[SettingsAuditEntry]:
        req = Request("GET", f"{_path(account_id)}/settings/audit", query=params, options=opts(options))
        return cast("builtins.list[SettingsAuditEntry]", await self._http.data(req))


class AccountActivity(SyncResource):
    """The account's audit trail. Page with ``starting_after=page["next_cursor"]``."""

    def list(
        self, account_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListAccountActivityParams]
    ) -> AccountActivityPage:
        return cast(AccountActivityPage, self._http.data(_activity(account_id, params, options)))

    def retrieve(
        self, account_id: str, event_id: str, *, options: RequestOptions | None = None
    ) -> AccountActivityEvent:
        path = f"{_path(account_id)}/activity/{path_id(event_id, 'event_id')}"
        return cast(AccountActivityEvent, self._http.data(Request("GET", path, options=opts(options))))


class AsyncAccountActivity(AsyncResource):
    async def list(
        self, account_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListAccountActivityParams]
    ) -> AccountActivityPage:
        return cast(AccountActivityPage, await self._http.data(_activity(account_id, params, options)))

    async def retrieve(
        self, account_id: str, event_id: str, *, options: RequestOptions | None = None
    ) -> AccountActivityEvent:
        path = f"{_path(account_id)}/activity/{path_id(event_id, 'event_id')}"
        return cast(AccountActivityEvent, await self._http.data(Request("GET", path, options=opts(options))))


class AccountResource(SyncResource):
    def __init__(self, http: SyncHttp) -> None:
        super().__init__(http)
        self.settings = AccountSettingsResource(http)
        self.activity = AccountActivity(http)

    def retrieve(self, account_id: str, *, options: RequestOptions | None = None) -> Account:
        return cast(Account, self._http.data(Request("GET", _path(account_id), options=opts(options))))

    def update(
        self, account_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateAccountParams]
    ) -> Account:
        return cast(Account, self._http.data(_update(account_id, params, options)))


class AsyncAccountResource(AsyncResource):
    def __init__(self, http: AsyncHttp) -> None:
        super().__init__(http)
        self.settings = AsyncAccountSettingsResource(http)
        self.activity = AsyncAccountActivity(http)

    async def retrieve(self, account_id: str, *, options: RequestOptions | None = None) -> Account:
        return cast(Account, await self._http.data(Request("GET", _path(account_id), options=opts(options))))

    async def update(
        self, account_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateAccountParams]
    ) -> Account:
        return cast(Account, await self._http.data(_update(account_id, params, options)))
