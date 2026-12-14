"""Pockets 1.1.6 and 1.1.13 (checks): Round 1 seats given never exceed MCC's own seat matrix, college by college.

For each year, the seats held after Round 1 per college code, course and quota are set beside the Round 1 seat matrix
for the same college, course and quota. Given > matrix is an error to explain; given < matrix is a vacant seat (shown).
Prints the totals per year and course and lists every college where more seats were given than the matrix had.
"""
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from colleges import matrix_rows  # noqa: E402
from seats import OUT as SEATS, flat  # noqa: E402


def main():
    college_of = json.loads(Path("/app/plan/witcircle/part11/mcc/data/college_of.json").read_text())
    codes26 = json.loads(Path("/app/plan/witcircle/part11/mcc/data/codes_2026.json").read_text())
    full26 = sorted(((flat(n), c) for c, ns in codes26.items() for n in ns), key=lambda t: -len(t[0]))
    report = {}
    for year in (2024, 2025, 2026):
        s = json.loads((SEATS / f"{year}.json").read_text())
        given = Counter()
        for c in s["cutoffs"]:
            if c["round"] == "R1":
                given[(college_of[str(year)][c["college"]], c["course"], c["quota"])] += c["n"]
        matrix, no_code = Counter(), 0
        for r in matrix_rows(year):
            code = r.get("code")
            if not code:
                f = flat(r["inst"])
                code = next((c for n, c in full26 if n.startswith(f) or f.startswith(n)), None)
            if not code:
                no_code += r["seats"]
                continue
            matrix[(code, r["c"], r["q"])] += r["seats"]
        over = {f"{k[0]} {k[1]} {k[2]}": (given[k], matrix.get(k, 0)) for k in given if given[k] > matrix.get(k, 0)}
        by_course = {c: (sum(v for k, v in given.items() if k[1] == c), sum(v for k, v in matrix.items() if k[1] == c)) for c in ("MBBS", "BDS", "BSCN")}
        report[year] = {"given_vs_matrix": by_course, "over": over, "matrix seats without a code": no_code}
        print(year, "R1 given / matrix", by_course, "| colleges given more than the matrix:", len(over), "| matrix seats not placed:", no_code)
        for k, v in list(over.items())[:8]:
            print("   over", k, v)
    Path("/app/plan/witcircle/part11/mcc/data/totals.json").write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
