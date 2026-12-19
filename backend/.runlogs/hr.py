from collections import Counter
from features.witcards.engine import rollout as R, gold as G
from features.witcards.engine.core import db
ch="neet-bio-12-human-reproduction"
p=R.run_chapter(ch, 1, 0.0145, only_prep=True)
secs=p["secs"]; tags=G.ncert_tags(None, G.BOOK)
W=db()['witcards']
live=Counter(d["ncert"] for d in W.find({"chapter_id":ch,"hidden":{"$ne":True}},{"ncert":1}))
subs=Counter(d["subtopic_id"] for d in W.find({"chapter_id":ch,"hidden":{"$ne":True}},{"subtopic_id":1}))
for k,v in secs.items(): print("SEC", k, len(v), tags.get(k), live.get(tags.get(k),0), flush=True)
print("SUBS", dict(subs), "PKEYS", list(p.keys()), flush=True)
print("SUBOF", getattr(G,"SUBTOPIC_OF",None), getattr(G,"SEC",None), flush=True)
