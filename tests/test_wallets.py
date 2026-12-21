"""Input the SDK refuses before sending, and the public wallet call of the hosted checkout."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

import httpx
import pytest

from hsrcpay import HsrcpayClient, HsrcpayPublicClient, HsrcpayValidationError
from tests.conftest import Recorder


@pytest.mark.parametrize("amount", [0, -1, True, 1.5])
def test_amounts_must_be_positive_integers(client: HsrcpayClient, recorder: Recorder, amount: int) -> None:
    calls: list[Callable[[], object]] = [
        lambda: client.wallets.credit("wal_1", amount=amount, idempotency_key="k"),
        lambda: client.wallets.debit("wal_1", amount=amount, idempotency_key="k"),
        lambda: client.wallets.transactions.reverse("wal_1", "wtx_1", amount=amount, idempotency_key="k"),
        lambda: client.wallets.holds.create("wal_1", amount=amount, idempotency_key="k"),
        lambda: client.wallets.holds.capture("wal_1", "hold_1", amount=amount),
        lambda: client.wallets.auto_top_up.update("wal_1", payment_method_id="pm_1", threshold=amount, amount=1),
        lambda: client.wallet_gift_codes.create(currency="TRY", amount=amount),
        lambda: client.payments.apply_wallet("pay_1", wallet_id="wal_1", amount=amount),
        lambda: client.payments.refund("pay_1", amount=amount),
    ]
    for call in calls:
        with pytest.raises(HsrcpayValidationError):
            call()
    assert recorder.requests == []


def test_movements_need_an_idempotency_key(client: HsrcpayClient, recorder: Recorder) -> None:
    with pytest.raises(HsrcpayValidationError):
        client.wallets.credit("wal_1", amount=100)  # type: ignore[call-arg]
    assert recorder.requests == []


def test_checkout_session_wallet_rules(client: HsrcpayClient, recorder: Recorder) -> None:
    base: dict[str, Any] = {"currency": "TRY", "amount": 100, "url": "https://pay.example.com"}
    extras: list[dict[str, Any]] = [
        {"wallet_ids": []},
        {"wallet_ids": [f"wal_{n}" for n in range(6)]},
        {"wallet_ids": ["wal_1"], "top_up_wallet_id": "wal_2"},
    ]
    for extra in extras:
        with pytest.raises(HsrcpayValidationError):
            client.checkout_sessions.create(**{**base, **extra})
    assert recorder.requests == []


def test_public_client_uses_a_session_wallet() -> None:
    seen: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"data": {"id": "cs_1"}})

    with HsrcpayPublicClient("pk_test_1", http_client=httpx.Client(transport=httpx.MockTransport(handle))) as public:
        public.checkout_sessions.use_wallet("tok_1", wallet_id="wal_1", confirm=True)
        public.checkout_sessions.use_wallet("tok_1", wallet_id=None)
    assert [(r.method, r.url.path, json.loads(r.content)) for r in seen] == [
        ("POST", "/v1/checkout-sessions/token/tok_1/wallet", {"wallet_id": "wal_1", "confirm": True}),
        ("POST", "/v1/checkout-sessions/token/tok_1/wallet", {"wallet_id": None}),
    ]
