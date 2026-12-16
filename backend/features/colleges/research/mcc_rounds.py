"""Phase 50 (pocket a): MCC NEET-UG 2025 LATER-ROUND results (Round 2 / Round 3 / Stray) -> closing ranks.

A later-round result PDF lists every candidate with BOTH rounds side by side (13 columns, "-" when empty):
SNo, Rank, R1 Quota, R1 Institute, R1 Course, R1 Remarks, R2 Quota, R2 Institute, R2 Course, Allotted Category,
Candidate Category, Option No, R2 Remarks. This round's closing rank = the highest rank ALLOTTED IN THIS ROUND (the
last 7 cells: "Fresh Allotted" / "Upgraded"), per institute (its name on the row line) + course + quota + category,
with the same PwD rule as Round 1 (mcc.parse): PwD candidates / PwD seats get their own "<category>-PwD" row.
Every row used is re-found in the PDF text (rank + quota + institute on one line). Read-only, no AI."""
import re

from features.colleges.research import mcc, net

COURSE = re.compile(r"^(MBBS|BDS|B\.?Sc\.? ?Nursing)$", re.I)
TAKEN = re.compile(r"fresh allot|upgrad|allotted", re.I)
WRAPPED_QUOTA = {"Open": "Open Seat", "All": "All India"}  # Round 3: "Open / Seat / Quota", "All / India" wrap
REMARK_WORD = re.compile(r"^(not|reported|did|no|upgraded|fresh|allotted|retained|seat|choice)\b", re.I)
NOT_TAKEN = re.compile(r"not\s+allot|cancel|surrender|withdraw|vacat|did not|no upgrad", re.I)


def parse(text: str, source: str, round_name: str, course: str = "MBBS") -> dict:
    lines = text.splitlines()
    no_sno = any(re.match(r"^\s*Rank\s{2,}Allotted", l) for l in lines)  # Round 3 lists start with the rank (no SNo)
    rowline = re.compile(r"^\s*(\d+)\s{2,}\S") if no_sno else mcc.ROWLINE
    rows, problems = [], []
    for line in lines:
        if not rowline.match(line):
            continue
        cells = [c for c in re.split(r"\s{2,}", line.strip()) if c]
        head = [c for c in re.split(r"\s+", cells[0]) + cells[1:] if c]
        if no_sno:
            head = ["0"] + head  # the same cell positions as the SNo layout
        if len(head) < 9 or not (head[0].isdigit() and head[1].isdigit()):
            problems.append({"line": line.strip()[:160], "problem": "row does not read cleanly"})
            continue
        q, inst, crs, cat, cand, opt, rem = head[-7:]
        if q == "-":
            continue  # nothing allotted to this candidate in this round
        if REMARK_WORD.match(q):  # an earlier round's remark split into cells: the columns are shifted, not used
            problems.append({"line": line.strip()[:160], "problem": "columns shifted (a remark in the quota column)"})
            continue
        if not COURSE.match(crs) or not opt.isdigit():
            problems.append({"line": line.strip()[:160], "problem": "this round's columns do not read cleanly"})
            continue
        if not (re.search(rf"(^|\s){head[1]}\s", line) and q in line and inst in line):
            problems.append({"line": line.strip()[:160], "problem": "not re-found on its line"})
            continue
        q = WRAPPED_QUOTA.get(q, q)  # a quota name that wraps onto the next lines: its first word on the row line
        rows.append({"rank": int(head[1]), "quota": q, "institute": inst, "course": crs, "category": cat, "candidate_category": cand, "remarks": rem})
    groups: dict = {}
    for r in rows:
        if course and r["course"].lower() != course.lower():
            continue
        if not TAKEN.search(r["remarks"]) or NOT_TAKEN.search(r["remarks"]):
            continue
        pwd = bool(re.search(r"pwd|ph\b", f"{r['category']} {r['candidate_category']}", re.I))
        seat = re.sub(r"[\s-]*(PwD|PH)\b", "", r["category"], flags=re.I).strip() or r["category"]
        k = (re.sub(r"\s+", " ", r["institute"]).lower(), r["course"], r["quota"], f"{seat}-PwD" if pwd else seat)
        g = groups.setdefault(k, {"institute": r["institute"], "closing_rank": 0, "seats_allotted_this_round": 0, "pwd": pwd})
        g["seats_allotted_this_round"] += 1
        g["closing_rank"] = max(g["closing_rank"], r["rank"])
    out = [{"institute": v.pop("institute"), "course": k[1], "quota": k[2], "category": k[3], **v, "round": round_name, "source": source}
           for k, v in sorted(groups.items())]
    return {"source": source, "round": round_name, "rows_allotted_this_round": len(rows), "closing_ranks": out,
            "problems_count": len(problems), "problems": problems[:50]}


def read(url: str, round_name: str, **kw) -> dict:
    try:
        data, meta = net.fetch(url)
    except net.Unreachable as e:
        return {"source": url, "round": round_name, "status": "unreachable", "problem": e.reason}
    return {"status": "ok", "fetched_on": meta["fetched_on"], **parse(mcc.pdf_text(data), url, round_name, **kw)}
