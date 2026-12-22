# Webhooks

## Managing endpoints

Needs a secret key.

| Method | Request |
|---|---|
| `webhooks.list(**params)` | `GET /v1/webhooks` |
| `webhooks.create(**params)` | `POST /v1/webhooks` (`account_id` in the query) |
| `webhooks.retrieve(id)` | `GET /v1/webhooks/:id` |
| `webhooks.update(id, **params)` | `PUT /v1/webhooks/:id` |
| `webhooks.delete(id)` | `DELETE /v1/webhooks/:id` |
| `webhooks.secret(id)` | `GET /v1/webhooks/:id/secret` |
| `webhooks.deliveries.list(**params)` | `GET /v1/webhooks/deliveries` |
| `webhooks.deliveries.retrieve(id)` | `GET /v1/webhooks/deliveries/:id` |
| `webhooks.deliveries.retry_failed(id)` | `POST /v1/webhooks/:id/deliveries/retry-failed` |

```python
hook = hsrcpay.webhooks.create(
    endpoint="https://merchant.example/hooks/hsrcpay",
    enabled_events=["payment.succeeded"],
)
secret = hsrcpay.webhooks.secret(hook["id"])["secret"]  # store server side, never log it
```

Endpoint replies show the secret masked (`whsec_***abc123`); only `secret(id)` returns the raw value. Setting `secret`
in `update` rotates it, and later deliveries are signed with the new one.

## Verifying deliveries

Each delivery carries `X-Hsrcpay-Signature: sha256=<hex>`, the HMAC-SHA256 of the raw request body keyed with the
endpoint secret. Verify it against the **raw bytes**: parsing and re-serializing JSON changes the bytes.

```python
from hsrcpay import WebhookSignatureError, webhooks


def handle(raw_body: bytes, headers: Mapping[str, str]) -> int:
    try:
        event = webhooks.construct_event(raw_body, headers, WEBHOOK_SECRET)
    except WebhookSignatureError:
        return 400
    if already_processed(event["id"]):
        return 200
    ...
    return 200
```

`webhooks.verify_signature(payload, signature, secret)` raises `WebhookSignatureError` when it does not verify; use it if
you parse the body yourself. The second argument is the header value or all request headers, and `secret` may be a list
while you rotate it. The comparison is constant time. The timestamped `Hsrcpay-Signature: t=...,v1=...` header is accepted
too and refused when it is older than 5 minutes.

## Event shape

```json
{
  "id": "evt_...",
  "event": "payment.succeeded",
  "metadata": { "accountId": "acc_...", "subjectId": "pay_...", "subjectType": "payment" },
  "createdAt": "2026-12-11T12:00:00.000Z",
  "sandboxMode": false,
  "data": { "object": { } }
}
```

Deliveries are retried until your endpoint answers 2xx, so the same `id` can arrive more than once. Answer quickly and do
slow work in the background.
