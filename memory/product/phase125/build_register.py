"""Phase 125: register.md (Hinglish, per state: found / blocked / missing + the exact document to look for), the internal
cross-check hints table (REQ-12506: aggregator figures, never served) and the privacy scan of the repo derivatives
(Q-12502). Run after intake.py:  cd /app/backend && python3 /app/memory/product/phase125/build_register.py"""
import json
import os
import re
from collections import defaultdict

from pymongo import MongoClient

D = "/app/memory/product/phase125"
reg = json.load(open(f"{D}/register.json"))
NAMES = {"BR": "Bihar (BCECEB)", "KL": "Kerala (CEE)", "WB": "West Bengal (WBMCC)", "TN": "Tamil Nadu (Selection Committee)", "MH": "Maharashtra (CET Cell / DMER)",
         "KA": "Karnataka (KEA)", "GJ": "Gujarat (ACPUGMEC)", "MP": "Madhya Pradesh (DME)", "UP": "Uttar Pradesh (DGME)", "RJ": "Rajasthan", "PB": "Punjab (BFUHS)"}
LOOK = {  # the exact official document still to find, per state (owner can upload it; see ingest.md)
    "KA": "cetonline.karnataka.gov.in → UGNEET 2025 → 'UGNEET-2025 Medical Round 1/2/3 Cut-off ranks' (English) ya 'Final Seat Allotment List' PDFs. Pod se KEA timeout hota hai; owner ki upload chahiye.",
    "GJ": "medadmgujarat.org → UG 2025 → 'Round 1..6 Last Merit Rank (MOP-wise)' PDF (r1_last_merit_mopwise.pdf …) aur 'Institute-wise admission' PDF. ncode.in host pod/crawl dono se nahi khula.",
    "MP": "dme.mponline.gov.in → DME UG Counselling 2025 → 'Round 1 Allotment Result' aur 'Opening/Closing rank' PDF (Final result PDF mil gaya hai; cut-off list nahi).",
    "UP": "upneet.gov.in → UG 2025 → 'Round 1 Seat Allotment Result / Cut-off (MBBS/BDS)' PDF. Abhi sirf web pages mile, aur unme 2026 cycle dikhta hai.",
    "WB": "wbmcc.nic.in → UG Medical Archive 2025 → 'State Quota Round 1/2/3 Provisional Allotment Result' PDF (3 rounds mil gaye; 'Mop-up / Stray' bacha).",
    "MH": "cetcell.mahacet.org / medical2025.mahacet.org → 'NEET UG 2025 State Quota CAP Round 1–4 Selection List + Cut-off' PDFs (R1 SellList + merit mil gaye; R2–R4 bache).",
    "TN": "tnmedicalselection.net → 2025-26 → 'Government Quota Round 1/2/3 Allotment (MBBS/BDS)' PDFs mil gaye; 'Cut-off marks / rank (category-wise)' PDF bacha.",
    "KL": "cee.kerala.gov.in/keam2025 → 'MBBS Last Rank (Phase 1/2/3)' mil gaye; Phase 4 / stray ka 'Last Rank' PDF bacha.",
    "BR": "bceceboard.bihar.gov.in → UGMAC25 → R1+R2 SOCRANK / TOCRANK / SVR mil gaye; Round 3 / Mop-up 'OCRANK' PDF bacha.",
    "RJ": "rajmedical.org / medicaleducation.rajasthan.gov.in → 'NEET UG 2025 State Quota Round 1 Allotment / Cut-off' PDF. Abhi kuch nahi mila.",
    "PB": "bfuhs.ac.in → MBBS/BDS 2025 → 'Round 1 Result / Cut-off (state quota)' PDF. Sirf home page mila.",
}
by = defaultdict(list)
for f in reg["files"]:
    by[f.get("state") or "non-official"].append(f)
