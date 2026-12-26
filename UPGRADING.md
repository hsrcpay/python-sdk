# Upgrading from 1.0.0-rc.2

| 1.0.0-rc.2 | Now |
|---|---|
| `amount="500"` on `checkout_sessions.update_amount`, customer credits (`max_amount` on `apply`), pending invoice items and invoice lines (also `unit_amount`) | `amount=500`, an integer in minor units |
| `fixed_amount=2900`, `customer_input_min`, `customer_input_max`, `customer_input_preset` on payment links | `fixed_amount="2900"`, a string of digits |
| `include_stats="true"`, `include_archived="true"` | `include_stats=True`, `include_archived=True` |
| Any text for `guest` and `has_active_subscription` in `customers.list` | `"true"` or `"false"` (type `BooleanText`) |
| Type `RetrievePaymentProviderParamsSandboxMode` | `BooleanText` |
| `account.update(...)` returns `Account` | returns `AccountUpdateResult`, without the requirement fields |
| `address`, `city`, `state`, `zip` on `customers.update` (the API ignored them) | `customers.addresses.create` and `customers.addresses.update` |
| Any value for `billing_cycle_anchor` on subscriptions, `period_start` and `period_end` on invoice lines | ISO 8601 text with `Z` or a UTC offset, or `None` |
| Type `CreatePaymentParamsPreferencesCard` in `payments.confirm` preferences | `ConfirmPaymentParamsPreferencesCard`: `authentication` is required in it |
| A `False` query flag is left out | It is sent as `false`; leave the argument out to send nothing |

`None` clears `name`, `phone` and `country` on `customers.update`, and `customer_input_min` or `customer_input_max` on
`payment_links.update`. `account.retrieve` also returns `requirements_status`, `requirements` and `partner_suspension`. New methods:
`payments.lookup_card` and `account.requirements.list`, `retrieve` and `submit`.

# Upgrading from 1.0.0-rc.1

The SDK is now generated from the HSRCPay OpenAPI document with sdkgen. It covers the current API, including customer
wallets, and changes the Python surface.

| 1.0.0-rc.1 | Now |
|---|---|
| `options={"idempotency_key": ...}` | `request_options={"idempotency_key": ...}` |
| `HsrcpayApiError`, `HsrcpayConnectionError`, `HsrcpayTimeoutError`, `HsrcpayValidationError` | `APIError` (with a subclass per status), `APIConnectionError`, `APITimeoutError`, `ValidationError` |
| A wrong key or client setting raises `TypeError` or `ValueError` | `ValidationError` (a `ValueError`) |
| `error.code` | `error.status`, `error.error_code` |
| `classify_error(e).kind`, `.retryable` | `kind, retryable = classify_error(e)` |
| `is_retryable_error(e)` | `is_retryable(e)` |
| `page["data"]`, `page["total"]` | `page.data`, `page.total`; iterating a page walks every page |
| `construct_webhook_event(...)`, `verify_webhook_signature(...)` returns a bool | `webhooks.construct_event(...)`, `webhooks.verify_signature(...)` raises `WebhookSignatureError` |
| `sign_webhook_payload`, `WEBHOOK_SIGNATURE_HEADER` | removed; pass the request headers to `construct_event` |
| `subscriptions.update(id, days_until_due=7)` | `subscriptions.update(id, subscription={"days_until_due": 7})` |
| `subscriptions.cancel(id, cancel_at_period_end=True)` | `subscriptions.cancel(id, cancel={"cancel_at_period_end": True})` |
| `invoices.update(id, description=...)`, `invoices.lines.update(...)` | wrapped in `invoice=` and `line=` |
| `products.update_status(id, "archived")` (also prices) | `products.update_status(id, status="archived")` |
| `products.prices.create(id, currency=..., amount=...)` | `products.prices.create(id, currencies=[{"currency": ..., "amount": ...}])` |
| `payment_methods.create(kind=...)`, `meter_events.ingest(event=...)`, `ingest(events=[...])` | the body is the first argument: `create({"kind": ...})`, `ingest({...})`, `ingest({"events": [...]})` |
| `payment_provider_configs.create(provider_options=...)` | `options=...` |
| `sandbox_mode=True` | `sandbox_mode="true"` |
| `routing_policy.save(...)` | `routing_policy.draft.save(document=...)`, then `routing_policy.draft.publish(...)` |
| `POST` calls are sent once | they get a random `Idempotency-Key` and are retried; pass `max_retries: 0` to turn that off |
| `hsrcpay.__version__` | `hsrcpay.VERSION` |
