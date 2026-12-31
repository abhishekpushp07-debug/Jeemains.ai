import json, random, re
import jsonschema
from pymongo import MongoClient
from features.match.pilot import card_text, norm, FIELDS

db = MongoClient()["test_database"]
PUB = {"status": "published"}


def _card_blob(c):
    t = card_text(c)
    raw = " ".join(str(c.get(f) or "") for f in FIELDS)
    return norm(" ".join(t.values()) + " " + raw)


def test_sample_quotes_verbatim_and_live_ids():
    rnd = random.Random(9292)
    chs = sorted(db.match_v1_sets.distinct("chapter_id", {**PUB, "subject": "Physics"}))
    picked = rnd.sample(chs, 8)
    bad, sample = [], []
    for ch in picked:
        rows = list(db.match_v1_sets.find({**PUB, "chapter_id": ch, "owner": {"$ne": "mq"}}, {"_id": 0}))
        for x in rnd.sample(rows, min(3, len(rows))):
            for cid in x["source_card_ids"]:
                if not db.witcards.find_one({"id": cid, "hidden": {"$ne": True}}, {"_id": 1}):
                    bad.append(("dead-source", x["set_id"], cid))
            for f in x["fact_pool"]:
                cid = f.get("source_card_id") or (x["source_card_ids"][0] if x["source_card_ids"] else None)
                c = db.witcards.find_one({"id": cid, "hidden": {"$ne": True}}, {"_id": 0}) if cid else None
                if not c:
                    bad.append(("no-live-card", f["fact_id"], cid)); continue
                if norm(f["source_quote"]) not in _card_blob(c):
                    bad.append(("quote-not-verbatim", f["fact_id"], f["source_quote"][:80]))
            sample.append({"set": x["set_id"], "anchor": x["anchor"]["text"], "facts": [f["text"] for f in x["fact_pool"]]})
    json.dump(sample, open("/tmp/p92_sample.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(bad, ensure_ascii=False)[:2000])
    assert not bad, bad


def test_all_published_gates():
    schema = json.load(open("/app/backend/features/match/set_schema_v1.json"))
    v = jsonschema.Draft202012Validator(schema) if "2020" in schema.get("$schema", "") else jsonschema.Draft7Validator(schema)
    single, qbad, sbad = [], [], []
    for x in db.match_v1_sets.find(PUB, {"_id": 0}):
        for t in [x["anchor"]["text"]] + [f["text"] for f in x["fact_pool"]]:
            if re.search(r"(?<!_)_(?!_)", t):
                single.append(t)
        if x["kind"] == "question" and "__" not in x["anchor"]["text"] and "?" not in x["anchor"]["text"]:
            qbad.append(x["set_id"])
        # iteration_151: stored rows also carry review bookkeeping from later phases (w10/w12 fixes, P139 reviews); the contract
        # is what the API serves, so validate the served form (api_v1._public = schema keys + beyond_ncert {source})
        from features.match.api_v1 import _public
        errs = list(v.iter_errors(_public(x)))
        if errs:
            sbad.append((x["set_id"], errs[0].message[:120]))
    print(len(single), len(qbad), len(sbad), sbad[:5])
    assert not single and not qbad and not sbad, (single[:5], qbad[:5], sbad[:5])
