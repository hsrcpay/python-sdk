from __future__ import annotations

import enum

#: The API recognises a key by ``sk_`` or ``pk_`` appearing within its first 32 characters.
_PREFIX_WINDOW = 32


class KeyKind(str, enum.Enum):
    SECRET = "secret"
    PUBLISHABLE = "publishable"


def detect_key_kind(api_key: str) -> KeyKind | None:
    """``sk_live_...`` / ``sk_test_...`` are secret keys, ``pk_live_...`` / ``pk_test_...`` publishable keys."""
    head = api_key[:_PREFIX_WINDOW]
    if "sk_" in head:
        return KeyKind.SECRET
    if "pk_" in head:
        return KeyKind.PUBLISHABLE
    return None


def is_test_key(api_key: str) -> bool:
    """Sandbox keys carry ``_test_``; the API resolves the sandbox from the key itself."""
    return "_test_" in api_key
