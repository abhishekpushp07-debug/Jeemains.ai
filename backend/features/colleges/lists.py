"""Phase 42c (REQ-1022..1024, Q-408): the two 200-college lists the pockets work through (CLI only; nothing goes live).

    python -m features.colleges.lists build engineering     -> data/colleges/lists/engineering_top200.json
    python -m features.colleges.lists build medical         -> data/colleges/lists/medical_top200.json
    python -m features.colleges.lists validate [engineering|medical]

Engineering: NIRF 2025 Engineering 1-100 (rank order), then the 101-150 band, then the 151-200 band (alphabetical inside
a band, as NIRF lists them), cut at 200.
Medical: NIRF 2025 Medical 1-50; then the other AIIMS / JIPMER campuses (from MCC's 2025 round-1 allotment PDF) by
year established (Wikidata, cited; unknown years last, alphabetical); then India Today Best Colleges (Medical) in its
2025 rank order, for the rows its official page shows with a 2025 rank; then MCC 2025 AIQ round-1 MBBS Open closing rank
(by seat, research/MCC.md), lowest first, until 200.
Every entry: position, name, city, state, rule tag, source URL(s), our id. Engineering ids are matched to the base
colleges on the importer's match keys within the same state; a name that matches 2+ colleges, or one in another state,
is "needs match" (candidates listed) and never merged; so is one that matches nothing while a same-state base college
looks like it. "new" = nothing in our base looks like it (a proposed id; nothing is created). Medical colleges are not
in our base yet: all "new", with a proposed id.
Data comes from the research tools (research/), so the cache and the politeness rules apply."""
import asyncio
import html as H
import json
import re
import sys
from pathlib import Path

from features.colleges.base import match_keys, slug
from features.colleges.research import mcc, net, nirf, wikidata

OUT = Path(__file__).resolve().parents[2] / "data" / "colleges" / "lists"
MCC_R1 = "https://cdnbbsr.s3waas.gov.in/s3e0f7a4d0ef9b84b83b693bbf3feb8e6e/uploads/2025/08/20250813289226788.pdf"
INDIA_TODAY = "https://bestcolleges.indiatoday.in/rankings/medical"
N = 200


def _key(name: str) -> str:
    n = name.lower().replace("&", "and")
    n = re.sub(r"\ball india institute of medical sciences\b", "aiims", n)
    n = re.sub(r"\bjawaharlal institute of post\s*graduate medical education and research\b", "jipmer", n)
    return re.sub(r"[^a-z0-9]", "", n)


def same(a: dict, b: dict) -> bool:
    """One institute in two sources: the same name (AIIMS / JIPMER spelled either way) and the same city."""
    ka, kb, ca, cb = _key(a["name"]), _key(b["name"]), _key(a.get("city", "")), _key(b.get("city", ""))
    cities_ok = not ca or not cb or ca in cb or cb in ca  # "New Delhi" / "Delhi" is one city; Karaikal / Puducherry are two
    if ka == kb and (cities_ok or "," in a["name"] + b["name"]):  # "AIIMS, Bhubaneswar" (city Khordha) = "AIIMS, Bhubaneswar"
        return True
    if not cities_ok:  # two campuses of one name (Amity University, Noida / Kolkata)
        return False
    def bare(k):  # the name without its city ("AIIMS, New Delhi" = "AIIMS Delhi")
        for c in sorted({ca, cb, ca.replace("new", ""), cb.replace("new", "")} - {""}, key=len, reverse=True):
            k = k.replace(c, "")
        return k
    return bare(ka) == bare(kb)


async def _base(stream: str) -> list:
    from core.db import get_db
    q = {"stream": "medical"} if stream == "medical" else {"stream": {"$ne": "medical"}}
    return [c async for c in get_db()["colleges"].find({**q, "test_data": {"$ne": True}}, {"_id": 0, "id": 1, "name": 1, "short": 1, "city": 1, "state": 1})]


COMMON = set("of and the for in at institute institutes technology technological engineering college colleges university vidyapeeth vishwavidyalaya "
             "national indian india science sciences research studies school deemed be management education academy centre center".split())


