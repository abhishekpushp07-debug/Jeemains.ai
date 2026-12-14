"""Phase 42b (REQ-1015): NIRF 2025 rank lists and institute data sheets, from nirfindia.org (CLI only).

    python -m features.colleges.research.nirf list engineering [--out FILE] [--refresh]
        NIRF 2025 Engineering 1-100 with score, city, state and data-sheet PDF, then the 101-150 and 151-200 bands
        (alphabetical inside a band, as NIRF lists them). `list medical` gives Medical 1-50.
    python -m features.colleges.research.nirf sheet engineering "Indian Institute of Technology Bombay" [--out FILE]
        (or the NIRF id, e.g. IR-E-U-0306): that institute's data sheet: sanctioned intake per programme (latest year),
        median salary of placed graduates per programme (latest graduating year), Ph.D. students (pursuing and graduated).

Every value carries its page / PDF URL. Pages are cached under backend/data/colleges/research_cache/ with the fetch date
(net.py: 1 request a second per host, robots.txt respected). A page that cannot be reached, a row that does not parse,
or a name that matches 0 or 2+ institutes is reported under "problems" and never filled in. PDF text: pdftotext
(poppler-utils) -layout."""
import html as H
import re
import subprocess
import sys

from features.colleges.research import net

YEAR = 2025
BASE = f"https://www.nirfindia.org/Rankings/{YEAR}/"
PAGES = {"engineering": [("EngineeringRanking.html", None), ("EngineeringRanking150.html", "101-150"), ("EngineeringRanking200.html", "151-200")],
         "medical": [("MedicalRanking.html", None)]}
ROW = re.compile(r"<tr><td>(IR-[A-Z]-[A-Z]-\d+)</td><td>(.*?)<div.*?href=\"([^\"]+\.pdf)\".*?</div></td><td>(.*?)</td><td>(.*?)</td><td>([\d.]+)</td><td>(\d+)</td></tr>", re.S)
BAND_ROW = re.compile(r"<tr><td>([^<]+)</td><td>([^<]*)</td><td>([^<]*)</td></tr>")


def _t(s: str) -> str:
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def parse_ranking(page: str, url: str, band: str | None = None) -> dict:
    """One NIRF ranking page -> {rows, problems}. A ranked page gives rank + score + data sheet; a band page
    ("Rank-band: 101-150", alphabetical) gives the band and the name / city / state only."""
    rows, problems = [], []
    page = re.sub(r">\s+", ">", re.sub(r"\s+<", "<", page))  # the Medical page is indented, Engineering is not
    if band is None:
        for m in ROW.finditer(page):
            nid, name, pdf, city, state, score, rank = m.groups()
            rows.append({"nirf_id": nid, "name": _t(name), "city": _t(city), "state": _t(state), "score": float(score), "rank": int(rank),
                         "band": None, "data_sheet": pdf, "source": url})
        ranks = [r["rank"] for r in rows]
        if not rows:
            problems.append({"url": url, "problem": "no ranked rows parsed (page layout changed?)"})
        elif ranks != sorted(ranks):
            problems.append({"url": url, "problem": "ranks are not in order"})
    else:
        said = re.search(r"Rank-band:\s*(\d+-\d+)", _t(page))
        if not said or said.group(1) != band:
            problems.append({"url": url, "problem": f"page does not say Rank-band {band} (says {said.group(1) if said else 'nothing'})"})
        body = page[page.find("<tbody"):]
        for m in BAND_ROW.finditer(body):
            name, city, state = (_t(x) for x in m.groups())
            if name and name != "Name":
                rows.append({"nirf_id": None, "name": name, "city": city, "state": state, "score": None, "rank": None, "band": band,
                             "data_sheet": None, "source": url})
        if not rows:
            problems.append({"url": url, "problem": "no band rows parsed"})
    return {"rows": rows, "problems": problems}


def rank_list(discipline: str, refresh=False) -> dict:
    out = {"list": f"NIRF {YEAR} {discipline.title()}", "fetched_on": net.today(), "rows": [], "problems": [], "sources": []}
    for page, band in PAGES[discipline]:
        url = BASE + page
        try:
            body, meta = net.fetch(url, refresh)
        except net.Unreachable as e:
            out["problems"].append({"url": url, "problem": e.reason})
            continue
        got = parse_ranking(body.decode("utf-8", "replace"), url, band)
        out["rows"] += got["rows"]
        out["problems"] += got["problems"]
        out["sources"].append({"url": url, "fetched_on": meta["fetched_on"]})
    return out


# ---------- the data sheet (PDF text, pdftotext -layout) ----------
def pdf_text(data: bytes) -> str:
    r = subprocess.run(["pdftotext", "-layout", "-", "-"], input=data, capture_output=True, timeout=120)
    if r.returncode:
        raise ValueError(f"pdftotext: {r.stderr.decode()[:200]}")
    return r.stdout.decode("utf-8", "replace")


def _cells(line: str) -> list:
    return [c for c in re.split(r"\s{2,}", line.strip()) if c]


PROG = re.compile(r"^\s*((?:UG|PG|PG-Int|PG-Integrated)[^\]]*\])")


