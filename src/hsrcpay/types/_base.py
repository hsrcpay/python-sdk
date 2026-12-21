"""Typed request parameters and response shapes.

Responses are plain ``dict`` objects at runtime; these ``TypedDict`` classes describe the fields the API documents.
The API may add fields at any time, so treat every response as open-ended.
Amounts are integers in minor units (``2500`` is 25.00).
"""

from __future__ import annotations

from typing import Any, Generic, Literal, TypeVar

from typing_extensions import NotRequired, TypedDict

T = TypeVar("T")

Currency = Literal["USD", "TRY", "EUR", "GBP"]
Metadata = dict[str, Any]

#: A metadata object may hold at most this many key-value pairs.
MAX_METADATA_KEYS = 100


class Page(TypedDict, Generic[T]):
    """Envelope of a paginated list endpoint."""

    data: list[T]
    total: int
    page: int
    limit: int
    pages: int


class PageParams(TypedDict, total=False):
    page: int
    limit: int


# ---------- payments ----------

PaymentStatus = Literal[
    "CREATED",
    "REQUIRES_PAYMENT_METHOD",
    "REQUIRES_ACTION",
    "PROCESSING",
    "REQUIRES_REVIEW",
    "SUCCEEDED",
    "AUTHORIZED",
    "CANCELED",
    "REFUNDED",
    "EXPIRED",
]
PreferredMethodKind = Literal["card", "wallet", "bank_debit", "bank_transfer", "crypto"]
PaymentPurpose = Literal["payment", "wallet_top_up"]
#: ``original``: back to the card or method that paid, and to the wallet for its part. ``wallet``: as wallet balance.
RefundTarget = Literal["original", "wallet"]
RefundReason = Literal["DEFAULT", "CUSTOMER_REQUEST", "RESTOCK", "FRAUD", "OTHER"]


class CardPreferences(TypedDict, total=False):
    #: ``required`` only 3DS, ``off`` only non-3DS, ``automatic`` 3DS first, then non-3DS by the fallback rules.
    authentication: Literal["required", "automatic", "off"]


class PaymentPreferences(TypedDict, total=False):
    """Keys are camelCase, as the API expects them."""

    methodKinds: list[PreferredMethodKind]
    #: ``automatic`` captures on success, ``manual`` only authorizes (capture later with ``payments.capture``).
    capture: Literal["automatic", "manual"]
    card: CardPreferences
    reuse: Literal["customer_initiated", "merchant_initiated"]
    channel: Literal["web", "mobile_app"]
    #: Pins provider configs; the account routing policy is skipped.
    configIds: list[str]


class CreatePaymentParams(TypedDict, total=False):
    #: Minor units, at least 10. Omit when ``price_id`` sets the amount.
    amount: int
    currency: Currency
    customer_id: str
    product_id: str
    price_id: str
    preferences: PaymentPreferences
    #: 1 to 64; needs ``preferences.capture`` automatic or unset.
    installments: int
    metadata: Metadata
    #: Fills this wallet with ``amount`` once the payment succeeds.
    top_up_wallet_id: str
    #: Owning account; defaults to the account of the API key.
    account_id: str


class IncludeFlags(TypedDict, total=False):
    include_charges: bool
    include_payment_provider_details: bool
    include_customer: bool
    include_routing_plans: bool
    include_events: bool


class RetrievePaymentParams(IncludeFlags, total=False):
    account_id: str


class ListPaymentsParams(IncludeFlags, PageParams, total=False):
    account_id: str
    customer_id: str
    product_id: str


class PaymentMethodInput(TypedDict, total=False):
    """One of: ``{"type": "card" | "wallet" | "crypto", "data": {...}, "save"?: bool}``, ``{"type": "card",
    "hosted": True}`` (the provider's page collects the card) or ``{"id": "pm_..."}`` (a saved method)."""

    type: Literal["card", "wallet", "crypto"]
    data: dict[str, Any]
    save: bool
    hosted: Literal[True]
    id: str


class PayerIdentity(TypedDict, total=False):
    ip_address: str | None
    user_agent: str | None
    ip_address_details: dict[str, Any] | None


