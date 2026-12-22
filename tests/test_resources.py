from __future__ import annotations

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
    assert seen[0].headers["authorization"] == f"Bearer {PUBLISHABLE_KEY}"


async def test_async_resources(async_client: AsyncHsrcpayClient, recorder: Recorder) -> None:
    recorder.replies += [ok({"id": "cus_1"}), ok({"id": "pay_1"})]
    customer = await async_client.customers.create(name="Ada")
    payment = await async_client.payments.capture("pay_1")
    assert (customer["id"], payment["id"]) == ("cus_1", "pay_1")
    assert [r.method for r in recorder.requests] == ["POST", "POST"]
