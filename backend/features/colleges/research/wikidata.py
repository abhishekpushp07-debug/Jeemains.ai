"""Phase 42b (REQ-1016): a college's facts from Wikidata (CC0), each with its Wikidata item URL as source (CLI only).

    python -m features.colleges.research.wikidata "Indian Institute of Technology Bombay" Mumbai [--out FILE]

Gives: established year (P571), coordinates (P625), official website (P856), city (P131) and state (the first state /
union territory up the P131 chain), and what the item is (P31 labels, e.g. "public technical university"; we do not
turn these into our college "type": the researcher decides). Matched by name + city: the item's label or an alias
must be the name, and the city must be its P131 / P131-of-P131 / headquarters (P159) or be named in its description.
One match: "ok". Two or more: "needs match" with every candidate listed, nothing picked. None: "not found".
Wikimedia APIs are the sanctioned bot access (API etiquette: our User-Agent, one request a second)."""
import json
import re
import sys

from features.colleges.research import net

API = "https://www.wikidata.org/w/api.php"
ITEM = "https://www.wikidata.org/wiki/"
STATE_TYPES = {"Q131541", "Q467745", "Q12443800"}  # state of India, union territory of India, state of India (older)


def _api(**params) -> dict:
    net._wait("www.wikidata.org")
    r = net.S.get(API, params={"format": "json", **params}, timeout=60)
    r.raise_for_status()
    return r.json()


def _key(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (s or "").lower().replace("&", "and"))


def _entities(ids: list, props="labels|aliases|descriptions|claims") -> dict:
    out = {}
    for i in range(0, len(ids), 50):
        out.update(_api(action="wbgetentities", ids="|".join(ids[i:i + 50]), props=props, languages="en").get("entities", {}))
    return out


def _vals(e: dict, p: str) -> list:
    out = []
    for c in e.get("claims", {}).get(p, []):
        if c.get("rank") == "deprecated":
            continue
        v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
        if v is not None:
            out.append((c.get("rank"), v))
    pref = [v for r, v in out if r == "preferred"]
    return pref or [v for _, v in out]


def _ids(e: dict, p: str) -> list:
    return [v["id"] for v in _vals(e, p) if isinstance(v, dict) and "id" in v]


EDU = re.compile(r"universit|institut|college|school|academ", re.I)


def media(qid: str) -> dict:
    """Phase 47 (CTO): the item's own main image (P18, its curated picture) and its Commons category (P373)."""
    e = _entities([qid], props="claims").get(qid, {})
    p18, p373 = _vals(e, "P18"), _vals(e, "P373")
    return {"p18": p18[0] if p18 and isinstance(p18[0], str) else None, "commons_category": p373[0] if p373 and isinstance(p373[0], str) else None}


def _label(e: dict) -> str:
    return (e.get("labels", {}).get("en") or {}).get("value", "")


def facts(e: dict, places: dict) -> dict:
    """One Wikidata item -> the facts we use, each with the item URL as source (empty when Wikidata has nothing)."""
    src = ITEM + e["id"]
    out = {"wikidata": src, "label": _label(e), "description": (e.get("descriptions", {}).get("en") or {}).get("value", "")}
    t = next((v for v in _vals(e, "P571") if isinstance(v, dict) and "time" in v), None)
    if t and t.get("precision", 0) >= 9:
        out["established"] = {"value": int(t["time"][1:5]), "source": src}
    c = next(iter(_vals(e, "P625")), None)
    if c:
        out["coordinates"] = {"lat": round(c["latitude"], 6), "lon": round(c["longitude"], 6), "source": src}
    w = next(iter(_vals(e, "P856")), None)
    if w:
        out["website"] = {"value": w, "source": src}
    p131 = _ids(e, "P131")
    if p131 and p131[0] in places:
        out["city"] = {"value": _label(places[p131[0]]), "source": src}
        seen, cur = 0, places[p131[0]]
        while cur and seen < 5:
            if set(_ids(cur, "P31")) & STATE_TYPES:
                out["state"] = {"value": _label(cur), "source": src}
                break
            up = _ids(cur, "P131")
            cur, seen = places.get(up[0]) if up else None, seen + 1
    kinds = [_label(places[k]) for k in _ids(e, "P31") if k in places]
    if kinds:
        out["instance_of"] = {"value": kinds, "source": src}
    return out


