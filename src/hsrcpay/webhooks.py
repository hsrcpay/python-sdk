"""Verify the signature of webhook deliveries that HSRCPay sends to your endpoint."""

from __future__ import annotations

import hashlib
import hmac
import json
from typing import cast

from ._errors import HsrcpayError
from .types import WebhookEvent

#: The header that carries ``sha256=<hex HMAC-SHA256 of the raw body>``.
WEBHOOK_SIGNATURE_HEADER = "X-Hsrcpay-Signature"
_PREFIX = "sha256="


class WebhookSignatureError(HsrcpayError):
    """The delivery is missing a signature, is signed with another secret, or its body is not an event."""


def _raw(payload: str | bytes) -> bytes:
    return payload.encode("utf-8") if isinstance(payload, str) else payload


def sign_webhook_payload(payload: str | bytes, secret: str) -> str:
    """The header value HSRCPay sends for ``payload``. Useful for tests of your own webhook handler."""
    digest = hmac.new(secret.encode("utf-8"), _raw(payload), hashlib.sha256).hexdigest()
    return _PREFIX + digest


def verify_webhook_signature(payload: str | bytes, signature: str | None, secret: str) -> bool:
    """True when ``signature`` matches ``payload``. Pass the raw request body, before any JSON parsing, since
    re-serialized JSON does not keep the signed bytes."""
    if not signature or not secret or not signature.startswith(_PREFIX):
        return False
    return hmac.compare_digest(sign_webhook_payload(payload, secret), signature.strip())


def construct_webhook_event(payload: str | bytes, signature: str | None, secret: str) -> WebhookEvent:
    """Verifies the signature and returns the parsed event. Raises ``WebhookSignatureError`` otherwise.

    Deliveries are retried, so use ``event["id"]`` to ignore an event you already handled."""
    if not verify_webhook_signature(payload, signature, secret):
        raise WebhookSignatureError("Webhook signature does not match the payload")
    try:
        event = json.loads(_raw(payload))
    except ValueError:
        raise WebhookSignatureError("Webhook payload is not valid JSON") from None
    if not isinstance(event, dict) or not isinstance(event.get("id"), str) or not isinstance(event.get("event"), str):
        raise WebhookSignatureError("Webhook payload is not an HSRCPay event")
    return cast(WebhookEvent, event)
