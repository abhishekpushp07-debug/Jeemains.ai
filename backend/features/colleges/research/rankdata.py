"""Phase 42b (REQ-1018): a college's closing ranks from our own Rank data, as engineering Admission tabs (CLI only).

    python -m features.colleges.research.rankdata iit-bombay [--out FILE]

Reads the college's rank_ids (JoSAA / JEE Main, JEE Advanced, COMEDK, WBJEE, BITSAT) and asks the Rank tools
(features/colleges/cutoffs.py, the same numbers the Cut off screen shows): last-round closing ranks per branch and
category, gender-neutral, with the data year and the Rank data's official sources. Output: draft college.v3 "list" tabs
for the Admission section (per exam + category, as many rows as the checker's limits allow a tab: 5 rows, one screen), each already passed
through the v3 checker, plus the raw rows. A college with no rank_ids gives nothing (it is not in our Rank data)."""
import asyncio
import sys

from features.colleges import v3
from features.colleges.cutoffs import cutoffs
from features.colleges.research import net


def tabs_of(data: dict) -> tuple:
    """cutoffs() rows -> checked v3 list tabs: '<exam> closing ranks · <category>', best rank first; a tab takes rows
    until the checker's limits (5 rows, one screen) are reached, then the next tab starts."""
    groups: dict = {}
    for r in data.get("rows", []):
        groups.setdefault((r["exam"], r["category"]), []).append(r)
    out, problems = [], []

    def tab(exam, cat, rows):
        return {"kind": "list", "title": f"{exam} closing ranks · {cat}"[:v3.CHARS["title"]], "year": data.get("year"),
                "rows": [{"label": r["branch"][:v3.CHARS["label"]], "sub": f"{r['path']} · {r.get('round', '')}".strip(" ·")[:v3.CHARS["sub"]],
                          "value": r["closing_rank"] if isinstance(r.get("closing_rank"), int) else "Not available"} for r in rows],
                "note": f"Last round {data.get('year')}. Pichhle saal ka data: estimate, guarantee nahi."[:v3.CHARS["note"]],
                "sources": data.get("sources", []), "checked_on": net.today()}

    def check(t):
        return v3.tab(t, f"admission {t['title']}", "engineering", "", "admission")

    for (exam, cat), rows in groups.items():
        rows = sorted(rows, key=lambda r: r["closing_rank"] if isinstance(r.get("closing_rank"), int) else 10 ** 9)
        cur = []
        for r in rows:
            try:
                check(tab(exam, cat, cur + [r]))
                cur.append(r)
            except v3.Bad:
                if not cur:
                    problems.append(f"{exam} {cat}: '{r['branch']}' does not fit one tab on its own")
                    continue
                out.append(check(tab(exam, cat, cur)))
                cur = [r]
        if cur:
            out.append(check(tab(exam, cat, cur)))
    return out, problems


async def run(cid: str) -> dict:
    from core.db import get_db
    c = await get_db()["colleges"].find_one({"id": cid}, {"_id": 0, "id": 1, "name": 1, "rank_ids": 1, "stream": 1})
    if not c:
        return {"college": cid, "status": "not found"}
    if not c.get("rank_ids"):
        return {"college": cid, "name": c["name"], "status": "no rank data", "note": "this college is not in our Rank data (no rank_ids)"}
    data = cutoffs(c["rank_ids"])
    tabs, problems = tabs_of(data)
    return {"college": cid, "name": c["name"], "status": "ok", "rank_ids": c["rank_ids"], "year": data.get("year"), "sources": data.get("sources", []),
            "admission_tabs": tabs, "problems": problems, "rows": data.get("rows", [])}


def main(argv: list) -> int:
    if not argv or "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0 if argv else 2
    res = asyncio.run(run(argv[0]))
    net.out(res, argv[argv.index("--out") + 1] if "--out" in argv else None)
    return 0 if res["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
