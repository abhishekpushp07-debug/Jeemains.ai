# Contacts "Dost dhundo" against the PUBLIC preview URL with TEST A (9000004281) only (iteration 197, T1).
# Writes only for TEST A: a yes, one batch of made-up numbers (one is TEST B's, so it should be found), then
# "Contacts band karo" (wipes numbers/names, rows stay). Nothing is deleted. Also: CEO door and privacy section.
import os
import uuid

import pytest
import requests
from dotenv import dotenv_values

BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
TOKEN = os.environ.get("CEO_API_TOKEN") or dotenv_values("/app/backend/.env").get("CEO_API_TOKEN")
PHONE, PIN = "9000004281", "4281"
S = requests.Session()


@pytest.fixture(scope="module")
def grant():
    sid = "t1-contacts-" + uuid.uuid4().hex
    h = {"X-JL-Sid": sid, "Content-Type": "application/json"}
    r = S.post(f"{BASE}/jl/auth/phone", headers=h, json={"phone": PHONE, "pin": PIN}, timeout=60)
    if r.status_code != 200:
        pytest.skip(f"sign-in failed {r.status_code} {r.text[:200]}")
    a = S.post(f"{BASE}/rf/access", headers=h, json={}, timeout=60)
    if a.status_code != 200:
        pytest.skip(f"rf access failed {a.status_code} {a.text[:200]}")
    tok = a.json().get("token")
    return {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}


# --- doors closed without a pass / guest
def test_no_pass_401():
    r = S.get(f"{BASE}/rf/contacts", params={"platform": "android"}, timeout=30)
    assert r.status_code in (401, 403), r.text


def test_guest_students_only():
    g = S.post(f"{BASE}/rf/guest", json={}, timeout=30)
    if g.status_code != 200 or not g.json().get("token"):
        pytest.skip(f"guest grant unavailable {g.status_code} {g.text[:150]}")
    r = S.get(f"{BASE}/rf/contacts", params={"platform": "android"}, headers={"Authorization": "Bearer " + g.json()["token"]}, timeout=30)
    assert r.status_code == 403 and r.json().get("code") == "students_only", r.text


# --- student flow
def test_state_shape(grant):
    r = S.get(f"{BASE}/rf/contacts", params={"platform": "android"}, headers=grant, timeout=30)
    assert r.status_code == 200 and "no-store" in r.headers.get("cache-control", "")
    j = r.json()
    print("BEFORE", {k: j[k] for k in ("on", "version", "consent", "kept")})
    assert j["on"] is True and j["version"] == "c1" and isinstance(j["kept"], int) and isinstance(j["friends"], list)
    assert S.get(f"{BASE}/rf/contacts", params={"platform": "web"}, headers=grant, timeout=30).status_code == 422


def test_validation(grant):
    assert S.post(f"{BASE}/rf/contacts/consent", headers=grant, json={"version": "c0", "platform": "ios"}, timeout=30).status_code == 409
    assert S.post(f"{BASE}/rf/contacts/consent", headers=grant, json={"version": "c1", "platform": "web"}, timeout=30).status_code == 422
    assert S.post(f"{BASE}/rf/contacts/batch", headers=grant, json={"version": "c1", "platform": "android", "contacts": []}, timeout=30).status_code == 422
    big = [{"number": f"98{i:08d}", "name": "x"} for i in range(501)]
    assert S.post(f"{BASE}/rf/contacts/batch", headers=grant, json={"version": "c1", "platform": "android", "contacts": big}, timeout=30).status_code == 422
    assert S.post(f"{BASE}/rf/contacts/friend", headers=grant, json={"pid": "bad"}, timeout=30).status_code == 422


