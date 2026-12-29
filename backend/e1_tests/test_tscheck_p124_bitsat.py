# P124 criterion 3: BITSAT deals only verified; quarantined / give-away / c3bf200d never dealt
import httpx
from tscheck_p124_helpers import API, DB, qids, session, guest

BAD = qids("p124-bitsat") | qids("p124-giveaway") | qids("p124-followups")
CH = [("English", "bitsat-eng-grammar"), ("English", "bitsat-eng-vocabulary"), ("Logical Reasoning", "bitsat-lr-verbal-reasoning"),
      ("Logical Reasoning", "bitsat-lr-non-verbal-reasoning"), ("English", "bitsat-eng-composition")]


def test_quarantine_sizes_and_unserved():
    assert len(qids("p124-bitsat")) == 50 and len(qids("p124-giveaway")) == 10
    assert any(i.startswith("c3bf200d") for i in BAD)
    assert DB.content_cards.count_documents({"id": {"$in": list(BAD)}, "wc.served": True}) == 0


def test_five_rounds_and_bank_only_verified():
    dealt = set()
    for subj, ch in CH:
        j = session("JEE", [{"subject": subj, "chapter": ch}], 30, guest())
        dealt |= {c["id"] for c in j["cards"]}
    for subj in ("English", "Logical Reasoning"):
        r = httpx.get(API + "/rf/bank/part", params={"exam": "JEE", "subject": subj}, timeout=60)
        assert r.status_code == 200
        dealt |= {c["id"] for c in r.json()["cards"]}
    assert len(dealt) >= 5000
    assert not dealt & BAD
    unver = DB.content_cards.count_documents({"id": {"$in": list(dealt)}, "verified": {"$ne": 1}})
    assert unver == 0, unver
