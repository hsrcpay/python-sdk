from __future__ import annotations

import asyncio
import json
import random
import time
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import quote

import httpx
from typing_extensions import TypedDict

from ._classify import RETRYABLE_STATUS
from ._errors import HsrcpayApiError, HsrcpayConnectionError, HsrcpayTimeoutError, HsrcpayValidationError

#: Repeating these never changes the outcome beyond the first success (RFC 9110).
_SAFE_TO_REPEAT = frozenset({"GET", "PUT", "DELETE"})
#: Longest wait between two attempts, in seconds. A longer ``Retry-After`` is reported instead of slept through.
MAX_BACKOFF = 8.0


class RequestOptions(TypedDict, total=False):
    """Per-call overrides accepted by every method."""

    #: Seconds before one attempt is abandoned.
    timeout: float
    #: Retry budget for this call; defaults to the client setting.
    max_retries: int
    #: Sent as ``Idempotency-Key`` (1 to 255 characters). The API honors it on ``payments.confirm`` only, and only that
    #: call is then retried automatically. Every other POST or PATCH is sent once, with or without a key.
    idempotency_key: str


@dataclass(frozen=True)
class Request:
    method: str
    path: str
    query: Mapping[str, Any] | None = None
    #: ``None`` sends no body.
    body: Any = None
    #: Set on an endpoint where the API honors ``Idempotency-Key`` (today: confirming a payment).
    honors_idempotency_key: bool = False
    options: RequestOptions = field(default_factory=lambda: RequestOptions())


@dataclass(frozen=True)
class HttpConfig:
    api_key: str
    base_url: str
    timeout: float
    max_retries: int
    retry_delay: float
    user_agent: str


def path_id(value: object, name: str) -> str:
    """Validates and URL-encodes a resource id for use as a path segment."""
    if not isinstance(value, str) or value.strip() == "":
        raise HsrcpayValidationError(name, [f"{name}: must be a non-empty string"])
    return quote(value.strip(), safe="")


def _retry_after_seconds(response: httpx.Response) -> float | None:
    """``Retry-After`` in seconds. The API never sends the HTTP-date form."""
    raw = response.headers.get("retry-after")
    if raw is None or raw.strip() == "":
        return None
    try:
        seconds = float(raw)
    except ValueError:
        return None
    return seconds if seconds >= 0 else None


QueryParam = tuple[str, str | int | float | bool | None]


def _query_params(query: Mapping[str, Any] | None) -> list[QueryParam]:
    params: list[QueryParam] = []
    for key, value in (query or {}).items():
        # The API coerces query flags with JavaScript truthiness, so the string "false" would read as true.
        # Every flag defaults to off, so an omitted flag is the only way to say false.
        if value is None or value is False:
            continue
        params.append((key, "true" if value is True else str(value)))
    return params


def _parse(response: httpx.Response) -> Any:
    text = response.text
    request_id = response.headers.get("x-request-id")
    retry_after = _retry_after_seconds(response)
    ok = 200 <= response.status_code < 300
    try:
        body = json.loads(text) if text else None
    except ValueError:
        if not ok:
            raise HsrcpayApiError(
                text[:200] or response.reason_phrase or "Request failed",
                status=response.status_code,
                request_id=request_id,
                retry_after=retry_after,
            ) from None
        raise HsrcpayConnectionError("Response body is not valid JSON") from None

    if ok:
        return body

    record = body if isinstance(body, dict) else {}
    # ``error`` is an object in the standard envelope, and a plain string on an unexpected 500.
    raw_error = record.get("error")
    err: dict[str, Any] = raw_error if isinstance(raw_error, dict) else {}
    details = err.get("details")
    # A few endpoints refuse with a bare ``{ code, field? }`` body instead of the standard error envelope.
    bare_code = record.get("code") if isinstance(record.get("code"), str) else None
    details_code = details.get("code") if isinstance(details, dict) and isinstance(details.get("code"), str) else None
    error_code = bare_code or details_code
    field_name = record.get("field") if isinstance(record.get("field"), str) else None
    message = (
        (err.get("message") if isinstance(err.get("message"), str) and err.get("message") else None)
        or (record.get("message") if isinstance(record.get("message"), str) and record.get("message") else None)
        or (record.get("error") if isinstance(record.get("error"), str) and record.get("error") else None)
        or error_code
        or response.reason_phrase
        or "Request failed"
    )
    if details is None and field_name is not None:
        details = {"field": field_name}
    raise HsrcpayApiError(
        message,
        status=response.status_code,
        code=err.get("code") if isinstance(err.get("code"), int) else None,
        error_code=error_code,
        details=details,
        body=body,
        request_id=request_id,
        retry_after=retry_after,
    )


