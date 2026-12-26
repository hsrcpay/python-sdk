from __future__ import annotations

import httpx
import pytest

from hsrcpay import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    ErrorKind,
    HsrcpayClient,
    ValidationError,
    classify_error,
    is_retryable,
)
from tests.conftest import Recorder, error, ok


def test_get_is_retried_on_503(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies += [error(503, {}), error(503, {}), ok({"id": "pay_1"})]
    assert client.payments.retrieve("pay_1")["id"] == "pay_1"
    assert len(recorder.requests) == 3
    assert recorder.sleeps == [0.5, 1.0]


def test_retry_budget_is_respected(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies += [error(502, {})] * 5
    with pytest.raises(APIError) as caught:
        client.payments.retrieve("pay_1")
    assert caught.value.status == 502
    assert len(recorder.requests) == 3


def test_per_call_max_retries(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies += [error(503, {})] * 3
    with pytest.raises(APIError):
        client.payments.retrieve("pay_1", request_options={"max_retries": 0})
    assert len(recorder.requests) == 1


def test_retry_after_is_honored(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies += [error(429, {}, **{"Retry-After": "3"}), ok({"id": "pay_1"})]
    client.payments.retrieve("pay_1")
    assert recorder.sleeps == [3.0]


def test_long_retry_after_is_reported(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies += [error(503, {"error": {"message": "Maintenance"}}, **{"Retry-After": "60"})]
    with pytest.raises(APIError) as caught:
        client.payments.retrieve("pay_1")
    assert caught.value.retry_after == 60
    assert recorder.sleeps == []


def test_post_is_retried_with_one_generated_key(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies += [error(503, {}), ok({"id": "pay_1"})]
    client.payments.capture("pay_1")
    keys = [request.headers["idempotency-key"] for request in recorder.requests]
    assert len(keys) == 2
    assert keys[0] == keys[1]
    assert keys[0].startswith("hsrc_")


def test_patch_is_sent_once(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies += [error(503, {}), ok({})]
    with pytest.raises(APIError):
        client.customers.update("cus_1", name="Ada")
    assert len(recorder.requests) == 1


def test_confirm_with_idempotency_key_is_retried(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies += [error(503, {}), ok({"payment": {"id": "pay_1"}, "confirmResult": {"ok": True}})]
    result = client.payments.confirm(
        "pay_1", payment_method={"id": "pm_1"}, request_options={"idempotency_key": "order-1"}
    )
    assert result["confirmResult"]["ok"] is True
    assert len(recorder.requests) == 2
    assert all(r.headers["idempotency-key"] == "order-1" for r in recorder.requests)


def test_network_error_is_retried_then_raised(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies += [httpx.ConnectError("boom")] * 3
    with pytest.raises(APIConnectionError) as caught:
        client.payments.retrieve("pay_1")
    assert classify_error(caught.value)[0] == ErrorKind.NETWORK
    assert len(recorder.requests) == 3


def test_timeout_error(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies += [httpx.ReadTimeout("slow")]
    with pytest.raises(APITimeoutError):
        client.payments.retrieve("pay_1", request_options={"max_retries": 0, "timeout": 1})


def test_error_envelope_is_parsed(client: HsrcpayClient, recorder: Recorder) -> None:
    body = {"error": {"code": 422, "message": "Invalid amount", "details": {"code": "AMOUNT_TOO_LOW"}}}
    recorder.replies.append(error(422, body, **{"X-Request-Id": "req_1"}))
    with pytest.raises(APIError) as caught:
        client.payments.create(amount=100, currency="TRY")
    err = caught.value
    assert (err.status, err.error_code, err.request_id) == (422, "AMOUNT_TOO_LOW", "req_1")
    assert str(err) == "422 Invalid amount (request req_1)"
    assert classify_error(err)[0] == ErrorKind.INVALID_REQUEST
    assert not is_retryable(err)


def test_bare_code_body_is_parsed(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies.append(error(409, {"code": "ALREADY_CAPTURED", "field": "status"}))
    with pytest.raises(APIError) as caught:
        client.payments.capture("pay_1")
    assert caught.value.error_code == "ALREADY_CAPTURED"
    assert caught.value.body == {"code": "ALREADY_CAPTURED", "field": "status"}
    assert classify_error(caught.value)[0] == ErrorKind.CONFLICT


def test_non_json_error_body(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies.append(httpx.Response(502, text="<html>Bad gateway</html>"))
    with pytest.raises(APIError) as caught:
        client.payments.retrieve("pay_1", request_options={"max_retries": 0})
    assert caught.value.status == 502
    assert is_retryable(caught.value)


def test_query_flags(client: HsrcpayClient, recorder: Recorder) -> None:
    client.payments.list(limit=10, include_charges=True, include_events=False)
    assert dict(recorder.last.url.params) == {"limit": "10", "include_charges": "true", "include_events": "false"}


def test_path_ids_are_encoded(client: HsrcpayClient, recorder: Recorder) -> None:
    client.payments.retrieve("pay/../1")
    assert recorder.last.url.raw_path == b"/v1/payments/pay%2F..%2F1"


def test_empty_id_is_refused(client: HsrcpayClient, recorder: Recorder) -> None:
    with pytest.raises(ValidationError):
        client.payments.retrieve(" ")
    assert recorder.requests == []
