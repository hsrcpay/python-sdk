# Errors

Every exception the SDK raises is an `HsrcpayError`.

| Class | Raised when | Useful attributes |
|---|---|---|
| `HsrcpayValidationError` | The SDK refused the arguments before sending anything. | `issues` |
| `HsrcpayApiError` | The API answered with a non-2xx status. | `status`, `code`, `error_code`, `details`, `body`, `request_id`, `retry_after` |
| `HsrcpayConnectionError` | No usable answer: DNS, connection reset, TLS, or a 2xx body that is not JSON. | |
| `HsrcpayTimeoutError` | One attempt took longer than `timeout` (subclass of `HsrcpayConnectionError`). | `timeout` |
| `WebhookSignatureError` | `construct_webhook_event` could not verify or parse a delivery. | |

`error_code` is the machine-readable reason (`AMOUNT_TOO_LOW`, `ALREADY_CAPTURED`, ...). The API sends it either in
`error.details.code` or as a bare `{ "code": ..., "field": ... }` body; the SDK reads both.

## Classifying

```python
from hsrcpay import ErrorKind, HsrcpayError, classify_error

try:
    hsrcpay.payments.capture(payment_id)
except HsrcpayError as error:
    info = classify_error(error)
    if info.kind is ErrorKind.CONFLICT:
        ...  # already captured or cancelled
    elif info.retryable:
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

A declined card is not an exception: `payments.confirm` returns `confirmResult["ok"] == False` with the decline reason.

Always log `request_id` when you report a problem; it identifies the request on the HSRCPay side.
