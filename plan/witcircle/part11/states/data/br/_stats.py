import sys, collections, pymupdf
sys.path.insert(0, "/app/plan/witcircle/part11/states")
import br
allrows = {}
for _id, year, rnd, title, path in br.LISTS:
    doc = pymupdf.open(br.CACHE / path.rsplit("/", 1)[1])
    rows, odd = br.read(doc, br.words_b, rnd)
    allrows[_id] = rows
    C = lambda k: collections.Counter(r[k] if not isinstance(r[k], dict) else tuple(sorted(r[k])) for r in rows)
    print("=====", _id, len(rows))
    for k in ("sex", "cat", "ncat", "acat", "stype", "status", "course", "list", "round"):
        print(" ", k, dict(C(k).most_common(14)))
    print("  ranks keys", dict(C("ranks").most_common(8)))
    print("  air None", sum(r["air"] is None for r in rows), "score None", sum(r["score"] is None for r in rows))
    print("  remark", dict(collections.Counter(r["remark"] for r in rows).most_common(12)))
import pickle; pickle.dump(allrows, open("/app/plan/witcircle/part11/states/data/br/_rows.pkl", "wb"))
