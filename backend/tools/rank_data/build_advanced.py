"""Builds backend/rank_data/jee_adv_2026.json.gz for the Rank tab's JEE Advanced tools (IIT seats only).

Official sources:
  * JoSAA 2026 opening/closing ranks of the IITs, rounds 1-5   josaa.admissions.nic.in/Applicant/SeatAllotmentResult/CurrentORCR.aspx
  * JoSAA 2025 final round closing ranks (the trend)          josaa.admissions.nic.in/applicant/seatmatrix/openingclosingrankarchieve.aspx
  * JEE (Advanced) 2026 Joint Implementation Committee Report  jeeadv.ac.in : sections 6.8-6.13 "Aggregate Total Marks
    with Different Ranks" (every 100th rank and its total marks, for the common list and each category / PwD list)

Usage:  python build_advanced.py fetch <raw_dir>                 # about 3 minutes
        python build_advanced.py build <raw_dir> <report.pdf>
"""
import gzip, json, re, sys
from pathlib import Path

from build_rank_data import JOSAA, P, SEAT, _hidden, _rows, norm, rank_value, split_program, branch_group

ARCHIVE = "https://josaa.admissions.nic.in/applicant/seatmatrix/openingclosingrankarchieve.aspx"
OUT = Path(__file__).resolve().parents[2] / "rank_data" / "jee_adv_2026.json.gz"
ROUNDS = 5
IITS = [  # distinctive piece of the JoSAA name -> short name, city, state
    ("bhubaneswar", "IIT Bhubaneswar", "Bhubaneswar", "Odisha"), ("bombay", "IIT Bombay", "Mumbai", "Maharashtra"),
    ("mandi", "IIT Mandi", "Mandi", "Himachal Pradesh"), ("delhi", "IIT Delhi", "New Delhi", "Delhi"),
    ("indore", "IIT Indore", "Indore", "Madhya Pradesh"), ("kharagpur", "IIT Kharagpur", "Kharagpur", "West Bengal"),
    ("hyderabad", "IIT Hyderabad", "Hyderabad", "Telangana"), ("jodhpur", "IIT Jodhpur", "Jodhpur", "Rajasthan"),
    ("kanpur", "IIT Kanpur", "Kanpur", "Uttar Pradesh"), ("madras", "IIT Madras", "Chennai", "Tamil Nadu"),
    ("gandhinagar", "IIT Gandhinagar", "Gandhinagar", "Gujarat"), ("patna", "IIT Patna", "Patna", "Bihar"),
    ("roorkee", "IIT Roorkee", "Roorkee", "Uttarakhand"), ("dhanbad", "IIT (ISM) Dhanbad", "Dhanbad", "Jharkhand"),
    ("ropar", "IIT Ropar", "Rupnagar", "Punjab"), ("varanasi", "IIT (BHU) Varanasi", "Varanasi", "Uttar Pradesh"),
    ("guwahati", "IIT Guwahati", "Guwahati", "Assam"), ("bhilai", "IIT Bhilai", "Bhilai", "Chhattisgarh"),
    ("goa", "IIT Goa", "Goa", "Goa"), ("palakkad", "IIT Palakkad", "Palakkad", "Kerala"),
    ("tirupati", "IIT Tirupati", "Tirupati", "Andhra Pradesh"), ("jammu", "IIT Jammu", "Jammu", "Jammu & Kashmir"),
    ("dharwad", "IIT Dharwad", "Dharwad", "Karnataka"),
    ("science, bangalore", "IISc Bengaluru", "Bengaluru", "Karnataka"),  # JoSAA lists IISc's BS with the IITs (JEE Advanced rank)
]
# The report prints these six lists (6.8-6.13); category-PwD lists (GEN-EWS-PwD, ...) are not printed, so those
# ranks are taken from the student's rank card.
LISTS = ["CRL", "GEN-EWS", "OBC-NCL", "SC", "ST", "CRL-PwD"]


def _post_all(s, url, h, picks):
    values = {}
    for name, value in picks:
        values[P + name] = value
        h = s.post(url, data={**_hidden(h), **values, "__EVENTTARGET": P + name, "__EVENTARGUMENT": ""}, timeout=180).text
    return _rows(s.post(url, data={**_hidden(h), **values, "__EVENTTARGET": "", "__EVENTARGUMENT": "", P + "btnSubmit": "Submit"}, timeout=300).text)


def fetch(raw):
    import requests
    raw.mkdir(parents=True, exist_ok=True)
    for r in range(1, ROUNDS + 1):
        s = requests.Session()
        s.headers["User-Agent"] = "Mozilla/5.0"
        rows = _post_all(s, JOSAA, s.get(JOSAA, timeout=60).text,
                         [("ddlroundno", str(r)), ("ddlInstype", "IIT"), ("ddlInstitute", "ALL"), ("ddlBranch", "ALL"), ("ddlSeattype", "ALL")])
        json.dump(rows, open(raw / f"iit_r{r}.json", "w"))
        print("JoSAA 2026 IIT round", r, len(rows))
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0"
    h = s.get(ARCHIVE, timeout=60).text
    h = s.post(ARCHIVE, data={**_hidden(h), P + "ddlYear": "2025", "__EVENTTARGET": P + "ddlYear", "__EVENTARGUMENT": ""}, timeout=180).text
    m = re.search(r'<select[^>]*name="%s"[^>]*>(.*?)</select>' % re.escape(P + "ddlroundno"), h, re.S)
    last = max(int(v) for v in re.findall(r'value="(\d+)"', m.group(1)))
    rows = _post_all(s, ARCHIVE, h, [("ddlYear", "2025"), ("ddlroundno", str(last)), ("ddlInstype", "IIT"), ("ddlInstitute", "ALL"),
                                     ("ddlBranch", "ALL"), ("ddlSeatType", "ALL")])
    json.dump({"round": last, "rows": rows}, open(raw / "iit_2025_final.json", "w"))
    print("JoSAA 2025 IIT round", last, len(rows))