class ConfirmPaymentParams(TypedDict, total=False):
    payment_method: PaymentMethodInput
    #: Overrides the payment's preferences for this confirm.
    preferences: PaymentPreferences
    payer_identity: PayerIdentity


class RefundDestination(TypedDict):
    address: str
    #: Must match the payment's network.
    network: str
    asset: NotRequired[str]
    #: Memo or destination tag.
    memo: NotRequired[str]


class ApplyWalletParams(TypedDict):
    wallet_id: str
    #: What the wallet pays, minor units. As much as it has, up to the payment amount, when omitted.
    amount: NotRequired[int]
    #: Pays the whole payment with the wallet now. Refused when the wallet does not cover it.
    confirm: NotRequired[bool]


class RefundPaymentParams(TypedDict, total=False):
    #: Minor units. Everything not refunded yet when omitted.
    amount: int
    #: ``original`` by default.
    refund_to: RefundTarget
    #: The wallet that gets the money, with ``refund_to="wallet"``. Defaults to the wallet that paid a part.
    wallet_id: str
    reason: RefundReason
    reason_other: str
    metadata: Metadata
    #: Crypto payments: where the refund goes.
    destination: RefundDestination
    #: Crypto payments: refund only the overpaid difference. Needs a ``destination``.
    overpay_return: bool


class PaymentTimelineParams(TypedDict, total=False):
    #: 1 to 100.
    limit: int
    starting_after: str


class Payment(TypedDict, total=False):
    object: Literal["payment"]
    id: str
    account_id: str | None
    customer_id: str | None
    product_id: str | None
    price_id: str | None
    amount: int
    currency: Currency
    status: PaymentStatus
    metadata: Metadata
    created_at: str
    updated_at: str
    checkout_session_id: str | None
    installments: int | None
    #: Sum of completed refunds.
    refunded_amount: int
    purpose: PaymentPurpose
    #: The wallet that pays a part of this payment, or the wallet a top-up fills.
    wallet_id: str | None
    #: The part paid from the wallet; the rest is charged to the payment method. 0 for a top-up.
    wallet_amount: int
    preferences: PaymentPreferences
    #: What the customer does next while the payment is ``REQUIRES_ACTION``: ``three_ds_form``, ``redirect``, ``qr``
    #: or ``push_transfer``.
    next_action: dict[str, Any] | None
    charges: list[dict[str, Any]]
    latest_attempt: dict[str, Any] | None


class ConfirmResult(TypedDict, total=False):
    ok: bool
    results: list[Any]
    latestResult: Any
    paymentNextAction: dict[str, Any]
    latest_attempt: dict[str, Any] | None


class ConfirmedPayment(TypedDict):
    payment: Payment
    #: A declined card is not an error: ``confirmResult["ok"]`` is ``False``.
    confirmResult: ConfirmResult


# ---------- refunds ----------


class ListRefundsParams(PageParams, total=False):
    account_id: str
    payment_id: str
    charge_id: str


class Refund(TypedDict, total=False):
    object: Literal["refund"]
    id: str
    #: ``None`` for the part of a payment a wallet paid.
    charge_id: str | None
    payment_id: str | None
    target: RefundTarget
    #: The wallet that got the money.
    wallet_id: str | None
    #: ``CREATED``, ``PROCESSING``, ``COMPLETED`` or ``FAILED``.
    status: str
    reason: str
    reason_other: str | None
    amount: int
    currency: Currency
    destination: RefundDestination | None
    overpay_return: bool
    created_at: str
    updated_at: str


# ---------- customers ----------


class CustomerAddressInput(TypedDict):
    #: ``BILLING`` or ``SHIPPING``.
    type: str
    country: str
    id: NotRequired[str]
    is_default: NotRequired[bool]
    label: NotRequired[str | None]
    city: NotRequired[str | None]
    state: NotRequired[str | None]
    line1: NotRequired[str | None]
    line2: NotRequired[str | None]
    zip: NotRequired[str | None]


class CreateCustomerParams(TypedDict, total=False):
    name: str
    email: str | None
    phone: str | None
    country: str | None
    #: Your own id for this customer.
    external_reference: str | None
    alternate_emails: list[str]
    metadata: Metadata
    addresses: list[CustomerAddressInput]
    account_id: str


