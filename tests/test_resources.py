from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

import httpx
import pytest

from hsrcpay import AsyncHsrcpayClient, HsrcpayClient, HsrcpayPublicClient, ValidationError
from tests.conftest import PUBLISHABLE_KEY, Recorder, ok


def test_create_payment_moves_account_id_to_query(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies.append(ok({"id": "pay_1"}))
    client.payments.create(amount=2500, currency="TRY", account_id="acc_1", metadata={"order": "1042"})
    assert recorder.last.method == "POST"
    assert recorder.last.url.path == "/v1/payments"
    assert dict(recorder.last.url.params) == {"account_id": "acc_1"}
    assert recorder.last_json() == {"amount": 2500, "currency": "TRY", "metadata": {"order": "1042"}}
    assert recorder.last.headers["content-type"] == "application/json"


@pytest.mark.parametrize("amount", [5, 10.5, True])
def test_create_payment_checks_amount(client: HsrcpayClient, recorder: Recorder, amount: object) -> None:
    with pytest.raises(ValidationError) as caught:
        client.payments.create(amount=amount, currency="TRY")  # type: ignore[arg-type]
    assert "amount" in caught.value.issues[0]
    assert recorder.requests == []


def test_text_amounts_are_refused(client: HsrcpayClient, recorder: Recorder) -> None:
    amount: Any = "100"
    line: Any = {"type": "custom", "description": "d", "amount": amount, "currency": "TRY"}
    calls: list[Callable[[], object]] = [
        lambda: client.customers.credits.issue("cus_1", currency="TRY", amount=amount, reason="MANUAL"),
        lambda: client.customers.credits.adjust("cus_1", currency="TRY", amount=amount),
        lambda: client.customers.credits.apply("cus_1", invoice_id="in_1", max_amount=amount),
        lambda: client.customers.pending_invoice_items.add(
            "cus_1", key="k", group_key="g", description="d", amount=amount, currency="TRY"
        ),
        lambda: client.invoices.create(customer_id="cus_1", currency="TRY", lines=[line]),
    ]
    for call in calls:
        with pytest.raises(ValidationError) as caught:
            call()
        assert "amount" in caught.value.issues[0]
    assert recorder.requests == []


def test_list_returns_page(client: HsrcpayClient, recorder: Recorder) -> None:
    body = {"data": [{"id": "pay_1"}], "total": 1, "page": 1, "limit": 20, "pages": 1}
    recorder.replies.append(httpx.Response(200, json=body))
    page = client.payments.list(page=1)
    assert page.data == body["data"]
    assert (page.total, page.page, page.limit, page.pages) == (1, 1, 20, 1)
    assert not page.has_next_page()


def test_iterating_a_page_walks_every_page(client: HsrcpayClient, recorder: Recorder) -> None:
    for number in (1, 2):
        body = {"data": [{"id": f"pay_{number}"}], "total": 2, "page": number, "limit": 1, "pages": 2}
        recorder.replies.append(httpx.Response(200, json=body))
    assert [payment["id"] for payment in client.payments.list(limit=1)] == ["pay_1", "pay_2"]
    assert dict(recorder.last.url.params) == {"limit": "1", "page": "2"}


def test_refund_sends_body(client: HsrcpayClient, recorder: Recorder) -> None:
    client.payments.refund("pay_1", reason="CUSTOMER_REQUEST")
    assert recorder.last.url.path == "/v1/payments/pay_1/refund"
    assert recorder.last_json() == {"reason": "CUSTOMER_REQUEST"}


def test_customer_addresses(client: HsrcpayClient, recorder: Recorder) -> None:
    client.customers.addresses.mark_primary("cus_1", "addr_1")
    assert recorder.last.method == "POST"
    assert recorder.last.url.path == "/v1/customers/cus_1/addresses/addr_1/mark-primary"
    assert recorder.last_json() == {}


def test_customer_update_uses_patch(client: HsrcpayClient, recorder: Recorder) -> None:
    client.customers.update("cus_1", email="ada@example.com")
    assert recorder.last.method == "PATCH"
    assert recorder.last_json() == {"email": "ada@example.com"}


def test_customer_update_sends_null_to_clear(client: HsrcpayClient, recorder: Recorder) -> None:
    client.customers.update("cus_1", name=None, phone=None, country=None)
    assert recorder.last_json() == {"name": None, "phone": None, "country": None}


@pytest.mark.parametrize("field", ["address", "city", "state", "zip"])
def test_customer_update_has_no_address_fields(client: HsrcpayClient, recorder: Recorder, field: str) -> None:
    fields: dict[str, Any] = {field: "x"}
    with pytest.raises(TypeError, match=field):
        client.customers.update("cus_1", **fields)
    assert recorder.requests == []


@pytest.mark.parametrize("bin_", ["4111111111111111", "4111 1111 1111 1111", "41111", "41111111\n"])
def test_card_lookup_refuses_more_than_the_bin(client: HsrcpayClient, recorder: Recorder, bin_: str) -> None:
    with pytest.raises(ValidationError) as caught:
        client.payments.lookup_card(bin=bin_, amount=2500, currency="TRY")
    assert "bin: must match" in caught.value.issues[0]
    for text in (str(caught.value), repr(caught.value), *caught.value.issues):
        assert bin_ not in text
    assert recorder.requests == []


def test_payment_link_amounts_are_digits(client: HsrcpayClient, recorder: Recorder) -> None:
    for amount in (2900, "29.00"):
        value: Any = amount
        with pytest.raises(ValidationError, match="fixed_amount"):
            client.payment_links.create(name="Pro", currency="TRY", amount_mode="FIXED", fixed_amount=value)
    assert recorder.requests == []
    client.payment_links.update("pl_1", customer_input_min="100", customer_input_max=None)
    assert recorder.last_json() == {"customer_input_min": "100", "customer_input_max": None}


def test_account_requirements(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies += [
        ok([{"id": "req_1", "can_submit": False}]),
        ok({"id": "req_1", "can_submit": True, "documents": [{"id": "doc_1", "size_bytes": 48213}]}),
        ok({"id": "req_1", "status": "pending_review"}),
    ]
    requirements = client.account.requirements
    assert [r["can_submit"] for r in requirements.list("acc_1")] == [False]
    assert requirements.retrieve("acc_1", "req_1")["documents"][0]["size_bytes"] == 48213
    assert requirements.submit("acc_1", "req_1")["status"] == "pending_review"
    assert recorder.last.headers["idempotency-key"].startswith("hsrc_")
    with pytest.raises(ValidationError):
        requirements.submit("acc_1", " ")
    assert len(recorder.requests) == 3


def test_checkout_session_search(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies.append(ok([]))
    assert client.checkout_sessions.search(q="order", account_id="acc_1") == []
    assert recorder.last.url.path == "/v1/checkout-sessions/search"
    assert dict(recorder.last.url.params) == {"q": "order", "account_id": "acc_1"}


def test_webhook_secret_and_deliveries(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies.append(ok({"secret": "whsec_1"}))
    assert client.webhooks.secret("wh_1")["secret"] == "whsec_1"
    client.webhooks.deliveries.list()
    assert recorder.last.method == "GET"


def test_public_client_prepares_checkout() -> None:

    seen: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"data": {"id": "pay_1"}})

    with HsrcpayPublicClient(
        PUBLISHABLE_KEY, base_url="https://api.test", http_client=httpx.Client(transport=httpx.MockTransport(handle))
    ) as public:
        public.payments.retrieve("pay_1")
        public.checkout_sessions.update_amount("tok_1", amount=4000)
        text: Any = "4000"
        with pytest.raises(ValidationError, match="amount"):
            public.checkout_sessions.update_amount("tok_1", amount=text)
    assert seen[0].headers["authorization"] == f"Bearer {PUBLISHABLE_KEY}"
    assert [json.loads(request.content) for request in seen[1:]] == [{"amount": 4000}]


async def test_async_resources(async_client: AsyncHsrcpayClient, recorder: Recorder) -> None:
    recorder.replies += [ok({"id": "cus_1"}), ok({"id": "pay_1"})]
    customer = await async_client.customers.create(name="Ada")
    payment = await async_client.payments.capture("pay_1")
    assert (customer["id"], payment["id"]) == ("cus_1", "pay_1")
    assert [r.method for r in recorder.requests] == ["POST", "POST"]
