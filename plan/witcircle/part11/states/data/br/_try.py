import sys, collections, pymupdf
sys.path.insert(0, "/app/plan/witcircle/part11/states")
import br
NEED = ("sex", "cat", "inst", "course", "acat", "stype", "remark")
for _id, year, rnd, title, path in br.LISTS:
    if len(sys.argv) > 1 and _id not in sys.argv[1:]:
        continue
    doc = pymupdf.open(br.CACHE / path.rsplit("/", 1)[1])
    a, oa = br.read(doc, br.words_a, rnd)
    b, ob = br.read(doc, br.words_b, rnd)
    na, nb = [br.norm(x) for x in a], [br.norm(x) for x in b]
    empty = {k: sum(1 for x in na if not x[k] and x["course"] != "other") for k in NEED}
    print(_id, len(doc), len(na), len(nb), na == nb, len(oa), len(ob), dict(collections.Counter(x["round"] for x in na)),
          "empty", {k: v for k, v in empty.items() if v}, flush=True)
    for o in oa[:6]:
        print("   A", o)
    for o in ob[:3]:
        print("   B", o)
    for x, y in [(x, y) for x, y in zip(na, nb) if x != y][:3]:
        print("   D", x, "\n     ", y)
