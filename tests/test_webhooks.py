from __future__ import annotations

import hashlib
import hmac
import json

import pytest

from hsrcpay import WebhookSignatureError, construct_webhook_event, sign_webhook_payload, verify_webhook_signature

SECRET = "whsec_test"
EVENT = {
    "id": "evt_1",
    "event": "payment.succeeded",
    "metadata": {"accountId": "acc_1", "subjectId": "pay_1", "subjectType": "payment"},
    "createdAt": "2026-12-11T12:00:00.000Z",
    "sandboxMode": True,
    "data": {"object": {"id": "pay_1"}},
}
PAYLOAD = json.dumps(EVENT, separators=(",", ":"))


def test_signature_matches_backend_format() -> None:
    expected = "sha256=" + hmac.new(SECRET.encode(), PAYLOAD.encode(), hashlib.sha256).hexdigest()
    assert sign_webhook_payload(PAYLOAD, SECRET) == expected


def test_verify_accepts_str_and_bytes() -> None:
    signature = sign_webhook_payload(PAYLOAD, SECRET)
    assert verify_webhook_signature(PAYLOAD, signature, SECRET)
    assert verify_webhook_signature(PAYLOAD.encode(), signature, SECRET)


@pytest.mark.parametrize("signature", [None, "", "deadbeef", "sha256=deadbeef"])
def test_verify_rejects_bad_signatures(signature: str | None) -> None:
    assert not verify_webhook_signature(PAYLOAD, signature, SECRET)


def test_verify_rejects_other_secret() -> None:
    assert not verify_webhook_signature(PAYLOAD, sign_webhook_payload(PAYLOAD, "other"), SECRET)


def test_verify_rejects_tampered_body() -> None:
    signature = sign_webhook_payload(PAYLOAD, SECRET)
    assert not verify_webhook_signature(PAYLOAD.replace("pay_1", "pay_2"), signature, SECRET)


def test_construct_event() -> None:
    event = construct_webhook_event(PAYLOAD, sign_webhook_payload(PAYLOAD, SECRET), SECRET)
    assert event["id"] == "evt_1"
    assert event["metadata"]["subjectType"] == "payment"


def test_construct_event_rejects_bad_signature() -> None:
    with pytest.raises(WebhookSignatureError):
        construct_webhook_event(PAYLOAD, "sha256=00", SECRET)


def test_construct_event_rejects_non_event() -> None:
    payload = "[1,2]"
    with pytest.raises(WebhookSignatureError, match="not an HSRCPay event"):
        construct_webhook_event(payload, sign_webhook_payload(payload, SECRET), SECRET)
