import httpx, json
from collections import Counter
def test_neet_serving(db):
    neet=list(db.content_cards.find({"wc.served":True,"wc.links":{"$regex":"^neet-"}},{"_id":0,"id":1,"subject":1,"prompt":1,"options":1,"answer":1,"wc":1}))
    c=Counter(d["subject"] for d in neet)
    assert all(c.get(k,0)>=v for k,v in {"Physics":5519,"Chemistry":4709,"Biology":2898}.items()), c  # library grew (Phase 33b + Rapid Fire expansion); nothing lost
    keys=Counter((d["prompt"],json.dumps(d["options"]),str(d["answer"])) for d in neet)
    dups=[k for k,v in keys.items() if v>1]
    ids=Counter(d["id"] for d in neet); assert max(ids.values())==1
    ns=db.content_cards.count_documents({"wc.served":False})
    assert ns>=4261, ns  # more duplicates suppressed as the library grew; the orphan check below is the invariant
    orphan=[d["id"] for d in db.content_cards.find({"wc.served":False,"wc.duplicate_of":{"$ne":None}},{"wc.duplicate_of":1,"id":1}) if not db.content_cards.find_one({"id":d["wc"]["duplicate_of"],"wc.served":True})]
    assert not orphan, orphan[:5]
    # (cards unserved because they are on the source hold list - wc.held, 17 Dec - have no duplicate_of; they are not orphans)
    # shared only where chapter is in NEET syllabus
    neet_ch=set()
    def walk(o):
        if isinstance(o,dict):
            if "subtopics" in o or ("ncert" in o and "id" in o): neet_ch.add(o.get("id"))
            for v in o.values(): walk(v)
        elif isinstance(o,list):
            for v in o: walk(v)
    walk(httpx.get("http://localhost:8001/api/content/syllabus?exam=NEET").json()); assert len(neet_ch)>=82, len(neet_ch)
    badlink=[d["id"] for d in neet for l in d["wc"]["links"] if l.startswith("neet-") and l not in neet_ch]
    assert not badlink, badlink[:5]
    assert not dups, (len(dups), dups[:3])
