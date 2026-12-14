"""Phase 31 (REQ-803): a college's cut offs straight from our Rank data, by the Rank tools' own functions, so the numbers
are the tools' answers: JEE Main / COMEDK / BITSAT from Cut off (college-wise), JEE Advanced / WBJEE from their college
list, for each category (gender-neutral, no PwD; JEE Main without a home state = Other State / All India seats).
COMEDK's official per-course fees (seat matrix & fee PDF) come along for the Fees section's fallback."""
from functools import lru_cache

from features.rank import comedk as ck
from features.rank import jee_cutoff as jc
from features.rank import x_seats as xs

JEE_CATS = ["GEN", "EWS", "OBC-NCL", "SC", "ST"]
YEAR = 2026
LABEL = {"jee": "JEE Main", "adv": "JEE Advanced", "wb": "WBJEE", "comedk": "COMEDK", "bitsat": "BITSAT"}


def _src(exam: str) -> list:
    if exam in ("adv", "wb"):
        m = xs.exam_of(exam).meta()
        return [s["url"] for s in m["sources"]]
    if exam == "comedk":
        return [s["url"] for s in ck.meta()["sources"]]
    from features.rank import jee_main as jm
    if exam == "jee":
        return [s["url"] for s in jm.meta()["sources"]]
    from features.rank import bitsat as rb
    return [rb.SOURCE] if isinstance(rb.SOURCE, str) else [s["url"] for s in rb.SOURCE] if isinstance(rb.SOURCE, list) else [rb.SOURCE["url"]]


def _row(exam, cat, r, score=False):
    return {"exam": LABEL[exam], "branch": r["branch"] + (f" ({r['degree']})" if r.get("degree") else ""), "category": cat, "path": r["path"],
            "round": r["final"]["label"], ("closing_score" if score else "closing_rank"): r["final"]["close"], "rank_type": r["rank_type"], "year": YEAR}


@lru_cache(maxsize=1024)
def _exam_rows(exam: str, ref: str) -> tuple:
    rows = []
    if exam == "jee":
        for cat in JEE_CATS:
            rows += [_row(exam, cat, r) for r in jc.cutoff(jc.CutoffIn(exam="jee", by="college", key=ref, category=cat))["rows"]]
    elif exam == "comedk":
        if ref in ck.BY_COLLEGE:
            rows = [_row(exam, "GM", r) for r in jc.cutoff(jc.CutoffIn(exam="comedk", by="college", key=ref))["rows"]]
    elif exam == "bitsat":
        rows = [_row(exam, "All", r, score=True) for r in jc.cutoff(jc.CutoffIn(exam="bitsat", by="college", key=ref))["rows"]]
    else:
        for cat in xs.exam_of(exam).categories:
            rows += [_row(exam, cat, r) for r in xs.college(exam, xs.CollegeXIn(id=int(ref), category=cat))["rows"]]
    return tuple(rows)


def cutoffs(rank_ids: dict):
    """The Cut offs section for a college with Rank data, else None."""
    if not rank_ids:
        return None
    rows, src, notes = [], [], []
    for exam, ref in rank_ids.items():
        got = list(_exam_rows(exam, ref))
        rows += got
        src += _src(exam)
        if exam == "comedk" and not got:
            notes.append("COMEDK 2026 seat matrix mein is college ki koi Engineering GM seat nahi thi.")
    exams = ", ".join(LABEL[e] for e in rank_ids)
    return {"summary": f"{YEAR} ke official last-round closing ranks ({exams}), har category ke liye. Pichhle saal ka data: estimate, guarantee nahi.",
            "rows": rows, "notes": notes, "year": YEAR, "sources": list(dict.fromkeys(src)), "from": "rank_data"}


@lru_cache(maxsize=256)
def comedk_fees(code: str):
    """COMEDK's official yearly fee per course (2026 seat matrix & fee), for the Fees section when the owner gave none."""
    if code not in ck.BY_COLLEGE:
        return None
    rows = jc.cutoff(jc.CutoffIn(exam="comedk", by="college", key=code))["rows"]
    by = [{"branch": r["branch"], "fee_per_year_inr": r["fee"]} for r in rows if r.get("fee")]
    if not by:
        return None
    fees = sorted({b["fee_per_year_inr"] for b in by})
    url = next(s["url"] for s in ck.meta()["sources"] if "fee" in s["label"].lower())
    return {"tuition_per_year_inr": fees[0] if len(fees) == 1 else "Not available", "by_course": by,
            "hostel_mess_per_year_inr": "Not available", "one_time_admission_inr": "Not available", "year": YEAR, "sources": [url], "from": "rank_data",
            "note": "COMEDK GM seat ki saalana fee (official seat matrix & fee)."}
