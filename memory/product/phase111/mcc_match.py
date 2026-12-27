"""P111 retry · match each state's official college names to the MCC 2025 institute list (591, full official names + address)
and through it to our college ids. A match is accepted only when exactly one MCC institute in the same state satisfies:
both are medical or both dental, AND every distinctive word of the abbreviation-expanded state name appears in
the MCC name (at most one, e.g. the town, may instead appear only in the MCC address). Everything else stays unmatched (official name still shown)."""
import gzip
import json
import re
import sys

MCC = json.load(open("/app/backend/data/colleges/neet/mcc_2025.json"))
OURS = {v: k for k, v in MCC["colleges"].items()}  # mcc id -> our medical id
ST = {"MH": "Maharashtra", "BR": "Bihar"}
EXP = [(r"\bG\.?\s?M\.?\s?C\b\.?", "GOVERNMENT MEDICAL COLLEGE"), (r"\bG\.?\s?D\.?\s?C\b\.?", "GOVERNMENT DENTAL COLLEGE"),
       (r"\bGOVT\b\.?|\bGOVERMENT\b", "GOVERNMENT"), (r"\bM\.?\s?C\b\.?", "MEDICAL COLLEGE"), (r"\bCOLL\b\.?", "COLLEGE"),
       (r"\bHOSP\b\.?|\bHOS\b", "HOSPITAL"), (r"\bD\.?\s?C\b\.?", "DENTAL COLLEGE"), (r"&", " AND ")]
STOP = {"GOVERNMENT", "MEDICAL", "COLLEGE", "DENTAL", "AND", "HOSPITAL", "OF", "THE", "INSTITUTE", "INST", "SCIENCE", "SCIENCES",
        "RESEARCH", "CENTRE", "CENTER", "DR", "SHRI", "SHREE", "SIR", "H", "MAHARASHTRA", "BIHAR", "MUNICIPAL", "GENERAL"}


def norm(s: str) -> str:
    s = s.upper()
    for a, b in EXP:
        s = re.sub(a, " " + b + " ", s)
    return re.sub(r"[^A-Z0-9 ]", " ", s)


def words(s: str) -> set[str]:
    return {w for w in norm(s).split() if len(w) > 1}


def match(code: str, name: str):
    cands = [i for i in MCC["institutes"] if i["state"] == ST[code]]
    w = words(name)
    dist = w - STOP
    hits = []
    for i in cands:
        nm, full = words(i["name"]), words(i["full"])
        if ("DENTAL" in w) != ("DENTAL" in nm):  # a medical college never matches a dental one, and back
            continue
        miss = dist - nm
        if dist & nm and (not miss or (len(miss) == 1 and miss <= full)):
            hits.append(i)
    if len(hits) > 1:  # prefer institutes whose own name carries every distinctive word
        strict = [i for i in hits if dist <= words(i["name"])]
        hits = strict if len(strict) == 1 else hits
    return hits[0] if len(hits) == 1 else None


if __name__ == "__main__":
    for code, path in (("MH", "/app/backend/data/rank/neet_state/MH.json.gz"), ("BR", "/tmp/sq/br/BR.json.gz")):
        d = json.loads(gzip.open(path).read())
        n = 0
        for k, c in d["colleges"].items():
            m = match(code, c["official"])
            c["mcc"] = m["id"] if m else None
            c["mcc_name"] = m["name"] if m else None
            c["id"] = OURS.get(m["id"]) if m else c.get("id")
            n += bool(m)
            if "-v" in sys.argv:
                print(code, c["official"][:42].ljust(42), "→", (m["name"][:60] if m else "-"), "| ours:", c["id"])
        if "-w" in sys.argv:
            with gzip.GzipFile(path, "wb", compresslevel=9, mtime=0) as g:
                g.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode())
        print(code, "colleges", len(d["colleges"]), "mcc-matched", n, "with our page", sum(1 for c in d["colleges"].values() if c["id"]))