def _host(u: str) -> str:
    return re.sub(r"^www\.", "", re.sub(r"^https?://", "", str(u)).split("/")[0].lower())


def find(name: str, city: str, site: str | None = None) -> dict:
    """site (Phase 43b): the college's official website from an OFFICIAL source (types_official.json). When no item of
    the name is in the city, the one item of the name whose own official website (P856) is that site is the college."""
    hits = _api(action="wbsearchentities", search=name, language="en", type="item", limit=10).get("search", [])
    # Phase 53: the city in the name under its other spellings ("AIIMS, Bibi Nagar" is Wikidata's "AIIMS, Bibinagar")
    from features.colleges.research import gazetteer
    alts = [re.sub(re.escape(city), v.title(), name, flags=re.I) for v in gazetteer.variants(city)][:3] if city and city.lower() in name.lower() else []
    for a in alts:
        hits += _api(action="wbsearchentities", search=a, language="en", type="item", limit=5).get("search", [])
    ents = _entities(sorted({h["id"] for h in hits})) if hits else {}
    wants = {_key(name)} | {_key(a) for a in alts}
    # Phase 47: an alias with a trailing " - <place>, India" ("Jain University - Bengaluru, India") is that name too (the city is still checked below)
    named = [e for e in ents.values() if wants & ({_key(_label(e))} | {_key(v) for a in e.get("aliases", {}).get("en", []) for v in (a["value"], re.sub(r"\s+-\s+[^-]+$", "", a["value"]))})]
    # the places around them (city, its district / state, headquarters) and their instance-of, two levels up
    ref = {i for e in named for i in _ids(e, "P131") + _ids(e, "P159") + _ids(e, "P31")}
    places = _entities(sorted(ref)) if ref else {}
    up = {i for p in places.values() for i in _ids(p, "P131") + _ids(p, "P31")} - set(places)
    places.update(_entities(sorted(up)) if up else {})
    up2 = {i for p in places.values() for i in _ids(p, "P131")} - set(places)
    places.update(_entities(sorted(up2), props="labels|claims") if up2 else {})

    def in_city(e) -> bool:
        near = [_label(places[i]) for i in _ids(e, "P131") + _ids(e, "P159") if i in places]
        near += [_label(places[j]) for i in _ids(e, "P131") if i in places for j in _ids(places[i], "P131") if j in places]
        desc = (e.get("descriptions", {}).get("en") or {}).get("value", "")
        cities = {_key(city)} | {_key(v) for v in gazetteer.variants(city)}  # Phase 53: Deogarh = Deoghar
        if any(_key(n) in cities | {c + "district" for c in cities} for n in near) or any(c in _key(desc) or c in _key(_label(e)) for c in cities):  # Phase 54: "ESIC Medical College, Faridabad" has no P131  # 43a: "<City> district" too
            return True
        return any(same_place(n, city) for n in near[:3])  # Phase 47: the city under another name ("Bangalore" = Bengaluru, cached P131)

    match = [e for e in named if in_city(e)]
    res = {"query": {"name": name, "city": city}, "fetched_on": net.today()}
    if len(match) == 1:
        return {**res, "status": "ok", **facts(match[0], places)}
    # Phase 42c: two items with the name in the city (e.g. the institute and its research park): when exactly one of
    # them is an educational institution by its own "instance of", that is the college; otherwise still a human's pick
    edu = [e for e in match if any(EDU.search(_label(places[k])) for k in _ids(e, "P31") if k in places)]
    if len(match) >= 2 and len(edu) == 1:
        return {**res, "status": "ok", "picked": "the only item of the name in this city that is an educational institution", **facts(edu[0], places)}
    by_site = [e for e in named if site and any(_host(v) == _host(site) for v in _vals(e, "P856"))] if not match else []
    if len(by_site) == 1:
        return {**res, "status": "ok", "picked": f"the only item of the name whose official website is {_host(site)} (the official list's site)", **facts(by_site[0], places)}
    pool = match or named
    return {**res, "status": "needs match" if len(match) >= 2 else "not found",
            "candidates": [{"wikidata": ITEM + e["id"], "label": _label(e), "description": (e.get("descriptions", {}).get("en") or {}).get("value", "")} for e in pool],
            "note": "two or more items match the name and city: pick by hand" if len(match) >= 2 else "no item has this name in this city"}


