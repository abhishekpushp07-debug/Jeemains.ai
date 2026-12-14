from p21_helpers import B, C, M, guest


def test_board_own_exam_rank_and_limit():
    h, u = guest(xp=3, exam="JEE")
    r = C.get(f"{B}/rf/trophy/board?exam=JEE", headers=h)
    assert r.status_code == 200
    d = r.json()
    assert len(d["items"]) <= 100 and d["you"] and d["you"]["xp"] == 3 and d["you"]["rank"] >= 1 and "level" in d["you"]
    assert all("uid" not in x and "phone" not in x for x in d["items"])
    neet = C.get(f"{B}/rf/trophy/board?exam=NEET", headers=h).json()
    assert neet["you"] is None  # no NEET XP: not on that board


def test_unknown_exam_rejected():
    h, _ = guest()
    assert C.get(f"{B}/rf/trophy/board?exam=XYZ", headers=h).status_code == 422
