"""Subscriptions, invoices, billing settings and usage meters."""

from __future__ import annotations

from typing import Any, Literal

from typing_extensions import NotRequired, TypedDict

from ._base import Currency, Metadata, PageParams

# ---------- subscriptions ----------

SubscriptionStatus = Literal["active", "trialing", "pending", "past_due", "unpaid", "canceled", "incomplete", "expired"]
SubscriptionItemStatus = Literal["active", "replaced", "canceled", "pending_activation", "scheduled"]
InvoiceCollectionBehavior = Literal["auto_charge", "email", "manual"]
SubscriptionChangeType = Literal["replace_item", "add_item", "remove_item", "quantity_change"]
SubscriptionChangeStatus = Literal["pending_payment", "applied", "payment_failed", "expired", "canceled", "superseded"]
SubscriptionChangeTiming = Literal["immediate", "period_end"]
ProrationBehavior = Literal["none", "create_prorations", "always_invoice"]
SubscriptionChangePaymentBehavior = Literal["pending_if_incomplete", "allow_incomplete"]


class SubscriptionItemInput(TypedDict):
    price_id: str
    quantity: NotRequired[int]
    metadata: NotRequired[Metadata]


class CreateSubscriptionParams(TypedDict):
    customer_id: str
    currency: Currency
    #: 1 to 20 items.
    items: list[SubscriptionItemInput]
    account_id: NotRequired[str]
    payment_method_id: NotRequired[str | None]
    #: Invoices are paid from this wallet first; the payment method pays the rest.
    wallet_id: NotRequired[str | None]
    metadata: NotRequired[Metadata]
    trial_period_days: NotRequired[int | None]
    collection_behavior: NotRequired[InvoiceCollectionBehavior | None]
    days_until_due: NotRequired[int | None]


class ListSubscriptionsParams(PageParams, total=False):
    account_id: str
    customer_id: str
    status: SubscriptionStatus


class UpdateSubscriptionParams(TypedDict, total=False):
    payment_method_id: str | None
    #: ``None`` removes it.
    wallet_id: str | None
    metadata: Metadata
    collection_behavior: InvoiceCollectionBehavior | None
    days_until_due: int | None


class CancelSubscriptionParams(TypedDict, total=False):
    cancel_at_period_end: bool
    canceled_reason: str | None
    #: Immediate cancellation only.
    prorate: bool


class SubscriptionChangeParams(TypedDict):
    change_type: SubscriptionChangeType
    item_id: NotRequired[str]
    price_id: NotRequired[str]
    quantity: NotRequired[int]
    timing: NotRequired[SubscriptionChangeTiming]
    proration_behavior: NotRequired[ProrationBehavior]
    payment_behavior: NotRequired[SubscriptionChangePaymentBehavior]


class CancelSubscriptionChangeParams(TypedDict, total=False):
    canceled_reason: str | None


class SubscriptionItem(TypedDict, total=False):
    id: str
    subscription_id: str
    price_id: str
    status: SubscriptionItemStatus
    quantity: int
    period_start: str
    period_end: str
    replaced_by_item_id: str | None
    replaced_at: str | None
    canceled_at: str | None
    canceled_reason: str | None
    metadata: Metadata
    created_at: str
    updated_at: str


class Subscription(TypedDict, total=False):
    id: str
    account_id: str
    customer_id: str
    payment_method_id: str | None
    wallet_id: str | None
    currency: Currency
    status: SubscriptionStatus
    start_date: str
    end_date: str | None
    trial_start_at: str | None
    trial_end_at: str | None
    billing_cycle_anchor: str
    collection_behavior: InvoiceCollectionBehavior | None
    days_until_due: int | None
    trial_will_end_notified_at: str | None
    renewal_reminder_sent_for: str | None
    cancel_at_period_end: bool
    canceled_at: str | None
    canceled_reason: str | None
    metadata: Metadata
    created_at: str
    updated_at: str
    items: list[SubscriptionItem]
    dunning_state: dict[str, Any] | None


class SubscriptionChange(TypedDict, total=False):
    id: str
    subscription_id: str
    change_type: SubscriptionChangeType
    old_item_id: str | None
    old_price_id: str | None
    new_price_id: str | None
    old_quantity: int | None
    new_quantity: int | None
    effective_at: str
    expires_at: str | None
    proration_behavior: ProrationBehavior
    proration_amount: int | None
    payment_behavior: SubscriptionChangePaymentBehavior | None
    currency: Currency
    invoice_id: str | None
    status: SubscriptionChangeStatus
    canceled_at: str | None
    canceled_reason: str | None
    superseded_by_id: str | None
    created_at: str
    updated_at: str


