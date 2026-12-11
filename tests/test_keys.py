from __future__ import annotations

from hsrcpay import KeyKind, detect_key_kind, is_test_key


def test_detect_key_kind() -> None:
    assert detect_key_kind("sk_live_1") is KeyKind.SECRET
    assert detect_key_kind("pk_test_1") is KeyKind.PUBLISHABLE
    assert detect_key_kind("acct_" + "x" * 40 + "sk_") is None
    assert detect_key_kind("nope") is None


def test_is_test_key() -> None:
    assert is_test_key("sk_test_1")
    assert not is_test_key("sk_live_1")
