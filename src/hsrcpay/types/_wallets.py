"""Customer wallets and gift codes.

Wallet amounts are integers in minor units in requests. Responses carry them as integer strings (``"5000"``).
"""

from __future__ import annotations

from typing import Literal

from typing_extensions import NotRequired, TypedDict

from ._base import Currency, Metadata, PageParams

WalletStatus = Literal["active", "frozen", "archived"]
WalletGrantKind = Literal["promotion", "billing_credit"]
WalletTransactionType = Literal["credit", "debit", "hold", "capture", "release", "reversal", "expire"]
WalletTransactionOrigin = Literal["api", "system"]
WalletHoldStatus = Literal["open", "captured", "released", "expired"]
WalletAutoTopUpStatus = Literal["active", "paused"]
WalletGiftCodeStatus = Literal["active", "redeemed", "disabled"]


# ---------- wallets ----------


class CreateWalletParams(TypedDict):
    currency: Currency
    customer_id: NotRequired[str]
    name: NotRequired[str]
    metadata: NotRequired[Metadata]
    account_id: NotRequired[str]


class ListWalletsParams(PageParams, total=False):
    account_id: str
    customer_id: str
    currency: Currency
    status: WalletStatus
    #: Archived wallets are left out unless this is ``True``.
    include_archived: bool


class UpdateWalletParams(TypedDict, total=False):
    name: str | None
    #: Cannot change while a hold is open.
    customer_id: str | None
    metadata: Metadata


class WalletGrantInput(TypedDict):
    kind: WalletGrantKind
    #: ISO-8601 string.
    expires_at: NotRequired[str]


class DebitWalletParams(TypedDict):
    #: Positive integer, minor units.
    amount: int
    #: Unique per wallet, over movements and holds. The same request with the same key returns the first result.
    idempotency_key: str
    source_type: NotRequired[str]
    source_id: NotRequired[str]
    description: NotRequired[str]
    metadata: NotRequired[Metadata]


class CreditWalletParams(DebitWalletParams):
    #: Credits given balance instead of cash: spent first, never paid out, gone after ``expires_at``.
    grant: NotRequired[WalletGrantInput]


class TransferWalletCreditsParams(TypedDict):
    #: Positive integer, minor units.
    amount: int
    idempotency_key: str


class WalletPeriodParams(TypedDict, total=False):
    #: ISO-8601 string, part of the period. Sent as ``from``.
    from_: str
    #: ISO-8601 string, not part of the period.
    to: str


class ListWalletTransactionsParams(PageParams, WalletPeriodParams, total=False):
    pass


class ReverseWalletTransactionParams(TypedDict):
    idempotency_key: str
    #: Everything not reversed yet when omitted.
    amount: NotRequired[int]
    description: NotRequired[str]
    metadata: NotRequired[Metadata]


class CreateWalletHoldParams(DebitWalletParams):
    #: ISO-8601 string. A hold still open then is freed. Default: never.
    expires_at: NotRequired[str]


class ListWalletHoldsParams(PageParams, total=False):
    status: WalletHoldStatus


class CaptureWalletHoldParams(TypedDict, total=False):
    #: The whole hold when omitted; a smaller amount frees the rest.
    amount: int


class UpdateWalletAutoTopUpParams(TypedDict):
    #: Reusable payment method of the wallet's customer. It is charged without asking them again.
    payment_method_id: str
    #: A top-up starts when the available balance is below this.
    threshold: int
    #: Added by one top-up.
    amount: int
    #: The most it may charge in one UTC month. No limit when omitted.
    monthly_limit: NotRequired[int | None]


class Wallet(TypedDict, total=False):
    object: Literal["wallet"]
    id: str
    account_id: str
    customer_id: str | None
    currency: Currency
    name: str | None
    status: WalletStatus
    balance: str
    held: str
    #: ``balance`` minus ``held``.
    available: str
    #: The part of ``balance`` that was given, not paid for.
    granted: str
    sequence: int
    metadata: Metadata
    archived_at: str | None
    created_at: str
    updated_at: str


class WalletTransactionAllocation(TypedDict):
    grant_id: str
    amount: str


class WalletTransaction(TypedDict, total=False):
    object: Literal["wallet_transaction"]
    id: str
    wallet_id: str
    sequence: int
    type: WalletTransactionType
    amount: str
    balance_after: str
    held_after: str
    hold_id: str | None
    reverses_transaction_id: str | None
    allocations: list[WalletTransactionAllocation]
    origin: WalletTransactionOrigin
    customer_id: str | None
    idempotency_key: str | None
    source_type: str | None
    source_id: str | None
    description: str | None
    metadata: Metadata
    created_at: str


class WalletGrant(TypedDict, total=False):
    object: Literal["wallet_grant"]
    id: str
    wallet_id: str
    kind: WalletGrantKind
    amount: str
    remaining: str
    expires_at: str | None
    created_at: str


class WalletHold(TypedDict, total=False):
    object: Literal["wallet_hold"]
    id: str
    wallet_id: str
    amount: str
    captured_amount: str
    status: WalletHoldStatus
    origin: WalletTransactionOrigin
    idempotency_key: str | None
    source_type: str | None
    source_id: str | None
    description: str | None
    metadata: Metadata
    expires_at: str | None
    closed_at: str | None
    created_at: str
    updated_at: str


class WalletAutoTopUp(TypedDict, total=False):
    object: Literal["wallet_auto_top_up"]
    id: str
    wallet_id: str
    account_id: str
    payment_method_id: str
    threshold: str
    amount: str
    monthly_limit: str | None
    charged_this_month: str
    status: WalletAutoTopUpStatus
    failure_count: int
    failure_code: str | None
    next_attempt_at: str | None
    #: The top-up payment that is running now.
    payment_id: str | None
    created_at: str
    updated_at: str


WalletStatement = TypedDict(
    "WalletStatement",
    {
        "object": Literal["wallet_statement"],
        "wallet_id": str,
        "currency": Currency,
        "from": "str | None",
        "to": "str | None",
        "opening_balance": str,
        "closing_balance": str,
        "credited": str,
        "debited": str,
        "expired": str,
        "reversed": str,
        "transaction_count": int,
    },
    total=False,
)


# ---------- gift codes ----------


class CreateWalletGiftCodeParams(TypedDict):
    currency: Currency
    #: Positive integer, minor units.
    amount: int
    #: Makes the credit a grant: spent first, never paid out. Omit for a gift card (cash).
    grant_kind: NotRequired[WalletGrantKind]
    #: ISO-8601 string. When the credited grant expires; only with ``grant_kind``.
    credit_expires_at: NotRequired[str]
    #: ISO-8601 string. The last moment the code can be redeemed.
    expires_at: NotRequired[str]
    metadata: NotRequired[Metadata]
    account_id: NotRequired[str]


class ListWalletGiftCodesParams(PageParams, total=False):
    account_id: str
    status: WalletGiftCodeStatus


class WalletGiftCode(TypedDict, total=False):
    object: Literal["wallet_gift_code"]
    id: str
    account_id: str
    #: The whole code, only in the answer of ``create``.
    code: str | None
    code_last4: str
    currency: Currency
    amount: str
    #: ``None`` for a gift card (cash).
    grant_kind: WalletGrantKind | None
    credit_expires_at: str | None
    expires_at: str | None
    status: WalletGiftCodeStatus
    redeemed_wallet_id: str | None
    redeemed_at: str | None
    metadata: Metadata
    created_at: str
    updated_at: str
