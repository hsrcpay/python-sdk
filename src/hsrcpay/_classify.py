from __future__ import annotations

import enum
from dataclasses import dataclass

from ._errors import (
    HsrcpayApiError,
    HsrcpayConnectionError,
    HsrcpayTimeoutError,
    HsrcpayValidationError,
)


class ErrorKind(str, enum.Enum):
    """Stable category of an error raised by the SDK."""

    #: Arguments rejected on the client before any request was sent.
    VALIDATION = "validation"
    #: The API rejected the request (400, 422 and other unlisted 4xx).
    INVALID_REQUEST = "invalid_request"
    #: Missing, invalid or expired API key (401).
    AUTHENTICATION = "authentication"
    #: The key is valid but not allowed to do this (403).
    PERMISSION = "permission"
    NOT_FOUND = "not_found"
    #: The resource state forbids the operation (409).
    CONFLICT = "conflict"
    RATE_LIMITED = "rate_limited"
    #: The API failed (5xx).
    SERVER = "server"
    #: No usable response: DNS, socket, TLS or a body that is not JSON.
    NETWORK = "network"
    TIMEOUT = "timeout"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class ErrorClassification:
    kind: ErrorKind
    #: Whether repeating the same call can succeed without changing it. Mutating calls still need an idempotency key.
    retryable: bool
    status: int | None = None
    error_code: str | None = None


RETRYABLE_STATUS = frozenset({429, 502, 503, 504})


def _classify_status(status: int) -> ErrorKind:
    if status == 401:
        return ErrorKind.AUTHENTICATION
    if status == 403:
        return ErrorKind.PERMISSION
    if status == 404:
        return ErrorKind.NOT_FOUND
    if status == 409:
        return ErrorKind.CONFLICT
    if status == 429:
        return ErrorKind.RATE_LIMITED
    if status >= 500:
        return ErrorKind.SERVER
    if status >= 400:
        return ErrorKind.INVALID_REQUEST
    return ErrorKind.UNKNOWN


def classify_error(error: BaseException) -> ErrorClassification:
    """Maps anything raised by the SDK to a stable category plus a retry hint. Never raises."""
    if isinstance(error, HsrcpayApiError):
        return ErrorClassification(
            kind=_classify_status(error.status),
            retryable=error.status in RETRYABLE_STATUS,
            status=error.status,
            error_code=error.error_code,
        )
    if isinstance(error, HsrcpayTimeoutError):
        return ErrorClassification(kind=ErrorKind.TIMEOUT, retryable=True)
    if isinstance(error, HsrcpayConnectionError):
        return ErrorClassification(kind=ErrorKind.NETWORK, retryable=True)
    if isinstance(error, HsrcpayValidationError):
        return ErrorClassification(kind=ErrorKind.VALIDATION, retryable=False)
    return ErrorClassification(kind=ErrorKind.UNKNOWN, retryable=False)


def is_retryable_error(error: BaseException) -> bool:
    return classify_error(error).retryable


def is_error_kind(error: BaseException, kind: ErrorKind) -> bool:
    return classify_error(error).kind is kind
