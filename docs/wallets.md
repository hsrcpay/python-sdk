# Wallets

Needs a **secret key**. A wallet is a customer's prepaid balance in one currency. It can be spent only on your account's
payments, invoices and subscriptions.

| Method | Request |
|---|---|
| `wallets.create(...)` | `POST /v1/wallets` |
| `wallets.retrieve(id)` | `GET /v1/wallets/:id` |
| `wallets.list(...)` | `GET /v1/wallets` |
| `wallets.update(id, ...)` | `PATCH /v1/wallets/:id` |
| `wallets.freeze(id)`, `unfreeze(id)`, `archive(id)` | `POST /v1/wallets/:id/freeze`, `/unfreeze`, `/archive` |
| `wallets.credit(id, ...)`, `debit(id, ...)` | `POST /v1/wallets/:id/credit`, `/debit` |
| `wallets.redeem(id, code=...)` | `POST /v1/wallets/:id/redeem` |
| `wallets.transfer_credits(id, ...)` | `POST /v1/wallets/:id/transfer-credits` |
| `wallets.statement(id, ...)` | `GET /v1/wallets/:id/statement` |
| `wallets.transactions.list(id, ...)` | `GET /v1/wallets/:id/transactions` |
| `wallets.transactions.reverse(id, transaction_id, ...)` | `POST /v1/wallets/:id/transactions/:transaction_id/reverse` |
| `wallets.grants.list(id)` | `GET /v1/wallets/:id/grants` |
| `wallets.holds.create`, `retrieve`, `list`, `capture`, `release` | `/v1/wallets/:id/holds` |
| `wallets.auto_top_up.retrieve(id)`, `update(id, ...)`, `delete(id)` | `GET`, `PUT`, `DELETE /v1/wallets/:id/auto-top-up` |
| `wallet_gift_codes.create`, `list`, `disable` | `/v1/wallet-gift-codes` |

```python
wallet = hsrcpay.wallets.create(currency="TRY", customer_id="cus_1")

hsrcpay.wallets.credit(wallet["id"], amount=5000, idempotency_key="goodwill-42")
```

- Amounts you send are integers in minor units. Balances and ledger rows come back as integer strings.
- `credit`, `debit`, `transfer_credits`, `transactions.reverse` and `holds.create` need your own `idempotency_key`, unique
  per wallet. The same request with the same key returns the first result.
- `grant` on `credit` adds given balance (`promotion` or `billing_credit`): spent first, never paid out, gone after
  `expires_at`.
- `available` is `balance` minus `held`. `debit` and `holds.create` answer 409 `wallet_insufficient_balance` above it.

## Top up with a payment

```python
hsrcpay.checkout_sessions.create(
    currency="TRY",
    amount=10000,
    url="https://pay.example.com/checkout",
    top_up_wallet_id=wallet["id"],
)
```

`payments.create(amount=..., currency=..., top_up_wallet_id=...)` does the same without the hosted page. The wallet is credited
when the payment succeeds. `auto_top_up.update` charges a saved payment method when the balance falls below `threshold`.

## Pay with a wallet

```python
# The wallet pays 20.00 and the rest is charged to a payment method on confirm.
hsrcpay.payments.apply_wallet("pay_1", wallet_id=wallet["id"], amount=2000)

# The wallet pays everything now.
hsrcpay.payments.apply_wallet("pay_1", wallet_id=wallet["id"], confirm=True)
```

`payments.remove_wallet(id)` takes the wallet off again. For the hosted checkout, attach the signed-in customer's wallets
with `wallet_ids` on `checkout_sessions.create`; the browser then calls `checkout_sessions.use_wallet(token, wallet_id=...)`
with the publishable key. Whoever opens the session can spend the attached wallets, so attach only wallets of the customer
you signed in.

`subscriptions.create(wallet_id=...)` and `invoices.pay(id, wallet_id=...)` pay from the wallet first.

## Refund to a wallet

```python
hsrcpay.payments.refund("pay_1", amount=500, refund_to="wallet", wallet_id=wallet["id"])
```
