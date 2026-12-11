# hsrcpay

[![PyPI](https://img.shields.io/pypi/v/hsrcpay)](https://pypi.org/project/hsrcpay/)
[![CI](https://github.com/hsrcpay/python-sdk/actions/workflows/ci.yaml/badge.svg)](https://github.com/hsrcpay/python-sdk/actions/workflows/ci.yaml)
[![License](https://img.shields.io/badge/license-HSRCPAY%20API%20Client-blue)](./LICENSE)

The official Python SDK for [HSRCPay](https://hsrcpay.com): payments, refunds, customers, hosted checkout, payment
links and webhooks, with typed requests and responses and both sync and asyncio clients.

## Install

```sh
pip install hsrcpay
# or
uv add hsrcpay
```

Requires Python 3.10+. The only dependencies are `httpx` and `typing_extensions`.

## Quick start

```python
from hsrcpay import HsrcpayClient

hsrcpay = HsrcpayClient()  # reads HSRCPAY_API_KEY, or pass api_key="sk_test_..."

payment = hsrcpay.payments.create(amount=2500, currency="TRY")

result = hsrcpay.payments.confirm(
    payment["id"],
    payment_method={"type": "card", "data": {"name": name, "pan": pan, "month": month, "year": year, "cvv": cvv}},
    options={"idempotency_key": "order-1042"},
)

hsrcpay.payments.refund(payment["id"], reason="CUSTOMER_REQUEST")
```

Amounts are integers in minor units (`2500` is 25.00). Keys starting with `sk_test_` use the sandbox. Responses are
plain dicts, typed with `TypedDict` for your editor and type checker.

### Async

```python
import asyncio
from hsrcpay import AsyncHsrcpayClient


async def main() -> None:
    async with AsyncHsrcpayClient() as hsrcpay:
        page = await hsrcpay.payments.list(limit=20, include_charges=True)
        for payment in page["data"]:
            print(payment["id"], payment["amount"])


asyncio.run(main())
```

## Resources

`HsrcpayClient` / `AsyncHsrcpayClient` (secret key, server-side):

| Resource | Methods |
|---|---|
| `payments` | `create`, `retrieve`, `list`, `confirm`, `capture`, `cancel`, `refund`, `accept`, `methods`, `timeline` |
| `refunds` | `retrieve`, `list` |
| `customers` (+ `addresses`) | `create`, `retrieve`, `list`, `update`, `delete`; `addresses.create`, `update`, `mark_primary`, `delete` |
| `checkout_sessions` | `create`, `retrieve`, `list`, `update`, `expire`, `search` |
| `payment_links` | `create`, `retrieve`, `list`, `update`, `archive`, `open`, `stats` |
| `webhooks` (+ `deliveries`) | `list`, `create`, `retrieve`, `update`, `delete`, `secret`; `deliveries.list`, `retrieve` |

`HsrcpayPublicClient` / `AsyncHsrcpayPublicClient` (publishable key, safe for client apps):

| Resource | Methods |
|---|---|
| `checkout_sessions` | `retrieve_by_token`, `update_amount`, `prepare` |
| `payments` | `retrieve`, `confirm`, `methods`, `timeline` |

More resources (products, prices, subscriptions, invoices, metering) follow the Node SDK and land in later releases.

## Errors

Every failure raises a subclass of `HsrcpayError`:

| Error | When |
|---|---|
| `HsrcpayValidationError` | The SDK refused the input before sending it. `issues` lists each problem. |
| `HsrcpayApiError` | The API answered with an error. Carries `status`, `code`, `error_code`, `details`, `request_id`, `retry_after`. |
| `HsrcpayConnectionError` | The request never got an answer (DNS, TLS, reset). |
| `HsrcpayTimeoutError` | An attempt took longer than `timeout`. |

`classify_error(error)` maps any of them to an `ErrorKind` (`invalid_request`, `authentication`, `rate_limited`,
`server`, `network`, ...) and says whether retrying can help. See [docs/errors.md](docs/errors.md).

A declined card is not an error: `payments.confirm` returns `confirmResult["ok"] == False`.

## Retries and idempotency

`GET`, `PUT` and `DELETE` are retried on network errors and on 429, 502, 503 and 504 with exponential backoff
(`max_retries=2`, `retry_delay=0.5` seconds, at most 8 seconds between attempts, `Retry-After` honored). `POST` and
`PATCH` are sent once, except `payments.confirm` with an `idempotency_key`, which is then safe to retry. See
[docs/retries-and-idempotency.md](docs/retries-and-idempotency.md).

```python
hsrcpay = HsrcpayClient(timeout=10, max_retries=3)
hsrcpay.payments.retrieve("pay_123", options={"timeout": 5, "max_retries": 0})
```

## Webhooks

```python
from hsrcpay import WEBHOOK_SIGNATURE_HEADER, WebhookSignatureError, construct_webhook_event


@app.post("/webhooks/hsrcpay")
async def hsrcpay_webhook(request: Request) -> Response:
    payload = await request.body()  # the raw bytes, before any JSON parsing
    try:
        event = construct_webhook_event(payload, request.headers.get(WEBHOOK_SIGNATURE_HEADER), WEBHOOK_SECRET)
    except WebhookSignatureError:
        return Response(status_code=400)
    if event["event"] == "payment.succeeded":
        ...
    return Response(status_code=200)
```

Deliveries are retried, so use `event["id"]` to skip an event you already handled. See [docs/webhooks.md](docs/webhooks.md).

## Custom HTTP client

Pass your own `httpx.Client` (or `httpx.AsyncClient`) for proxies, custom transports or connection limits. The SDK
does not close a client you pass in.

```python
import httpx
from hsrcpay import HsrcpayClient

hsrcpay = HsrcpayClient(http_client=httpx.Client(proxy="http://proxy.internal:8080"))
```

## Development

```sh
uv sync
uv run ruff check . && uv run ruff format --check .
uv run mypy
uv run pytest
```

Releases are automated, see [docs/releasing.md](docs/releasing.md).

## License

[HSRCPAY API Client License v1.0](./LICENSE)