def _words(s: str) -> set:
    return {w for w in re.findall(r"[a-z]{3,}", s.lower().replace("&", " ")) if w not in COMMON}


def _acronym(name: str) -> str:
    return "".join(w[0] for w in re.findall(r"[A-Z][a-z]+", name.split(",")[0]) if w.lower() not in ("of", "and", "the"))


def match(e: dict, base: list) -> dict:
    """matched: one base college shares the importer's match keys, in the same state. needs match: 2+ do, or one in
    another state, or none does but a same-state base college shares a distinctive word / the acronym in this city
    (candidates listed; never merged). new: nothing in our base looks like it (a proposed id, nothing created)."""
    keys = set(match_keys(e["name"], e["name"], e["city"]))
    hits = [c for c in base if keys & set(match_keys(c["name"], c["short"], c["city"]))]
    same_state = [c for c in hits if _key(c.get("state", "")) == _key(e.get("state", ""))]
    if len(same_state) == 1 and len(hits) == 1:
        return {"id": same_state[0]["id"], "match": "matched"}
    if hits:
        return {"id": None, "match": "needs match", "candidates": [c["id"] for c in hits]}
    w, ac, city = _words(e["name"]) - _words(e["state"]), _acronym(e["name"]), _key(e["city"])
    near = [c for c in base if _key(c.get("state", "")) == _key(e.get("state", "")) and
            ((w & _words(c["name"] + " " + c["short"])) or (len(ac) >= 3 and ac in c["short"].replace(" ", "").upper() and city and (city in _key(c["city"]) or _key(c["city"]) in city)))]
    if near:
        return {"id": None, "match": "needs match", "candidates": [c["id"] for c in near][:8]}
    return {"id": slug(f"{e['name']} {e['city']}") if "," not in e["name"] else slug(e["name"].replace(",", " ")), "match": "new"}


def engineering(base: list) -> dict:
    lst = nirf.rank_list("engineering")
    rows = [r for r in lst["rows"] if r["rank"]] + [r for r in lst["rows"] if r["band"] == "101-150"] + [r for r in lst["rows"] if r["band"] == "151-200"]
    out = []
    for r in rows[:N]:
        rule = f"nirf-2025-engineering-rank-{r['rank']}" if r["rank"] else f"nirf-2025-engineering-band-{r['band']}"
        out.append({"pos": len(out) + 1, "name": r["name"], "city": r["city"], "state": r["state"], "rule": rule, "nirf_rank": r["rank"], "nirf_band": r["band"],
                    "nirf_id": r["nirf_id"], "sources": [r["source"]], **match(r, base)})
    return {"list": "engineering_top200", "built_on": net.today(), "rules": __doc__.split("Medical:")[0].split("Engineering:")[1].strip(),
            "problems": lst["problems"] + ([f"NIRF gives {len(rows)} colleges in 1-200 (a tie in the last band); the list stops at {N}"] if len(rows) > N else []), "colleges": out}


def _mcc_name(inst: str) -> tuple:
    """MCC's "AIIMS, Bhopal,Saket Nagar ..." / "Maulana Azad Medical College, New Delhi,..." -> (name, city)."""
    parts = [p.strip() for p in inst.split(",")]
    if parts[0] in ("AIIMS",) and len(parts) > 1:
        return f"All India Institute of Medical Sciences, {parts[1]}", parts[1]
    m = re.match(r"JIPMER\s+(\w+)", parts[0], re.I)
    if m:
        return f"Jawaharlal Institute of Postgraduate Medical Education and Research, {m.group(1).title()}", m.group(1).title()
    return parts[0], parts[1] if len(parts) > 1 else ""


