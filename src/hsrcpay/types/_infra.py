"""Charges, disputes, transactions, routing, saved payment methods and provider connections."""

from __future__ import annotations

from typing import Any, Literal

from typing_extensions import NotRequired, TypedDict

from ._base import Currency, Metadata, PageParams, Payment, PreferredMethodKind

# ---------- charges ----------


class ListChargesParams(PageParams, total=False):
    account_id: str


class RetrieveChargeParams(TypedDict, total=False):
    #: Adds the provider attempt details (``attempt_details``).
    include_attempt_details: bool


class Charge(TypedDict, total=False):
    """One attempt to collect a payment at a provider. Amounts are minor-unit strings."""

    object: Literal["charge"]
    id: str
    payment_id: str
    payment_method_id: str | None
    customer_id: str | None
    account_id: str
    product_id: str | None
    price_id: str | None
    status: str
    amount: str
    authorized_amount: str | None
    captured_amount: str | None
    refunded_amount: str | None
    currency: Currency
    installments: int | None
    security: dict[str, Any] | None
    transaction: dict[str, Any] | None
    exchanges: list[dict[str, Any]] | None
    details: dict[str, Any] | None
    performance: dict[str, Any] | None
    metadata: Metadata
    routing_plan_id: str | None
    routing_origin: str | None
    attempt_no: int | None
    previous_charge_id: str | None
    attempt_reason: str | None
    decline_class: str | None
    provider_identifier: str | None
    payment_provider_config_id: str | None
    method_key: str | None
    operation: str | None
    capture_mode: str | None
    customer_action: dict[str, Any] | None
    definition_hash: str | None
    execution: dict[str, Any] | None
    quote: dict[str, Any] | None
    created_at: str
    updated_at: str
    completed_at: str | None
    superseded_at: str | None
    attempt: dict[str, Any] | None
    attempt_details: dict[str, Any] | None


# ---------- disputes ----------

DisputeStatus = Literal["needs_response", "under_review", "won", "lost"]
DisputeReason = Literal[
    "fraudulent",
    "duplicate",
    "product_not_received",
    "product_unacceptable",
    "subscription_canceled",
    "credit_not_processed",
    "unrecognized",
    "general",
]
DisputeOutcome = Literal["won", "lost"]
#: Upper bound of each free-text evidence field.
DISPUTE_EVIDENCE_TEXT_MAX = 5000
#: Upper bound of each evidence reference (tracking number, date, name).
DISPUTE_EVIDENCE_REFERENCE_MAX = 500


class DisputeEvidence(TypedDict, total=False):
    """Free-text fields take up to 5000 characters, references up to 500. An empty string clears a field."""

    product_description: str
    customer_name: str
    customer_email: str
    customer_communication: str
    shipping_carrier: str
    shipping_tracking_number: str
    shipping_date: str
    refund_policy: str
    cancellation_policy: str
    uncategorized_text: str


class ListDisputesParams(PageParams, total=False):
    account_id: str
    status: DisputeStatus
    payment_id: str


class DisputeAccountParams(TypedDict, total=False):
    account_id: str


class UpdateDisputeParams(TypedDict, total=False):
    account_id: str
    evidence: DisputeEvidence
    metadata: dict[str, str]
    #: Sends the evidence to the issuer; the dispute moves to ``under_review`` and the evidence locks.
    submit: bool


class CreateTestDisputeParams(TypedDict):
    payment_id: str
    account_id: NotRequired[str]
    reason: NotRequired[DisputeReason]
    amount: NotRequired[int]
    metadata: NotRequired[dict[str, str]]


class CloseTestDisputeParams(TypedDict):
    outcome: DisputeOutcome
    account_id: NotRequired[str]


class Dispute(TypedDict, total=False):
    id: str
    account_id: str
    payment_id: str
    charge_id: str | None
    amount: int
    currency: Currency
    reason: DisputeReason
    status: DisputeStatus
    evidence: DisputeEvidence
    evidence_due_by: str | None
    provider_reference: str | None
    metadata: dict[str, str]
    submitted_at: str | None
    closed_at: str | None
    created_at: str
    updated_at: str


# ---------- transactions ----------


class Transaction(TypedDict, total=False):
    """The payment context of one payment: the payment, its methods and the provider configs it touched."""

    payment: Payment
    payment_methods: list[dict[str, Any]]
    payment_provider_configs: list[dict[str, Any]]
    payment_providers: list[dict[str, Any]]


# ---------- routing plans ----------


class RoutingPlanExpansion(TypedDict, total=False):
    #: Accepted by the API, but the plan does not show attempts today; use ``include_charges``.
    include_attempts: bool
    include_charges: bool
    include_payment: bool


class ListRoutingPlansParams(RoutingPlanExpansion, PageParams, total=False):
    account_id: str


class RetrieveRoutingPlanParams(RoutingPlanExpansion, total=False):
    pass


