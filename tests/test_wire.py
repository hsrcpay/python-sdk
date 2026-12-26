"""Every endpoint, checked on the wire: method, path, query and body, for the sync and the async client.

Each case calls the SDK the way a user would and states the request the API must receive. The same table runs
against ``HsrcpayClient`` and ``AsyncHsrcpayClient``, so the two can never drift apart.
"""

from __future__ import annotations

import inspect
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import pytest

from hsrcpay import AsyncHsrcpayClient, HsrcpayClient
from tests.conftest import Recorder

NO_BODY = object()
CARD = {
    "type": "card",
    "data": {"name": "Ada", "pan": "4242424242424242", "month": "12", "year": "2030", "cvv": "123"},
}


@dataclass(frozen=True)
class Case:
    id: str
    call: Callable[[Any], Any]
    method: str
    path: str
    query: dict[str, str | list[str]] = field(default_factory=dict)
    body: Any = NO_BODY


CASES = [
    # payments
    Case(
        "payments.create",
        lambda c: c.payments.create(amount=2500, currency="TRY", account_id="acc_1"),
        "POST",
        "/v1/payments",
        {"account_id": "acc_1"},
        {"amount": 2500, "currency": "TRY"},
    ),
    Case(
        "payments.retrieve",
        lambda c: c.payments.retrieve("pay_1", include_charges=True),
        "GET",
        "/v1/payments/pay_1",
        {"include_charges": "true"},
    ),
    Case(
        "payments.list",
        lambda c: c.payments.list(page=2, limit=5, customer_id="cus_1"),
        "GET",
        "/v1/payments",
        {"page": "2", "limit": "5", "customer_id": "cus_1"},
    ),
    Case(
        "payments.confirm",
        lambda c: c.payments.confirm("pay_1", payment_method={"id": "pm_1"}),
        "POST",
        "/v1/payments/pay_1/confirm",
        body={"payment_method": {"id": "pm_1"}},
    ),
    Case("payments.capture", lambda c: c.payments.capture("pay_1"), "POST", "/v1/payments/pay_1/capture"),
    Case("payments.cancel", lambda c: c.payments.cancel("pay_1"), "POST", "/v1/payments/pay_1/cancel"),
    Case(
        "payments.refund",
        lambda c: c.payments.refund("pay_1", reason="FRAUD"),
        "POST",
        "/v1/payments/pay_1/refund",
        body={"reason": "FRAUD"},
    ),
    Case("payments.accept", lambda c: c.payments.accept("pay_1"), "POST", "/v1/payments/pay_1/accept"),
    Case("payments.methods", lambda c: c.payments.methods("pay_1"), "GET", "/v1/payments/pay_1/methods"),
    Case(
        "payments.timeline",
        lambda c: c.payments.timeline("pay_1", limit=10),
        "GET",
        "/v1/payments/pay_1/timeline",
        {"limit": "10"},
    ),
    Case(
        "payments.lookup_card",
        lambda c: c.payments.lookup_card(
            bin="42424242", amount=2500, currency="TRY", drivers=["stripe"], account_id="acc_1"
        ),
        "POST",
        "/v1/payments/card_lookup",
        {"account_id": "acc_1"},
        {"bin": "42424242", "amount": 2500, "currency": "TRY", "drivers": ["stripe"]},
    ),
    # charges, refunds, disputes, transactions
    Case(
        "charges.retrieve",
        lambda c: c.charges.retrieve("ch_1", include_attempt_details=True),
        "GET",
        "/v1/charges/ch_1",
        {"include_attempt_details": "true"},
    ),
    Case("charges.list", lambda c: c.charges.list(account_id="acc_1"), "GET", "/v1/charges", {"account_id": "acc_1"}),
    Case("refunds.retrieve", lambda c: c.refunds.retrieve("re_1"), "GET", "/v1/refunds/re_1"),
    Case("refunds.list", lambda c: c.refunds.list(limit=3), "GET", "/v1/refunds", {"limit": "3"}),
    Case(
        "disputes.list",
        lambda c: c.disputes.list(status="needs_response"),
        "GET",
        "/v1/disputes",
        {"status": "needs_response"},
    ),
    Case("disputes.retrieve", lambda c: c.disputes.retrieve("dp_1"), "GET", "/v1/disputes/dp_1"),
    Case(
        "disputes.update",
        lambda c: c.disputes.update("dp_1", account_id="acc_1", submit=True),
        "PATCH",
        "/v1/disputes/dp_1",
        {"account_id": "acc_1"},
        {"submit": True},
    ),
    Case("disputes.accept", lambda c: c.disputes.accept("dp_1"), "POST", "/v1/disputes/dp_1/accept"),
    Case(
        "disputes.create_test",
        lambda c: c.disputes.create_test(payment_id="pay_1", reason="fraudulent"),
        "POST",
        "/v1/disputes",
        body={"payment_id": "pay_1", "reason": "fraudulent"},
    ),
    Case(
        "disputes.close_test",
        lambda c: c.disputes.close_test("dp_1", outcome="won"),
        "POST",
        "/v1/disputes/dp_1/close",
        body={"outcome": "won"},
    ),
    Case("transactions.retrieve", lambda c: c.transactions.retrieve("pay_1"), "GET", "/v1/transactions/pay_1"),
    # routing
    Case(
        "routing_plans.list",
        lambda c: c.routing_plans.list(include_payment=True),
        "GET",
        "/v1/routing-plans",
        {"include_payment": "true"},
    ),
    Case("routing_plans.retrieve", lambda c: c.routing_plans.retrieve("rp_1"), "GET", "/v1/routing-plans/rp_1"),
    Case("routing_policy.retrieve", lambda c: c.routing_policy.retrieve(), "GET", "/v1/routing-policy"),
    Case(
        "routing_policy.draft.save",
        lambda c: c.routing_policy.draft.save(document={"routes": []}),
        "PUT",
        "/v1/routing-policy/draft",
        body={"document": {"routes": []}},
    ),
    Case(
        "routing_policy.disable",
        lambda c: c.routing_policy.disable(account_id="acc_1"),
        "DELETE",
        "/v1/routing-policy",
        {"account_id": "acc_1"},
    ),
    Case(
        "routing_policy.simulate",
        lambda c: c.routing_policy.simulate(sample={"amount_minor": 1000, "currency": "TRY"}, source="draft"),
        "POST",
        "/v1/routing-policy/simulate",
        body={"sample": {"amount_minor": 1000, "currency": "TRY"}, "source": "draft"},
    ),
    Case(
        "routing_policy.versions.list", lambda c: c.routing_policy.versions.list(), "GET", "/v1/routing-policy/versions"
    ),
    Case(
        "routing_policy.versions.retrieve",
        lambda c: c.routing_policy.versions.retrieve("rpv_1"),
        "GET",
        "/v1/routing-policy/versions/rpv_1",
    ),
    # payment methods, providers, configs
    Case(
        "payment_methods.create",
        lambda c: c.payment_methods.create({"kind": "wallet", "brand": "cash_app_pay", "account_id": "acc_1"}),
        "POST",
        "/v1/payment-methods",
        body={"kind": "wallet", "brand": "cash_app_pay", "account_id": "acc_1"},
    ),
    Case(
        "payment_methods.list",
        lambda c: c.payment_methods.list(customer_id="cus_1"),
        "GET",
        "/v1/payment-methods",
        {"customer_id": "cus_1"},
    ),
    Case("payment_methods.retrieve", lambda c: c.payment_methods.retrieve("pm_1"), "GET", "/v1/payment-methods/pm_1"),
    Case("payment_methods.delete", lambda c: c.payment_methods.delete("pm_1"), "DELETE", "/v1/payment-methods/pm_1"),
    Case(
        "payment_methods.attach",
        lambda c: c.payment_methods.attach("pm_1", customer_id="cus_1"),
        "POST",
        "/v1/payment-methods/pm_1/attach",
        body={"customer_id": "cus_1"},
    ),
    Case(
        "payment_methods.detach",
        lambda c: c.payment_methods.detach("pm_1"),
        "POST",
        "/v1/payment-methods/pm_1/detach",
        body={},
    ),
    Case(
        "payment_providers.list",
        lambda c: c.payment_providers.list(sandbox_mode="false", method_kind="card"),
        "GET",
        "/v1/payment-providers",
        {"sandbox_mode": "false", "method_kind": "card"},
    ),
    Case(
        "payment_providers.retrieve",
        lambda c: c.payment_providers.retrieve("stripe", sandbox_mode="true"),
        "GET",
        "/v1/payment-providers/stripe",
        {"sandbox_mode": "true"},
    ),
    Case(
        "payment_provider_configs.list",
        lambda c: c.payment_provider_configs.list(),
        "GET",
        "/v1/payment-provider-configs",
    ),
    Case(
        "payment_provider_configs.create",
        lambda c: c.payment_provider_configs.create(
            account_id="acc_1",
            provider_identifier="stripe",
            credentials={"k": "v"},
            allowed_capabilities=[],
            options={"statement": "X"},
        ),
        "POST",
        "/v1/payment-provider-configs",
        {"account_id": "acc_1"},
        {
            "provider_identifier": "stripe",
            "credentials": {"k": "v"},
            "allowed_capabilities": [],
            "options": {"statement": "X"},
        },
    ),
    Case(
        "payment_provider_configs.retrieve",
        lambda c: c.payment_provider_configs.retrieve("ppc_1"),
        "GET",
        "/v1/payment-provider-configs/ppc_1",
    ),
    Case(
        "payment_provider_configs.update",
        lambda c: c.payment_provider_configs.update("ppc_1", status="disabled"),
        "PUT",
        "/v1/payment-provider-configs/ppc_1",
        body={"status": "disabled"},
    ),
    Case(
        "payment_provider_configs.delete",
        lambda c: c.payment_provider_configs.delete("ppc_1"),
        "DELETE",
        "/v1/payment-provider-configs/ppc_1",
    ),
    Case(
        "payment_provider_configs.routing",
        lambda c: c.payment_provider_configs.routing("ppc_1"),
        "GET",
        "/v1/payment-provider-configs/ppc_1/routing",
    ),
    Case(
        "payment_provider_configs.fee_rules.list",
        lambda c: c.payment_provider_configs.fee_rules.list("ppc_1"),
        "GET",
        "/v1/payment-provider-configs/ppc_1/fee-rules",
    ),
    Case(
        "payment_provider_configs.fee_rules.create",
        lambda c: c.payment_provider_configs.fee_rules.create(
            "ppc_1", percent_bps=250, fixed_minor="0", fixed_currency="TRY"
        ),
        "POST",
        "/v1/payment-provider-configs/ppc_1/fee-rules",
        body={"percent_bps": 250, "fixed_minor": "0", "fixed_currency": "TRY"},
    ),
    Case(
        "payment_provider_configs.fee_rules.update",
        lambda c: c.payment_provider_configs.fee_rules.update("ppc_1", "fr_1", percent_bps=199),
        "PUT",
        "/v1/payment-provider-configs/ppc_1/fee-rules/fr_1",
        body={"percent_bps": 199},
    ),
    Case(
        "payment_provider_configs.fee_rules.delete",
        lambda c: c.payment_provider_configs.fee_rules.delete("ppc_1", "fr_1"),
        "DELETE",
        "/v1/payment-provider-configs/ppc_1/fee-rules/fr_1",
    ),
    Case(
        "payment_provider_configs.fee_rules.options",
        lambda c: c.payment_provider_configs.fee_rules.options("ppc_1"),
        "GET",
        "/v1/payment-provider-configs/ppc_1/fee-rules/options",
    ),
    # customers
    Case(
        "customers.create",
        lambda c: c.customers.create(name="Ada", account_id="acc_1"),
        "POST",
        "/v1/customers",
        {"account_id": "acc_1"},
        {"name": "Ada"},
    ),
    Case("customers.retrieve", lambda c: c.customers.retrieve("cus_1"), "GET", "/v1/customers/cus_1"),
    Case("customers.list", lambda c: c.customers.list(limit=1), "GET", "/v1/customers", {"limit": "1"}),
    Case(
        "customers.update",
        lambda c: c.customers.update("cus_1", name="Ada L."),
        "PATCH",
        "/v1/customers/cus_1",
        body={"name": "Ada L."},
    ),
    Case("customers.delete", lambda c: c.customers.delete("cus_1"), "DELETE", "/v1/customers/cus_1"),
    Case(
        "customers.addresses.delete",
        lambda c: c.customers.addresses.delete("cus_1", "ad_1"),
        "DELETE",
        "/v1/customers/cus_1/addresses/ad_1",
    ),
    Case(
        "customers.credits.balance",
        lambda c: c.customers.credits.balance("cus_1", currency="TRY"),
        "GET",
        "/v1/customers/cus_1/credits/balance",
        {"currency": "TRY"},
    ),
    Case(
        "customers.credits.transactions",
        lambda c: c.customers.credits.transactions("cus_1", type="ISSUE"),
        "GET",
        "/v1/customers/cus_1/credits/transactions",
        {"type": "ISSUE"},
    ),
    Case(
        "customers.credits.issue",
        lambda c: c.customers.credits.issue("cus_1", currency="TRY", amount=500, reason="MANUAL"),
        "POST",
        "/v1/customers/cus_1/credits/issue",
        body={"currency": "TRY", "amount": 500, "reason": "MANUAL"},
    ),
    Case(
        "customers.credits.apply",
        lambda c: c.customers.credits.apply("cus_1", invoice_id="in_1"),
        "POST",
        "/v1/customers/cus_1/credits/apply",
        body={"invoice_id": "in_1"},
    ),
    Case(
        "customers.credits.adjust",
        lambda c: c.customers.credits.adjust("cus_1", currency="TRY", amount=-100),
        "POST",
        "/v1/customers/cus_1/credits/adjust",
        body={"currency": "TRY", "amount": -100},
    ),
    Case(
        "customers.entitlements.active",
        lambda c: c.customers.entitlements.active("cus_1"),
        "GET",
        "/v1/customers/cus_1/active-entitlements",
    ),
    Case(
        "customers.entitlements.grants.list",
        lambda c: c.customers.entitlements.grants.list("cus_1"),
        "GET",
        "/v1/customers/cus_1/entitlement-grants",
    ),
    Case(
        "customers.entitlements.grants.create",
        lambda c: c.customers.entitlements.grants.create(
            "cus_1", feature_id="ft_1", value={"type": "boolean"}, account_id="acc_1"
        ),
        "POST",
        "/v1/customers/cus_1/entitlement-grants",
        {"account_id": "acc_1"},
        {"feature_id": "ft_1", "value": {"type": "boolean"}},
    ),
    Case(
        "customers.entitlements.grants.revoke",
        lambda c: c.customers.entitlements.grants.revoke("cus_1", "eg_1"),
        "DELETE",
        "/v1/customers/cus_1/entitlement-grants/eg_1",
    ),
    Case(
        "customers.entitlements.credit_ledger.list",
        lambda c: c.customers.entitlements.credit_ledger.list("cus_1", feature="credits"),
        "GET",
        "/v1/customers/cus_1/credit-ledger",
        {"feature": "credits"},
    ),
    Case(
        "customers.entitlements.credit_ledger.adjust",
        lambda c: c.customers.entitlements.credit_ledger.adjust(
            "cus_1", feature="credits", amount="-2.5", reason="goodwill", idempotency_key="adj-1"
        ),
        "POST",
        "/v1/customers/cus_1/credit-ledger/adjustments",
        body={"feature": "credits", "amount": "-2.5", "reason": "goodwill", "idempotency_key": "adj-1"},
    ),
    # catalog
    Case(
        "products.create",
        lambda c: c.products.create(name="Pro", type="service"),
        "POST",
        "/v1/products",
        body={"name": "Pro", "type": "service"},
    ),
    Case("products.retrieve", lambda c: c.products.retrieve("prod_1"), "GET", "/v1/products/prod_1"),
    Case("products.list", lambda c: c.products.list(query="pro"), "GET", "/v1/products", {"query": "pro"}),
    Case(
        "products.update",
        lambda c: c.products.update("prod_1", name="Pro+"),
        "PUT",
        "/v1/products/prod_1",
        body={"name": "Pro+"},
    ),
    Case(
        "products.update_status",
        lambda c: c.products.update_status("prod_1", status="archived"),
        "POST",
        "/v1/products/prod_1/status",
        body={"status": "archived"},
    ),
    Case("products.usage", lambda c: c.products.usage("prod_1"), "GET", "/v1/products/prod_1/usage"),
    Case("products.delete", lambda c: c.products.delete("prod_1"), "DELETE", "/v1/products/prod_1"),
    Case(
        "products.prices.list",
        lambda c: c.products.prices.list("prod_1", type="recurring"),
        "GET",
        "/v1/products/prod_1/prices",
        {"type": "recurring"},
    ),
    Case(
        "products.prices.create",
        lambda c: c.products.prices.create("prod_1", type="one_time", currencies=[{"currency": "TRY", "amount": 990}]),
        "POST",
        "/v1/products/prod_1/prices",
        body={"type": "one_time", "currencies": [{"currency": "TRY", "amount": 990}]},
    ),
    Case(
        "products.prices.retrieve",
        lambda c: c.products.prices.retrieve("prod_1", "price_1"),
        "GET",
        "/v1/products/prod_1/prices/price_1",
    ),
    Case(
        "products.prices.update",
        lambda c: c.products.prices.update("prod_1", "price_1", name="Yearly"),
        "PUT",
        "/v1/products/prod_1/prices/price_1",
        body={"name": "Yearly"},
    ),
    Case(
        "products.prices.update_status",
        lambda c: c.products.prices.update_status("prod_1", "price_1", status="inactive"),
        "POST",
        "/v1/products/prod_1/prices/price_1/status",
        body={"status": "inactive"},
    ),
    Case("products.features.list", lambda c: c.products.features.list("prod_1"), "GET", "/v1/products/prod_1/features"),
    Case(
        "products.features.set",
        lambda c: c.products.features.set("prod_1", "ft_1", value={"type": "capacity", "limit": 5}, account_id="acc_1"),
        "PUT",
        "/v1/products/prod_1/features/ft_1",
        {"account_id": "acc_1"},
        {"value": {"type": "capacity", "limit": 5}},
    ),
    Case(
        "products.features.remove",
        lambda c: c.products.features.remove("prod_1", "ft_1", price_id="price_1"),
        "DELETE",
        "/v1/products/prod_1/features/ft_1",
        {"price_id": "price_1"},
    ),
    Case(
        "prices.list",
        lambda c: c.prices.list(lookup_keys=["basic", "pro"]),
        "GET",
        "/v1/prices",
        {"lookup_keys": ["basic", "pro"]},
    ),
    Case("prices.retrieve", lambda c: c.prices.retrieve("price_1"), "GET", "/v1/prices/price_1"),
    Case(
        "checkout_sessions.create",
        lambda c: c.checkout_sessions.create(currency="TRY", amount=1000, url="https://x.test"),
        "POST",
        "/v1/checkout-sessions",
        body={"currency": "TRY", "amount": 1000, "url": "https://x.test"},
    ),
    Case(
        "checkout_sessions.retrieve",
        lambda c: c.checkout_sessions.retrieve("cs_1"),
        "GET",
        "/v1/checkout-sessions/cs_1",
    ),
    Case(
        "checkout_sessions.expire",
        lambda c: c.checkout_sessions.expire("cs_1"),
        "POST",
        "/v1/checkout-sessions/cs_1/expire",
    ),
    Case(
        "payment_links.create",
        lambda c: c.payment_links.create(
            name="Donate", currency="TRY", amount_mode="CUSTOMER_INPUT", customer_input_min="100"
        ),
        "POST",
        "/v1/payment-links",
        body={"name": "Donate", "currency": "TRY", "amount_mode": "CUSTOMER_INPUT", "customer_input_min": "100"},
    ),
    Case(
        "payment_links.update",
        lambda c: c.payment_links.update("pl_1", status="INACTIVE"),
        "PATCH",
        "/v1/payment-links/pl_1",
        body={"status": "INACTIVE"},
    ),
    Case("payment_links.archive", lambda c: c.payment_links.archive("pl_1"), "POST", "/v1/payment-links/pl_1/archive"),
    Case("payment_links.stats", lambda c: c.payment_links.stats("pl_1"), "GET", "/v1/payment-links/pl_1/stats"),
    # billing
    Case(
        "subscriptions.create",
        lambda c: c.subscriptions.create(customer_id="cus_1", currency="TRY", items=[{"price_id": "price_1"}]),
        "POST",
        "/v1/subscriptions",
        body={"customer_id": "cus_1", "currency": "TRY", "items": [{"price_id": "price_1"}]},
    ),
    Case(
        "subscriptions.list",
        lambda c: c.subscriptions.list(status="active"),
        "GET",
        "/v1/subscriptions",
        {"status": "active"},
    ),
    Case("subscriptions.retrieve", lambda c: c.subscriptions.retrieve("sub_1"), "GET", "/v1/subscriptions/sub_1"),
    Case(
        "subscriptions.update",
        lambda c: c.subscriptions.update("sub_1", subscription={"days_until_due": 7}),
        "PATCH",
        "/v1/subscriptions/sub_1",
        body={"subscription": {"days_until_due": 7}},
    ),
    Case(
        "subscriptions.cancel",
        lambda c: c.subscriptions.cancel("sub_1", cancel={"cancel_at_period_end": True}),
        "POST",
        "/v1/subscriptions/sub_1/cancel",
        body={"cancel": {"cancel_at_period_end": True}},
    ),
    Case("subscriptions.resume", lambda c: c.subscriptions.resume("sub_1"), "POST", "/v1/subscriptions/sub_1/resume"),
    Case(
        "subscriptions.changes.list",
        lambda c: c.subscriptions.changes.list("sub_1"),
        "GET",
        "/v1/subscriptions/sub_1/changes",
    ),
    Case(
        "subscriptions.changes.schedule",
        lambda c: c.subscriptions.changes.schedule("sub_1", change_type="quantity_change", item_id="si_1", quantity=3),
        "POST",
        "/v1/subscriptions/sub_1/changes",
        body={"change_type": "quantity_change", "item_id": "si_1", "quantity": 3},
    ),
    Case(
        "subscriptions.changes.preview",
        lambda c: c.subscriptions.changes.preview("sub_1", change_type="replace_item", item_id="si_1", price_id="p_2"),
        "POST",
        "/v1/subscriptions/sub_1/changes/preview",
        body={"change_type": "replace_item", "item_id": "si_1", "price_id": "p_2"},
    ),
    Case(
        "subscriptions.changes.cancel",
        lambda c: c.subscriptions.changes.cancel("sub_1", "sc_1"),
        "POST",
        "/v1/subscriptions/sub_1/changes/sc_1/cancel",
        body={},
    ),
    Case(
        "invoices.create",
        lambda c: c.invoices.create(customer_id="cus_1", currency="TRY", account_id="acc_1"),
        "POST",
        "/v1/invoices",
        {"account_id": "acc_1"},
        {"customer_id": "cus_1", "currency": "TRY"},
    ),
    Case("invoices.list", lambda c: c.invoices.list(status="open"), "GET", "/v1/invoices", {"status": "open"}),
    Case("invoices.retrieve", lambda c: c.invoices.retrieve("in_1"), "GET", "/v1/invoices/in_1"),
    Case(
        "invoices.update",
        lambda c: c.invoices.update("in_1", invoice={"description": "March"}),
        "PATCH",
        "/v1/invoices/in_1",
        body={"invoice": {"description": "March"}},
    ),
    Case("invoices.delete", lambda c: c.invoices.delete("in_1"), "DELETE", "/v1/invoices/in_1"),
    Case("invoices.finalize", lambda c: c.invoices.finalize("in_1"), "POST", "/v1/invoices/in_1/finalize"),
    Case("invoices.mark_paid", lambda c: c.invoices.mark_paid("in_1"), "POST", "/v1/invoices/in_1/mark-paid"),
    Case(
        "invoices.mark_uncollectible",
        lambda c: c.invoices.mark_uncollectible("in_1"),
        "POST",
        "/v1/invoices/in_1/mark-uncollectible",
    ),
    Case("invoices.void", lambda c: c.invoices.void("in_1"), "POST", "/v1/invoices/in_1/void"),
    Case(
        "invoices.lines.add",
        lambda c: c.invoices.lines.add("in_1", type="custom", description="Setup", amount=5000, currency="TRY"),
        "POST",
        "/v1/invoices/in_1/lines",
        body={"type": "custom", "description": "Setup", "amount": 5000, "currency": "TRY"},
    ),
    Case(
        "invoices.lines.update",
        lambda c: c.invoices.lines.update("in_1", "il_1", line={"amount": 4000}),
        "PATCH",
        "/v1/invoices/in_1/lines/il_1",
        body={"line": {"amount": 4000}},
    ),
    Case(
        "invoices.lines.remove",
        lambda c: c.invoices.lines.remove("in_1", "il_1"),
        "DELETE",
        "/v1/invoices/in_1/lines/il_1",
    ),
    Case("billing_settings.retrieve", lambda c: c.billing_settings.retrieve(), "GET", "/v1/billing/settings"),
    Case(
        "billing_settings.update",
        lambda c: c.billing_settings.update(account_id="acc_1", dunning={"retry_schedule_days": [1, 3]}),
        "PATCH",
        "/v1/billing/settings",
        {"account_id": "acc_1"},
        {"dunning": {"retry_schedule_days": [1, 3]}},
    ),
    Case(
        "features.create",
        lambda c: c.features.create(lookup_key="seats", name="Seats", type="capacity"),
        "POST",
        "/v1/features",
        body={"lookup_key": "seats", "name": "Seats", "type": "capacity"},
    ),
    Case("features.list", lambda c: c.features.list(status="active"), "GET", "/v1/features", {"status": "active"}),
    Case("features.retrieve", lambda c: c.features.retrieve("ft_1"), "GET", "/v1/features/ft_1"),
    Case(
        "features.update",
        lambda c: c.features.update("ft_1", name="Users"),
        "PATCH",
        "/v1/features/ft_1",
        body={"name": "Users"},
    ),
    Case("features.archive", lambda c: c.features.archive("ft_1"), "POST", "/v1/features/ft_1/archive"),
    Case(
        "entitlements.check",
        lambda c: c.entitlements.check(lookup_key="seats", customer_id="cus_1"),
        "POST",
        "/v1/entitlements/check",
        body={"lookup_key": "seats", "customer_id": "cus_1"},
    ),
    Case(
        "meters.create",
        lambda c: c.meters.create(event_name="api.call", display_name="API calls", aggregation="count"),
        "POST",
        "/v1/billing/meters",
        body={"event_name": "api.call", "display_name": "API calls", "aggregation": "count"},
    ),
    Case("meters.list", lambda c: c.meters.list(status="active"), "GET", "/v1/billing/meters", {"status": "active"}),
    Case("meters.retrieve", lambda c: c.meters.retrieve("mtr_1"), "GET", "/v1/billing/meters/mtr_1"),
    Case(
        "meters.update",
        lambda c: c.meters.update("mtr_1", display_name="Calls"),
        "PATCH",
        "/v1/billing/meters/mtr_1",
        body={"display_name": "Calls"},
    ),
    Case("meters.deactivate", lambda c: c.meters.deactivate("mtr_1"), "POST", "/v1/billing/meters/mtr_1/deactivate"),
    Case("meters.reactivate", lambda c: c.meters.reactivate("mtr_1"), "POST", "/v1/billing/meters/mtr_1/reactivate"),
    Case(
        "meters.event_summaries",
        lambda c: c.meters.event_summaries(
            "mtr_1", customer_id="cus_1", start_time="2026-01-01T00:00:00Z", end_time="2026-02-01T00:00:00Z"
        ),
        "GET",
        "/v1/billing/meters/mtr_1/event-summaries",
        {"customer_id": "cus_1", "start_time": "2026-01-01T00:00:00Z", "end_time": "2026-02-01T00:00:00Z"},
    ),
    Case(
        "meter_events.ingest (single)",
        lambda c: c.meter_events.ingest(
            {"event_name": "api.call", "payload": {"customer": "cus_1"}, "timestamp": "2026-01-01T00:00:00Z"}
        ),
        "POST",
        "/v1/billing/meter-events",
        body={"event_name": "api.call", "payload": {"customer": "cus_1"}, "timestamp": "2026-01-01T00:00:00Z"},
    ),
    Case(
        "meter_events.ingest (batch)",
        lambda c: c.meter_events.ingest(
            {"events": [{"event_name": "api.call", "payload": {}, "timestamp": "2026-01-01T00:00:00Z"}]},
            account_id="acc_1",
        ),
        "POST",
        "/v1/billing/meter-events",
        {"account_id": "acc_1"},
        {"events": [{"event_name": "api.call", "payload": {}, "timestamp": "2026-01-01T00:00:00Z"}]},
    ),
    # account, webhooks, reports, search
    Case("account.retrieve", lambda c: c.account.retrieve("acc_1"), "GET", "/v1/accounts/acc_1"),
    Case(
        "account.update",
        lambda c: c.account.update("acc_1", name="Shop"),
        "PUT",
        "/v1/accounts/acc_1",
        body={"name": "Shop"},
    ),
    Case(
        "account.settings.retrieve",
        lambda c: c.account.settings.retrieve("acc_1"),
        "GET",
        "/v1/accounts/acc_1/settings",
    ),
    Case(
        "account.settings.update",
        lambda c: c.account.settings.update("acc_1", changes={"payments.max_amount": 5}),
        "PATCH",
        "/v1/accounts/acc_1/settings",
        body={"changes": {"payments.max_amount": 5}},
    ),
    Case(
        "account.settings.audit",
        lambda c: c.account.settings.audit("acc_1", limit=5),
        "GET",
        "/v1/accounts/acc_1/settings/audit",
        {"limit": "5"},
    ),
    Case(
        "account.activity.list",
        lambda c: c.account.activity.list("acc_1", actor_type=["USER", "API_KEY"], from_="2026-01-01T00:00:00Z"),
        "GET",
        "/v1/accounts/acc_1/activity",
        {"actor_type": ["USER", "API_KEY"], "from": "2026-01-01T00:00:00Z"},
    ),
    Case(
        "account.activity.retrieve",
        lambda c: c.account.activity.retrieve("acc_1", "42"),
        "GET",
        "/v1/accounts/acc_1/activity/42",
    ),
    Case(
        "account.requirements.list",
        lambda c: c.account.requirements.list("acc_1"),
        "GET",
        "/v1/accounts/acc_1/requirements",
    ),
    Case(
        "account.requirements.retrieve",
        lambda c: c.account.requirements.retrieve("acc_1", "req_1"),
        "GET",
        "/v1/accounts/acc_1/requirements/req_1",
    ),
    Case(
        "account.requirements.submit",
        lambda c: c.account.requirements.submit("acc_1", "req_1"),
        "POST",
        "/v1/accounts/acc_1/requirements/req_1/submit",
    ),
    Case("webhooks.list", lambda c: c.webhooks.list(), "GET", "/v1/webhooks"),
    Case("webhooks.retrieve", lambda c: c.webhooks.retrieve("wh_1"), "GET", "/v1/webhooks/wh_1"),
    Case("webhooks.delete", lambda c: c.webhooks.delete("wh_1"), "DELETE", "/v1/webhooks/wh_1"),
    Case("webhooks.secret", lambda c: c.webhooks.secret("wh_1"), "GET", "/v1/webhooks/wh_1/secret"),
    Case(
        "webhooks.deliveries.retrieve",
        lambda c: c.webhooks.deliveries.retrieve("wd_1"),
        "GET",
        "/v1/webhooks/deliveries/wd_1",
    ),
    Case(
        "reports.payments_summary",
        lambda c: c.reports.payments_summary(from_="2026-01-01", to="2026-01-31"),
        "GET",
        "/v1/reports/payments-summary",
        {"from": "2026-01-01", "to": "2026-01-31"},
    ),
    Case(
        "reports.export",
        lambda c: c.reports.export(type="refunds", account_id="acc_1", from_="2026-01-01"),
        "POST",
        "/v1/reports/export",
        {"account_id": "acc_1"},
        {"type": "refunds", "from": "2026-01-01"},
    ),
    Case(
        "search.query",
        lambda c: c.search.query("ada lovelace", account_id="acc_1", category="customer"),
        "GET",
        "/v1/search/ada%20lovelace",
        {"account_id": "acc_1", "category": "customer"},
    ),
    # wallets
    Case(
        "payments.refund partial",
        lambda c: c.payments.refund("pay_1", amount=500, refund_to="wallet", wallet_id="wal_1"),
        "POST",
        "/v1/payments/pay_1/refund",
        {},
        {"amount": 500, "refund_to": "wallet", "wallet_id": "wal_1"},
    ),
    Case(
        "payments.apply_wallet",
        lambda c: c.payments.apply_wallet("pay_1", wallet_id="wal_1", amount=2000),
        "POST",
        "/v1/payments/pay_1/wallet",
        {},
        {"wallet_id": "wal_1", "amount": 2000},
    ),
    Case(
        "payments.remove_wallet",
        lambda c: c.payments.remove_wallet("pay_1"),
        "DELETE",
        "/v1/payments/pay_1/wallet",
    ),
    Case(
        "invoices.pay",
        lambda c: c.invoices.pay("in_1", wallet_id="wal_1", account_id="acc_1"),
        "POST",
        "/v1/invoices/in_1/pay",
        {"account_id": "acc_1"},
        {"wallet_id": "wal_1"},
    ),
    Case(
        "wallets.create",
        lambda c: c.wallets.create(currency="TRY", customer_id="cus_1", account_id="acc_1"),
        "POST",
        "/v1/wallets",
        {"account_id": "acc_1"},
        {"currency": "TRY", "customer_id": "cus_1"},
    ),
    Case(
        "wallets.retrieve",
        lambda c: c.wallets.retrieve("wal_1"),
        "GET",
        "/v1/wallets/wal_1",
    ),
    Case(
        "wallets.list",
        lambda c: c.wallets.list(status="active", include_archived=True),
        "GET",
        "/v1/wallets",
        {"status": "active", "include_archived": "true"},
    ),
    Case(
        "customers.list (false filters)",
        lambda c: c.customers.list(guest="false", has_active_subscription="true", include_stats=False),
        "GET",
        "/v1/customers",
        {"guest": "false", "has_active_subscription": "true", "include_stats": "false"},
    ),
    Case(
        "wallets.update",
        lambda c: c.wallets.update("wal_1", customer_id=None),
        "PATCH",
        "/v1/wallets/wal_1",
        {},
        {"customer_id": None},
    ),
    Case(
        "wallets.freeze",
        lambda c: c.wallets.freeze("wal_1"),
        "POST",
        "/v1/wallets/wal_1/freeze",
        body={},
    ),
    Case(
        "wallets.unfreeze",
        lambda c: c.wallets.unfreeze("wal_1"),
        "POST",
        "/v1/wallets/wal_1/unfreeze",
        body={},
    ),
    Case(
        "wallets.archive",
        lambda c: c.wallets.archive("wal_1"),
        "POST",
        "/v1/wallets/wal_1/archive",
        body={},
    ),
    Case(
        "wallets.credit",
        lambda c: c.wallets.credit("wal_1", amount=5000, idempotency_key="k1", grant={"kind": "promotion"}),
        "POST",
        "/v1/wallets/wal_1/credit",
        {},
        {"amount": 5000, "idempotency_key": "k1", "grant": {"kind": "promotion"}},
    ),
    Case(
        "wallets.debit",
        lambda c: c.wallets.debit("wal_1", amount=700, idempotency_key="k2"),
        "POST",
        "/v1/wallets/wal_1/debit",
        {},
        {"amount": 700, "idempotency_key": "k2"},
    ),
    Case(
        "wallets.redeem",
        lambda c: c.wallets.redeem("wal_1", code="ABCD-1234"),
        "POST",
        "/v1/wallets/wal_1/redeem",
        {},
        {"code": "ABCD-1234"},
    ),
    Case(
        "wallets.transfer_credits",
        lambda c: c.wallets.transfer_credits("wal_1", amount=300, idempotency_key="k3"),
        "POST",
        "/v1/wallets/wal_1/transfer-credits",
        {},
        {"amount": 300, "idempotency_key": "k3"},
    ),
    Case(
        "wallets.statement",
        lambda c: c.wallets.statement("wal_1", from_="2026-01-01T00:00:00Z", to="2026-02-01T00:00:00Z"),
        "GET",
        "/v1/wallets/wal_1/statement",
        {"from": "2026-01-01T00:00:00Z", "to": "2026-02-01T00:00:00Z"},
    ),
    Case(
        "wallets.transactions.list",
        lambda c: c.wallets.transactions.list("wal_1", limit=5, from_="2026-01-01T00:00:00Z"),
        "GET",
        "/v1/wallets/wal_1/transactions",
        {"limit": "5", "from": "2026-01-01T00:00:00Z"},
    ),
    Case(
        "wallets.transactions.reverse",
        lambda c: c.wallets.transactions.reverse("wal_1", "wtx_1", idempotency_key="k4"),
        "POST",
        "/v1/wallets/wal_1/transactions/wtx_1/reverse",
        {},
        {"idempotency_key": "k4"},
    ),
    Case(
        "wallets.grants.list",
        lambda c: c.wallets.grants.list("wal_1"),
        "GET",
        "/v1/wallets/wal_1/grants",
    ),
    Case(
        "wallets.holds.create",
        lambda c: c.wallets.holds.create("wal_1", amount=100, idempotency_key="k5"),
        "POST",
        "/v1/wallets/wal_1/holds",
        {},
        {"amount": 100, "idempotency_key": "k5"},
    ),
    Case(
        "wallets.holds.retrieve",
        lambda c: c.wallets.holds.retrieve("wal_1", "hold_1"),
        "GET",
        "/v1/wallets/wal_1/holds/hold_1",
    ),
    Case(
        "wallets.holds.list",
        lambda c: c.wallets.holds.list("wal_1", status="open"),
        "GET",
        "/v1/wallets/wal_1/holds",
        {"status": "open"},
    ),
    Case(
        "wallets.holds.capture",
        lambda c: c.wallets.holds.capture("wal_1", "hold_1", amount=60),
        "POST",
        "/v1/wallets/wal_1/holds/hold_1/capture",
        {},
        {"amount": 60},
    ),
    Case(
        "wallets.holds.release",
        lambda c: c.wallets.holds.release("wal_1", "hold_1"),
        "POST",
        "/v1/wallets/wal_1/holds/hold_1/release",
        body={},
    ),
    Case(
        "wallets.auto_top_up.retrieve",
        lambda c: c.wallets.auto_top_up.retrieve("wal_1"),
        "GET",
        "/v1/wallets/wal_1/auto-top-up",
    ),
    Case(
        "wallets.auto_top_up.update",
        lambda c: c.wallets.auto_top_up.update("wal_1", payment_method_id="pm_1", threshold=1000, amount=5000),
        "PUT",
        "/v1/wallets/wal_1/auto-top-up",
        {},
        {"payment_method_id": "pm_1", "threshold": 1000, "amount": 5000},
    ),
    Case(
        "wallets.auto_top_up.delete",
        lambda c: c.wallets.auto_top_up.delete("wal_1"),
        "DELETE",
        "/v1/wallets/wal_1/auto-top-up",
    ),
    Case(
        "wallet_gift_codes.create",
        lambda c: c.wallet_gift_codes.create(currency="TRY", amount=10000, account_id="acc_1"),
        "POST",
        "/v1/wallet-gift-codes",
        {"account_id": "acc_1"},
        {"currency": "TRY", "amount": 10000},
    ),
    Case(
        "wallet_gift_codes.list",
        lambda c: c.wallet_gift_codes.list(status="active"),
        "GET",
        "/v1/wallet-gift-codes",
        {"status": "active"},
    ),
    Case(
        "wallet_gift_codes.disable",
        lambda c: c.wallet_gift_codes.disable("gc_1"),
        "POST",
        "/v1/wallet-gift-codes/gc_1/disable",
        body={},
    ),
    # endpoints added with the generated SDK
    Case(
        "payments.prepare",
        lambda c: c.payments.prepare("pay_1", payment_method=CARD),
        "POST",
        "/v1/payments/pay_1/prepare",
        body={"payment_method": CARD},
    ),
    Case(
        "payments.continue_",
        lambda c: c.payments.continue_("pay_1", charge_id="ch_1"),
        "POST",
        "/v1/payments/pay_1/continue",
        body={"charge_id": "ch_1"},
    ),
    Case(
        "payments.preparations.retrieve",
        lambda c: c.payments.preparations.retrieve("pay_1", "prep_1"),
        "GET",
        "/v1/payments/pay_1/preparations/prep_1",
    ),
    Case(
        "routing_policy.validate",
        lambda c: c.routing_policy.validate(document={"routes": []}),
        "POST",
        "/v1/routing-policy/validate",
        body={"document": {"routes": []}},
    ),
    Case(
        "routing_policy.replay",
        lambda c: c.routing_policy.replay(days=7),
        "POST",
        "/v1/routing-policy/replay",
        body={"days": 7},
    ),
    Case(
        "routing_policy.draft.discard",
        lambda c: c.routing_policy.draft.discard(),
        "DELETE",
        "/v1/routing-policy/draft",
    ),
    Case(
        "routing_policy.draft.diff",
        lambda c: c.routing_policy.draft.diff(),
        "GET",
        "/v1/routing-policy/draft/diff",
    ),
    Case(
        "routing_policy.draft.publish",
        lambda c: c.routing_policy.draft.publish(document_hash="h1"),
        "POST",
        "/v1/routing-policy/draft/publish",
        body={"document_hash": "h1"},
    ),
    Case(
        "routing_policy.versions.diff",
        lambda c: c.routing_policy.versions.diff("rpv_1"),
        "GET",
        "/v1/routing-policy/versions/rpv_1/diff",
    ),
    Case(
        "routing_policy.versions.restore",
        lambda c: c.routing_policy.versions.restore("rpv_1"),
        "POST",
        "/v1/routing-policy/versions/rpv_1/restore",
    ),
    Case(
        "routing_policy.test_cases.list",
        lambda c: c.routing_policy.test_cases.list(),
        "GET",
        "/v1/routing-policy/test-cases",
    ),
    Case(
        "routing_policy.test_cases.create",
        lambda c: c.routing_policy.test_cases.create(name="n", sample={"currency": "TRY"}, expect={}),
        "POST",
        "/v1/routing-policy/test-cases",
        body={"name": "n", "sample": {"currency": "TRY"}, "expect": {}},
    ),
    Case(
        "routing_policy.test_cases.update",
        lambda c: c.routing_policy.test_cases.update("tc_1", name="n", sample={"currency": "TRY"}, expect={}),
        "PUT",
        "/v1/routing-policy/test-cases/tc_1",
        body={"name": "n", "sample": {"currency": "TRY"}, "expect": {}},
    ),
    Case(
        "routing_policy.test_cases.delete",
        lambda c: c.routing_policy.test_cases.delete("tc_1"),
        "DELETE",
        "/v1/routing-policy/test-cases/tc_1",
    ),
    Case(
        "routing_policy.test_cases.run",
        lambda c: c.routing_policy.test_cases.run(source="draft"),
        "POST",
        "/v1/routing-policy/test-cases/run",
        body={"source": "draft"},
    ),
    Case(
        "customers.pending_invoice_items.list",
        lambda c: c.customers.pending_invoice_items.list("cus_1"),
        "GET",
        "/v1/customers/cus_1/pending-invoice-items",
    ),
    Case(
        "customers.pending_invoice_items.add",
        lambda c: c.customers.pending_invoice_items.add(
            "cus_1", key="k", group_key="g", description="d", amount=100, currency="TRY"
        ),
        "POST",
        "/v1/customers/cus_1/pending-invoice-items",
        body={"key": "k", "group_key": "g", "description": "d", "amount": 100, "currency": "TRY"},
    ),
    Case(
        "customers.pending_invoice_items.invoice",
        lambda c: c.customers.pending_invoice_items.invoice("cus_1", currency="TRY"),
        "POST",
        "/v1/customers/cus_1/pending-invoice-items/invoice",
        body={"currency": "TRY"},
    ),
    Case(
        "customers.pending_invoice_items.void",
        lambda c: c.customers.pending_invoice_items.void("cus_1", "pii_1"),
        "POST",
        "/v1/customers/cus_1/pending-invoice-items/pii_1/void",
    ),
    Case(
        "products.prices.delete",
        lambda c: c.products.prices.delete("prod_1", "price_1"),
        "DELETE",
        "/v1/products/prod_1/prices/price_1",
    ),
    Case(
        "subscriptions.extend_trial",
        lambda c: c.subscriptions.extend_trial("sub_1", trial_end_at="2026-02-01T00:00:00Z"),
        "POST",
        "/v1/subscriptions/sub_1/extend-trial",
        body={"trial_end_at": "2026-02-01T00:00:00Z"},
    ),
    Case(
        "subscriptions.retry_payment",
        lambda c: c.subscriptions.retry_payment("sub_1"),
        "POST",
        "/v1/subscriptions/sub_1/retry-payment",
    ),
    Case(
        "subscriptions.send_reminder",
        lambda c: c.subscriptions.send_reminder("sub_1"),
        "POST",
        "/v1/subscriptions/sub_1/send-reminder",
    ),
    Case(
        "subscriptions.stats",
        lambda c: c.subscriptions.stats(),
        "GET",
        "/v1/subscriptions/stats",
    ),
    Case(
        "invoices.summary",
        lambda c: c.invoices.summary(),
        "GET",
        "/v1/invoices/summary",
    ),
    Case(
        "account.delete",
        lambda c: c.account.delete("acc_1"),
        "DELETE",
        "/v1/accounts/acc_1",
    ),
    Case(
        "account.branding.retrieve",
        lambda c: c.account.branding.retrieve(),
        "GET",
        "/v1/branding",
    ),
    Case(
        "account.checkout_configuration.retrieve",
        lambda c: c.account.checkout_configuration.retrieve(),
        "GET",
        "/v1/checkout-configuration",
    ),
    Case(
        "account.checkout_configuration.update",
        lambda c: c.account.checkout_configuration.update(texts={}),
        "PATCH",
        "/v1/checkout-configuration",
        body={"texts": {}},
    ),
    Case(
        "account.checkout_configuration.reset",
        lambda c: c.account.checkout_configuration.reset(),
        "POST",
        "/v1/checkout-configuration/reset",
    ),
    Case(
        "reports.today",
        lambda c: c.reports.today(time_zone="Europe/Istanbul"),
        "GET",
        "/v1/reports/today",
        {"time_zone": "Europe/Istanbul"},
    ),
    Case(
        "webhooks.deliveries.retry_failed",
        lambda c: c.webhooks.deliveries.retry_failed("wh_1"),
        "POST",
        "/v1/webhooks/wh_1/deliveries/retry-failed",
    ),
]


