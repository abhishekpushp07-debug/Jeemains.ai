"""Phase 54: /app/memory/product/colleges_program/medical_100_summary.md - every medical_top200 position 1-100."""
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, "/app/backend")
DATA = Path("/app/backend/data/colleges")
OUT = Path("/app/memory/product/colleges_program/medical_100_summary.md")
API = "http://localhost:8001/api/colleges"
get = lambda u: json.load(urllib.request.urlopen(API + u, timeout=60))  # noqa: E731

HELD = json.loads(Path("/app/memory/product/phase54/proof/held_reasons.json").read_text())
L = json.loads((DATA / "lists" / "medical_top200.json").read_text())["colleges"][:100]
idx = get("/index?stream=medical")
idx = idx if isinstance(idx, list) else idx.get("colleges") or idx.get("rows")
live = {c["id"]: c for c in idx if c.get("has_content")}
ties = json.loads((DATA / "neet" / "mcc_2025.json").read_text())["colleges"]
fees = json.loads((DATA / "medical_fees.json").read_text())
fees = fees.get("colleges", fees)
usd = 0.0
for line in (DATA / "drafts" / "cost_ledger.jsonl").read_text().splitlines():
    r = json.loads(line)
    if r.get("list") == "medical_top200" or r.get("kind") == "vision" and r.get("college") in {e["id"] for e in L}:
        usd += r.get("usd") or 0
IMAGES = 1.608  # Phase 51: the 12 representative images (one-time)

rows, n_live = [], 0
for e in L:
    cid = e["id"]
    if cid in live:
        n_live += 1
        d = get(f"/{cid}")
        pub = [s["key"] for s in d["stories"] if s["status"] == "published"]
        slots = 0
        if "campus" in pub:
            lead = (get(f"/{cid}/section/campus").get("data") or {}).get("lead") or []
            slots = len({t.get("slot") for t in lead if t.get("slot")})
        fee = "y" if cid in fees and (fees[cid] or {}).get("ok", True) else "n"
        tie = "y" if cid in ties else "n"
        rows.append(f"| {e['pos']} | {cid} | live | {len(pub)} | {fee} | {slots} | {tie} |")
    else:
        rows.append(f"| {e['pos']} | {cid} | **held**: {HELD.get(str(e['pos']), 'see phase reports')} | – | – | – | – |")

OUT.write_text("\n".join([
    "# Medical top 100: summary (Phase 54, the last batch)", "",
    f"Live: **{n_live} / 100**. AI $ for medical 1-100: vision ${usd:.4f} (cost ledger) + representative image set ${IMAGES:.3f} = **${usd + IMAGES:.2f}**.", "",
    "Columns: published sections; official fee (y/n); own-photo slots in Campus; NEET 2025 cut-off tie (Rank).", "",
    "| Pos | College | Status | Sections | Fee | Photo slots | Cut-off tie |", "|---|---|---|---|---|---|---|", *rows, ""]))
print(n_live, round(usd + IMAGES, 4))