class RoutingPlan(TypedDict, total=False):
    """The routing decision of one payment. ``charges`` and ``payment`` appear when requested."""

    object: str
    id: str
    account_id: str
    payment_id: str
    charges: list[Charge]
    payment: Payment


# ---------- routing policy ----------

RoutingPolicyStrategy = Literal["ordered", "cheapest", "weighted"]
RoutingPolicyCountry = Literal["US", "TR"]
RoutingPolicySource = Literal["candidate", "active", "none"]


class MinorAmountRange(TypedDict, total=False):
    #: Minor units, as an integer or a digit string.
    min: int | str
    max: int | str


class IntRange(TypedDict, total=False):
    min: int
    max: int


class RoutingPolicyConditions(TypedDict, total=False):
    """Every listed condition must match. Lists must not be empty."""

    methodKinds: list[PreferredMethodKind]
    methodKeys: list[str]
    currencies: list[Currency]
    amountMinor: MinorAmountRange
    cardNetworks: list[str]
    cardCountries: list[RoutingPolicyCountry]
    issuers: list[str]
    #: Each range is ``{"from": "411111", "to": "411199"}``.
    binRanges: list[dict[str, str]]
    installments: IntRange
    metadata: dict[str, str]


class RoutingPolicyTarget(TypedDict):
    configIds: list[str]
    strategy: RoutingPolicyStrategy
    #: For ``weighted``: config id to a non-negative weight.
    weights: NotRequired[dict[str, float]]


class RoutingPolicyRuleInput(TypedDict):
    then: RoutingPolicyTarget
    #: Leave out to match every payment.
    when: NotRequired[RoutingPolicyConditions]


class RoutingPolicyScopeParams(TypedDict, total=False):
    account_id: str


class ListRoutingPolicyVersionsParams(PageParams, total=False):
    account_id: str


class SaveRoutingPolicyParams(TypedDict):
    #: The full ordered rule list. The first matching rule wins.
    rules: list[RoutingPolicyRuleInput]
    layout: NotRequired[Any]
    account_id: NotRequired[str]


class RoutingSimulationSample(TypedDict):
    amount_minor: int | str
    currency: Currency
    #: The method of the sample payment, for example ``{"kind": "card", "network": "visa", "country": "TR"}``.
    method: dict[str, Any]
    customer_country: NotRequired[RoutingPolicyCountry | None]
    installments: NotRequired[int]
    preferences: NotRequired[dict[str, Any]]
    metadata: NotRequired[dict[str, str]]


class SimulateRoutingPolicyParams(TypedDict):
    sample: RoutingSimulationSample
    #: Candidate rules; the active policy is used when left out.
    rules: NotRequired[list[RoutingPolicyRuleInput]]
    account_id: NotRequired[str]


class RoutingPolicyRule(TypedDict, total=False):
    object: Literal["routing_policy_rule"]
    id: str
    priority: int
    when: RoutingPolicyConditions
    then: RoutingPolicyTarget


class RoutingPolicy(TypedDict, total=False):
    object: Literal["routing_policy"]
    id: str
    account_id: str
    version: int
    status: str
    layout: Any
    created_by: str | None
    created_at: str
    rules: list[RoutingPolicyRule]


class RoutingPolicyVersion(TypedDict, total=False):
    object: str
    id: str
    version: int
    status: str
    created_by: str | None
    created_at: str
    rule_count: int


class SavedRoutingPolicy(TypedDict, total=False):
    policy: RoutingPolicy
    warnings: list[dict[str, Any]]


class DisabledRoutingPolicy(TypedDict, total=False):
    disabled: bool
    policy_id: str | None
    version: int | None


class RoutingSimulation(TypedDict, total=False):
    policy_source: RoutingPolicySource
    routing_origin: str
    steps: list[dict[str, Any]]
    rejected: list[dict[str, Any]]
    warnings: list[dict[str, Any]]


# ---------- payment methods ----------

WalletBrand = Literal["cash_app_pay", "papara", "paypal"]


class ListPaymentMethodsParams(PageParams, total=False):
    account_id: str
    customer_id: str


class CreatePaymentMethodParams(TypedDict, total=False):
    """``kind="wallet"`` takes ``brand`` (and ``handle`` or ``cashtag``); ``kind="crypto"`` takes ``asset`` and
    ``network``. Card methods are saved by confirming a payment with ``save: True``."""

    kind: Literal["wallet", "crypto"]
    #: Sent in the body here, unlike other calls. Defaults to the account of the API key.
    account_id: str
    customer_id: str
    metadata: Metadata
    brand: WalletBrand
    handle: str
    cashtag: str
    asset: str
    network: str
    payer_address: str
    refund_address: str


class AttachPaymentMethodParams(TypedDict):
    customer_id: str


