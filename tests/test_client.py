from __future__ import annotations

import pytest

from hsrcpay import AsyncHsrcpayClient, HsrcpayClient, HsrcpayPublicClient, __version__
from tests.conftest import PUBLISHABLE_KEY, SECRET_KEY, Recorder, ok


def test_secret_client_refuses_publishable_key() -> None:
    with pytest.raises(TypeError, match="use HsrcpayPublicClient"):
        HsrcpayClient(PUBLISHABLE_KEY)


def test_public_client_refuses_secret_key() -> None:
    with pytest.raises(TypeError, match="Never use a secret key"):
        HsrcpayPublicClient(SECRET_KEY)


def test_unknown_key_is_refused() -> None:
    with pytest.raises(TypeError, match="sk_live_"):
        HsrcpayClient("not-a-key")


def test_missing_key_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HSRCPAY_API_KEY", raising=False)
    with pytest.raises(TypeError, match="api_key is required"):
        HsrcpayClient()


def test_key_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HSRCPAY_API_KEY", SECRET_KEY)
    with HsrcpayClient() as client:
        assert client.payments is not None


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [({"timeout": 0}, "timeout"), ({"max_retries": -1}, "max_retries"), ({"retry_delay": -1}, "retry_delay")],
)
def test_invalid_options(kwargs: dict[str, float], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        HsrcpayClient(SECRET_KEY, **kwargs)  # type: ignore[arg-type]


def test_headers(client: HsrcpayClient, recorder: Recorder) -> None:
    recorder.replies.append(ok({"id": "pay_1"}))
    client.payments.retrieve("pay_1")
    request = recorder.last
    assert request.headers["authorization"] == f"Bearer {SECRET_KEY}"
    assert request.headers["user-agent"] == f"hsrcpay-python/{__version__}"
    assert request.headers["accept"] == "application/json"
    assert "content-type" not in request.headers


async def test_async_client_context_manager(async_client: AsyncHsrcpayClient, recorder: Recorder) -> None:
    recorder.replies.append(ok({"id": "pay_1"}))
    async with async_client as client:
        payment = await client.payments.retrieve("pay_1")
    assert payment["id"] == "pay_1"
