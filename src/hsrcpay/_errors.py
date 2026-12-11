from __future__ import annotations

from typing import Any


class HsrcpayError(Exception):
    """Base class of every error raised by the SDK."""


class HsrcpayApiError(HsrcpayError):
    """The API answered with a non-2xx status."""

    def __init__(
        self,
        message: str,
        *,
        status: int,
        code: int | None = None,
        error_code: str | None = None,
        details: Any = None,
        body: Any = None,
        request_id: str | None = None,
        retry_after: float | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status = status
        #: Platform error code from ``error.code``, usually the HTTP status echoed by the server.
        self.code = code
        #: Machine-readable reason (``payment_outcome_pending``, ``immutable_field``, ...) when the API sent one.
        self.error_code = error_code
        self.details = details
        self.body = body
        #: The ``x-request-id`` response header. Include it when you contact support.
        self.request_id = request_id
        #: The ``Retry-After`` response header in seconds, sent with 429 and with 503 during planned maintenance.
        self.retry_after = retry_after

    def __repr__(self) -> str:
        return f"HsrcpayApiError(status={self.status}, error_code={self.error_code!r}, message={self.message!r})"


class HsrcpayConnectionError(HsrcpayError):
    """The request never produced a usable HTTP response (DNS, socket, TLS, a body that is not JSON)."""


class HsrcpayTimeoutError(HsrcpayConnectionError):
    """The attempt exceeded the timeout."""

    def __init__(self, timeout: float) -> None:
        super().__init__(f"Request timed out after {timeout:g}s")
        self.timeout = timeout


class HsrcpayValidationError(HsrcpayError):
    """Raised before any request is sent when the arguments violate the API contract."""

    def __init__(self, label: str, issues: list[str]) -> None:
        super().__init__(f"Invalid {label}: {'; '.join(issues)}")
        self.issues = issues
