"""Products, prices, features, entitlements and customer credits."""

from __future__ import annotations

from typing import Any, Literal

from typing_extensions import NotRequired, Required, TypedDict

from ._base import Currency, Metadata, PageParams

# ---------- prices ----------

PriceStatus = Literal["active", "inactive", "archived"]
PriceType = Literal["recurring", "one_time"]
PriceInterval = Literal["day", "week", "month", "year"]
TaxBehavior = Literal["include", "exclude", "unspecified"]
PriceBillingScheme = Literal["per_unit", "tiered"]
PriceUsageType = Literal["licensed", "metered"]
PriceTiersMode = Literal["graduated", "volume"]
#: At most this many ``lookup_keys`` in ``prices.list``.
MAX_LOOKUP_KEYS = 10


class PriceTierInput(TypedDict):
    #: ``None`` for the last, open-ended tier.
    up_to: int | None
    unit_amount: NotRequired[int | None]
    flat_amount: NotRequired[int | None]


class PriceDraft(TypedDict):
    """A price to create. Amounts are integers in minor units."""

    type: PriceType
    currency: Currency
    #: Unique per account. Generated when omitted.
    lookup_key: NotRequired[str]
    #: Defaults to the product name.
    name: NotRequired[str]
    description: NotRequired[str | None]
    status: NotRequired[Literal["active", "inactive"]]
    interval: NotRequired[PriceInterval | None]
    interval_count: NotRequired[int]
    #: 0 for tiered or customer-chosen prices.
    amount: NotRequired[int]
    tax_behavior: NotRequired[TaxBehavior]
    billing_scheme: NotRequired[PriceBillingScheme]
    usage_type: NotRequired[PriceUsageType]
    #: Required for metered usage and refused otherwise.
    meter_id: NotRequired[str | None]
    tiers_mode: NotRequired[PriceTiersMode | None]
    tiers: NotRequired[list[PriceTierInput]]
    custom_unit_amount: NotRequired[dict[str, Any] | None]
    transform_quantity: NotRequired[dict[str, Any] | None]
    trial_period_days: NotRequired[int | None]
    metadata: NotRequired[dict[str, str]]


class CreatePriceParams(PriceDraft):
    #: Makes the new price the product's default price.
    set_as_default: NotRequired[bool]


class UpdatePriceParams(TypedDict, total=False):
    lookup_key: str
    name: str
    description: str | None
    tax_behavior: TaxBehavior
    meter_id: str | None
    metadata: dict[str, str]


class PriceListFilters(TypedDict, total=False):
    status: PriceStatus
    type: PriceType
    currency: Currency


class ListProductPricesParams(PriceListFilters, PageParams, total=False):
    pass


class ListPricesParams(PriceListFilters, PageParams, total=False):
    account_id: str
    product_id: str
    #: At most 10; sent comma separated.
    lookup_keys: list[str]


class Price(TypedDict, total=False):
    object: Literal["price"]
    id: str
    product_id: str
    lookup_key: str
    name: str
    description: str | None
    status: PriceStatus
    active: bool
    type: PriceType
    interval: PriceInterval | None
    interval_count: int | None
    recurring: dict[str, Any] | None
    amount: int
    currency: Currency
    tax_behavior: TaxBehavior
    billing_scheme: PriceBillingScheme
    usage_type: PriceUsageType | None
    meter_id: str | None
    tiers_mode: PriceTiersMode | None
    tiers: list[dict[str, Any]] | None
    custom_unit_amount: dict[str, Any] | None
    transform_quantity: dict[str, Any] | None
    trial_period_days: int | None
    metadata: dict[str, str]
    archived_at: str | None
    created_at: str
    updated_at: str


# ---------- products ----------

ProductStatus = Literal["active", "inactive", "archived"]
ProductType = Literal["service", "good"]