def parse_sheet(text: str, url: str) -> dict:
    """-> {name, nirf_id, intake[], median_salary[], phd{}, problems[]}; each value with the PDF URL as source."""
    out = {"name": None, "nirf_id": None, "intake": [], "median_salary": [], "phd": {}, "problems": [], "source": url}
    m = re.search(r"Institute Name:\s*(.+?)\s*\[(IR-[A-Z]-[A-Z]-\d+)\]", text)
    if m:
        out["name"], out["nirf_id"] = m.group(1).strip(), m.group(2)
    else:
        out["problems"].append("institute name / id line not found")
    lines = text.splitlines()

    def block(start: str, stop: str) -> list:
        i = next((k for k, l in enumerate(lines) if start in l), None)
        if i is None:
            return []
        j = next((k for k in range(i + 1, len(lines)) if stop in lines[k]), len(lines))
        return lines[i + 1:j]

    # sanctioned intake: "Academic Year 2023-24 2022-23 ..." then one row per programme; the first column is the latest year
    rows = block("Sanctioned (Approved) Intake", "Total Actual Student Strength")
    years = next((re.findall(r"\d{4}-\d{2}", l) for l in rows if "Academic Year" in l), [])
    for l in rows:
        p = PROG.match(l)
        if p and years:
            vals = _cells(l[p.end():])
            if vals and re.fullmatch(r"\d+", vals[0]):
                out["intake"].append({"programme": p.group(1), "year": years[0], "value": int(vals[0]), "source": url})
    if not out["intake"]:
        out["problems"].append("sanctioned intake not found")
    # median salary: each "<programme>: Placement & higher studies" table; its last data row is the latest graduating year
    starts = [k for k, l in enumerate(lines) if re.search(r"Placement\s*&\s*higher studies for previous 3 years", l)]
    for n, k in enumerate(starts):
        prog = PROG.match(lines[k])
        end = starts[n + 1] if n + 1 < len(starts) else next((x for x in range(k, len(lines)) if "Ph.D" in lines[x]), len(lines))
        data = [l for l in lines[k + 1:end] if re.match(r"^\s*\d{4}-\d{2}\s", l)]
        if not prog or not data:
            continue
        last = data[-1]
        ys = re.findall(r"\b\d{4}-\d{2}\b", last)
        sal = re.search(r"\b(\d{4,9})\s*\(", last)
        if sal and len(ys) >= 2:
            out["median_salary"].append({"programme": prog.group(1), "graduating_year": ys[-1], "inr": int(sal.group(1)), "source": url})
        else:
            out["problems"].append(f"{prog.group(1)}: median salary not readable in the latest row")
    # Ph.D.: pursuing (full / part time) and graduated in the latest year
    phd = block("Ph.D Student Details", "Financial Resources")
    till = next((re.search(r"till (\d{4}-\d{2})", l) for l in phd if "pursuing" in l), None)
    pursuing = [l for l in phd[: next((i for i, l in enumerate(phd) if "graduated" in l), len(phd))]]
    grads_at = next((i for i, l in enumerate(phd) if "graduated" in l), None)
    for kind in ("Full Time", "Part Time"):
        v = next((re.search(rf"^\s*{kind}\s+(\d+)\s*$", l) for l in pursuing if re.search(rf"^\s*{kind}\s+(\d+)\s*$", l)), None)
        if v:
            out["phd"][f"pursuing_{kind.split()[0].lower()}_time"] = {"value": int(v.group(1)), "year": till.group(1) if till else None, "source": url}
    if grads_at is not None:
        gyears = next((re.findall(r"\d{4}-\d{2}", l) for l in phd[grads_at + 1:grads_at + 3] if re.findall(r"\d{4}-\d{2}", l)), [])
        for l in phd[grads_at + 1:]:
            g = re.match(r"^\s*(Full Time|Part Time)\s+(\d+)", l)
            if g and gyears:
                out["phd"][f"graduated_{g.group(1).split()[0].lower()}_time"] = {"value": int(g.group(2)), "year": gyears[0], "source": url}
    if not out["phd"]:
        out["problems"].append("Ph.D. numbers not found")
    return out


def sheet(discipline: str, who: str, refresh=False) -> dict:
    lst = rank_list(discipline, refresh)
    hit = [r for r in lst["rows"] if r["data_sheet"] and (r["nirf_id"] == who or r["name"].lower() == who.lower())]
    if len(hit) != 1:
        near = [r["name"] for r in lst["rows"] if who.lower() in r["name"].lower()][:6]
        return {"query": who, "status": "needs match" if hit or near else "not found", "candidates": [h["name"] for h in hit] or near, "problems": lst["problems"]}
    row = hit[0]
    try:
        data, meta = net.fetch(row["data_sheet"], refresh)
    except net.Unreachable as e:
        return {"query": who, "status": "unreachable", "problems": [{"url": e.url, "problem": e.reason}]}
    out = parse_sheet(pdf_text(data), row["data_sheet"])
    if out["nirf_id"] and out["nirf_id"] != row["nirf_id"]:
        out["problems"].append(f"the PDF is {out['nirf_id']}, the list says {row['nirf_id']}")
    return {"query": who, "status": "ok", "rank": {k: row[k] for k in ("rank", "score", "city", "state", "source")}, "fetched_on": meta["fetched_on"], **out}


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help") or argv[0] not in ("list", "sheet") or len(argv) < 2 or argv[1] not in PAGES:
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    path = argv[argv.index("--out") + 1] if "--out" in argv else None
    refresh = "--refresh" in argv
    if argv[0] == "list":
        res = rank_list(argv[1], refresh)
    else:
        res = sheet(argv[1], argv[2], refresh)
    net.out(res, path)
    return 0 if not res.get("problems") or res.get("rows") or res.get("status") == "ok" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
