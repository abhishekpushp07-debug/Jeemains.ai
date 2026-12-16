"""Phase 50 (pocket a, REQ-1172/1173, Q-489/490): build the versioned NEET dataset from MCC's official CDN PDFs.

    cd /app/backend && nice python3 -m features.colleges.research.neet_build      # needs /tmp/neet/raw_<round>.json (mcc_tables.table_rows)

Rounds read: Round 1, Round 2, Round 3 (the revised = final list), Stray Vacancy, Special Stray. MBBS and BDS.
Every MCC institute named in a round's current-round column is kept (not only our colleges).
Short names: a later round's PDF prints the earlier round's institute by its short name in the same candidate's row; the
candidate's rank joins it to the full name (name + address) the earlier round's own PDF prints. Otherwise the name before
the address. Our colleges are tied to an institute by the institute Phase 48 read for them (letters-only prefix).
Output: data/colleges/neet/mcc_2025.json (rows: [institute, course, quota, category, round, closing rank, seats, page])."""
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

from features.colleges.research import mcc_tables as T

CDN = "https://cdnbbsr.s3waas.gov.in/s3e0f7a4d0ef9b84b83b693bbf3feb8e6e/uploads/"
ROUNDS = [  # key, label, raw file, source
    ("R1", "Round 1", "r1", CDN + "2025/08/20250813289226788.pdf"),
    ("R2", "Round 2", "r2", CDN + "2025/09/202509182057444522.pdf"),
    ("R3", "Round 3", "r3", CDN + "2025/10/202510231856675154.pdf"),
    ("STRAY", "Stray", "st", CDN + "2025/11/2025111596488171.pdf"),
    ("SPECIAL", "Special stray", "sst", CDN + "2025/12/202512231822103663.pdf"),
]
OUT = Path(__file__).resolve().parents[3] / "data" / "colleges" / "neet" / "mcc_2025.json"
RAW = Path("/tmp/neet")


def norm(s: str) -> str:
    return re.sub(r"[^a-z]", "", s.lower())


def inst_id(full: str) -> str:
    return "m" + hashlib.sha1(norm(full).encode()).hexdigest()[:10]


STATES = ["Andaman and Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chandigarh", "Chhattisgarh",
          "Dadra and Nagar Haveli", "Daman and Diu", "Delhi (NCT)", "Delhi", "Goa", "Gujarat", "Haryana", "Himachal Pradesh",
          "Jammu and Kashmir", "Jharkhand", "Karnataka", "Kerala", "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Manipur",
          "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana",
          "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal"]


def state_of(full: str) -> str | None:
    """The state MCC prints before the PIN code at the end of the address."""
    tail = full[-60:].lower()
    hit = [s for s in STATES if s.lower() in tail]
    return max(hit, key=len).replace("Delhi (NCT)", "Delhi") if hit else None


def fallback_short(full: str) -> str:
    parts = [p.strip() for p in full.split(",")]
    if len(parts) > 1 and len(parts[1]) <= 22 and not re.search(r"\d", parts[1]):
        return f"{parts[0]}, {parts[1]}"
    return parts[0]


def _bare(t: str) -> str:
    return re.sub(r"^[^\w]+|[^\w]+$", "", t).lower()


def wrap_fixer(raw: dict):
    """pdfplumber keeps a cell's line breaks; a name wrapped mid-word ("BASAIDARAP / UR") is joined back when the joined
    word is printed whole somewhere else in these PDFs and one half is not a word of its own."""
    words: set = set()
    for rows in raw.values():
        for _, cells in rows:
            for c in cells:
                for line in (c or "").split("\n"):
                    words.update(w.lower() for w in re.findall(r"\w+", line)[1:-1])  # whole words only: not a line's first or last

    def fix(s: str) -> str:
        lines = [x.strip() for x in (s or "").split("\n") if x.strip()]
        out = lines[0] if lines else ""
        for nxt in lines[1:]:
            a = (re.findall(r"\w+", out.split()[-1]) or [""])[-1] if out.split() and re.search(r"\w$", out) else ""
            b = (re.findall(r"^\w+", nxt) or [""])[0]
            glue = "" if a and b and (a + b).lower() in words and (a.lower() not in words or b.lower() not in words) else " "
            out = out + glue + nxt
        out = re.sub(r"\s+", " ", out).strip()
        # a last letter MCC's cell pushed onto its own line ("AGARTAL A", "AHMEDABA D"): joined to the word before it
        return re.sub(r"\b([A-Z]{5,}) ([A-Z])(?=,|$)", r"\1\2", out)
    return fix