def _india_today() -> dict:
    """The official India Today rankings page rows that carry a 2025 rank (name, Cutoff, Fees, Add To Compare, 2026, 2025, city)."""
    try:
        body, meta = net.fetch(INDIA_TODAY)
    except net.Unreachable as e:
        return {"rows": [], "problem": f"{INDIA_TODAY}: {e.reason}"}
    t = re.sub(r"<script.*?</script>", "", body.decode("utf-8", "replace"), flags=re.S)
    t = [x.strip() for x in re.sub(r"<[^>]+>", "\n", t).split("\n") if x.strip()]
    rows = []
    for i, x in enumerate(t[:-6]):
        if t[i + 1:i + 4] == ["Cutoff", "Fees", "Add To Compare"] and t[i + 5].isdigit():
            rows.append({"name": H.unescape(x), "rank_2026": int(t[i + 4]), "rank_2025": int(t[i + 5]), "city": t[i + 6], "source": INDIA_TODAY})
    note = f"{INDIA_TODAY} (the 2026 edition page) lists {len(rows)} colleges, each with its 2025 rank; the rest of the 2025 list is not served as a page, so this tier has only those"
    return {"rows": sorted(rows, key=lambda r: r["rank_2025"]), "problem": note, "fetched_on": meta["fetched_on"]}


PLACE = {"bangalore": "bengaluru", "bombay": "mumbai", "madras": "chennai", "calcutta": "kolkata", "poona": "pune", "mysore": "mysuru", "trivandrum": "thiruvananthapuram"}
MED_COMMON = COMMON | set("medical college hospital government govt sciences health and research post graduate".split())


def likely(a: dict, b: dict) -> bool:
    """Probably one institute written two ways ("Seth GS Medical College & KEM Hospital" / "SETH G.S. MEDICAL COLLEGE")."""
    places = {_key(a.get("city", "")), _key(b.get("city", ""))}
    places |= {o for p in list(places) for k, o in PLACE.items() if p in (k, o)} | {k for p in list(places) for k, o in PLACE.items() if p in (k, o)}
    wa, wb = ({w for w in re.findall(r"[a-z]{3,}", x["name"].lower()) if w not in MED_COMMON and w not in places} for x in (a, b))
    ca, cb = _key(a.get("city", "")), _key(b.get("city", ""))
    city_ok = not ca or not cb or ca in cb or cb in ca or ca in _key(b["name"]) or cb in _key(a["name"])
    return bool(wa and wb) and city_ok and len(wa & wb) >= min(len(wa), len(wb))


def medical() -> dict:
    out, problems = [], []
    lst = nirf.rank_list("medical")
    problems += lst["problems"]
    for r in lst["rows"]:
        out.append({"name": r["name"], "city": r["city"], "state": r["state"], "rule": f"nirf-2025-medical-rank-{r['rank']}", "nirf_rank": r["rank"], "nirf_id": r["nirf_id"], "sources": [r["source"]]})
    r1 = mcc.read(MCC_R1, course="MBBS")
    if r1["status"] != "ok":
        problems.append(f"MCC round 1: {r1.get('problem')}")
    def seen(e):
        """Already in the list: the same institute (same()), or probably it (likely(): skipped and noted, to check by hand)."""
        if any(same(e, o) for o in out):
            return True
        o = next((o for o in out if likely(e, o)), None)
        if o:
            problems.append(f"skipped '{e['name']}' ({e['rule']}): probably '{o['name']}' already in the list; check by hand")
        return bool(o)
    # tier 2: AIIMS / JIPMER campuses in MCC's allotment, not in NIRF's 50, by year established (Wikidata)
    camp = {}
    for x in r1.get("closing_ranks", []):
        name, city = _mcc_name(x["institute"])
        if re.match(r"(All India Institute of Medical Sciences|Jawaharlal Institute)", name) and not seen({"name": name, "city": city}):
            camp.setdefault((name, city), x)
    tier2 = []
    for (name, city), x in camp.items():
        w = wikidata.find(name, city)
        est = w.get("established") if w["status"] == "ok" else None
        tier2.append({"name": name, "city": city, "state": (w.get("state") or {}).get("value", ""), "rule": "aiims-jipmer-by-year-established",
                      "established": est, "wikidata": w.get("wikidata") if w["status"] == "ok" else None, "wikidata_status": w["status"],
                      "sources": [MCC_R1] + ([est["source"]] if est else [])})
    out += sorted(tier2, key=lambda e: (e["established"]["value"] if e["established"] else 9999, e["name"]))
    # tier 3: India Today 2025 order (only what its page shows)
    it = _india_today()
    problems.append(it["problem"])
    for r in it["rows"]:
        e = {"name": r["name"], "city": r["city"], "state": "", "rule": f"india-today-2025-rank-{r['rank_2025']}", "india_today_2025_rank": r["rank_2025"], "sources": [r["source"]]}
        if not seen(e):
            out.append(e)
    # tier 4: MCC 2025 AIQ round-1 MBBS Open closing rank (by seat), lowest first
    opens = sorted((x for x in r1.get("closing_ranks", []) if x["category"] == "Open"), key=lambda x: x["closing_rank"])
    for x in opens:
        if len(out) >= N:
            break
        name, city = _mcc_name(x["institute"])
        e = {"name": name, "city": city, "state": "", "rule": "mcc-2025-r1-aiq-open-mbbs-closing-rank", "mcc_open_closing_rank": x["closing_rank"], "mcc_quota": x["quota"],
             "mcc_institute": x["institute"], "sources": [MCC_R1]}
        if not seen(e):
            out.append(e)
    out = out[:N]
    for i, e in enumerate(out, 1):
        short = re.sub(r"^All India Institute of Medical Sciences,?", "AIIMS", re.sub(r"^Jawaharlal Institute of Post\s*graduate Medical Education (and|&) Research,?", "JIPMER", e["name"], flags=re.I))
        pid = slug(f"{short} {e['city']}" if e["city"] and _key(e["city"]) not in _key(short) else short)
        while any(o.get("id") == pid for o in out[:i - 1]):
            pid += "-2"
        e.update(pos=i, id=pid, match="new")
    return {"list": "medical_top200", "built_on": net.today(), "rules": "Medical:" + __doc__.split("Medical:")[1].split("Every entry")[0].rstrip(),
            "problems": problems, "colleges": [{"pos": e.pop("pos"), **e} for e in out]}


