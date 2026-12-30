# Retries and idempotency

## What is retried

| Request | Retried on network errors and 429, 502, 503, 504 |
|---|---|
| `GET`, `PUT`, `DELETE` | yes |
| `POST` | yes, every attempt with the same `Idempotency-Key` |
| `PATCH`, `routing_policy.draft.save` | no, sent once |

A `POST` without your own key gets a random one (`hsrc_...`), so a repeated attempt of one call is recognized by the API.
Pass your own key to also cover a retry from your code.

A 409 with `idempotency_key_in_use` means that an earlier attempt with the same key is still running, so the SDK waits and
repeats the call with that key. If it is still running after the last retry, the call raises `OutcomeUnknownError`. That
error, `APITimeoutError` and `APIConnectionError` carry the key in `idempotency_key`. The API may have applied such a call.
Repeat it with that key; a new key can charge twice.

## Backoff

- Attempts: `1 + max_retries` (default `max_retries=2`).
- Wait before retry `n` (from 0): `retry_delay * 2**n` plus up to `retry_delay` of jitter, capped at 8 seconds
  (default `retry_delay=0.5`).
- A `Retry-After` header of up to 8 seconds replaces the computed wait. A longer one (planned maintenance) is not slept
  through: the error is raised with `retry_after` set, so you can schedule the retry yourself.

## Settings

Without a timeout of your own an attempt gets 30 seconds, and `payments.confirm`, `capture` and `refund` get 130.

```python
hsrcpay = HsrcpayClient(timeout=10, max_retries=3, retry_delay=0.25)

hsrcpay.payments.confirm(
    payment_id,
    payment_method={"id": "pm_123"},
    request_options={"idempotency_key": f"confirm-{order_id}", "timeout": 20},
)
hsrcpay.payments.retrieve(payment_id, request_options={"max_retries": 0})
```

Use a key that is stable for the business operation (for example the order id), not a random value per attempt, so a
retry from your own code is also deduplicated.
