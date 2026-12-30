# Errors

Every exception the SDK raises is an `HsrcpayError`.

| Class | Raised when | Useful attributes |
|---|---|---|
| `ValidationError` | The SDK refused the arguments before sending anything. | `issues` |
| `APIError` | The API answered with a non-2xx status. | `status`, `error_code`, `details`, `body`, `request_id`, `retry_after` |
| `APIConnectionError` | No usable answer: DNS, connection reset, TLS, or a 2xx body that is not JSON. | `idempotency_key` |
| `APITimeoutError` | One attempt took longer than `timeout` (subclass of `APIConnectionError`). | `timeout`, `idempotency_key` |
| `OutcomeUnknownError` | An earlier attempt with the same key is still running after the last retry. Repeat the call with that key. | `idempotency_key`, `api_error` |
| `WebhookSignatureError` | `webhooks.verify_signature` or `webhooks.construct_event` refused a delivery. | |

`error_code` is the machine-readable reason (`AMOUNT_TOO_LOW`, `ALREADY_CAPTURED`, ...). The API sends it either in
`error.details.code` or as a bare `{ "code": ..., "field": ... }` body; the SDK reads both, and `body` holds the whole reply.

`APIError` has a subclass per status: `BadRequestError` (400), `AuthenticationError` (401), `PermissionDeniedError`
(403), `NotFoundError` (404), `ConflictError` (409), `UnprocessableEntityError` (422), `RateLimitError` (429) and
`InternalServerError` (5xx).

## Classifying

```python
from hsrcpay import ErrorKind, HsrcpayError, classify_error

try:
    hsrcpay.payments.capture(payment_id)
except HsrcpayError as error:
    kind, retryable = classify_error(error)
    if kind == ErrorKind.CONFLICT:
        ...  # already captured or cancelled
    elif retryable:
        ...  # try again later
    else:
        raise
```

| `ErrorKind` | Status or cause | Retryable |
|---|---|---|
| `validation` | rejected by the SDK | no |
| `invalid_request` | 400, 422, other 4xx | no |
| `authentication` | 401 | no |
| `permission` | 403 | no |
| `not_found` | 404 | no |
| `conflict` | 409 | no |
| `rate_limited` | 429 | yes |
| `server` | 5xx | 502, 503, 504 only |
| `network` | connection failure | yes |
| `timeout` | attempt timed out | yes |
| `outcome_unknown` | a request with the same idempotency key is still running | only with the same key |

A declined card is not an exception: `payments.confirm` returns `confirmResult["ok"] == False` with the decline reason.

Always log `request_id` when you report a problem; it identifies the request on the HSRCPay side.
