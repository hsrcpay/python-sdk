"""The account, its settings and activity, reports and search."""

from __future__ import annotations

from typing import Any, Literal

from typing_extensions import NotRequired, Required, TypedDict

from ._base import Currency, Metadata

AccountCountry = Literal["US", "TR"]
ActivityActorType = Literal["USER", "API_KEY", "PUBLISHABLE_KEY", "PARTNER", "OPERATOR", "SYSTEM", "CUSTOMER", "PUBLIC"]
#: Settings a secret key cannot change. ``account.settings.update`` refuses them before sending.
SENSITIVE_SETTING_KEYS: tuple[str, ...] = (
    "routing.decline_class_overrides",
    "routing.three_ds_verified_non_secure_fallback",
    "payments.auto_reverse_duplicate_success",
    "card_data.cache_ttl",
)


class UpdateAccountParams(TypedDict, total=False):
    name: str
    country: AccountCountry
    currency: Currency
    #: An IANA zone the API supports, for example ``Europe/Istanbul``.
    timezone: str
    metadata: Metadata


class Account(TypedDict, total=False):
    object: Literal["account"]
    id: str
    workspace_id: str
    name: str
    country: AccountCountry
    currency: Currency
    timezone: str
    #: Set on a sandbox account: the id of its production account.
    prod_account_id: str | None
    deleted: bool
    metadata: Metadata
    created_at: str
    updated_at: str


class UpdateAccountSettingsParams(TypedDict):
    #: Setting key to its new value. ``None`` resets a setting to its default.
    changes: dict[str, Any]
    #: Setting key to the ``updated_at`` you read; a newer change answers 409 instead of being overwritten.
    expected: NotRequired[dict[str, str | None]]


class AccountSettings(TypedDict, total=False):
    object: str
    mode: str
    settings: list[dict[str, Any]]


class ListSettingsAuditParams(TypedDict, total=False):
    key: str
    limit: int
    starting_after: str


class SettingsAuditEntry(TypedDict, total=False):
    object: str
    id: str
    account_id: str
    actor_type: str
    actor_id: str | None
    action: str
    resource_type: str
    resource_id: str | None
    scope_type: str | None
    scope_id: str | None
    before: Any
    after: Any
    request_id: str | None
    created_at: str


class ListAccountActivityParams(TypedDict, total=False):
    action: str
    resource_type: str
    resource_id: str
    #: ISO 8601 with offset.
    #: Sent as ``from``, a Python keyword.
    from_: str
    to: str
    #: A digit string from ``next_cursor``.
    starting_after: str
    limit: int
    #: Sent comma separated.
    actor_type: list[ActivityActorType]
    actor_id: str


class AccountActivityEvent(TypedDict, total=False):
    id: str
    occurred_at: str
    action: str
    category: str
    outcome: str
    severity: str
    description: str | None
    actor: dict[str, Any]


class AccountActivityPage(TypedDict, total=False):
    entries: list[AccountActivityEvent]
    #: Pass as ``starting_after`` for the next page; ``None`` on the last page.
    next_cursor: str | None


# ---------- reports ----------

ReportType = Literal["payments", "refunds", "disputes"]


class PaymentsSummaryParams(TypedDict, total=False):
    """``from_`` (sent as ``from``) and ``to`` are ``YYYY-MM-DD``."""

    account_id: str
    #: Sent as ``from``, a Python keyword.
    from_: str
    to: str
    currency: Currency


class ExportReportParams(TypedDict, total=False):
    type: Required[ReportType]
    account_id: str
    #: Sent as ``from``, a Python keyword.
    from_: str
    to: str
    currency: Currency


class PaymentsSummary(TypedDict, total=False):
    start: str
    end: str
    currencies: list[dict[str, Any]]


class ReportExport(TypedDict, total=False):
    type: ReportType
    filename: str
    content_type: str
    #: The CSV file as text.
    content: str
    row_count: int


# ---------- search ----------

SearchCategory = Literal["customer", "account", "account_membership", "api_key", "payment_provider", "routing_plan"]


class SearchHit(TypedDict, total=False):
    #: A ``SearchCategory`` value; the other fields follow the resource.
    resource: str
