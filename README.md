# hsrcpay

[![PyPI](https://img.shields.io/pypi/v/hsrcpay)](https://pypi.org/project/hsrcpay/)
[![CI](https://github.com/hsrcpay/python-sdk/actions/workflows/ci.yaml/badge.svg)](https://github.com/hsrcpay/python-sdk/actions/workflows/ci.yaml)
[![License](https://img.shields.io/badge/license-HSRCPAY%20API%20Client-blue)](./LICENSE)

The official Python SDK for [HSRCPay](https://hsrcpay.com): payments, disputes, routing, customers, catalog,
subscriptions, invoices, metering, entitlements, reports and webhooks, with typed requests and responses and both sync
and asyncio clients. It mirrors the Node SDK (`@hsrcpay/sdk`) endpoint for endpoint.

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
| `payments` | `create`, `retrieve`, `list`, `confirm`, `capture`, `cancel`, `refund`, `apply_wallet`, `remove_wallet`, `accept`, `methods`, `timeline` |
| `charges` | `list`, `retrieve` |
| `refunds` | `retrieve`, `list` |
| `disputes` | `list`, `retrieve`, `update`, `accept`, `create_test`, `close_test` |
| `transactions` | `list`, `retrieve` |
| `routing_plans` | `list`, `retrieve` |
| `routing_policy` (+ `versions`) | `retrieve`, `save`, `disable`, `simulate`; `versions.list` |
| `payment_methods` | `create`, `list`, `retrieve`, `delete`, `attach`, `detach` |
| `payment_providers` | `list`, `retrieve` |
| `payment_provider_configs` (+ `fee_rules`) | `list`, `create`, `retrieve`, `update`, `delete`, `routing`; `fee_rules.list`, `create`, `update`, `delete`, `options` |
| `customers` (+ `addresses`, `credits`, `entitlements`) | `create`, `retrieve`, `list`, `update`, `delete`; addresses, customer credits (`balance`, `transactions`, `issue`, `apply`, `adjust`), entitlements (`active`, `grants`, `credit_ledger`) |
| `wallets` (+ `transactions`, `grants`, `holds`, `auto_top_up`) | `create`, `retrieve`, `list`, `update`, `freeze`, `unfreeze`, `archive`, `credit`, `debit`, `redeem`, `transfer_credits`, `statement`; `transactions.list`, `reverse`; `grants.list`; `holds.create`, `retrieve`, `list`, `capture`, `release`; `auto_top_up.retrieve`, `update`, `delete` |
| `wallet_gift_codes` | `create`, `list`, `disable` |
| `products` (+ `prices`, `features`) | `create`, `retrieve`, `list`, `update`, `update_status`, `usage`, `delete`; product prices and features |
| `prices` | `list`, `retrieve` |
| `features` | `create`, `list`, `retrieve`, `update`, `archive` |
| `entitlements` | `check` |
| `checkout_sessions` | `create`, `retrieve`, `list`, `update`, `expire`, `search` |
| `payment_links` | `create`, `retrieve`, `list`, `update`, `archive`, `open`, `stats` |
| `subscriptions` (+ `changes`) | `create`, `list`, `retrieve`, `update`, `cancel`, `resume`; `changes.list`, `schedule`, `preview`, `cancel` |
| `invoices` (+ `lines`) | `create`, `list`, `retrieve`, `update`, `delete`, `finalize`, `pay`, `mark_paid`, `mark_uncollectible`, `void`; `lines.add`, `update`, `remove` |
| `billing_settings` | `retrieve`, `update` |
| `meters` / `meter_events` | `create`, `list`, `retrieve`, `update`, `deactivate`, `reactivate`, `event_summaries`; `meter_events.ingest` (one event or a batch of up to 500) |
| `account` (+ `settings`, `activity`) | `retrieve`, `update`; `settings.retrieve`, `update`, `audit`; `activity.list` |
| `reports` | `payments_summary`, `export` |
| `search` | `query` |
| `webhooks` (+ `deliveries`) | `list`, `create`, `retrieve`, `update`, `delete`, `secret`; `deliveries.list`, `retrieve` |

Wallets, top-ups, split payments and refunds to a wallet: [docs/wallets.md](docs/wallets.md).

Python naming notes: `from` is a keyword, so date ranges take `from_=` (sent as `from`). A payment provider config's
`options` field is `provider_options=` (sent as `options`), because `options=` is the per-request options argument on
every method.

`HsrcpayPublicClient` / `AsyncHsrcpayPublicClient` (publishable key, safe for client apps):

| Resource | Methods |
|---|---|
| `checkout_sessions` | `retrieve_by_token`, `update_amount`, `prepare`, `use_wallet` |
| `payments` | `retrieve`, `confirm`, `methods`, `timeline` |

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