class SubscriptionChangePreview(TypedDict, total=False):
    subscription_id: str
    change_type: SubscriptionChangeType
    effective_at: str
    proration_behavior: ProrationBehavior
    currency: Currency
    amount_due_now: int
    credit_amount: int


# ---------- invoices ----------

InvoiceStatus = Literal["draft", "open", "paid", "void", "expired", "uncollectible"]
InvoiceReason = Literal[
    "manual",
    "subscription_create",
    "subscription_renewal",
    "subscription_update",
    "proration",
    "subscription_cancellation",
]
InvoiceLineItemType = Literal[
    "subscription",
    "proration_credit",
    "proration_debit",
    "custom",
    "discount",
    "tax",
    "credit",
    "usage",
    "overage",
]


class InvoiceLineItemParams(TypedDict):
    type: InvoiceLineItemType
    description: str
    #: Minor units.
    amount: int
    currency: Currency
    quantity: NotRequired[float]
    unit_amount: NotRequired[int | None]
    subscription_id: NotRequired[str | None]
    subscription_item_id: NotRequired[str | None]
    price_id: NotRequired[str | None]
    metadata: NotRequired[Metadata]


class CreateInvoiceLineItemParams(TypedDict):
    type: InvoiceLineItemType
    description: str
    amount: int
    currency: Currency
    quantity: NotRequired[float | None]
    unit_amount: NotRequired[int | None]
    subscription_id: NotRequired[str | None]
    subscription_item_id: NotRequired[str | None]
    price_id: NotRequired[str | None]
    meter_id: NotRequired[str | None]
    metadata: NotRequired[Metadata]


class UpdateInvoiceLineItemParams(TypedDict, total=False):
    type: InvoiceLineItemType
    description: str
    amount: int
    currency: Currency
    quantity: float | None
    unit_amount: int | None
    subscription_id: str | None
    subscription_item_id: str | None
    price_id: str | None
    meter_id: str | None
    metadata: Metadata


class CreateInvoiceParams(TypedDict):
    customer_id: str
    currency: Currency
    account_id: NotRequired[str]
    subscription_id: NotRequired[str | None]
    reason: NotRequired[InvoiceReason]
    description: NotRequired[str | None]
    metadata: NotRequired[Metadata]
    lines: NotRequired[list[CreateInvoiceLineItemParams]]


class ListInvoicesParams(PageParams, total=False):
    account_id: str
    customer_id: str
    status: InvoiceStatus


class UpdateInvoiceParams(TypedDict, total=False):
    description: str | None
    collection_behavior: InvoiceCollectionBehavior | None
    metadata: Metadata


class InvoiceLineItem(TypedDict, total=False):
    id: str
    invoice_id: str
    type: InvoiceLineItemType
    description: str
    quantity: float | None
    quantity_decimal: str | None
    unit_amount: int | None
    amount: int
    currency: Currency
    subscription_id: str | None
    subscription_item_id: str | None
    price_id: str | None
    period_start: str | None
    period_end: str | None
    meter_id: str | None
    usage_quantity: float | None
    usage_period_start: str | None
    usage_period_end: str | None
    metadata: Metadata
    created_at: str
    updated_at: str


class Invoice(TypedDict, total=False):
    id: str
    account_id: str
    customer_id: str
    subscription_id: str | None
    status: InvoiceStatus
    reason: InvoiceReason
    currency: Currency
    subtotal: int
    tax_amount: int
    discount_amount: int
    credit_amount: int
    total: int
    amount_due: int
    amount_paid: int
    amount_remaining: int
    due_at: str | None
    finalized_at: str | None
    paid_at: str | None
    voided_at: str | None
    expired_at: str | None
    public_token: str | None
    hosted_url: str | None
    pdf_url: str | None
    number: str | None
    description: str | None
    collection_behavior: InvoiceCollectionBehavior | None
    overdue_at: str | None
    idempotency_key: str | None
    customer_snapshot: dict[str, Any] | None
    metadata: Metadata
    created_at: str
    updated_at: str
    lines: list[InvoiceLineItem]


class PayInvoiceParams(TypedDict, total=False):
    #: Pay from this wallet first; the subscription's own when omitted. The saved payment method pays the rest.
    wallet_id: str
    account_id: str


