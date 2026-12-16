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