def _page(body: Any) -> dict[str, Any]:
    record = body if isinstance(body, dict) else {}
    return {
        "data": record.get("data") or [],
        "total": record.get("total"),
        "page": record.get("page"),
        "limit": record.get("limit"),
        "pages": record.get("pages"),
    }


def _data(body: Any) -> Any:
    return body.get("data") if isinstance(body, dict) else None


class _Core:
    def __init__(self, config: HttpConfig, rand: Callable[[], float]) -> None:
        self.config = config
        self._rand = rand

    def _url(self, path: str) -> str:
        return self.config.base_url.rstrip("/") + path

    def _headers(self, req: Request) -> dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Accept": "application/json",
            "User-Agent": self.config.user_agent,
        }
        if req.body is not None:
            headers["Content-Type"] = "application/json"
        key = req.options.get("idempotency_key")
        if key:
            headers["Idempotency-Key"] = key
        return headers

    def _content(self, req: Request) -> bytes | None:
        return None if req.body is None else json.dumps(req.body, separators=(",", ":")).encode()

    def _timeout(self, req: Request) -> float:
        return float(req.options.get("timeout", self.config.timeout))

    def _max_retries(self, req: Request) -> int:
        can_retry = req.method in _SAFE_TO_REPEAT or (
            req.honors_idempotency_key and bool(req.options.get("idempotency_key"))
        )
        return req.options.get("max_retries", self.config.max_retries) if can_retry else 0

    def _backoff(self, attempt: int, retry_after: float | None) -> float:
        if retry_after is not None:
            return retry_after
        delay = self.config.retry_delay
        exponential: float = delay * 2.0**attempt
        return min(exponential + self._rand() * delay, MAX_BACKOFF)

    def _status_wait(self, response: httpx.Response, attempt: int, max_retries: int) -> float | None:
        """Seconds to wait before the next attempt, or ``None`` when this response is final."""
        if response.status_code not in RETRYABLE_STATUS or attempt >= max_retries:
            return None
        retry_after = _retry_after_seconds(response)
        if retry_after is not None and retry_after > MAX_BACKOFF:
            # Planned maintenance: report the wait on the error instead of sleeping through it.
            return None
        return self._backoff(attempt, retry_after)

    @staticmethod
    def _failure(error: httpx.TransportError, timeout: float) -> HsrcpayConnectionError:
        if isinstance(error, httpx.TimeoutException):
            return HsrcpayTimeoutError(timeout)
        failure = HsrcpayConnectionError(str(error) or "Network error")
        failure.__cause__ = error
        return failure


class SyncHttp(_Core):
    def __init__(
        self,
        config: HttpConfig,
        client: httpx.Client | None = None,
        *,
        sleep: Callable[[float], None] = time.sleep,
        rand: Callable[[], float] = random.random,
    ) -> None:
        super().__init__(config, rand)
        self._owns_client = client is None
        self._client = client or httpx.Client()
        self._sleep = sleep

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def send(self, req: Request) -> Any:
        timeout = self._timeout(req)
        max_retries = self._max_retries(req)
        attempt = 0
        while True:
            try:
                response = self._client.request(
                    req.method,
                    self._url(req.path),
                    params=_query_params(req.query),
                    headers=self._headers(req),
                    content=self._content(req),
                    timeout=timeout,
                )
            except httpx.TransportError as error:
                if attempt >= max_retries:
                    raise self._failure(error, timeout) from error
                self._sleep(self._backoff(attempt, None))
                attempt += 1
                continue
            wait = self._status_wait(response, attempt, max_retries)
            if wait is None:
                return _parse(response)
            self._sleep(wait)
            attempt += 1

    def data(self, req: Request) -> Any:
        return _data(self.send(req))

    def page(self, req: Request) -> Any:
        return _page(self.send(req))


class AsyncHttp(_Core):
    def __init__(
        self,
        config: HttpConfig,
        client: httpx.AsyncClient | None = None,
        *,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        rand: Callable[[], float] = random.random,
    ) -> None:
        super().__init__(config, rand)
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient()
        self._sleep = sleep

    async def close(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def send(self, req: Request) -> Any:
        timeout = self._timeout(req)
        max_retries = self._max_retries(req)
        attempt = 0
        while True:
            try:
                response = await self._client.request(
                    req.method,
                    self._url(req.path),
                    params=_query_params(req.query),
                    headers=self._headers(req),
                    content=self._content(req),
                    timeout=timeout,
                )
            except httpx.TransportError as error:
                if attempt >= max_retries:
                    raise self._failure(error, timeout) from error
                await self._sleep(self._backoff(attempt, None))
                attempt += 1
                continue
            wait = self._status_wait(response, attempt, max_retries)
            if wait is None:
                return _parse(response)
            await self._sleep(wait)
            attempt += 1

    async def data(self, req: Request) -> Any:
        return _data(await self.send(req))

    async def page(self, req: Request) -> Any:
        return _page(await self.send(req))
