from __future__ import annotations

import hashlib
import hmac
import json

import pytest

from hsrcpay import HsrcpayError, WebhookSignatureError, webhooks

SECRET = "whsec_test"
NOW = 1_780_000_000
EVENT = {
    "id": "evt_1",
    "event": "payment.succeeded",
    "metadata": {"accountId": "acc_1", "subjectId": "pay_1", "subjectType": "payment"},
    "createdAt": "2026-12-11T12:00:00.000Z",
    "sandboxMode": True,
    "data": {"object": {"id": "pay_1"}},
}
PAYLOAD = json.dumps(EVENT, separators=(",", ":"))


def _sign(payload: str, secret: str = SECRET) -> str:
    """The hex scheme: `X-Hsrcpay-Signature: sha256=<HMAC of the raw body>`."""
    return "sha256=" + hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()


def _sign_at(payload: str, timestamp: int, secret: str = SECRET) -> str:
    """The timestamped scheme: `Hsrcpay-Signature: t=<seconds>,v1=<HMAC of "seconds.body">`."""
    digest = hmac.new(secret.encode(), f"{timestamp}.{payload}".encode(), hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={digest}"


@pytest.mark.parametrize("payload", [PAYLOAD, PAYLOAD.encode(), bytearray(PAYLOAD.encode())])
def test_hex_signature_verifies(payload: str | bytes | bytearray) -> None:
    webhooks.verify_signature(payload, _sign(PAYLOAD), SECRET)


def test_timestamped_signature_verifies() -> None:
    webhooks.verify_signature(PAYLOAD, _sign_at(PAYLOAD, NOW), SECRET, now=NOW + 299)


@pytest.mark.parametrize("skew", [-301, 301])
def test_old_and_future_timestamps_are_refused(skew: int) -> None:
    with pytest.raises(WebhookSignatureError, match="tolerance"):
        webhooks.verify_signature(PAYLOAD, _sign_at(PAYLOAD, NOW), SECRET, now=NOW + skew)


@pytest.mark.parametrize("signature", [None, "", "deadbeef", "sha256=deadbeef", "t=x,v1=00", "t=1"])
def test_bad_signatures_are_refused(signature: str | None) -> None:
    with pytest.raises(WebhookSignatureError):
        webhooks.verify_signature(PAYLOAD, signature, SECRET)


def test_other_secret_and_changed_body_are_refused() -> None:
    with pytest.raises(WebhookSignatureError):
        webhooks.verify_signature(PAYLOAD, _sign(PAYLOAD, "other"), SECRET)
    with pytest.raises(WebhookSignatureError):
        webhooks.verify_signature(PAYLOAD.replace("pay_1", "pay_2"), _sign(PAYLOAD), SECRET)


def test_several_secrets_while_rotating() -> None:
    webhooks.verify_signature(PAYLOAD, _sign(PAYLOAD, "old"), [SECRET, "old"])


def test_request_headers_are_accepted_in_any_case() -> None:
    webhooks.verify_signature(PAYLOAD, {"x-hsrcpay-signature": _sign(PAYLOAD)}, SECRET)
    webhooks.verify_signature(PAYLOAD, {"HSRCPAY-SIGNATURE": _sign_at(PAYLOAD, NOW)}, SECRET, now=NOW)


def test_construct_event() -> None:
    event = webhooks.construct_event(PAYLOAD, _sign(PAYLOAD), SECRET)
    assert event["id"] == "evt_1"
    assert event["metadata"]["subjectType"] == "payment"


def test_construct_event_refuses_a_bad_signature() -> None:
    with pytest.raises(WebhookSignatureError):
        webhooks.construct_event(PAYLOAD, "sha256=00", SECRET)


@pytest.mark.parametrize("payload", ["[1,2]", "not json"])
def test_construct_event_refuses_a_body_that_is_no_event(payload: str) -> None:
    with pytest.raises(HsrcpayError, match="Webhook body is not"):
        webhooks.construct_event(payload, _sign(payload), SECRET)
