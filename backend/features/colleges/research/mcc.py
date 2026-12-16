"""Phase 42b (REQ-1020): AIQ closing ranks from an official MCC allotment PDF (CLI only).

    python -m features.colleges.research.mcc URL_OR_PDF [--course MBBS] [--quota "All India"] [--college "AIIMS"] [--out FILE]

Reads the MCC "NEET-UG Counselling Seats Allotment" result (columns: SNo, Rank, [RollNo, in the 2026 lists], Allotted
Quota, Allotted Institute, Course, Allotted Category, Candidate Category, Remarks). AIQ = the "All India" quota (15% of
state government seats) and the "Open Seat Quota" (AIIMS / JIPMER, all-India seats); --quota picks one exact quota and
--quota any keeps every quota. For each institute + course + quota + allotted
category it gives the closing rank: the highest NEET rank allotted to that SEAT (quota + seat category) in that
round, whoever got it (a PwD candidate on an Open seat counts for Open), the way MCC / JoSAA publish opening and
closing ranks; the rank below it (next_highest: a big gap is worth a look by hand) and how many seats were allotted, with the PDF URL and its own title ("... Allotment -2025 Round 1") as source. Only rows whose rank (roll
number) and quota stand on one line of the PDF text are used (each is re-found in the text before it counts); a line
that looks like a row but does not read cleanly is reported, never guessed. --college keeps institutes whose name
contains that text. PDF text: pdftotext (poppler-utils) -layout. URLs go through net.py (cached, polite)."""
import re
import sys
from pathlib import Path

from features.colleges.research import net
from features.colleges.research.nirf import pdf_text

ROWLINE = re.compile(r"^\s*(\d+)\s+(\d+)\s+(?:\d{6,12}\s+)?\S")
AIQ = ("all india", "open seat quota")
SKIPLINE = re.compile(r"Page No\.|NEET-UG Counselling|^\s*SNo\s|Category\s+Category|^\s*$")
TAKEN = re.compile(r"allot|upgrad|retain", re.I)
NOT_TAKEN = re.compile(r"not\s+allot|cancel|surrender|withdraw|vacat", re.I)


