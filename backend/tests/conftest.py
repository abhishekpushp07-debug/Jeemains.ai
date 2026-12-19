"""Phase 48: the photo vision check is the one paid AI call; tests never make it (they stub it where they test it)."""
import pytest


@pytest.fixture(autouse=True)
def _no_vision(monkeypatch):
    try:
        from features.colleges import pocket
        monkeypatch.setattr(pocket, "VISION", False)
    except Exception:
        pass
    yield


# Root (iteration 93): no test may write to the LIVE witcards collection. Every pymongo write method on <DB_NAME>.witcards
# raises inside the test process; tests that import cards use the isolated <DB_NAME>_pytest database instead.
_WRITES = ("insert_one", "insert_many", "update_one", "update_many", "replace_one", "delete_one", "delete_many",
           "bulk_write", "find_one_and_update", "find_one_and_replace", "find_one_and_delete", "drop")


from features.witcards.importer import LiveWitcardsWrite  # noqa: E402


@pytest.fixture(autouse=True, scope="session")
def _guard_live_witcards():
    from pymongo.collection import Collection
    from core.config import DB_NAME
    orig = {m: getattr(Collection, m) for m in _WRITES}

    def wrap(name, fn):
        def guarded(self, *a, **k):
            if self.database.name == DB_NAME and self.name == "witcards":
                raise LiveWitcardsWrite(f"tests may not {name} on the live {DB_NAME}.witcards collection")
            return fn(self, *a, **k)
        return guarded
    for m, fn in orig.items():
        setattr(Collection, m, wrap(m, fn))
    yield
    for m, fn in orig.items():
        setattr(Collection, m, fn)


@pytest.fixture(autouse=True)
def _reset_auth_ip_limits():
    """Root (iteration 98): every test starts with a fresh per-IP sign-in budget. The whole suite signs in from one IP, so the
    production per-IP limit (unchanged) would otherwise answer 429 late in the run. Per-phone PIN lockouts are untouched; the tests
    that check them build their own state inside the test."""
    import os as _os
    from pymongo import MongoClient as _MC
    _MC(_os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[_os.environ.get("DB_NAME", "test_database")]["auth_limits"].delete_many({"key": {"$regex": "^ip:"}})
    yield
