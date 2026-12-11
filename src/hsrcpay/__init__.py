"""Official Python SDK for the HSRCPay API."""

from . import types
from ._classify import ErrorClassification, ErrorKind, classify_error, is_error_kind, is_retryable_error
from ._client import (
    DEFAULT_BASE_URL,
    AsyncHsrcpayClient,
    AsyncHsrcpayPublicClient,
    HsrcpayClient,
    HsrcpayPublicClient,
)
from ._errors import (
    HsrcpayApiError,
    HsrcpayConnectionError,
    HsrcpayError,
    HsrcpayTimeoutError,
    HsrcpayValidationError,
)
from ._http import RequestOptions
from ._keys import KeyKind, detect_key_kind, is_test_key
from ._version import __version__
from .webhooks import (
    WEBHOOK_SIGNATURE_HEADER,
    WebhookSignatureError,
    construct_webhook_event,
    sign_webhook_payload,
    verify_webhook_signature,
)

__all__ = [
    "DEFAULT_BASE_URL",
    "WEBHOOK_SIGNATURE_HEADER",
    "AsyncHsrcpayClient",
    "AsyncHsrcpayPublicClient",
    "ErrorClassification",
    "ErrorKind",
    "HsrcpayApiError",
    "HsrcpayClient",
    "HsrcpayConnectionError",
    "HsrcpayError",
    "HsrcpayPublicClient",
    "HsrcpayTimeoutError",
    "HsrcpayValidationError",
    "KeyKind",
    "RequestOptions",
    "WebhookSignatureError",
    "__version__",
    "classify_error",
    "construct_webhook_event",
    "detect_key_kind",
    "is_error_kind",
    "is_retryable_error",
    "is_test_key",
    "sign_webhook_payload",
    "types",
    "verify_webhook_signature",
]