def parse(text: str, source: str, course: str | None = None, quota: str | None = None, college: str | None = None) -> dict:
    title = next((re.sub(r"\s+", " ", l).strip() for l in text.splitlines() if "Seats Allotment" in l), None)
    roll = any(re.search(r"^\s*SNo\s+Rank\s+Roll", l) for l in text.splitlines())  # 2026 lists have a RollNo column, 2025 not
    n = 3 if roll else 2
    # the quota names, from the PDF's own "Quota Abbrevation" table: a row whose quota and institute run together
    # ("Open Seat Quota JIPMER ...") is split at a name the PDF itself lists, never at a guess
    qa = text.find("Quota Abbrevation")
    qz = text.find("Category Abbrevations", qa)
    names = sorted({m.group(1).strip() for m in re.finditer(r"^\s*[A-Z]{2}\s{2,}(\S.*?)\s*$", text[qa:qz] if qa >= 0 and qz > qa else "", re.M)}, key=len, reverse=True)
    rows, problems, cur = [], [], None
    for line in text.splitlines():
        m = ROWLINE.match(line)
        if m:
            cells = [c for c in re.split(r"\s{2,}", line.strip()) if c]
            head = re.split(r"\s+", cells[0]) + cells[1:]  # "1    31235" can fall in one cell
            head = [c for c in head if c]
            if len(head) == n + 5:  # quota + institute in one cell: split at a quota name from the PDF's table
                q = next((x for x in names if head[n].startswith(x + " ")), None)
                if q:
                    head[n:n + 1] = [q, head[n][len(q):].strip()]
            if len(head) < n + 6 or not all(x.isdigit() for x in head[:n]):
                problems.append({"line": line.strip()[:160], "problem": "row does not read cleanly"})
                cur = None
                continue
            q = head[n]
            cur = {"sno": int(head[0]), "rank": int(head[1]), "roll": head[2] if roll else None, "quota": q, "institute": " ".join(head[n + 1:-4]), "course": head[-4], "key": " ".join(head[n + 1:-4]),
                   "category": head[-3], "candidate_category": head[-2], "remarks": head[-1], "line": line}
            rows.append(cur)
        elif cur and not SKIPLINE.search(line):
            # Phase 43b: a category that wraps ("Open" / "PwD" under it, far right) belongs to the category columns, by column
            tail = list(re.finditer(r"(?<=\s{2})(PwD|PH)\b", line))
            if tail and re.fullmatch(r"(\s*(PwD|PH))+\s*", line[tail[0].start():]):
                row = cur["line"]
                cat_col, cand_col = row.rfind(cur["category"], 0, row.rfind(cur["candidate_category"])), row.rfind(cur["candidate_category"])
                for t in tail:
                    k = "category" if abs(t.start() - cat_col) <= abs(t.start() - cand_col) else "candidate_category"
                    cur[k] += " " + t.group(1)
                line = line[:tail[0].start()]
            if line.strip():
                cur["institute"] += " " + re.sub(r"\s+", " ", line.strip())  # the institute's name wraps onto the next lines
        else:
            cur = None
    # every row re-found in the text: its rank, roll number and quota on one line
    lines = set(text.splitlines())
    ok = []
    for r in rows:
        line = r.pop("line")
        roll_re = rf"{r['roll']}\s+" if r["roll"] else ""
        if line in lines and re.search(rf"\b{r['rank']}\s+{roll_re}{re.escape(r['quota'])}\s", line) and r["key"] in re.sub(r"\s+", " ", line):
            ok.append(r)
        else:
            problems.append({"line": line.strip()[:160], "problem": "not re-found in the PDF text"})
    groups: dict = {}
    for r in ok:
        if (quota or "").lower() != "any" and (r["quota"].lower() != quota.lower() if quota else r["quota"].lower() not in AIQ):
            continue
        if course and r["course"].lower() != course.lower():
            continue
        if college and college.lower() not in r["institute"].lower():
            continue
        if not TAKEN.search(r["remarks"]) or NOT_TAKEN.search(r["remarks"]):
            continue
        # Phase 43a (CTO): a category's closing rank counts non-PwD candidates only; PwD candidates (on a PwD seat or a
        # PwD candidate on any seat) get their own row "<category>-PwD", the way MCC publishes horizontal PwD reservation
        pwd = bool(re.search(r"pwd|ph\b", f"{r['category']} {r['candidate_category']}", re.I))
        seat = re.sub(r"[\s-]*(PwD|PH)\b", "", r["category"], flags=re.I).strip() or r["category"]
        cat = f"{seat}-PwD" if pwd else seat
        k = (re.sub(r"\s+", " ", r["key"]).lower(), r["course"], r["quota"], cat)  # one institute = its name on the row line
        g = groups.setdefault(k, {"institute": r["institute"], "closing_rank": 0, "next_highest": None, "seats_allotted": 0, "seat_category": r["category"], "pwd": pwd})
        g["seats_allotted"] += 1  # by the allotted seat (quota + seat category), whoever holds it
        if r["rank"] > g["closing_rank"]:
            g["next_highest"], g["closing_rank"] = (g["closing_rank"] or None), r["rank"]
        elif g["next_highest"] is None or r["rank"] > g["next_highest"]:
            g["next_highest"] = r["rank"]
    out = [{"institute": v.pop("institute"), "course": k[1], "quota": k[2], "category": k[3], **v, "round": title, "source": source}
           for k, v in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[1]["closing_rank"]))]
    return {"source": source, "title": title, "rows_read": len(rows), "rows_verified": len(ok), "closing_ranks": out,
            "problems_count": len(problems), "problems": problems[:100]}  # rows not used (first 100 shown)


def read(where: str, **kw) -> dict:
    if re.match(r"https?://", where):
        try:
            data, meta = net.fetch(where)
        except net.Unreachable as e:
            return {"source": where, "status": "unreachable", "problem": e.reason}
        res = parse(pdf_text(data), where, **kw)
        return {"status": "ok", "fetched_on": meta["fetched_on"], **res}
    return {"status": "ok", **parse(pdf_text(Path(where).read_bytes()), str(where), **kw)}


def main(argv: list) -> int:
    if not argv or "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0 if argv else 2
    opt = lambda k: argv[argv.index(k) + 1] if k in argv else None
    res = read(argv[0], course=opt("--course"), quota=opt("--quota"), college=opt("--college"))
    net.out(res, opt("--out"))
    return 0 if res["status"] == "ok" and res.get("closing_ranks") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