def report_lists(pdf_path):
    """Sections 6.8-6.13: every 100th rank of each list and its aggregate marks -> {list: [[rank, marks], ...]}."""
    import pdfplumber
    head = re.compile(r'Aggregate Total Marks with Different Ranks in (.+)$')
    out, cur = {}, None
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages[20:34]:
            for line in (page.extract_text() or "").splitlines():
                m = head.search(line.strip())
                if m:
                    name = m.group(1).strip()
                    cur = name if name in LISTS else None
                    if cur:
                        out[cur] = []
                    continue
                toks = line.split()
                if cur and toks and len(toks) % 2 == 0 and all(t.isdigit() for t in toks):
                    out[cur] += [[int(toks[i]), int(toks[i + 1])] for i in range(0, len(toks), 2)]
                elif cur and re.match(r'^\d+(\.\d+)* ', line) and not toks[0].isdigit():
                    cur = None
    for k in out:
        out[k].sort()
    missing = [k for k in LISTS if not out.get(k)]
    if missing:
        raise SystemExit(f"report lists missing: {missing}")
    return out


def iit_of(name):
    low = norm(name).lower()
    if not low.startswith(("indian institute of technology", "indian institute of science")) or "information" in low:
        return None
    hits = [m for m in IITS if m[0] in low]
    return hits[0] if len(hits) == 1 else None


def build(raw, pdf_path):
    insts, inst_ix, progs, prog_ix, seats, unknown = [], {}, [], {}, {}, set()
    for r in range(1, ROUNDS + 1):
        for row in json.load(open(raw / f"iit_r{r}.json")):
            if len(row) < 7 or row[0] == "Institute":
                continue
            meta, seat = iit_of(row[0]), SEAT.get(row[3])
            if not meta:
                unknown.add(norm(row[0]))
                continue
            if row[2] != "AI" or not seat:
                continue
            base, degree = split_program(row[1])
            if base is None:
                continue
            if meta[1] not in inst_ix:
                inst_ix[meta[1]] = len(insts)
                insts.append({"name": norm(row[0]), "short": meta[1], "city": meta[2], "state": meta[3], "kind": meta[1].split()[0]})
            key = (inst_ix[meta[1]], base, degree)
            if key not in prog_ix:
                prog_ix[key] = len(progs)
                progs.append({"inst": key[0], "name": base, "degree": degree, "group": branch_group(base)})
            skey = (prog_ix[key], "AI", seat[0], seat[1], int(row[4].startswith("Female")))
            cells = seats.setdefault(skey, [[None, None] for _ in range(ROUNDS)])
            cells[r - 1] = [rank_value(row[5]), rank_value(row[6])]
    prev = json.load(open(raw / "iit_2025_final.json"))
    y25 = {}
    for row in prev["rows"]:
        if len(row) < 7 or row[0] == "Institute":
            continue
        meta, seat = iit_of(row[0]), SEAT.get(row[3])
        if not meta or not seat or row[2] != "AI" or meta[1] not in inst_ix:
            continue
        base, degree = split_program(row[1])
        prog = prog_ix.get((inst_ix[meta[1]], base, degree))
        close = rank_value(row[6])
        if prog is not None and close:
            y25[(prog, "AI", seat[0], seat[1], int(row[4].startswith("Female")))] = close
    lists = report_lists(pdf_path)
    rows = [[*k, [c for c in cells], y25.get(k)] for k, cells in seats.items() if any(c[1] for c in cells)]
    data = {
        "exam": "adv", "name": "JEE Advanced", "year": 2026, "max_marks": 360, "rounds": [f"R{i}" for i in range(1, ROUNDS + 1)],
        "trend_label": f"JoSAA 2025 R{prev['round']}", "institutes": insts, "programs": progs, "seats": rows, "lists": lists,
        "sources": [
            {"label": "JoSAA 2026 opening & closing ranks (IITs), Round 1-5", "url": JOSAA},
            {"label": "JoSAA 2025 final round (trend)", "url": ARCHIVE},
            {"label": "JEE (Advanced) 2026 report: marks vs rank, every list", "url": "https://jeeadv.ac.in"},
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT, "wt", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))
    print(f"IITs {len(insts)}, programs {len(progs)}, seats {len(rows)}, with 2025 trend {sum(1 for r in rows if r[-1])}")
    print("lists", {k: (len(v), v[0], v[-1]) for k, v in lists.items()})
    if unknown:
        print("skipped institutes:", sorted(unknown))


if __name__ == "__main__":
    step, raw = sys.argv[1], Path(sys.argv[2])
    fetch(raw) if step == "fetch" else build(raw, sys.argv[3])