L = ["# Phase 125 register: NEET UG 2025 state quota ki official files", "",
     "Har official URL teen tareeke se try hua: pod → server crawl tool → Wayback (exact URL). Har mili file ka SHA-256, bytes, pages, aur 2025 cycle (file ke andar ke text se) `register.json` me hai. Originals private Object Storage (`research-cache/state-quota-2025/<STATE>/`) me hain; repo me sirf yeh register hai. Aggregator ke numbers kabhi student ko nahi dikhte.", "",
     "| State | Mili (fetched) | Ruki (failed / OCR) | Reject / duplicate | Kya bacha hai: owner kya dhoondhe |", "|---|---|---|---|---|"]
for st in sorted(by, key=lambda s: (s == "non-official", s)):
    fs = by[st]
    ok = [f for f in fs if f["outcome"] == "fetched" and f.get("pdf")]
    pages = [f for f in fs if f["outcome"] == "fetched" and not f.get("pdf")]
    bad = [f for f in fs if f["outcome"] in ("failed", "needs_ocr")]
    rej = [f for f in fs if f["outcome"] in ("rejected", "duplicate")]
    kinds = ", ".join(sorted({f"{f['doc_type']}" for f in ok})) or "-"
    L.append(f"| {NAMES.get(st, st)} | {len(ok)} PDF ({kinds}){f' + {len(pages)} page' if pages else ''} | {len(bad)} | {len(rej)} | {LOOK.get(st, '-')} |")
L += ["", "## Har file", "", "| State | Outcome | Doc | Round | Pages | Rank printed | SHA-256 (12) | URL / reason |", "|---|---|---|---|---|---|---|---|"]
for f in reg["files"]:
    L.append(f"| {f.get('state') or '-'} | {f['outcome']} | {f.get('doc_type') or '-'} | {f.get('round') or '-'} | {f.get('pages') or '-'} | {', '.join(f.get('rank_type_printed') or []) or '-'} | "
             f"{(f.get('sha256') or '')[:12] or '-'} | {f['url']}{' · ' + f['reason'] if f.get('reason') else ''} |")
open(f"{D}/register.md", "w").write("\n".join(L) + "\n")

# REQ-12506: the owner's aggregator-built ranges as an internal hints table (flags only; never served by any API)
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
txt = open(f"{D}/owner_uploads/claude_closing_rank_ranges_11_states.txt", errors="ignore").read()
state, rows = None, []
SN = {"bihar": "BR", "kerala": "KL", "west bengal": "WB", "tamil nadu": "TN", "maharashtra": "MH", "karnataka": "KA", "gujarat": "GJ", "madhya pradesh": "MP",
      "uttar pradesh": "UP", "rajasthan": "RJ", "punjab": "PB", "delhi": "DL", "haryana": "HR", "telangana": "TG", "andhra": "AP", "odisha": "OD"}
for ln in txt.splitlines():
    low = ln.lower().strip()
    for k, v in SN.items():
        if low.startswith(k) or re.match(rf"^\d+[.)]?\s*{k}", low):
            state = v
    if state and re.search(r"\d[\d,]{2,}", ln):
        rows.append({"state": state, "line": re.sub(r"\s+", " ", ln.strip())[:300], "source": "owner_pdf:claude_closing_rank_ranges_11_states", "served": False})
db["sq2025_hints"].delete_many({"source": "owner_pdf:claude_closing_rank_ranges_11_states"})
if rows:
    db["sq2025_hints"].insert_many(rows)
print("hints", len(rows), "states", sorted({r["state"] for r in rows}))

# Q-12502: no candidate names / roll numbers in any repo derivative (register.json / register.md / manifests)
bad = 0
for p in ("register.json", "register.md"):
    t = open(f"{D}/{p}").read()
    shas = {f["sha256"][:12] for f in reg["files"] if f.get("sha256")}  # an all-digit sha256 prefix is a file hash, not an id (P127)
    bad += len([m for m in re.finditer(r"\broll\s*(no|number)\s*[:\-]?\s*\d{5,}|(?<![/\-\w])\d{9,12}(?![\w.])", t) if m.group(0) not in shas])  # file names (…/2025061472.pdf) are not ids
print("privacy hits", bad)
