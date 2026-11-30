"""Score 200 DNA (1 Dec 2026): the two released banks' item DNA, made small for our server.

    python3 tools/score200_dna.py <Bloodline_Final_DNA.xlsx> <Wing_Fire_Final_DNA.xlsx> [Wing_Fire_Source_Text.txt]

Writes backend/score200_dna/bloodline.json and wingfire.json. Kept per item: stable ID, subject, format, original mock
and position, the released /85 score, figure supplied / credited, allocation chapter (Historical archive chapter),
primary chapter, route, design phase, release status and the author's seconds. NEVER kept: stem, options, answer key,
worked solution, source evidence or PDF pages: the questions, keys and grading stay on jeelive.ai. The app's server
only uses this to check that an issued paper keeps the brief's rules (score200.py) and to show the owner the bank.
Needs openpyxl (a one-time owner tool, not a server dependency)."""
import hashlib
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "score200_dna"
SUBJ = {"Physics": "P", "Chemistry": "C", "Mathematics": "M"}
# Supplied figures outside the credited quota in this exact Bloodline release (the brief's list).
BL_UNCREDITED = set("""BL-02-20 BL-03-16 BL-06-05 BL-07-18 BL-07-43 BL-09-01 BL-09-40 BL-10-04 BL-11-16 BL-13-20 BL-14-02 BL-14-27
BL-15-41 BL-16-42 BL-17-27 BL-17-28 BL-19-04 BL-19-08 BL-20-03 BL-20-05 BL-21-02 BL-23-23 BL-23-36""".split())
SERIES = {
    "bloodline": {"name": "Bloodline", "tag": "Push to 160", "prefix": "BL-",
                  "bands": [[40, "[", 50, ")"], [50, "[", 60, "]"]],
                  "bins": [[40, "[", 45, ")"], [45, "[", 50, ")"], [50, "[", 55, ")"], [55, "[", 60, "]"]]},
    "wingfire": {"name": "Wing Fire", "tag": "Fly to 200", "prefix": "WF-",
                 "bands": [[55, "(", 65, ")"], [65, "[", 80, ")"], [80, "[", 85, "]"]],
                 "bins": [[55, "(", 60, ")"], [60, "[", 65, ")"], [65, "[", 70, ")"], [70, "[", 75, ")"], [75, "[", 80, ")"], [80, "[", 85, "]"]]},
}


def sheet(wb, name):
    rows = list(wb[name].iter_rows(values_only=True))
    head = list(rows[3])
    return [dict(zip(head, r)) for r in rows[4:] if r and r[0] is not None]


def build(track: str, xlsx: Path, credited_of=None) -> dict:
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    tags = sheet(wb, "Question Tags")
    plan = sheet(wb, "Mock Plan")
    chapters, primaries, phases = [], [], []
    idx = lambda lst, v: (lst.index(v) if v in lst else (lst.append(v) or len(lst) - 1))
    items = []
    for t in tags:
        qid = str(t["Question ID"]).strip()
        visual = str(t.get("Supplied visual type") or "None").strip()
        supplied = visual.lower() != "none"
        credited = credited_of[qid] if credited_of is not None else (supplied and qid not in BL_UNCREDITED)
        fmt = str(t["Answer format"]).lower()
        items.append({
            "id": qid, "s": SUBJ[t["Subject"]], "f": "n" if "numer" in fmt else "m",
            "mock": int(t["Mock"]), "q": int(t["Question"]), "sc": float(t["Difficulty /85"]),
            "fig": supplied, "cr": bool(credited),
            "ch": idx(chapters, str(t["Historical archive chapter"]).strip()),
            "pc": idx(primaries, str(t["Primary chapter"]).strip()),
            "rt": str(t.get("Route ID") or "").strip(),
            "ph": idx(phases, str(t.get("Design section") or "").strip()),
            "ok": str(t.get("Release status") or "").startswith("Released"),
            "est": int(t.get("Estimated seconds") or 0),
        })
    mocks = {}
    for r in plan:
        if r.get("Scope") == "Whole paper":
            mocks[int(r["Mock"])] = {"phase": int(r["Phase"]), "estimate_min": round(float(r["Released item estimate (min)"]), 1),
                                     "status": r.get("Release status")}
    return {
        "track": track, **{k: v for k, v in SERIES[track].items() if k != "prefix"},
        "source": {"workbook": xlsx.name, "sha256": hashlib.sha256(xlsx.read_bytes()).hexdigest()},
        "chapters": chapters, "primary_chapters": primaries, "phases": phases, "mocks": mocks, "items": items,
    }


def main(argv):
    bl, wf = Path(argv[1]), Path(argv[2])
    credited = None
    if len(argv) > 3:  # Wing Fire's text companion supplies credited_figure directly
        lines = Path(argv[3]).read_text().splitlines()
        credited = {}
        for line in lines[1:]:
            rec = json.loads(line)
            if rec.get("record_type") == "question":
                credited[rec["question_id"]] = bool(rec.get("credited_figure"))
    OUT.mkdir(exist_ok=True)
    for track, path, cr in (("bloodline", bl, None), ("wingfire", wf, credited)):
        if track == "wingfire" and cr is None:
            raise SystemExit("Wing Fire needs its text companion for credited_figure")
        dna = build(track, path, cr)
        (OUT / f"{track}.json").write_text(json.dumps(dna, separators=(",", ":"), ensure_ascii=False))
        print(track, len(dna["items"]), "items,", (OUT / f"{track}.json").stat().st_size, "bytes")


if __name__ == "__main__":
    main(sys.argv)