def build() -> dict:
    raw = {r: json.load(open(RAW / f"raw_{f}.json")) for r, _, f, _ in ROUNDS}
    fix = wrap_fixer(raw)
    rows_of: dict = {}
    full_at: dict = {}  # (round, rank) -> the full institute name allotted in that round
    named: dict = {}  # round -> institutes named in that round's current column (MBBS)
    rounds_meta = []
    for key, label, _, src in ROUNDS:
        cand = []
        for page, cells in raw[key]:
            r = T.row(cells, key == "R1")
            if r:
                r["institute"] = fix(r["institute"])
                cand.append((page, r))
                if r["institute"] != "-":
                    full_at[(key, r["rank"])] = r["institute"]
                    if r["course"].upper() == "MBBS":
                        named.setdefault(key, set()).add(inst_id(r["institute"]))
        cl = T.closing(cand, label, src)
        rows_of[key] = cl
        rounds_meta.append({"key": key, "label": label, "source": src, "candidate_rows": len(cand), "closing_rows": len(cl)})
    # short names by the candidate's rank: R2's PDF prints R1's institute short (cells[3]); R3's prints R1 (cells[2]) and R2 (cells[6])
    short: dict = {}
    for page, cells in raw["R2"]:
        if len(cells) == 13 and cells[1].isdigit() and cells[3] != "-" and (f := full_at.get(("R1", int(cells[1])))):
            short.setdefault(f, fix(cells[3]))
    for page, cells in raw["R3"]:
        if len(cells) == 16 and cells[0].isdigit():
            for col, rk in ((2, "R1"), (6, "R2")):
                if cells[col] != "-" and (f := full_at.get((rk, int(cells[0])))):
                    short.setdefault(f, fix(cells[col]))
    # one name per quota: a quota printed with a line break in a later round ("Deemed/ Paid Seats Quota") is the same
    # quota as Round 1's (same letters); Round 1's spelling is kept
    canon: dict = {}
    for key, *_ in ROUNDS:
        for c in rows_of[key]:
            canon.setdefault(norm(c["quota"]), c["quota"])
    insts: dict = {}
    rows = []
    for key, *_ in ROUNDS:
        for c in rows_of[key]:
            iid = inst_id(c["institute"])
            insts.setdefault(iid, {"id": iid, "name": short.get(c["institute"]) or fallback_short(c["institute"]), "full": c["institute"],
                                   "state": state_of(c["institute"]), "short_from": "MCC later-round list" if c["institute"] in short else "name before the address"})
            rows.append([iid, c["course"], canon[norm(c["quota"])], c["category"], key, c["closing_rank"], c["seats_allotted"], c["page"]])
    for m in rounds_meta:
        n = named.get(m["key"], set())  # every institute printed in this round's current column for an MBBS candidate
        have = {r[0] for r in rows if r[4] == m["key"] and r[1] == "MBBS"}
        m["mbbs_institutes_named"] = len(n)
        m["mbbs_institutes_with_closing"] = len(have & n)
        m["coverage_pct"] = round(100 * len(have & n) / len(n), 1) if n else None
    return {"format": "neet-mcc.v1", "version": "2025.2", "year": 2025, "built_on": dt.date.today().isoformat(),
            "rule": "Closing rank = the highest NEET AIR allotted in that round, per institute + course + quota + category. "
                    "A category counts non-PwD candidates; PwD candidates (PwD seat, or a PwD candidate on any seat) are their own "
                    "'<category>-PwD' row (the Phase 43a rule). Read from each page's table; every closing row is re-found on its page.",
            "rounds": rounds_meta, "institutes": sorted(insts.values(), key=lambda i: i["name"].lower()), "rows": rows}


