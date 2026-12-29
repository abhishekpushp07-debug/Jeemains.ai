# P124 criterion 1+2: new NEET RF questions grounded in their card; thin chapters fill 30-card rounds
import json, random
from tscheck_p124_helpers import DB, rel, qids, sq, session, guest
from content_build.rfgap124 import card_text

ON = rel("p124-neet-rf-gap")["on"]
TARGETS = json.load(open("/app/memory/product/phase124/work/targets.json"))


def test_sample_30_grounded_across_10_chapters():
    docs = list(DB.content_cards.find({"id": {"$in": ON}, "wc.served": True}, {"_id": 0}))
    assert len(docs) == 1020
    by = {}
    for d in docs:
        by.setdefault(d["wc"]["chapter_id"], []).append(d)
    random.seed(124)
    s = [x for c in random.sample(sorted(by), 15) for x in random.sample(by[c], 2)]
    bad = []
    for d in s:
        c = DB.witcards.find_one({"id": d["source_card_id"]}, {"_id": 0, "glyphs": 0, "formula_svg": 0})
        ok = c and sq(d["source_quote"]) in sq(card_text(c)) and len({o.casefold() for o in d["options"]}) == 4 \
            and 0 <= d["answer"] < 4 and d["source_label"] == "From a verified Wit Card" and sq(d["options"][d["answer"]]) not in sq(d["prompt"])
        if not ok:
            bad.append(d["id"])
    assert len(bad) <= 1, bad


def test_three_thin_chapters_fill_30_no_repeats_no_quarantine():
    q = {d["id"] for d in DB.content_cards.find({"wc.source": "p124-witcards", "wc.removed.reason": {"$regex": "^p124 quarantine"}}, {"id": 1})}
    assert len(q) == 194 and DB.content_cards.count_documents({"id": {"$in": list(q)}, "wc.served": True}) == 0
    on = set(ON)
    seen_new = 0
    for t in [TARGETS[0], TARGETS[len(TARGETS) // 2], TARGETS[-1]]:
        h = guest()
        j = session("NEET", [{"subject": t["subject"], "chapter": t["id"]}], 30, h)
        ids = [c["id"] for c in j["cards"]]
        assert len(ids) == 30 and len(set(ids)) == 30, (t["id"], len(ids))
        assert not set(ids) & q
        new = [c for c in j["cards"] if c["id"] in on]
        assert all(c.get("source_label") == "From a verified Wit Card" for c in new), t["id"]
        seen_new += len(new)
    assert seen_new > 0  # NEET rounds also draw from the shared JEE pool, so a chapter may deal few new ones
