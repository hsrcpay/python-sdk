from __future__ import annotations

import os
from types import TracebackType

import httpx

from ._http import AsyncHttp, HttpConfig, SyncHttp
from ._keys import KeyKind, detect_key_kind
from ._version import __version__
from .resources import (
    AsyncCheckoutSessions,
    AsyncCustomers,
    AsyncPaymentLinks,
    AsyncPayments,
    AsyncPublicCheckoutSessions,
    AsyncPublicPayments,
    AsyncRefunds,
    AsyncWebhooks,
    CheckoutSessions,
    Customers,
    PaymentLinks,
    Payments,
    PublicCheckoutSessions,
    PublicPayments,
    Refunds,
    Webhooks,
)

DEFAULT_BASE_URL = "https://api.hsrcpay.com"
DEFAULT_TIMEOUT = 30.0
DEFAULT_MAX_RETRIES = 2
DEFAULT_RETRY_DELAY = 0.5
#: Read when no ``api_key`` is passed to a secret-key client.
API_KEY_ENV = "HSRCPAY_API_KEY"


def _config(
    api_key: str | None,
    expected: KeyKind,
    client_name: str,
    *,
    base_url: str | None,
    timeout: float | None,
    max_retries: int | None,
    retry_delay: float | None,
) -> HttpConfig:
    """Validates the key kind and the options. Raises ``TypeError`` or ``ValueError`` on misuse."""
    if not isinstance(api_key, str) or api_key.strip() == "":
        raise TypeError("api_key is required")
    key = api_key.strip()
    kind = detect_key_kind(key)
    if expected is KeyKind.SECRET:
        if kind is KeyKind.PUBLISHABLE:
            raise TypeError(
                f"{client_name} needs a secret key (sk_...). This is a publishable key: use HsrcpayPublicClient."
            )
        if kind is None:
            raise TypeError(f"{client_name} needs a secret API key (sk_live_... or sk_test_...)")
    else:
        if kind is KeyKind.SECRET:
            raise TypeError(
                f"{client_name} needs a publishable key (pk_...). Never use a secret key (sk_...) in client-side code."
            )
        if kind is None:
            raise TypeError(f"{client_name} needs a publishable API key (pk_live_... or pk_test_...)")

    timeout = DEFAULT_TIMEOUT if timeout is None else timeout
    max_retries = DEFAULT_MAX_RETRIES if max_retries is None else max_retries
    retry_delay = DEFAULT_RETRY_DELAY if retry_delay is None else retry_delay
    if timeout <= 0:
        raise ValueError("timeout must be a positive number of seconds")
    if not isinstance(max_retries, int) or isinstance(max_retries, bool) or max_retries < 0:
        raise ValueError("max_retries must be a non-negative integer")
    if retry_delay < 0:
        raise ValueError("retry_delay must not be negative")
    return HttpConfig(
        api_key=key,
        base_url=base_url or DEFAULT_BASE_URL,
        timeout=float(timeout),
        max_retries=max_retries,
        retry_delay=float(retry_delay),
        user_agent=f"hsrcpay-python/{__version__}",
    )


class HsrcpayClient:
    """Server-side client for a secret key (``sk_live_...`` or ``sk_test_...``). Test keys use the sandbox.

    Reads ``HSRCPAY_API_KEY`` when ``api_key`` is omitted. Use it as a context manager, or call ``close()``, to
    release connections. Pass ``http_client`` to bring your own ``httpx.Client`` (proxies, transports); the SDK
    then leaves closing it to you."""

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str | None = None,
        timeout: float | None = None,
        max_retries: int | None = None,
        retry_delay: float | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        config = _config(
            api_key if api_key is not None else os.environ.get(API_KEY_ENV),
            KeyKind.SECRET,
            "HsrcpayClient",
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            retry_delay=retry_delay,
        )
        self._http = SyncHttp(config, http_client)
        self.payments = Payments(self._http)
        self.refunds = Refunds(self._http)
        self.customers = Customers(self._http)
        self.checkout_sessions = CheckoutSessions(self._http)
        self.payment_links = PaymentLinks(self._http)
        self.webhooks = Webhooks(self._http)

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> HsrcpayClient:
        return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        self.close()


class AsyncHsrcpayClient:
    """The asyncio version of ``HsrcpayClient``. Use ``async with``, or ``await client.close()``."""

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str | None = None,
        timeout: float | None = None,
        max_retries: int | None = None,
        retry_delay: float | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        config = _config(
            api_key if api_key is not None else os.environ.get(API_KEY_ENV),
            KeyKind.SECRET,
            "AsyncHsrcpayClient",
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            retry_delay=retry_delay,
        )
        self._http = AsyncHttp(config, http_client)
        self.payments = AsyncPayments(self._http)
        self.refunds = AsyncRefunds(self._http)
        self.customers = AsyncCustomers(self._http)
        self.checkout_sessions = AsyncCheckoutSessions(self._http)
        self.payment_links = AsyncPaymentLinks(self._http)
        self.webhooks = AsyncWebhooks(self._http)

    async def close(self) -> None:
        await self._http.close()

    async def __aenter__(self) -> AsyncHsrcpayClient:
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        await self.close()


class HsrcpayPublicClient:
    """Client for a publishable key (``pk_live_...`` or ``pk_test_...``). The API limits a publishable key to the
    hosted checkout flow: read a session by its token, set the customer-entered amount, prepare the payment, then
    read or confirm it. Everything else needs a secret key."""

    def __init__(
        self,
        publishable_key: str,
        *,
        base_url: str | None = None,
        timeout: float | None = None,
        max_retries: int | None = None,
        retry_delay: float | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        config = _config(
            publishable_key,
            KeyKind.PUBLISHABLE,
            "HsrcpayPublicClient",
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            retry_delay=retry_delay,
        )
        self._http = SyncHttp(config, http_client)
        self.checkout_sessions = PublicCheckoutSessions(self._http)
        self.payments = PublicPayments(self._http)

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> HsrcpayPublicClient:
        return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        self.close()


class AsyncHsrcpayPublicClient:
    """The asyncio version of ``HsrcpayPublicClient``."""

    def __init__(
        self,
        publishable_key: str,
        *,
        base_url: str | None = None,
        timeout: float | None = None,
        max_retries: int | None = None,
        retry_delay: float | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        config = _config(
            publishable_key,
            KeyKind.PUBLISHABLE,
            "AsyncHsrcpayPublicClient",
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            retry_delay=retry_delay,
        )
        self._http = AsyncHttp(config, http_client)
        self.checkout_sessions = AsyncPublicCheckoutSessions(self._http)
        self.payments = AsyncPublicPayments(self._http)

    async def close(self) -> None:
        await self._http.close()

    async def __aenter__(self) -> AsyncHsrcpayPublicClient:
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        await self.close()