def validate(doc: dict) -> list:
    """Q-408: 200 entries in order, no duplicates (name + city, id), a rule and a source on each."""
    bad, cs = [], doc.get("colleges", [])
    if len(cs) != N:
        bad.append(f"{len(cs)} colleges, {N} chahiye")
    if [c.get("pos") for c in cs] != list(range(1, len(cs) + 1)):
        bad.append("pos 1..n in order nahi")
    for i, c in enumerate(cs):
        if not c.get("rule") or not c.get("sources") or not all(re.match(r"https?://", s) for s in c["sources"]):
            bad.append(f"#{i + 1} {c.get('name')}: rule / source nahi")
        if c.get("match") not in ("matched", "new", "needs match") or (c["match"] == "needs match" and c.get("id")):
            bad.append(f"#{i + 1} {c.get('name')}: match '{c.get('match')}' theek nahi")
        for o in cs[:i]:
            if same(c, o) or (c.get("id") and c.get("id") == o.get("id")):
                bad.append(f"#{i + 1} {c['name']} = #{o['pos']} {o['name']} (do baar)")
    ranks = [c["nirf_rank"] for c in cs if c.get("nirf_rank")]
    if ranks != sorted(ranks):
        bad.append("NIRF ranks order mein nahi")
    for band in ("101-150", "151-200"):
        names = [c["name"] for c in cs if c.get("nirf_band") == band]
        if names != sorted(names, key=str.lower) and names != sorted(names):
            bad.append(f"band {band} alphabetical nahi")
    return bad


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help") or argv[0] not in ("build", "validate"):
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    kinds = [argv[1]] if len(argv) > 1 else ["engineering", "medical"]
    OUT.mkdir(parents=True, exist_ok=True)
    rc = 0
    for k in kinds:
        path = OUT / f"{k}_top200.json"
        if argv[0] == "build":
            doc = engineering(asyncio.run(_base("engineering"))) if k == "engineering" else medical()
            path.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
        doc = json.loads(path.read_text())
        bad = validate(doc)
        counts = {m: sum(c["match"] == m for c in doc["colleges"]) for m in ("matched", "new", "needs match")}
        print(f"{path.name}: {len(doc['colleges'])} colleges {counts}; problems recorded {len(doc['problems'])}; validator: {'OK' if not bad else bad[:8]}")
        rc |= bool(bad)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
