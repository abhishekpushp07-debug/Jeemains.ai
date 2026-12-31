import random
# iteration_151: review_status is the review pipeline's own field (P114 verification sets "p114-rf-jee_checked"), not copied text
F=["id","subject","chapter","topic","prompt","options","answer","explain","formula"]
def _ws(v):
    return " ".join(v.split()) if isinstance(v, str) else [_ws(x) for x in v] if isinstance(v, list) else v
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
        # P110 text hygiene collapses runs of spaces ("GM/R²  (same" -> "GM/R² (same"); compare the words, not the spacing
        if not any(all(_ws(ours.get(k))==_ws(s.get(k)) for k in F) for s in allv[i]):
            bad.append((i,[k for k in F if _ws(ours.get(k))!=_ws(first[i].get(k))]))
    assert not bad, bad[:10]
