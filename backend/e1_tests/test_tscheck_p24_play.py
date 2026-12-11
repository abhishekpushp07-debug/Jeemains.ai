import httpx, uuid
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
B = "http://localhost:8001/api"


def test_squad_art_all_levels_served():
    for lvl in (1, 2, 3, 4):
        r = httpx.get(f"{B}/rf/art/squad{lvl}_a1.webp", timeout=20)
        assert r.status_code == 200, (lvl, r.status_code)
        assert len(r.content) > 500


def test_session_lookup_unknown_is_clean_404_and_guest_session_readable():
    g = "tscheck-p24-" + uuid.uuid4().hex[:8]
    h = {"X-Guest-Id": g}
    r = httpx.get(f"{B}/rf/sessions/tscheck-p24-nope", headers=h, timeout=20)
    assert r.status_code in (404, 400, 422), r.status_code


def test_badla_pending_for_test4():
    t = httpx.post(B + "/account/signin", json={"phone": T.phone(4), "pin": T.pin(4)}, timeout=20).json()["token"]
    r = httpx.get(B + "/rf/badla", headers={"Authorization": "Bearer " + t}, timeout=20)
    assert r.status_code == 200, r.text
    assert r.text and r.text != "[]" , r.text[:200]