# ---------- Phase 43a pocket b (REQ-1037..1040): the extras, each with its item URL as source ----------
UNITS = {"Q81292": "acres", "Q35852": "hectares", "Q712226": "km²", "Q25343": "m²"}
GROUP_KINDS = re.compile(r"festival|\bfest\b|club|society|student (organi[sz]ation|union|association)|cultural event|sports team", re.I)
ALUMNI, ALUMNI_POOL = 6, 200  # up to 6 shown; ranked by sitelinks among the 200 most linked-to "educated at" items


def _search(q: str, limit: int, sort: str = "relevance") -> list:
    r = _api(action="query", list="search", srsearch=q, srlimit=limit, srprop="", srsort=sort)
    return [x["title"] for x in r.get("query", {}).get("search", []) if re.fullmatch(r"Q\d+", x["title"])]


def _amount(v) -> float | None:
    try:
        return float(str(v.get("amount", "")).lstrip("+"))
    except (TypeError, ValueError, AttributeError):
        return None


def _num(x: float):
    return int(x) if x == int(x) else round(x, 1)


def extras(qid: str) -> dict:
    """founder (P112), motto (P1451), campus area (P2046), students (P2196, the latest P585), the English description,
    up to 6 famous alumni (people "educated at" (P69) this item with an English Wikipedia article, ranked by sitelinks,
    none with a "convicted of" (P1399) statement: teen-safety) and the fests / clubs that are Wikidata items of their
    own (part of / parent / organizer / affiliation = this item, and an instance of a festival / club / society)."""
    src = ITEM + qid
    e = _entities([qid]).get(qid, {})
    out: dict = {"wikidata": src}
    d = (e.get("descriptions", {}).get("en") or {}).get("value")
    if d:
        out["description"] = {"value": d, "source": src}
    fids = _ids(e, "P112")
    if fids:
        names = [_label(x) for x in _entities(fids[:3], props="labels").values() if _label(x)]
        if names:
            out["founder"] = {"value": ", ".join(names), "source": src}
    mottos = [v for v in _vals(e, "P1451") if isinstance(v, dict) and v.get("text")]
    m = next((v for v in mottos if v.get("language") == "en"), mottos[0] if mottos else None)
    if m:
        out["motto"] = {"value": m["text"], "language": m.get("language"), "source": src}
    area = next((v for v in _vals(e, "P2046") if isinstance(v, dict) and (v.get("unit") or "").rsplit("/", 1)[-1] in UNITS), None)
    if area and _amount(area):
        out["campus_area"] = {"value": _num(_amount(area)), "unit": UNITS[area["unit"].rsplit("/", 1)[-1]], "source": src}
    best = None
    for c in e.get("claims", {}).get("P2196", []):
        if c.get("rank") == "deprecated":
            continue
        n = _amount(c.get("mainsnak", {}).get("datavalue", {}).get("value") or {})
        t = next((q["datavalue"]["value"]["time"] for q in c.get("qualifiers", {}).get("P585", []) if q.get("datavalue")), "")
        if n and (best is None or t > best[1]):
            best = (n, t)
    if best:
        out["students"] = {"value": int(best[0]), **({"year": int(best[1][1:5])} if best[1] else {}), "source": src}
    # famous alumni
    pool = _search(f"haswbstatement:P69={qid}", ALUMNI_POOL, "incoming_links_desc")
    links = {}
    for i in range(0, len(pool), 50):
        for pid, p in _api(action="wbgetentities", ids="|".join(pool[i:i + 50]), props="sitelinks").get("entities", {}).items():
            sl = p.get("sitelinks", {})
            if "enwiki" in sl:  # REQ-1039: no English Wikipedia article, not listed
                links[pid] = (len(sl), sl["enwiki"]["title"])
    alumni, skipped = [], 0
    ranked = sorted(links, key=lambda k: -links[k][0])
    for i in range(0, min(len(ranked), 18), 9):
        if len(alumni) >= ALUMNI:
            break
        ppl = _entities(ranked[i:i + 9], props="labels|claims")
        occ_ids = sorted({o for p in ppl.values() for o in _ids(p, "P106")[:1]})
        occ = {k: _label(v) for k, v in _entities(occ_ids, props="labels").items()} if occ_ids else {}
        for pid in ranked[i:i + 9]:
            p = ppl.get(pid, {})
            if p.get("claims", {}).get("P1399"):  # teen-safety: anyone with a "convicted of" statement is left out
                skipped += 1
                continue
            if _label(p) and len(alumni) < ALUMNI:
                o = next((occ.get(x) for x in _ids(p, "P106")[:1] if occ.get(x)), None)
                alumni.append({"name": _label(p), **({"occupation": o} if o else {}), "sitelinks": links[pid][0], "source": ITEM + pid})
    out["alumni"] = alumni
    out["alumni_note"] = {"educated_at_items_read": len(pool), "with_english_article": len(links), "left_out_convicted_of": skipped}
    # fests / clubs that are items of their own
    grp = _search(f"haswbstatement:P361={qid}|P749={qid}|P664={qid}|P1416={qid}", 50)
    found = []
    if grp:
        items = _entities(grp, props="labels|claims")
        kinds = _entities(sorted({k for x in items.values() for k in _ids(x, "P31")}), props="labels")
        for gid, x in items.items():
            ks = [_label(kinds[k]) for k in _ids(x, "P31") if k in kinds]
            if _label(x) and any(GROUP_KINDS.search(k) for k in ks):
                found.append({"name": _label(x), "kind": next(k for k in ks if GROUP_KINDS.search(k)), "source": ITEM + gid})
    out["fests_clubs"] = found
    return out