def test_consent_batch_friends_stop(grant):
    # stop first so a batch without yes is refused
    S.post(f"{BASE}/rf/contacts/stop", headers=grant, json={}, timeout=30)
    nb = S.post(f"{BASE}/rf/contacts/batch", headers=grant, json={"version": "c1", "platform": "android", "contacts": [{"number": "9876500001", "name": "x"}]}, timeout=30)
    assert nb.status_code == 409, nb.text
    y = S.post(f"{BASE}/rf/contacts/consent", headers=grant, json={"version": "c1", "platform": "android"}, timeout=30)
    assert y.status_code == 200 and y.json()["version"] == "c1"
    items = [{"number": "+91 90000 04282", "name": "  TEST   B "}, {"number": "09000004282", "name": "dup"},
             {"number": "+1 415 555 0100", "name": "US"}, {"number": "1800123456", "name": "Office"}, {"number": "919876500099", "name": "TEST_Z"}]
    b = S.post(f"{BASE}/rf/contacts/batch", headers=grant, json={"version": "c1", "platform": "android", "contacts": items}, timeout=30)
    assert b.status_code == 200, b.text
    bj = b.json()
    print("BATCH", bj)
    assert bj["kept"] == 2 and bj["skipped"] == 3 and 0 <= bj["left_today"] <= 4998
    s = S.get(f"{BASE}/rf/contacts", params={"platform": "android"}, headers=grant, timeout=30).json()
    print("AFTER", s["kept"], [(f["pid"], f["name"], f["saved_as"], f["friend"]) for f in s["friends"]])
    assert s["consent"]["version"] == "c1" and s["kept"] >= 2
    for f in s["friends"]:
        assert set(f) >= {"pid", "name", "level", "online", "friend", "saved_as"} and "phone" not in f and "number" not in f
    assert S.post(f"{BASE}/rf/contacts/friend", headers=grant, json={"pid": "P00000000"}, timeout=30).status_code == 404
    st = S.post(f"{BASE}/rf/contacts/stop", headers=grant, json={}, timeout=30)
    assert st.status_code == 200 and st.json()["wiped"] >= 2, st.text
    after = S.get(f"{BASE}/rf/contacts", params={"platform": "android"}, headers=grant, timeout=30).json()
    assert after["consent"] is None and after["kept"] == 0 and after["friends"] == []


# --- CEO door
def test_ceo_contacts_requires_token():
    assert S.get(f"{BASE}/ceo/contacts", timeout=30).status_code in (401, 403)
    assert S.get(f"{BASE}/ceo/contacts", headers={"Authorization": "Bearer wrong"}, timeout=30).status_code in (401, 403)


@pytest.mark.skipif(not TOKEN, reason="no CEO token")
def test_ceo_contacts_shape():
    r = S.get(f"{BASE}/ceo/contacts", params={"include_test": 1, "top": 5}, headers={"Authorization": f"Bearer {TOKEN}"}, timeout=60)
    assert r.status_code == 200, r.text
    j = r.json()
    print("CEO", j["totals"], j["top"][:3])
    assert set(j) >= {"from", "to", "version", "totals", "top", "rows", "at"} and j["version"] == "c1"
    assert set(j["totals"]) == {"students_yes", "students_stopped", "contacts_kept", "numbers", "numbers_on_jeelive"}
    assert len(j["rows"]) == 30 and set(j["rows"][0]) == {"date", "yes", "stops", "contacts_added", "students_sent"}
    assert len(j["top"]) <= 5
    for t in j["top"]:
        assert set(t) == {"number", "students", "student", "name"}
    assert S.get(f"{BASE}/ceo/contacts", params={"top": 201}, headers={"Authorization": f"Bearer {TOKEN}"}, timeout=30).status_code == 422


# --- privacy
def test_privacy_html_and_json():
    h = S.get(f"{BASE}/legal/privacy", timeout=30)
    assert h.status_code == 200 and "Dost dhundo" in h.text and "2026-12-10" in h.text
    print("HTML h2 count", h.text.count("<h2"))
    assert 'data-testid="public-privacy-contacts"' in h.text and h.text.count("<section") == 9
    j = S.get(f"{BASE}/legal/information", timeout=30).json()
    assert j["version"] == "2026-12-10" and len(j["sections"]) == 9
    assert "partner app" in j["sections"][0]["body"]  # 10 Dec 2026: shared sign-in with the partner app (partner_share.py)
    c = next(s for s in j["sections"] if s["id"] == "contacts")
    assert "5,000" in c["body"] and "500" in c["body"] and "Contacts band karo" in c["body"]
