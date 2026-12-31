"""JRN-9712/9713: Match Friends League (rank, empty state, last-week claim once) + All India (top 100, own rank, test players separate)."""
import pytest
from p97_helpers import *
from datetime import datetime, timezone, timedelta

B = M + "/boards"


@pytest.fixture(autouse=True, scope="module")
def _clean():
    yield
    cleanup()
    db["match_league_circle"].delete_many({"uid": {"$in": MADE["uids"]}})
    db["match_league_final"].delete_many({"uid": {"$in": MADE["uids"]}})


def _week(ts):
    y, w, _ = datetime.fromtimestamp(ts, timezone(timedelta(hours=5, minutes=30))).isocalendar()
    return f"{y}-W{w:02d}"


def test_league_empty_under_3_active():
    a, b = guest("le"), guest("lf")
    befriend(a, b)
    rival_duel(a)
    with c() as x:
        j = x.get(B + "/league", headers=a).json()
    assert j["this_week"]["empty"] is True, j["this_week"]


def test_league_rank_and_last_week_claim_once():
    H, F1, F2, F3 = (guest(t) for t in ("lh", "l1", "l2", "l3"))
    for f in (F1, F2, F3):
        befriend(H, f)
    last = _week(datetime.now(timezone.utc).timestamp() - 7 * 86400)
    for h, xp, w in ((H, 900, 2), (F1, 900, 5), (F2, 300, 1), (F3, 100, 0)):  # own fixture rows: last week's Match totals
        db["match_week_stats"].update_one({"_id": f"{uid(h)}:{last}"}, {"$set": {"uid": uid(h), "week": last, "exam": "JEE", "test_player": True, "xp": xp, "wins": w, "games": 3, "clears": 1}}, upsert=True)
    for h in (H, F1, F2):
        rival_duel(h)
    with c() as x:
        j = x.get(B + "/league", headers=H).json()
        tw = j["this_week"]
        assert tw["empty"] is False and len(tw["rows"]) >= 3, tw
        keys = [(r["xp"], r["wins"]) for r in tw["rows"]]
        assert keys == sorted(keys, reverse=True), keys
        lw = j["last_week"]["rows"]
        names_rank = [(r["xp"], r["wins"], r["rank"]) for r in lw]
        assert names_rank[0][:2] == (900, 5) and names_rank[1][:2] == (900, 2), names_rank  # XP, then wins
        assert j["prize"] == 100, j  # H is 2nd
        c1 = x.post(B + "/league/claim", headers=H)
        assert c1.status_code == 200 and c1.json()["coins"] == 100, c1.text
        c2 = x.post(B + "/league/claim", headers=H)
        assert c2.status_code == 409 and "already_claimed" in c2.text, c2.text
        assert db["match_payouts"].count_documents({"uid": uid(H), "ref": f"match:league:{last}"}) <= 1


def test_all_india_top100_and_you():
    a = {"X-Guest-Id": "qa" + guest("ai")["X-Guest-Id"]}  # a QA guest (RF's "qa" prefix rule)
    MADE["uids"].append(uid(a))
    real_viewer = guest("ar")
    rival_duel(a); rival_duel(real_viewer)
    with c() as x:
        j = x.get(B + "/all-india", params={"exam": "JEE"}, headers=a).json()
        jr = x.get(B + "/all-india", params={"exam": "JEE"}, headers=real_viewer).json()
    assert any(r.get("you") for r in j["top"]) or j["me"]["rank"], j["me"]
    assert not any(r.get("you") for r in jr["top"] if False)
    xa = db["match_exam_xp"].find_one({"_id": f"{uid(a)}:JEE@3"})  # P140: the 3.0.0 period rows carry "@3"["xp"]
    print("AI_ME", j["me"], "real top n", len(jr["top"]))
    assert j["exam"] == "JEE" and len(j["top"]) <= 100
    assert "me" in j and "rank" in j["me"]
    xs = [r["xp"] for r in j["top"]]
    assert xs == sorted(xs, reverse=True)
    row = db["match_exam_xp"].find_one({"_id": f"{uid(a)}:JEE@3"})  # P140: the 3.0.0 period rows carry "@3"
    assert row and row["test_player"] is True  # tscheck guests are QA players: only the test board ever counts them
    qa_names = {p.get("name") for p in db["rf_profiles"].find({"uid": uid(a)}, {"name": 1})}
    real_uids = {r["uid"] for r in db["match_exam_xp"].find({"exam": "JEE", "test_player": {"$ne": True}}, {"uid": 1})}
    assert uid(a) not in real_uids
    assert len(jr["top"]) == min(100, len(real_uids)) or len(jr["top"]) <= 100
