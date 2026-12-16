"""Phase 31 (REQ-800): the Colleges base list. One college per institute in our Rank data (JoSAA + JAC, JEE Advanced incl.
IISc, WBJEE, COMEDK, BITSAT), de-duplicated across exams (exam chips), each with a stable slug id and its Rank-data ids.
Built from the Rank data only; `python -m features.colleges.base` exports it checksummed to data/colleges/ and the bundle."""
import gzip
import hashlib
import json
import re
from pathlib import Path

from features.rank import comedk as ck
from features.rank import jee_cutoff as jc
from features.rank import x_seats as xs

BACKEND = Path(__file__).resolve().parents[2]
OUT = BACKEND / "data" / "colleges" / "base_v1.json"
TYPES = ["IIT", "NIT", "IIIT", "GFTI", "State Govt", "Private", "Deemed", "BITS", "Central University", "Institute of National Importance"]
EXAMS = ["jee", "adv", "wb", "comedk", "bitsat"]
EXAM_LABEL = {"jee": "JEE Main", "adv": "JEE Advanced", "wb": "WBJEE", "comedk": "COMEDK", "bitsat": "BITSAT"}
BITS_PLACE = {"Pilani": ("Pilani", "Rajasthan"), "Goa": ("Goa", "Goa"), "Hyderabad": ("Hyderabad", "Telangana")}
SOURCE = {"jee": "JoSAA / JAC Delhi 2026 (Wit Cards Rank data)", "adv": "JoSAA 2026 IIT seats (Wit Cards Rank data)",
          "wb": "WBJEEB 2026 (Wit Cards Rank data)", "comedk": "COMEDK UGET 2026 (Wit Cards Rank data)", "bitsat": "BITS Admissions 2026 (Wit Cards Rank data)"}
# Rank data kinds -> our types. JAC Delhi (DTU, NSUT, IIIT-D, IGDTUW) are Delhi state universities; IISc is a deemed university.
KIND = {"NIT": "NIT", "IIIT": "IIIT", "GFTI": "GFTI", "DELHI": "State Govt", "IIT": "IIT", "IISc": "Deemed", "Govt": "State Govt", "Private": "Private"}


def name_key(s: str) -> str:
    """Lower-case letters and digits of a name before any comma / "-Place" detail ("R V College of Engineering-Mysore Road")."""
    s = re.split(r"[,(]|-(?=[A-Z][a-z])", s)[0].replace("&", " and ")
    return re.sub(r"[^a-z0-9]", "", s.lower())


def match_keys(name: str, short: str, city: str) -> list:
    """The handoff de-dup rule: same city and the same name, short name, or the name's consonants ("Choudhary"/"Choudhury")."""
    town = "|" + re.sub(r"[^a-z]", "", (city or "").lower())
    k = name_key(name)
    return [k + town, name_key(short or name) + town, re.sub(r"[aeiouy]", "", k) + town]


def slug(s: str) -> str:
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower().replace("&", " and "))).strip("-")[:60]


def _rows():
    cols = jc.colleges()
    for c in cols["jee"]:
        yield "jee", str(c["inst"]), c["name"], c["short"], c.get("city") or "", c.get("state") or "", KIND[c["type"]]
    for e in ("adv", "wb"):
        for c in xs.exam_of(e).meta()["colleges"]:
            yield e, str(c["id"]), c["name"], c["short"], c.get("city") or "", c.get("state") or "", KIND[c["kind"]]
    for code in sorted(ck.INFO):  # all 151, also the 3 with no 2026 Engineering GM seat
        c = ck.INFO[code]
        yield "comedk", code, c["name"], c["short"], c.get("city") or "", "Karnataka", "Private"
    for c in cols["bitsat"]:
        city, state = BITS_PLACE[c["campus"]]
        yield "bitsat", c["campus"], c["name"], c["name"], city, state, "BITS"


def build() -> list:
    out, by_key = [], {}
    for exam, ref, name, short, city, state, typ in _rows():
        keys = match_keys(name, short, city)
        c = next((by_key[k] for k in keys if k in by_key and exam not in by_key[k]["rank_ids"]), None)  # one exam = distinct institutes
        if c is None:
            c = {"id": "", "name": name, "short": short, "city": city, "state": state, "type": typ, "stream": "engineering",
                 "exams": [], "rank_ids": {}, "sources": [], "origin": "base"}
            out.append(c)
            for k in keys:
                by_key.setdefault(k, c)
        if not city and "note" not in c:
            c["note"] = f"{EXAM_LABEL[exam]} ki list mein shehar nahi diya; hamne andaaza nahi lagaya."
        c["exams"].append(exam)
        c["rank_ids"][exam] = ref
        c["sources"].append(SOURCE[exam])
    seen = set()
    for c in sorted(out, key=lambda c: (EXAMS.index(c["exams"][0]), c["rank_ids"][c["exams"][0]].zfill(6))):  # stable order
        s = slug(c["short"])
        if s in seen:
            s = slug(f"{c['short']} {c['city']}")
        while s in seen:
            s += "-" + c["exams"][0]
        seen.add(s)
        c["id"] = s
    out.sort(key=lambda c: (TYPES.index(c["type"]), c["short"].lower()))
    return out


def export() -> dict:
    rows = build()
    body = json.dumps({"format": "colleges.base.v1", "count": len(rows), "colleges": rows}, ensure_ascii=False, indent=1).encode()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(body)
    sha = hashlib.sha256(body).hexdigest()
    (OUT.parent / "base_v1.sha256").write_text(f"{sha}  base_v1.json\n")
    # the content bundle: bootstrap inserts the missing colleges by id, never touching stored ones
    bundle = BACKEND / "data" / "bundle"
    lines = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode()
    gzip.GzipFile(bundle / "colleges.jsonl.gz", "wb", mtime=0).write(lines)
    man = json.loads((bundle / "manifest.json").read_text())
    man["collections"]["colleges"] = {"key": "id", "count": len(rows), "file": "colleges.jsonl.gz", "sha256": hashlib.sha256(lines).hexdigest(),
                                      "indexes": [{"keys": [["id", 1]], "unique": True, "name": "id_unique"}]}
    (bundle / "manifest.json").write_text(json.dumps(man, indent=1) + "\n")
    files = json.loads((bundle / "files.json").read_text())
    files["data/colleges/base_v1.json"] = sha
    (bundle / "files.json").write_text(json.dumps(files, indent=0) + "\n")
    return {"count": len(rows), "sha256": sha}


MED_OUT = BACKEND / "data" / "colleges" / "medical_base_v1.json"  # Phase 39a: the medical list (empty until imports fill it)


def load_medical() -> list:
    body = MED_OUT.read_bytes()
    if hashlib.sha256(body).hexdigest() != (MED_OUT.parent / "medical_base_v1.sha256").read_text().split()[0]:
        raise RuntimeError("data/colleges/medical_base_v1.json failed its checksum")
    return json.loads(body)["colleges"]


def load() -> list:
    """The exported list, verified against its checksum."""
    body = OUT.read_bytes()
    want = (OUT.parent / "base_v1.sha256").read_text().split()[0]
    if hashlib.sha256(body).hexdigest() != want:
        raise RuntimeError("data/colleges/base_v1.json failed its checksum")
    return json.loads(body)["colleges"]


if __name__ == "__main__":
    print(export())