# Ties checked by hand when Phase 48's Round 1 line reader found no row for a college: our college -> MCC's own name
MANUAL_TIES = {
    "kasturba-medical-college-manipal": "Kasturba Medical College, Manipal Univ., Manipal",  # Phase 54: unique MCC name (Manipal, not Mangalore)
    "chettinad-academy-of-research-and-education-kelambakkam-chen": "Chettinad Hos. and Res. Inst., Kancheepuram",  # Phase 54: MCC/NMC say Kancheepuram; Kelambakkam is in Chengalpattu district, carved out of Kanchipuram (2019)
    "seth-gs-medical-college-and-kem-hospital-mumbai": "SETH G.S. MEDICAL COLLEGE, MUMBAI",  # Phase 53: unique MCC name
    "lokmanya-tilak-municipal-medical-college-and-general-hospita": "LOKMANYA TILAK MUNICIPAL M C,MUMBAI",  # Phase 53: unique MCC name  # Phase 51: MCC abbreviates it; NMC's seat matrix row WB/014/G/1 is the same institute in Kolkata
    "institute-of-post-graduate-medical-education-and-research-ko": "INST OF PG MED EDU & RESEARCH,KOLKATA",
    # Phase 52: the MCC institute name is the only medical (not dental) one naming the college + its city (checked by hand)
    "aligarh-muslim-university": "Jawaharlal Nehru Medical College, AMU,ALIGARH",
    "kasturba-medical-college-mangalore-mangaluru": "Kasturba Medical College, Manipal Univ., Mangalore",
    "jss-medical-college-mysore-mysuru": "JSS Medical College, Mysuru",
    "sawai-man-singh-medical-college-jaipur": "S.M.S. MEDICAL COLLEGE, JAIPUR",
    "mahatma-gandhi-medical-college-and-research-institute-puduch": "Mahatma Gandhi Medical College, Pondicherry",
    "b-j-medical-college-ahmadabad": "B.J. MEDICAL COLLEGE, AHMEDABAD",
    "osmania-medical-college-hyderabad": "Osmania Medical College Koti",
    "govt-medical-college-and-hospital-chandigarh": "GOVERNMENT MEDICAL COLLEGE AND HOSPITAL, CHANDIGAR",
}


def tie_colleges(data: dict) -> dict:
    """Our live medical colleges -> their MCC institute (the one Phase 48 read for them in Round 1)."""
    from features.colleges import pocket as P
    meds = json.load(open(Path(__file__).resolve().parents[3] / "data/colleges/lists/medical_top200.json"))["colleges"]
    by_norm = {norm(i["full"]): i["id"] for i in data["institutes"]}
    out = {}
    import os
    from pymongo import MongoClient
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[3] / ".env")
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    live = set(db["college_stories"].distinct("college_id", {"live": True})) | set(db["college_sections"].distinct("college_id", {"live": True}))
    for e in meds[:100]:  # Phase 52: medical 26-50 too
        if e.get("id") not in live or e["id"].startswith("test-"):
            continue
        m = P._mcc_rows({**e, "list": "medical_top200"}, "medical")
        if m.get("status") != "ok" or not m.get("rows"):
            continue
        k = norm(m["rows"][0]["institute"])
        hits = [iid for n, iid in by_norm.items() if n.startswith(k[:28]) or k.startswith(n[:28])]
        if len(hits) == 1:
            out[e["id"]] = hits[0]
    for cid, name in MANUAL_TIES.items():
        hit = [i["id"] for i in data["institutes"] if i["name"] == name]
        if cid in live and len(hit) == 1:
            out.setdefault(cid, hit[0])
    return out


def main() -> int:
    data = build()
    data["colleges"] = tie_colleges(data)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print(json.dumps({"rounds": data["rounds"], "institutes": len(data["institutes"]), "rows": len(data["rows"]), "colleges": len(data["colleges"])}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
