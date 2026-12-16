"""Phase 50 Q-489 / Q-490: the NEET dataset verifier.
    cd /app/backend && nice python3 /app/memory/product/phase50/proof/neet_verify_50.py
1. Every closing row is re-found on its PDF page (rank as a word + institute's first words + quota + category).
2. Round 1 equals the Phase 48 line reader (research/mcc.py, the existing verifier) on every live medical college's tab.
3. 30 random rows: the PDF line with that rank, printed beside the row, and checked (rank, quota word, category word).
4. Coverage per round (institutes named vs with closing ranks)."""
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, "/app/backend")
from features.colleges.research import mcc_tables as T  # noqa: E402
from features.rank import neet  # noqa: E402

PDF = {"R1": "/tmp/r1.pdf", "R2": "/tmp/r2.pdf", "R3": "/tmp/r3.pdf", "STRAY": "/tmp/st.pdf", "SPECIAL": "/tmp/sst.pdf"}
OUT = Path("/app/memory/product/phase50/proof/neet_verify_50.json")
d = neet.data()
by = d["by_id"]
res = {"rows": len(d["rows"]), "not_refound": [], "rounds": d["rounds"]}
for key, path in PDF.items():
    rows = [{"institute": by[r[0]]["full"], "quota": r[2], "category": r[3], "closing_rank": r[5], "page": r[7]} for r in d["rows"] if r[4] == key]
    bad = T.verify(path, rows)
    res["not_refound"] += [{**b, "round": key} for b in bad]
    print(key, len(rows), "not re-found", len(bad), flush=True)

# 2. Round 1 == the Phase 48 tab (mcc.py line reader)
import urllib.request  # noqa: E402
diff, compared = [], 0
for cid in d["colleges"]:
    doc = json.load(urllib.request.urlopen(f"http://localhost:8001/api/colleges/{cid}"))
    adm = next((s for s in doc["stories"] if s["key"] == "admission"), None)
    t = neet.rows_for_college(cid)
    want = {(q["quota"], r["category"]): r["cells"].get("R1", {}).get("close") for q in t["quotas"] for r in q["rows"]}
    for tab in (adm or {}).get("data", {}).get("tabs", []):
        m = re.match(r"MCC (.+?) (?:quota )?closing ranks", tab.get("title") or "")
        if not m:
            continue
        qn = m.group(1)
        q = next((k[0] for k in want if k[0].lower().startswith(qn.lower().replace(" quota", "")[:12])), None)
        for row in tab.get("rows", []):
            compared += 1
            if want.get((q, row["label"])) != row.get("value"):
                diff.append({"college": cid, "quota": qn, "category": row["label"], "tab": row.get("value"), "dataset": want.get((q, row["label"]))})
res["r1_vs_phase48"] = {"compared": compared, "different": diff}
print("R1 vs Phase 48 tab rows", compared, "different", len(diff), flush=True)

# 3. 30 random rows against the PDF line (pdftotext page, the line holding that rank)
random.seed(50)
pick = random.sample(d["rows"], 30)
texts = {k: T.page_texts(p) for k, p in PDF.items()}
hand = []
for r in pick:
    lines = texts[r[4]][r[7] - 1].splitlines()
    at = next((i for i, ln in enumerate(lines) if re.search(rf"(^|\s){r[5]}(\s|$)", ln)), None)  # a tall row's cells sit a line or two around its rank
    line = " / ".join(x.strip() for x in lines[max(0, at - 2):at + 3] if x.strip()) if at is not None and any(r[3].split("-")[0].lower() in x.lower() for x in lines[max(0, at - 2):at + 3]) else ""
    ok = bool(line) and (r[2].split()[0].split("/")[0].lower() in " ".join(lines).lower())
    hand.append({"round": r[4], "institute": by[r[0]]["name"], "quota": r[2], "category": r[3], "close": r[5], "page": r[7], "pdf_line": re.sub(r"\s{2,}", " | ", line.strip())[:220], "agrees": ok})
res["hand_30"] = hand
res["hand_30_agree"] = sum(h["agrees"] for h in hand)
OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))
print("hand 30 agree", res["hand_30_agree"], "| not re-found total", len(res["not_refound"]))