class UpdateCustomerParams(TypedDict, total=False):
    name: str
    email: str
    phone: str
    country: str
    metadata: Metadata


class ListCustomersParams(PageParams, total=False):
    account_id: str
    external_reference: str


class Customer(TypedDict, total=False):
    id: str
    account_id: str
    name: str | None
    email: str | None
    phone: str | None
    country: str | None
    external_reference: str | None
    alternate_emails: list[str]
    is_guest: bool
    metadata: Metadata
    deleted: bool
    addresses: list[dict[str, Any]]
    created_at: str
    updated_at: str


class CreateCustomerAddressParams(TypedDict):
    #: ``BILLING`` or ``SHIPPING``.
    type: str
    is_default: bool
    country: str
    label: NotRequired[str]
    city: NotRequired[str]
    state: NotRequired[str]
    line1: NotRequired[str]
    line2: NotRequired[str]
    zip: NotRequired[str]


class UpdateCustomerAddressParams(TypedDict, total=False):
    label: str
    country: str
    city: str
    state: str
    line1: str
    line2: str
    zip: str


# ---------- checkout sessions ----------


class CheckoutLineItem(TypedDict):
    price_id: str
    quantity: NotRequired[int]


class CreateCheckoutSessionParams(TypedDict, total=False):
    """Give ``line_items``, or both ``amount`` and ``url``."""

    currency: Currency
    customer_id: str
    #: Minor units. Required unless ``line_items`` is given.
    amount: int
    #: Hosted page URL the payer opens. Required unless ``line_items`` is given.
    url: str
    #: Catalog prices to sell. A paid recurring price becomes a subscription.
    line_items: list[CheckoutLineItem]
    success_url: str
    cancel_url: str
    return_url: str
    metadata: Metadata
    #: ISO-8601 string.
    expires_at: str
    #: 1 to 5 wallets the payer may pay with. Attach only wallets of the customer you signed in: whoever opens the
    #: session can spend them.
    wallet_ids: list[str]
    #: Fills this wallet with ``amount`` once the session is paid. Not with ``line_items`` or ``wallet_ids``.
    top_up_wallet_id: str
    account_id: str


class UpdateCheckoutSessionParams(TypedDict, total=False):
    status: str
    metadata: Metadata


class ListCheckoutSessionsParams(PageParams, total=False):
    account_id: str


class CheckoutPayer(TypedDict, total=False):
    name: str
    email: str
    phone: str
    locale: str
    billing_address: dict[str, Any] | None
    shipping_address: dict[str, Any] | None
    custom_fields_values: dict[str, Any]


class PrepareCheckoutParams(TypedDict, total=False):
    payer: CheckoutPayer


# ---------- payment links ----------


class ListPaymentLinksParams(PageParams, total=False):
    account_id: str


class OpenPaymentLinkParams(TypedDict, total=False):
    #: Origin of the hosted checkout app. Optional when the platform sets it.
    checkout_base_url: str


# ---------- webhooks ----------


class CreateWebhookParams(TypedDict, total=False):
    endpoint: str
    enabled_events: list[str]
    account_id: str


class UpdateWebhookParams(TypedDict, total=False):
    endpoint: str
    enabled_events: list[str]
    #: Rotates the signing secret; deliveries after the change are signed with the new one.
    secret: str


class ListWebhooksParams(TypedDict, total=False):
    account_id: str


class ListWebhookDeliveriesParams(PageParams, total=False):
    account_id: str
    webhook_id: str


class Webhook(TypedDict, total=False):
    object: Literal["webhook"]
    id: str
    account_id: str
    endpoint: str
    enabled_events: list[str]
    #: Masked (``whsec_***abc123``); read the raw secret with ``webhooks.secret(id)``.
    secret: str
    created_at: str
    updated_at: str


class WebhookSecret(TypedDict):
    secret: str


class WebhookEventMetadata(TypedDict):
    accountId: str
    subjectId: str
    subjectType: str


class WebhookEvent(TypedDict):
    #: Stable per event: use it to ignore duplicates, since deliveries are retried.
    id: str
    event: str
    metadata: WebhookEventMetadata
    createdAt: str
    sandboxMode: bool
    data: dict[str, Any]