def _check(recorder: Recorder, case: Case) -> None:
    assert len(recorder.requests) == 1, "expected exactly one request"
    request = recorder.last
    assert request.method == case.method
    assert request.url.raw_path.split(b"?")[0].decode() == case.path
    sent = {name: request.url.params.get_list(name) for name in request.url.params}
    assert sent == {name: value if isinstance(value, list) else [value] for name, value in case.query.items()}
    if case.body is NO_BODY:
        assert request.content == b""
        assert "content-type" not in request.headers
    else:
        assert json.loads(request.content) == case.body


@pytest.mark.parametrize("case", CASES, ids=[case.id for case in CASES])
def test_sync_wire(client: HsrcpayClient, recorder: Recorder, case: Case) -> None:
    case.call(client)
    _check(recorder, case)


@pytest.mark.parametrize("case", CASES, ids=[case.id for case in CASES])
async def test_async_wire(async_client: AsyncHsrcpayClient, recorder: Recorder, case: Case) -> None:
    result = case.call(async_client)
    assert inspect.isawaitable(result)
    await result
    _check(recorder, case)


def _methods(resource: object) -> dict[str, list[str]]:
    """Public methods of a resource tree, keyed by dotted path."""
    found: dict[str, list[str]] = {}

    def walk(node: object, prefix: str) -> None:
        names = sorted(name for name in dir(node) if not name.startswith("_"))
        found[prefix] = [name for name in names if inspect.ismethod(getattr(node, name))]
        for name in names:
            child = getattr(node, name)
            if hasattr(child, "_http") and name != "with_raw_response":
                walk(child, f"{prefix}.{name}")

    walk(resource, "client")
    return found


def test_async_client_mirrors_sync_client(client: HsrcpayClient, async_client: AsyncHsrcpayClient) -> None:
    sync_tree = _methods(client)
    async_tree = _methods(async_client)
    for tree in (sync_tree, async_tree):
        tree["client"] = [name for name in tree["client"] if name not in {"close"}]
    assert sync_tree == async_tree


def test_every_public_method_has_a_wire_case(client: HsrcpayClient) -> None:
    covered = {case.id.split(" ")[0] for case in CASES}
    untested = {
        f"{path.removeprefix('client.')}.{name}"
        for path, names in _methods(client).items()
        if path != "client"
        for name in names
    } - covered
    # Covered in test_resources.py with dedicated assertions.
    untested -= {
        "checkout_sessions.list",
        "checkout_sessions.search",
        "checkout_sessions.update",
        "customers.addresses.create",
        "customers.addresses.mark_primary",
        "customers.addresses.update",
        "payment_links.list",
        "payment_links.open",
        "payment_links.retrieve",
        "webhooks.create",
        "webhooks.deliveries.list",
        "webhooks.update",
    }
    assert untested == set()