class ProductFields(TypedDict, total=False):
    description: str | None
    category: str | None
    #: Up to 8 absolute https URLs.
    images: list[str]
    #: Up to 15 bullet points shown on checkout, each ``{"name": ...}``.
    marketing_features: list[dict[str, str]]
    #: Goods only.
    package_dimensions: dict[str, float] | None
    #: Goods only.
    shippable: bool | None
    #: 5 to 22 characters shown on card statements.
    statement_descriptor: str | None
    tax_code: str | None
    #: Up to 12 characters, for example ``seat``.
    unit_label: str | None
    entitlement_priority: int | None
    url: str | None
    metadata: dict[str, str]


class CreateProductParams(ProductFields, total=False):
    name: Required[str]
    account_id: str
    lookup_key: str
    status: Literal["active", "inactive"]
    type: ProductType
    #: Creates the default price together with the product.
    default_price_data: PriceDraft | None


class UpdateProductParams(ProductFields, total=False):
    lookup_key: str
    name: str
    default_price_id: str | None


class ListProductsParams(PageParams, total=False):
    account_id: str
    status: ProductStatus
    type: ProductType
    category: str
    query: str


class Product(TypedDict, total=False):
    object: Literal["product"]
    id: str
    account_id: str
    lookup_key: str
    name: str
    description: str | None
    status: ProductStatus
    active: bool
    type: ProductType
    category: str | None
    images: list[str]
    marketing_features: list[dict[str, str]]
    package_dimensions: dict[str, float] | None
    shippable: bool | None
    statement_descriptor: str | None
    tax_code: str | None
    unit_label: str | None
    entitlement_priority: int | None
    url: str | None
    default_price_id: str | None
    default_price: Price | None
    metadata: dict[str, str]
    prices: list[Price]
    archived_at: str | None
    created_at: str
    updated_at: str


class ProductUsage(TypedDict, total=False):
    """How often a product is referenced. ``deletable`` is ``True`` only when nothing points to it."""

    object: str
    product_id: str
    prices: int
    payments: int
    charges: int
    checkout_session_line_items: int
    payment_link_line_items: int
    invoice_line_items: int
    deletable: bool


# ---------- features and entitlements ----------

FeatureType = Literal["boolean", "config", "capacity", "metered", "rate", "credit"]
FeatureStatus = Literal["active", "archived"]
FeatureAggregation = Literal["any", "priority", "union", "max", "min", "sum"]
FeatureConfigKind = Literal["string", "number", "boolean", "string_list"]
EntitlementGrantMode = Literal["add", "replace"]
EntitlementCheckCode = Literal["not_entitled", "limit_reached", "rate_limited", "insufficient_credits"]
CreditLedgerEntryType = Literal["GRANT", "CONSUME", "EXPIRE", "ROLLOVER", "ADJUST"]

#: The value a product or a grant gives for a feature. Its shape follows the feature type, for example
#: ``{"type": "boolean", "enabled": True}`` or ``{"type": "capacity", "limit": 10}``.
EntitlementValue = dict[str, Any]


class FeatureScopeParams(TypedDict, total=False):
    account_id: str


class CreateFeatureParams(TypedDict):
    #: Lowercase letters, digits, ``_``, ``.`` or ``-``; up to 128 characters.
    lookup_key: str
    name: str
    type: FeatureType
    account_id: NotRequired[str]
    description: NotRequired[str | None]
    aggregation: NotRequired[FeatureAggregation]
    config_kind: NotRequired[FeatureConfigKind | None]
    allowed_values: NotRequired[list[str | int | float | bool] | None]
    unit_label: NotRequired[str | None]
    meter_id: NotRequired[str | None]
    metadata: NotRequired[Metadata]


class UpdateFeatureParams(TypedDict, total=False):
    account_id: str
    name: str
    description: str | None
    aggregation: FeatureAggregation
    metadata: Metadata
    type: FeatureType
    meter_id: str | None


class ListFeaturesParams(PageParams, total=False):
    account_id: str
    lookup_key: str
    type: FeatureType
    status: FeatureStatus


class Feature(TypedDict, total=False):
    id: str
    account_id: str
    lookup_key: str
    name: str
    description: str | None
    type: FeatureType
    aggregation: FeatureAggregation
    config_kind: FeatureConfigKind | None
    allowed_values: list[str | int | float | bool] | None
    unit_label: str | None
    meter_id: str | None
    status: FeatureStatus
    metadata: Metadata
    created_at: str
    updated_at: str