def main(argv: list) -> int:
    args = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] != "--out")]
    if len(args) != 2 or "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0 if "-h" in argv or "--help" in argv else 2
    res = find(*args)
    net.out(res, argv[argv.index("--out") + 1] if "--out" in argv else None)
    return 0 if res["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


# ---- Phase 45 (CTO): one place inside another, through Wikidata's "located in" (P131) chain (cached) ----------------
PLACES = net.CACHE / "wikidata_places.json"  # {"name:<key>": [qid ...], "up:<qid>": [qid ...]}


def _places() -> dict:
    return json.loads(PLACES.read_text()) if PLACES.exists() else {}


def place_ids(name: str) -> list:
    """The Wikidata items a place name can be (a city, a district): label / alias search, items with a P131."""
    c, k = _places(), "name:" + _key(name)
    if k not in c:
        hits = [h["id"] for h in _api(action="wbsearchentities", search=name, language="en", type="item", limit=6).get("search", [])]
        hits += [h["id"] for h in _api(action="wbsearchentities", search=f"{name} district", language="en", type="item", limit=3).get("search", [])]
        ents = _entities(list(dict.fromkeys(hits)), props="claims") if hits else {}
        c[k] = [q for q, e in ents.items() if _ids(e, "P131")]
        for q, e in ents.items():
            c["up:" + q] = _ids(e, "P131")
        PLACES.write_text(json.dumps(c, indent=0))
    return c[k]


def _up(qid: str) -> list:
    c = _places()
    if "up:" + qid not in c:
        c["up:" + qid] = _ids(_entities([qid], props="claims").get(qid) or {}, "P131")
        PLACES.write_text(json.dumps(c, indent=0))
    return c["up:" + qid]


def same_place(a: str, b: str, depth: int = 2) -> bool:
    """True when the two names are one place, or one is located in the other (P131, up to `depth` steps): Noida (city)
    is in Gautam Buddh Nagar district, so "Noida" and "Gautam Budh Nagar" are the same place for a name + city match."""
    if not a or not b:
        return False
    if _key(a) == _key(b):
        return True
    ia, ib = set(place_ids(a)), set(place_ids(b))
    if ia & ib:
        return True
    for start, other in ((ia, ib), (ib, ia)):
        cur = set(start)
        for _ in range(depth):
            cur = {u for q in cur for u in _up(q)}
            if cur & other:
                return True
    return False


def is_place(word: str) -> bool:
    """Phase 45 (CTO): a word Wikidata knows as a place: an item labelled exactly the word with a "located in" (P131). Cached."""
    c, k = _places(), "isplace:" + _key(word)
    if k not in c:
        hits = _api(action="wbsearchentities", search=word, language="en", type="item", limit=5).get("search", [])
        geo = r"(river|lake|hill|hills|village|valley|mountain|peak|falls|dam|forest|nadi)?"  # "Uhl" = the "Uhl River"
        exact = [h["id"] for h in hits if re.fullmatch(re.escape(_key(word)) + geo, _key(h.get("label") or ""))]
        ents = _entities(exact, props="claims") if exact else {}
        c[k] = any(_ids(e, "P131") for e in ents.values())
        PLACES.write_text(json.dumps(c, indent=0))
    return c[k]
