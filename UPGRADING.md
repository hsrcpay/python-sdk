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
| `sandbox_mode=True`, `include_archived=True` | `"true"` |
| `routing_policy.save(...)` | `routing_policy.draft.save(document=...)`, then `routing_policy.draft.publish(...)` |
| `POST` calls are sent once | they get a random `Idempotency-Key` and are retried; pass `max_retries: 0` to turn that off |
| `hsrcpay.__version__` | `hsrcpay.VERSION` |
