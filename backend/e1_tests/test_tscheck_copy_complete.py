import hashlib, glob, os
from collections import Counter
def test_counts(db, src):
    seen={}
    for f,c in src: seen.setdefault(c["id"],(f,c))
    assert len(seen)==23761
    # the library has grown since the 14 Dec copy (Phase 33b sourced cards + Rapid Fire expansion): every copied card must still be
    # there, and no exam/subject may have fewer cards than the copy had
    assert db.content_cards.count_documents({})>=23761
    assert set(seen) <= set(db.content_cards.distinct("id"))
    got=Counter((d["wc"]["exam"],d["subject"]) for d in db.content_cards.find({},{"wc.exam":1,"subject":1}))
    exp={("JEE","Physics"):5292,("JEE","Chemistry"):4492,("JEE","Mathematics"):4046,("NEET","Biology"):2898,("NEET","Physics"):2610,("NEET","Chemistry"):2095,("BITSAT","English"):1416,("BITSAT","Logical Reasoning"):912}
    assert all(got.get(k, 0) >= v for k, v in exp.items()), got
def test_rank_checksums():
    base="/app/jeelive_reference/backend/rank_data"; n=0
    for f in glob.glob(base+"/**/*",recursive=True):
        if os.path.isfile(f):
            o="/app/backend/data/rank/"+os.path.relpath(f,base)
            h=lambda p:hashlib.sha256(open(p,"rb").read()).hexdigest()
            assert os.path.exists(o) and h(f)==h(o), f; n+=1
    assert n>=7