class ProductFeatureScopeParams(TypedDict, total=False):
    account_id: str


class SetProductFeatureParams(TypedDict):
    value: EntitlementValue
    account_id: NotRequired[str]
    #: Scopes the value to one price of the product.
    price_id: NotRequired[str | None]


class RemoveProductFeatureParams(TypedDict, total=False):
    account_id: str
    price_id: str


class ProductFeature(TypedDict, total=False):
    id: str
    account_id: str
    product_id: str
    price_id: str | None
    feature_id: str
    value: EntitlementValue
    created_at: str
    updated_at: str


class EntitlementCheckParams(TypedDict):
    """Pass exactly one of ``customer_id`` or ``customer_external_reference``. ``consume=True`` needs an
    ``idempotency_key``."""

    lookup_key: str
    account_id: NotRequired[str]
    customer_id: NotRequired[str | None]
    customer_external_reference: NotRequired[str | None]
    quantity: NotRequired[int]
    current_usage: NotRequired[int | None]
    consume: NotRequired[bool]
    idempotency_key: NotRequired[str | None]


class EntitlementCheckResult(TypedDict, total=False):
    allowed: bool
    code: EntitlementCheckCode | None
    effective: dict[str, Any] | None
    usage: dict[str, Any] | None
    warning: str | None


class CustomerEntitlementScopeParams(TypedDict, total=False):
    account_id: str


class ResolvedEntitlement(TypedDict, total=False):
    feature: Feature
    effective: dict[str, Any]
    sources: list[dict[str, Any]]


class ListEntitlementGrantsParams(PageParams, total=False):
    account_id: str


class CreateEntitlementGrantParams(TypedDict):
    feature_id: str
    value: EntitlementValue
    account_id: NotRequired[str]
    mode: NotRequired[EntitlementGrantMode]
    reason: NotRequired[str | None]
    #: ISO 8601. ``expires_at`` must be after ``starts_at``.
    starts_at: NotRequired[str | None]
    expires_at: NotRequired[str | None]


class EntitlementGrant(TypedDict, total=False):
    id: str
    account_id: str
    customer_id: str
    feature_id: str
    value: EntitlementValue
    mode: EntitlementGrantMode
    reason: str | None
    starts_at: str | None
    expires_at: str | None
    created_by: str | None
    created_at: str
    updated_at: str


class ListCreditLedgerParams(PageParams, total=False):
    account_id: str
    #: A credit feature lookup key or id.
    feature: str


class AdjustCreditLedgerParams(TypedDict):
    feature: str
    #: A signed decimal string with at most 9 fractional digits, for example ``"-2.5"``.
    amount: str
    #: 3 to 500 characters.
    reason: str
    #: Letters, digits, ``_`` or ``-`` (1 to 64 characters).
    idempotency_key: str
    account_id: NotRequired[str]


class CreditLedgerEntry(TypedDict, total=False):
    id: str
    account_id: str
    customer_id: str
    feature_id: str
    type: CreditLedgerEntryType
    amount: str
    period_start: str | None
    expires_at: str | None
    source_type: str | None
    source_id: str | None
    idempotency_key: str | None
    created_at: str


class CreditAdjustment(TypedDict, total=False):
    entries: list[CreditLedgerEntry]
    balance: str
    #: ``True`` when the idempotency key was seen before and nothing changed.
    replayed: bool


# ---------- customer credits (money) ----------

CustomerCreditTransactionType = Literal["ISSUE", "APPLY", "ADJUST"]
CustomerCreditReason = Literal[
    "PRORATION_DOWNGRADE", "PRORATION_CANCELLATION", "MANUAL", "INVOICE_APPLY", "WALLET_TRANSFER"
]


class CustomerCreditBalanceParams(TypedDict, total=False):
    currency: Currency


class ListCustomerCreditTransactionsParams(PageParams, total=False):
    currency: Currency
    type: CustomerCreditTransactionType


