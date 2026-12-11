import random
F=["id","subject","chapter","topic","prompt","options","answer","explain","formula","review_status"]
def test_500_random_cards_identical(db, src):
    first={}
    allv={}
    for f,c in src:
        first.setdefault(c["id"],c); allv.setdefault(c["id"],[]).append(c)
    ids=random.Random(7).sample(sorted(first),500)
    bad=[]
    for i in ids:
        ours=db.content_cards.find_one({"id":i},{"_id":0})
        assert ours, i
        if not any(all(ours.get(k)==s.get(k) for k in F) for s in allv[i]):
            bad.append((i,[k for k in F if ours.get(k)!=first[i].get(k)]))
    assert not bad, bad[:10]
