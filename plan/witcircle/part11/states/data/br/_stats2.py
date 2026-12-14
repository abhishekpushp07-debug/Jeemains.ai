import sys, collections, pymupdf
sys.path.insert(0, "/app/plan/witcircle/part11/states")
import br
for _id, year, rnd, title, path in br.LISTS:
    if len(sys.argv) > 1 and _id not in sys.argv[1:]: continue
    doc = pymupdf.open(br.CACHE / path.rsplit("/", 1)[1])
    rows, odd = br.read(doc, br.words_b, rnd)
    print("=====", _id, len(rows), "odd", len(odd), odd[:4])
    print("  status", dict(collections.Counter(r["status"] for r in rows).most_common(10)))
    print("  remark", dict(collections.Counter(r["remark"] for r in rows).most_common(30)))
    print("  inst n", len({r["inst"] for r in rows}), "acat", dict(collections.Counter(r["acat"] for r in rows)))