class IssueCustomerCreditParams(TypedDict):
    currency: Currency
    #: Positive integer, minor units.
    amount: int | str
    reason: CustomerCreditReason
    subscription_change_id: NotRequired[str | None]
    metadata: NotRequired[Metadata]


class ApplyCustomerCreditParams(TypedDict):
    invoice_id: str
    max_amount: NotRequired[int | str]


class AdjustCustomerCreditParams(TypedDict):
    currency: Currency
    #: Non-zero integer, minor units; negative lowers the balance.
    amount: int | str
    reason: NotRequired[CustomerCreditReason]
    metadata: NotRequired[Metadata]


class CustomerCreditBalance(TypedDict, total=False):
    id: str
    customer_id: str
    currency: Currency
    amount: str
    created_at: str
    updated_at: str


class CustomerCreditTransaction(TypedDict, total=False):
    id: str
    customer_id: str
    credit_balance_id: str
    currency: Currency
    amount: str
    type: CustomerCreditTransactionType
    reason: CustomerCreditReason | None
    subscription_change_id: str | None
    invoice_id: str | None
    invoice_line_item_id: str | None
    metadata: Metadata
    created_at: str


# ---------- payment links ----------

PaymentLinkStatus = Literal["ACTIVE", "INACTIVE", "ARCHIVED", "EXPIRED"]
PaymentLinkAmountMode = Literal["FIXED", "CUSTOMER_INPUT", "LINE_ITEMS"]
PaymentLinkCollectAddress = Literal["NONE", "BILLING", "BOTH"]
PaymentLinkAfterCompletionType = Literal["HOSTED_PAGE", "MESSAGE", "REDIRECT"]


class PaymentLinkFields(TypedDict, total=False):
    #: Minor units. Required with ``amount_mode="FIXED"``.
    fixed_amount: int
    customer_input_min: int
    customer_input_max: int
    customer_input_preset: int
    collect_address: PaymentLinkCollectAddress
    collect_phone: bool
    after_completion_type: PaymentLinkAfterCompletionType
    #: Required with ``after_completion_type="REDIRECT"``.
    after_completion_url: str | None
    after_completion_message: str | None
    #: ISO 8601, in the future.
    expires_at: str
    metadata: Metadata


class CreatePaymentLinkParams(PaymentLinkFields, total=False):
    """``FIXED`` takes ``fixed_amount``; ``CUSTOMER_INPUT`` takes ``customer_input_min`` and/or
    ``customer_input_max``; ``LINE_ITEMS`` takes no amount fields."""

    name: Required[str]
    currency: Required[Currency]
    amount_mode: Required[PaymentLinkAmountMode]
    account_id: str


class UpdatePaymentLinkParams(PaymentLinkFields, total=False):
    name: str
    #: ``EXPIRED`` is set by the platform and cannot be written.
    status: Literal["ACTIVE", "INACTIVE", "ARCHIVED"]
    currency: Currency
    amount_mode: PaymentLinkAmountMode


class PaymentLink(TypedDict, total=False):
    object: Literal["payment_link"]
    id: str
    account_id: str
    name: str
    status: PaymentLinkStatus
    currency: Currency
    amount_mode: PaymentLinkAmountMode
    fixed_amount: int | None
    customer_input_min: int | None
    customer_input_max: int | None
    customer_input_preset: int | None
    collect_address: PaymentLinkCollectAddress
    collect_phone: bool
    after_completion_type: PaymentLinkAfterCompletionType
    after_completion_url: str | None
    after_completion_message: str | None
    expires_at: str | None
    metadata: Metadata
    created_at: str
    updated_at: str
    line_items: list[dict[str, Any]]
    custom_fields: list[dict[str, Any]]


class PaymentLinkStats(TypedDict, total=False):
    object: str
    payment_link_id: str
    total_payments: int
    successful_payments: int
    failed_payments: int
    pending_payments: int
    success_rate: float
    revenue_by_currency: list[dict[str, Any]]
    recent_payments: list[dict[str, Any]]
