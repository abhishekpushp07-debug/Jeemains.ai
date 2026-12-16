"""Phase 44 (CTO bug 1): the official website of every live engine college whose Contact has none, from structured
official sources in this order: Wikidata P856 (the item whose label / alias IS the college's list name or short name),
the UGC list entry (deemed list: each row names its website). Own domain: Wikidata .ac.in / .edu.in / .edu; a UGC row's site is the college's own by the official list (no aggregator). None found:
held for the chip (no guess). Writes data/colleges/sites_official.json (never removes an entry) + proof/sites_44.json.
    cd /app/backend && python3 /app/memory/product/phase44/proof/sites_44.py"""
import json, re, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/app/backend")
from features.colleges.research import net, official, wikidata as W  # noqa: E402

HERE = Path(__file__).parent
API = "http://localhost:8001/api/colleges/"
SITES = Path("/app/backend/data/colleges/sites_official.json")
UGC_DEEMED = "https://deemed.ugc.ac.in/Home/ListOfDeemedToBeUniversity"
OWN = re.compile(r"\.(ac\.in|edu\.in|edu)$")
LISTS = {s: {c.get("id") or f"#{i}": c for i, c in enumerate(json.loads(Path(f"/app/backend/data/colleges/lists/{s}_top200.json").read_text())["colleges"])}
         for s in ("engineering", "medical")}


def host(u: str) -> str:
    return re.sub(r"^www\.", "", re.sub(r"^https?://", "", u).split("/")[0].lower())


def live_site(cid: str) -> str | None:
    c = json.loads(urllib.request.urlopen(API + cid, timeout=60).read())
    live = [s for s in c["stories"] if s["status"] == "published"]
    return next((l["url"] for s in live if s["key"] == "contact" for t in (s.get("data") or {}).get("tabs", []) for l in t.get("links", []) if l.get("icon") == "globe"), None) \
        or next(((s.get("data") or {}).get("website") for s in live if s["key"] == "contact"), None)


def from_wikidata(e: dict, short: str) -> dict | None:
    want = {W._key(e["name"]), W._key(short), W._key(re.sub(r"\s*\([^)]*\)", "", e["name"]))} - {""}  # Phase 46: "… (NSUT)"
    stem = re.sub(rf"[,\s]+{re.escape(e.get('city') or '#')}$", "", e["name"], flags=re.I).strip() or e["name"]
    stem = re.split(r",\s*", stem)[0]  # Phase 45 (CTO): "Amity University, <place>" with the place in the list's city (Wikidata P131)

    def at_city(n: str) -> bool:
        parts = re.split(r",\s*", n, maxsplit=1)
        return len(parts) == 2 and W._key(parts[0]) == W._key(stem) and W.same_place(parts[1], e.get("city") or "")
    for q in dict.fromkeys([e["name"], short, stem]):
        ids = [h["id"] for h in W._api(action="wbsearchentities", search=q, language="en", type="item", limit=10).get("search", [])]
        ids = ids or W._search(q, 10)  # the full-text search when the label search finds nothing (e.g. "... (Banaras Hindu University) Varanasi")
        ents = W._entities(ids) if ids else {}
        names = lambda x: [W._label(x)] + [a["value"] for a in x.get("aliases", {}).get("en", [])]
        named = [x for x in ents.values() if want & {W._key(n) for n in names(x)} or at_city(W._label(x))]
        if len(named) > 1:  # one brand's campuses share the bare name ("Amity University"): the one at the list's city
            named = [x for x in named if at_city(W._label(x))]
        if len(named) != 1:
            continue
        x = named[0]
        sites = [v for v in W._vals(x, "P856") if OWN.search(host(v))]
        if sites:
            site = sorted(sites, key=lambda v: (not v.startswith("https"), len(v)))[0]
            hit = next((n for n in names(x) if W._key(n) in want), None) or f"{W._label(x)} (its place is in {e.get('city')}: Wikidata P131)"
            return {"site": site, "source": W.ITEM + x["id"], "how": "wikidata P856", "says": f"Wikidata {x['id']} official website (P856)",
                    "quote": site, "matched_by": f"the only item whose label / alias is the college's name: \"{hit}\""}
    return None


def from_ugc(e: dict, text: str) -> dict | None:
    rows = re.findall(r"(?<!\d)\d{1,3} (.{10,900}?) (https?://\S+)", text)
    name, city = W._key(e["name"]), W._key(e.get("city") or "")
    for row, url in rows:
        if name[:18] in W._key(row) and city in W._key(row) and not official.AGGREGATOR.search(url):  # the official row names it: the college's own site (Phase 45: own .in / .org too)
            quote = f"{row} {url}"[-300:]
            return {"site": url, "source": UGC_DEEMED, "how": "official list", "says": "UGC list of Deemed to be Universities (the row names the website)",
                    "quote": quote, "matched_by": "name + city in one row of the official list"}
    return None


def main():
    scan = json.loads(urllib.request.urlopen(API + "index?stream=engineering").read())["colleges"] + json.loads(urllib.request.urlopen(API + "index?stream=medical").read())["colleges"]
    have = json.loads(SITES.read_text()) if SITES.exists() else {"format": "sites_official.v1", "rules": "", "colleges": {}}
    have["rules"] = ("Phase 44 (CTO): the college's official website for the Contact link / Official website chip when Wikidata's matched "
                     "item gave none. Order: Wikidata P856 of the only item whose label / alias is the college's name, the UGC list row. "
                     "Own domain: Wikidata .ac.in / .edu.in / .edu; a UGC row's site is the college's own by the official list (no aggregator). research/official.py re-checks every entry (P856 still says it / "
                     "the quote is in the official text). None: the chip is held (no guess).")
    ugc = official.text_of(UGC_DEEMED)
    out = {"scanned": 0, "had_site": 0, "found": {}, "held": []}
    for c in scan:
        if not c.get("has_content") or c["id"].startswith("test-"):
            continue
        out["scanned"] += 1
        if live_site(c["id"]):
            out["had_site"] += 1
            continue
        e = next((L[c["id"]] for L in LISTS.values() if c["id"] in L), None) or next(
            (x for L in LISTS.values() for x in L.values() if W._key(x["name"]) == W._key(c["name"])), None)  # a list entry without an id
        if not e:
            out["held"].append({"college": c["id"], "why": "not an engine college (an older v1 sample): no list entry"})
            continue
        got = from_wikidata(e, c.get("short") or e["name"]) or from_ugc(e, ugc)
        if not got:
            out["held"].append({"college": c["id"], "why": "no own-domain website in Wikidata P856 / the UGC list"})
            continue
        have["colleges"][c["id"]] = {**got, "checked_on": net.today()}
        out["found"][c["id"]] = {k: got[k] for k in ("site", "how", "matched_by")}
    SITES.write_text(json.dumps(have, indent=1, ensure_ascii=False) + "\n")
    (HERE / "sites_44.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


main()
