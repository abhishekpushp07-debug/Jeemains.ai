import time
import uuid
from p21_helpers import B, C, M, guest


def test_gangwar_bots_excluded_forfeit_no_win():
    (ha, ua), (hb, ub) = guest(), guest()
    did = "tscheck-p21-duel-" + uuid.uuid4().hex[:8]
    M.rf_duels.insert_one({"id": did, "team_mode": True, "status": "finished", "winner": "team:A", "tscheck": True,
                           "players": [{"uid": ua, "team": "A", "score": 70}, {"uid": ub, "team": "A", "score": 40, "forfeit": True},
                                       {"uid": "bot:tscheck", "team": "B", "score": 999, "bot": True}]})
    try:
        time.sleep(21)  # board cache 20 s
        a = C.get(f"{B}/rf/league/gangwar", headers=ha).json()
        b = C.get(f"{B}/rf/league/gangwar", headers=hb).json()
        assert a["you"]["score"] >= 70 and a["you"]["wins"] >= 1
        assert b["you"]["wins"] == 0 and b["you"]["matches"] >= 1
        assert all(x.get("score") != 999 for x in a["items"])
        fresh = C.get(f"{B}/rf/league/gangwar", headers=guest()[0]).json()
        assert fresh["you"] is None
    finally:
        M.rf_duels.delete_one({"id": did, "tscheck": True})
