import collections, re, sys, pymupdf
sys.path.insert(0, "/app/plan/witcircle/part11/states")
import br


def ocr(path):
    """Board's opening/closing table -> {(inst, course, stype, cat): (air_open, air_close)} (rows bottom-aligned)."""
    out = {}
    doc = pymupdf.open(path)
    for p in doc:
        ws = p.get_text("words")
        hy = next(w for w in ws if w[4] == "COURSE")[3]
        h = {w[4]: w for w in ws if abs(w[3] - hy) < 2}
        course_x = h["COURSE"][0]
        ends = sorted({round(w[3], 1) for w in ws if w[1] > hy and re.fullmatch(r"M\.B\.B\.S\.|B\.D\.S\.|B\.V\.Sc\.|B\.F\.Sc\.|B\.SC|B\.Sc\.?", w[4])})
        for i, y in enumerate(ends):
            y0 = hy if i == 0 else ends[i - 1] + 1.5
            rw = [w for w in ws if y0 < w[3] <= y + 1.5]
            inst = " ".join(w[4] for w in sorted((w for w in rw if w[2] < course_x - 2), key=lambda w: (round(w[1]), w[0])))
            line = sorted((w for w in rw if w[0] >= course_x - 2), key=lambda w: w[0])
            course = line[0][4]
            nums = [(w[0], int(w[4])) for w in line if w[4].isdigit()]
            words = [w[4] for w in line[1:] if not w[4].isdigit()]
            stype, cat = words[0], words[1]
            # numbers by column: air open/close sit under the NEET-AIR headings (x 360-532)
            airs = [n for x, n in nums if x < 540]
            out[(inst, course, stype, cat)] = tuple(airs)
    return out


for n, rnd, src in [(1, "R1", "UGMAC26_ALT_R1.pdf"), (2, "R2", "UGMAC26_ALT_R2.pdf"), (3, "R3", "UGMAC26_ALT_R3.pdf"),
                    (4, "STRAY", "UGMAC26_ALT_R4.pdf"), (5, "SSTRAY", "UGMAC26_ALT_R5.pdf")]:
    o = ocr(br.CACHE / f"UGMAC26_OCR_R{n}.pdf")
    rows, odd = br.read(pymupdf.open(br.CACHE / src), br.words_b, rnd)
    for label, keep in (("all", lambda r: True), ("new+up", lambda r: r["status"] in ("New Allotment", "NEW Allotment", "Upgraded", "")),
                        ("new", lambda r: r["status"] in ("New Allotment", "NEW Allotment", ""))):
        g = collections.defaultdict(list)
        for r in rows:
            if keep(r) and r["course"] != "other":
                g[(r["inst"], r["course"].split()[0], r["stype"].split()[0].title(), r["acat"])].append(r["air"])
        mine = {k: (min(v), max(v)) for k, v in g.items()}
        same = sum(1 for k in o if k in mine and o[k] == mine[k])
        miss = [k for k in o if k not in mine]
        diff = [(k, o[k], mine[k]) for k in o if k in mine and o[k] != mine[k]]
        extra = [k for k in mine if k not in o]
        print(rnd, label, "board", len(o), "same", same, "missing", len(miss), "differ", len(diff), "extra", len(extra))
        if label == "all":
            print("   miss", miss[:3]); print("   diff", diff[:3]); print("   extra", extra[:3])
