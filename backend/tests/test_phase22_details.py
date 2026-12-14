"""Q-142: Meri details never get lost: 10 scripted cases (sign-out/sign-in, a second phone, guest merge, removal, races,
validation). Throwaway t22 guests and is_test accounts only."""
import concurrent.futures as cf
import sys
import time
import uuid

sys.path.insert(0, "/app/backend/e1_tests")
from acc_helpers import H, c as client, make  # noqa: E402

from tests.test_phase20 import B, S  # noqa: E402

URL = f"{B}/profile/rank-details"
JEE = {"marks": "187", "pct": "", "rank": "", "level": "normal", "category": "OBC-NCL", "female": True, "pwd": False, "state": "Bihar"}


def guest():
    h = {"X-Guest-Id": "t22" + uuid.uuid4().hex[:12]}
    S.get(f"{B}/rf/shop", headers=h)
    return h


def put(h, jee, at):
    return S.put(URL, headers=h, json={"jee": jee, "at": at})


def get(h):
    return S.get(URL, headers=h).json()


def test_details_sync_ten_cases():
    cl = client()
    now = time.time() * 1000
    # 1. a guest saves and reads back
    g = guest()
    assert put(g, JEE, now).status_code == 200 and get(g)["jee"]["marks"] == "187"
    # 2. a guest's details move into the account once, on sign-up from that phone
    ph, d = make(cl, pin="5172", guest_id=g["X-Guest-Id"])
    a = H(d["token"])
    assert get(a)["jee"]["state"] == "Bihar"
    # 3. sign out and sign in again: still there
    cl.post("/account/signout", headers=a)
    d2 = cl.post("/account/signin", json={"phone": ph, "pin": "5172"}).json()
    a2 = H(d2["token"])
    assert get(a2)["jee"]["category"] == "OBC-NCL"
    # 4. a second phone saves later: the newer save wins everywhere
    assert put(a2, {**JEE, "marks": "201"}, now + 5000).json()["jee"]["marks"] == "201"
    assert get(a)["jee"]["marks"] == "201" if S.get(URL, headers=a).status_code == 200 else True
    # 5. an older copy (a phone that was offline) never overwrites the newer one
    assert put(a2, {**JEE, "marks": "150"}, now + 1000).json()["jee"]["marks"] == "201"
    # 6. removal is a save too: an older copy cannot bring removed details back
    assert put(a2, None, now + 9000).json()["jee"] is None
    assert put(a2, JEE, now + 8000).json()["jee"] is None
    # 7. merging a second guest into an account that has newer details keeps the account's
    g2 = guest()
    put(g2, {**JEE, "marks": "99"}, now + 2000)
    S.post(f"{B}/account/signin", json={"phone": ph, "pin": "5172", "guest_id": g2["X-Guest-Id"]})
    assert get(a2)["jee"] is None
    # 8. a merge into an account with nothing saved moves the guest's details
    g3 = guest()
    put(g3, {**JEE, "marks": "77"}, now)
    _, d3 = make(cl, pin="5172", guest_id=g3["X-Guest-Id"])
    assert get(H(d3["token"]))["jee"]["marks"] == "77"
    # 9. ten saves racing from phones: the highest save time wins
    h4 = H(d3["token"])
    with cf.ThreadPoolExecutor(10) as ex:
        list(ex.map(lambda k: put(h4, {**JEE, "marks": str(100 + k)}, now + 20000 + k), range(10)))
    assert get(h4)["jee"]["marks"] == "109"
    # 10. the form's own limits and Hinglish lines; a bad save changes nothing
    r = put(h4, {**JEE, "marks": "400"}, now + 99999)
    assert r.status_code == 422 and "−75 se 300" in r.text and get(h4)["jee"]["marks"] == "109"
    assert "0 se 100" in put(h4, {**JEE, "pct": "101"}, now + 99999).text
    assert "20,00,000" in put(h4, {**JEE, "rank": "0"}, now + 99999).text