class PaymentMethod(TypedDict, total=False):
    object: Literal["payment_method"]
    id: str
    account_id: str
    customer_id: str | None
    kind: str
    method_key: str | None
    display_brand: str | None
    display_suffix: str | None
    status: str
    is_guest: bool
    country: str | None
    details: dict[str, Any]
    save_preference: str | None
    fingerprint: str | None
    second_fingerprint: str | None
    metadata: Metadata
    deleted: bool
    created_at: str
    updated_at: str


# ---------- payment providers ----------

PaymentProviderMethodKind = Literal["card", "wallet", "bank_debit", "bank_transfer", "crypto"]


class PaymentProviderCatalogParams(TypedDict, total=False):
    """Send either ``account_id`` or ``sandbox_mode``, not both."""

    account_id: str
    #: ``True`` sandbox providers only, ``False`` production only.
    sandbox_mode: bool


class ListPaymentProvidersParams(PaymentProviderCatalogParams, PageParams, total=False):
    #: Matches identifier, name, family and method keys.
    query: str
    method_kind: PaymentProviderMethodKind
    method_key: str
    country: str


class PaymentProvider(TypedDict, total=False):
    object: Literal["payment_provider"]
    identifier: str
    name: str
    family: str | None
    countries: list[str]
    environments: list[str]
    definition_hash: str
    credentials_fields: list[dict[str, Any]]
    options_fields: list[dict[str, Any]]
    credentials_schema: dict[str, Any]
    options_schema: dict[str, Any]
    ingest: dict[str, Any] | None
    method_kinds: list[PaymentProviderMethodKind]
    method_keys: list[str]
    capabilities: list[dict[str, Any]]
    suggested_allowed_capabilities: list[dict[str, Any]]


# ---------- payment provider configs ----------

PaymentProviderConfigStatus = Literal["active", "disabled"]
FeeRuleCardOrigin = Literal["domestic", "international"]


class ListPaymentProviderConfigsParams(PageParams, total=False):
    account_id: str


class CreatePaymentProviderConfigParams(TypedDict):
    #: Required here, even with an API key, and sent in the query.
    account_id: str
    provider_identifier: str
    credentials: dict[str, Any]
    allowed_capabilities: list[dict[str, Any]]
    name: NotRequired[str]
    status: NotRequired[PaymentProviderConfigStatus]
    #: Sent as ``options``; renamed because ``options`` holds the per-call request settings.
    provider_options: NotRequired[dict[str, Any]]
    metadata: NotRequired[Metadata]


class UpdatePaymentProviderConfigParams(TypedDict, total=False):
    """``PUT``, but every field is optional: fields left out keep their value."""

    name: str
    status: PaymentProviderConfigStatus
    credentials: dict[str, Any]
    #: Sent as ``options``.
    provider_options: dict[str, Any]
    allowed_capabilities: list[dict[str, Any]]
    metadata: Metadata


class PaymentProviderConfigRoutingParams(TypedDict, total=False):
    account_id: str


class FeeRuleMatch(TypedDict, total=False):
    #: ``None`` matches any method.
    method_key: str | None
    #: ``None`` is a single payment; otherwise 2 or more.
    installments: int | None
    card_origin: FeeRuleCardOrigin | None
    currency: Currency | None


class CreateFeeRuleParams(FeeRuleMatch, total=False):
    percent_bps: int
    #: Minor units as a digit string.
    fixed_minor: str
    fixed_currency: Currency


class UpdateFeeRuleParams(FeeRuleMatch, total=False):
    percent_bps: int
    fixed_minor: str
    fixed_currency: Currency


class FeeRule(TypedDict, total=False):
    object: Literal["payment_provider_config_fee_rule"]
    id: str
    payment_provider_config_id: str
    method_key: str | None
    installments: int | None
    card_origin: FeeRuleCardOrigin | None
    currency: Currency | None
    percent_bps: int
    fixed_minor: str
    fixed_currency: Currency
    created_at: str
    updated_at: str
    method_label: str
    method_kind: str | None
    installments_label: str
    percent: str


class FeeRuleOptions(TypedDict, total=False):
    object: Literal["payment_provider_config_fee_rule_options"]
    methods: list[dict[str, Any]]
    supports_installments: bool
    card_origins: list[FeeRuleCardOrigin]
    currencies: list[Currency]
    percent_bps: dict[str, int]


class PaymentProviderConfig(TypedDict, total=False):
    object: Literal["payment_provider_config"]
    id: str
    account_id: str
    name: str
    provider_identifier: str
    status: PaymentProviderConfigStatus
    webhook_url: str | None
    #: Secrets come back masked.
    credentials: dict[str, Any]
    options: dict[str, Any]
    allowed_capabilities: list[dict[str, Any]]
    definition_hash_at_write: str | None
    definition_issues: list[dict[str, Any]]
    metadata: Metadata
    deleted: bool
    created_at: str
    updated_at: str
    fee_rules: list[FeeRule]


class PaymentProviderConfigRouting(TypedDict, total=False):
    config_id: str
    policy: dict[str, Any] | None
    referenced: bool
    references: list[dict[str, Any]]
