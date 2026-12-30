# hsrcpay

[![PyPI](https://img.shields.io/pypi/v/hsrcpay)](https://pypi.org/project/hsrcpay/)
[![CI](https://github.com/hsrcpay/python-sdk/actions/workflows/ci.yaml/badge.svg)](https://github.com/hsrcpay/python-sdk/actions/workflows/ci.yaml)
[![License](https://img.shields.io/badge/license-HSRCPAY%20API%20Client-blue)](./LICENSE)

The official Python SDK for [HSRCPay](https://hsrcpay.com): payments, disputes, routing, customers, catalog,
subscriptions, invoices, metering, entitlements, reports and webhooks, with typed requests and responses and both sync
and asyncio clients. It is generated from the HSRCPay OpenAPI document with
[sdkgen](https://github.com/hsrcpay/sdk-generator), like the other server SDKs.

Coming from an earlier release candidate? See [UPGRADING.md](UPGRADING.md).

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
    request_options={"idempotency_key": "order-1042"},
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
        async for payment in page:  # walks every page
            print(payment["id"], payment["amount"])


asyncio.run(main())
```

## Resources

`HsrcpayClient` / `AsyncHsrcpayClient` (secret key, server-side):

| Resource | Methods |
|---|---|
| `payments` | `create`, `retrieve`, `list`, `confirm`, `prepare`, `continue_`, `capture`, `cancel`, `refund`, `accept`, `apply_wallet`, `remove_wallet`, `methods`, `timeline`, `lookup_card` |
| `payments.preparations` | `retrieve` |
| `charges` | `retrieve`, `list` |
| `refunds` | `retrieve`, `list` |
| `disputes` | `list`, `retrieve`, `update`, `accept`, `create_test`, `close_test` |
| `transactions` | `retrieve` |
| `routing_plans` | `list`, `retrieve` |
| `routing_policy` | `retrieve`, `disable`, `validate`, `simulate`, `replay` |
| `routing_policy.draft` | `save`, `discard`, `diff`, `publish` |
| `routing_policy.versions` | `list`, `retrieve`, `diff`, `restore` |
| `routing_policy.test_cases` | `list`, `create`, `update`, `delete`, `run` |
| `payment_methods` | `list`, `retrieve`, `create`, `delete`, `attach`, `detach` |
| `payment_providers` | `list`, `retrieve` |
| `payment_provider_configs` | `list`, `create`, `retrieve`, `update`, `delete`, `routing` |
| `payment_provider_configs.fee_rules` | `list`, `create`, `update`, `delete`, `options` |
| `customers` | `create`, `retrieve`, `list`, `update`, `delete` |
| `customers.addresses` | `create`, `update`, `mark_primary`, `delete` |
| `customers.pending_invoice_items` | `list`, `add`, `invoice`, `void` |
| `customers.credits` | `balance`, `transactions`, `issue`, `apply`, `adjust` |
| `customers.entitlements` | `active` |
| `customers.entitlements.grants` | `list`, `create`, `revoke` |
| `customers.entitlements.credit_ledger` | `list`, `adjust` |
| `wallets` | `create`, `retrieve`, `list`, `update`, `freeze`, `unfreeze`, `archive`, `credit`, `debit`, `redeem`, `transfer_credits`, `statement` |
| `wallets.transactions` | `list`, `reverse` |
| `wallets.grants` | `list` |
| `wallets.holds` | `create`, `retrieve`, `list`, `capture`, `release` |
| `wallets.auto_top_up` | `retrieve`, `update`, `delete` |
| `wallet_gift_codes` | `create`, `list`, `disable` |
| `products` | `create`, `retrieve`, `usage`, `list`, `update`, `update_status`, `delete` |
| `products.prices` | `list`, `create`, `retrieve`, `update`, `update_status`, `delete` |
| `products.features` | `list`, `set`, `remove` |
| `prices` | `list`, `retrieve` |
| `checkout_sessions` | `create`, `retrieve`, `list`, `update`, `expire`, `search` |
| `payment_links` | `create`, `retrieve`, `list`, `update`, `archive`, `open`, `stats` |
| `subscriptions` | `create`, `list`, `retrieve`, `update`, `cancel`, `resume`, `extend_trial`, `retry_payment`, `send_reminder`, `stats` |
| `subscriptions.changes` | `list`, `schedule`, `preview`, `cancel` |
| `invoices` | `create`, `list`, `retrieve`, `update`, `delete`, `finalize`, `mark_paid`, `mark_uncollectible`, `void`, `pay`, `summary` |
| `invoices.lines` | `add`, `update`, `remove` |
| `billing_settings` | `retrieve`, `update` |
| `features` | `create`, `list`, `retrieve`, `update`, `archive` |
| `entitlements` | `check` |
| `meters` | `create`, `list`, `retrieve`, `update`, `deactivate`, `reactivate`, `event_summaries` |
| `meter_events` | `ingest` |
| `account` | `retrieve`, `update`, `delete` |
| `account.settings` | `retrieve`, `update`, `audit` |
| `account.activity` | `list`, `retrieve` |
| `account.requirements` | `list`, `retrieve`, `submit` |
| `account.branding` | `retrieve` |
| `account.checkout_configuration` | `retrieve`, `update`, `reset` |
| `webhooks` | `list`, `create`, `retrieve`, `update`, `delete`, `secret` |
| `webhooks.deliveries` | `list`, `retrieve`, `retry_failed` |
| `reports` | `payments_summary`, `export`, `today` |
| `search` | `query` |

Wallets, top-ups, split payments and refunds to a wallet: [docs/wallets.md](docs/wallets.md).

Python naming notes: `from` and `continue` are keywords, so date ranges take `from_=` and the method is
`payments.continue_`. Per-request settings go in `request_options=` on every method. `resource.with_raw_response` has the
same methods and returns the status, headers and request id next to the data.

`HsrcpayPublicClient` / `AsyncHsrcpayPublicClient` (publishable key, safe for client apps):

| Resource | Methods |
|---|---|
| `checkout_sessions` | `retrieve_by_token`, `update_amount`, `prepare`, `use_wallet` |
| `payments` | `retrieve`, `prepare`, `confirm`, `continue_`, `methods`, `timeline` |

## Errors

Every failure raises a subclass of `HsrcpayError`:

| Error | When |
|---|---|
| `ValidationError` | The SDK refused the input before sending it. `issues` lists each problem. |
| `APIError` | The API answered with an error. Subclasses per status: `NotFoundError`, `RateLimitError`, ... Carries `status`, `error_code`, `details`, `request_id`, `retry_after`. |
| `APIConnectionError` | The request never got an answer (DNS, TLS, reset). |
| `APITimeoutError` | An attempt took longer than `timeout`. |
| `OutcomeUnknownError` | An earlier attempt with the same idempotency key is still running. Repeat the call with `idempotency_key`. |

`classify_error(error)` returns a pair: the `ErrorKind` (`invalid_request`, `authentication`, `rate_limited`, `server`,
`network`, ...) and whether retrying can help. See [docs/errors.md](docs/errors.md).

A declined card is not an error: `payments.confirm` returns `confirmResult["ok"] == False`.

## Retries and idempotency

`GET`, `PUT` and `DELETE` are retried on network errors and on 429, 502, 503 and 504 with exponential backoff
(`max_retries=2`, `retry_delay=0.5` seconds, at most 8 seconds between attempts, `Retry-After` honored). `POST` calls get
an `Idempotency-Key` (yours, or a random one) and are retried with the same key. `PATCH` is sent once. See
[docs/retries-and-idempotency.md](docs/retries-and-idempotency.md).

```python
hsrcpay = HsrcpayClient(timeout=10, max_retries=3)
hsrcpay.payments.retrieve("pay_123", request_options={"timeout": 5, "max_retries": 0})
```

## Webhooks

```python
from hsrcpay import WebhookSignatureError, webhooks


@app.post("/webhooks/hsrcpay")
async def hsrcpay_webhook(request: Request) -> Response:
    payload = await request.body()  # the raw bytes, before any JSON parsing
    try:
        event = webhooks.construct_event(payload, request.headers, WEBHOOK_SECRET)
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
