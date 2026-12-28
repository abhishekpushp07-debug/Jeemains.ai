"""Iteration 132 (LOW): each round names its OWN official document + date (the source line follows the selected round).
Dates: the date printed on the file where it prints one, else the PDF's own creation date ("file dated"). Idempotent.
    cd /app/backend && python3 /app/memory/product/phase127/rounds_meta132.py"""
import gzip, json, re, subprocess
D = "/app/backend/data/rank/neet_state"
P = {"BR": "/tmp/p126/BR_", "KL": "/tmp/p126/KL_"}

def fdate(pdf):
    m = re.search(r"CreationDate:\s+\w+ (\w+)\s+(\d+) [\d:]+ (\d{4})", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout)
    mon = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split().index(m.group(1)) + 1
    return f"file dated {int(m.group(2)):02d}-{mon:02d}-{m.group(3)}"

for name, st in (("BR_p126", "BR"), ("KL", "KL")):
    p = f"{D}/{name}.json.gz"
    d = json.loads(gzip.open(p, "rt", encoding="utf-8").read())
    files = {f["round"]: f for f in d["source"].get("more", []) + d["source"].get("files", [])}
    for r in d["rounds"]:
        if st == "BR" and r["key"] == "R1":
            r["title"], r["dated"] = "BCECEB · First Round Seat Allotment Result of UGMAC-2025 (UGMAC25_FALT)", "printed 24-08-2025"
            continue
        f = files[r["key"]]
        fn = f["url"].split("/")[-1]
        r["title"] = (f"BCECEB · {f['title'].title().replace('Ugmac', 'UGMAC')} ({fn.rsplit('.', 1)[0]})" if st == "BR" else f"CEE Kerala · {f['title']}")
        r["dated"] = fdate(P[st] + fn)
    with gzip.GzipFile(p, "wb", compresslevel=9, mtime=0) as g:
        g.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode())
    print(name, [(r["key"], r["title"], r["dated"]) for r in d["rounds"]])
ix = json.load(open(f"{D}/index.json"))
for s in ix["states"]:
    if s["code"] == "BR":
        s["body"] = "BCECEB"
json.dump(ix, open(f"{D}/index.json", "w"), indent=1, ensure_ascii=False)
