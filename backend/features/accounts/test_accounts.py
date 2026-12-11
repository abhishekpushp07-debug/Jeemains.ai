"""The fixed TEST accounts (is_test), for preview and tests only.

Their phones, PINs and recovery codes are never in code. They live in an untracked file,
backend/.test_accounts.json (git-ignored), or in the file named by WC_TEST_ACCOUNTS_FILE.
Creating them needs WC_ALLOW_TEST_SEED=1, which is set only for preview test runs and never in
production, so a production start or deploy never creates them.
"""
import json
import os
from functools import lru_cache
from pathlib import Path

DEFAULT_FILE = Path(__file__).resolve().parents[2] / ".test_accounts.json"


def allowed() -> bool:
    return os.environ.get("WC_ALLOW_TEST_SEED") == "1"


@lru_cache(maxsize=1)
def accounts() -> list[dict]:
    path = Path(os.environ.get("WC_TEST_ACCOUNTS_FILE") or DEFAULT_FILE)
    if not path.exists():
        raise RuntimeError(f"No TEST accounts file at {path} (preview only; see memory/test_credentials.md).")
    return json.loads(path.read_text())["accounts"]


class _Accounts:
    """T.phone(1), T.pin(1), T.code(1), T.name(1): TEST account test-1 and so on."""

    def acc(self, n: int) -> dict:
        return next(a for a in accounts() if a["test_key"] == f"test-{n}")

    def phone(self, n: int) -> str:
        return self.acc(n)["phone"]

    def pin(self, n: int) -> str:
        return self.acc(n)["pin"]

    def code(self, n: int) -> str:
        return self.acc(n)["code"]

    def name(self, n: int) -> str:
        return self.acc(n)["name"]


T = _Accounts()


def seed_env() -> dict:
    """The environment for running a seed from a preview test (subprocess)."""
    return {**os.environ, "WC_ALLOW_TEST_SEED": "1"}
