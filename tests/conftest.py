from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any

import httpx
import pytest

from hsrcpay import AsyncHsrcpayClient, HsrcpayClient
from hsrcpay._http import AsyncHttp, SyncHttp

SECRET_KEY = "sk_test_abc123"
PUBLISHABLE_KEY = "pk_test_abc123"
BASE_URL = "https://api.test"

Reply = httpx.Response | Exception


@dataclass
class Recorder:
    """Answers each request with the next queued reply and keeps every request it saw."""

    replies: list[Reply] = field(default_factory=list)
    requests: list[httpx.Request] = field(default_factory=list)
    sleeps: list[float] = field(default_factory=list)

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        reply = self.replies.pop(0) if self.replies else httpx.Response(200, json={"data": None})
        if isinstance(reply, Exception):
            raise reply
        return reply

    @property
    def last(self) -> httpx.Request:
        return self.requests[-1]

    def last_json(self) -> Any:
        return json.loads(self.last.content)


def ok(data: Any, status: int = 200, **headers: str) -> httpx.Response:
    return httpx.Response(status, json={"data": data}, headers=headers)


def error(status: int, body: Any, **headers: str) -> httpx.Response:
    return httpx.Response(status, json=body, headers=headers)


@pytest.fixture
def recorder() -> Recorder:
    return Recorder()


def _patch_sleep(client: Any, recorder: Recorder, *, is_async: bool) -> None:
    http = client._http
    if is_async:

        async def sleep(seconds: float) -> None:
            recorder.sleeps.append(seconds)

        assert isinstance(http, AsyncHttp)
        http._sleep = sleep
    else:
        assert isinstance(http, SyncHttp)
        http._sleep = recorder.sleeps.append
    http._rand = lambda: 0.0


@pytest.fixture
def client(recorder: Recorder) -> Iterator[HsrcpayClient]:
    http_client = httpx.Client(transport=httpx.MockTransport(recorder.handle))
    sdk = HsrcpayClient(SECRET_KEY, base_url=BASE_URL, http_client=http_client)
    _patch_sleep(sdk, recorder, is_async=False)
    yield sdk
    http_client.close()


@pytest.fixture
def async_client(recorder: Recorder) -> AsyncHsrcpayClient:
    http_client = httpx.AsyncClient(transport=httpx.MockTransport(recorder.handle))
    sdk = AsyncHsrcpayClient(SECRET_KEY, base_url=BASE_URL, http_client=http_client)
    _patch_sleep(sdk, recorder, is_async=True)
    return sdk
