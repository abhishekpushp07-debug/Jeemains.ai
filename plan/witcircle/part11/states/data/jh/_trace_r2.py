"""Ad hoc: where are the Board's 2025 Round 2 closing ranks (its cut-off table) in the published lists? Prints only."""
import pymupdf, re
want = {683, 733, 689, 1656, 2389, 1415, 1565, 527, 2806, 2373}
m = pymupdf.open("pdf/1827.pdf")
hdr, hits = None, {}
for i, p in enumerate(m):
    for t in p.find_tables().tables:
        for r in t.extract():
            cs = [" ".join((c or "").split()) for c in r]
            if cs and cs[0].startswith("Sl"):
                hdr = cs
                continue
            if hdr and len(cs) == len(hdr):
                d = dict(zip(hdr, cs))
                cr = next((v for k, v in d.items() if re.sub(r"\W", "", k.lower()) in ("cmlrank", "statecml")), None)
                if cr and cr.isdigit() and int(cr) in want:
                    hits[int(cr)] = {k: v for k, v in d.items() if not re.search(r"Name|D.O.B", k)}
print("header", hdr)
for k, v in sorted(hits.items()):
    print(k, v)
apps = {v.get("App. No.") for v in hits.values()}
for n in (1780, 1852, 1850, 1851, 1909):
    doc = pymupdf.open(f"pdf/{n}.pdf")
    txt = " ".join(" ".join(p.get_text().split()) for p in doc)
    print(n, [a for a in apps if a and a in txt])