class InvoicePayment(TypedDict, total=False):
    invoice: Invoice
    charged: bool
    payment_id: str | None
    failure_code: str | None


# ---------- billing settings ----------

BillingDunningEndAction = Literal["cancel", "mark_unpaid", "keep_past_due"]
BillingTrialEndAction = Literal["cancel", "create_invoice"]


class BillingCollectionSettings(TypedDict, total=False):
    default_behavior: InvoiceCollectionBehavior
    days_until_due: int


class BillingDunningSettings(TypedDict, total=False):
    #: Up to 8 retries, each 1 to 60 days after the previous attempt.
    retry_schedule_days: list[int]
    end_action: BillingDunningEndAction
    retry_hard_declines: bool
    continue_renewals_while_past_due: bool


class BillingTrialSettings(TypedDict, total=False):
    end_without_payment_method: BillingTrialEndAction
    reminder_days_before: int


class BillingRenewalSettings(TypedDict, total=False):
    reminder_days_before: int


class BillingProrationSettings(TypedDict, total=False):
    default_behavior: ProrationBehavior


class BillingInvoiceSettings(TypedDict, total=False):
    #: Uppercase letters, digits and ``-``, up to 12 characters.
    number_prefix: str


class BillingCustomerEmailSettings(TypedDict, total=False):
    enabled: bool
    invoice_sent: bool
    payment_failed: bool
    receipt: bool
    trial_ending: bool
    upcoming_renewal: bool
    subscription_canceled: bool


class BillingSettings(TypedDict, total=False):
    collection: BillingCollectionSettings
    dunning: BillingDunningSettings
    trial: BillingTrialSettings
    renewal: BillingRenewalSettings
    proration: BillingProrationSettings
    invoice: BillingInvoiceSettings
    customer_emails: BillingCustomerEmailSettings


class BillingSettingsScopeParams(TypedDict, total=False):
    account_id: str


class UpdateBillingSettingsParams(BillingSettings, total=False):
    """Every section is a partial update: fields left out keep their value."""

    account_id: str


# ---------- meters ----------

MeterAggregation = Literal["sum", "count", "last", "max"]
MeterStatus = Literal["active", "inactive"]
MeterValueGroupingWindow = Literal["hour", "day"]
MeterEventIngestStatus = Literal["accepted", "duplicate", "invalid"]
#: Most events in one ``meter_events.ingest`` call.
METER_EVENT_MAX_BATCH_SIZE = 500


class MeterScopeParams(TypedDict, total=False):
    account_id: str


class CreateMeterParams(TypedDict):
    #: Lowercase letters, digits, ``_``, ``.`` or ``-``; up to 128 characters.
    event_name: str
    display_name: str
    aggregation: MeterAggregation
    account_id: NotRequired[str]
    #: The payload key that holds the value; not used by ``count``.
    value_key: NotRequired[str]
    #: The payload key that holds the customer id.
    customer_key: NotRequired[str]


class ListMetersParams(PageParams, total=False):
    account_id: str
    status: MeterStatus


class UpdateMeterParams(TypedDict, total=False):
    account_id: str
    display_name: str
    status: MeterStatus
    event_name: str
    aggregation: MeterAggregation
    value_key: str
    customer_key: str


class MeterEventSummariesParams(TypedDict):
    customer_id: str
    #: ISO 8601 with offset.
    start_time: str
    end_time: str
    account_id: NotRequired[str]
    value_grouping_window: NotRequired[MeterValueGroupingWindow]


class MeterEvent(TypedDict):
    event_name: str
    payload: dict[str, Any]
    #: ISO 8601 with offset; within the last 35 days and at most 5 minutes ahead.
    timestamp: str
    #: Dedup key, unique per account. A repeat is answered ``duplicate``.
    identifier: NotRequired[str | None]


class Meter(TypedDict, total=False):
    id: str
    account_id: str
    event_name: str
    display_name: str
    aggregation: MeterAggregation
    value_key: str | None
    customer_key: str | None
    status: MeterStatus
    created_at: str
    updated_at: str


class MeterEventSummary(TypedDict, total=False):
    window_start: str
    window_end: str
    value: float


class MeterEventIngestItem(TypedDict, total=False):
    index: int
    id: str | None
    status: MeterEventIngestStatus
    #: ``{"code": ..., "message": ...}`` when ``status`` is ``invalid``.
    error: dict[str, str]
