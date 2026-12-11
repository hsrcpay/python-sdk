# Retries and idempotency

## What is retried

| Request | Retried on network errors and 429, 502, 503, 504 |
|---|---|
| `GET`, `PUT`, `DELETE` | yes |
| `payments.confirm` with `options={"idempotency_key": ...}` | yes |
| any other `POST` or `PATCH`, with or without a key | no, sent once |

The API honors `Idempotency-Key` on `payments.confirm` only. Retrying any other mutation could repeat it, so the SDK
never does.

## Backoff

- Attempts: `1 + max_retries` (default `max_retries=2`).
- Wait before retry `n` (from 0): `retry_delay * 2**n` plus up to `retry_delay` of jitter, capped at 8 seconds
  (default `retry_delay=0.5`).
- A `Retry-After` header of up to 8 seconds replaces the computed wait. A longer one (planned maintenance) is not slept
  through: the error is raised with `retry_after` set, so you can schedule the retry yourself.

## Settings

```python
hsrcpay = HsrcpayClient(timeout=10, max_retries=3, retry_delay=0.25)

hsrcpay.payments.confirm(
    payment_id,
    payment_method={"id": "pm_123"},
    options={"idempotency_key": f"confirm-{order_id}", "timeout": 20},
)
hsrcpay.payments.retrieve(payment_id, options={"max_retries": 0})
```

Use a key that is stable for the business operation (for example the order id), not a random value per attempt, so a
retry from your own code is also deduplicated.
