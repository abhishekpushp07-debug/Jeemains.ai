"""Phase 42b (REQ-1016): a college's facts from Wikidata (CC0), each with its Wikidata item URL as source (CLI only).

    python -m features.colleges.research.wikidata "Indian Institute of Technology Bombay" Mumbai [--out FILE]

Gives: established year (P571), coordinates (P625), official website (P856), city (P131) and state (the first state /
union territory up the P131 chain), and what the item is (P31 labels, e.g. "public technical university"; we do not
turn these into our college "type": the researcher decides). Matched by name + city: the item's label or an alias
must be the name, and the city must be its P131 / P131-of-P131 / headquarters (P159) or be named in its description.
One match: "ok". Two or more: "needs match" with every candidate listed, nothing picked. None: "not found".
Wikimedia APIs are the sanctioned bot access (API etiquette: our User-Agent, one request a second)."""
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


def find(name: str, city: str) -> dict:
    hits = _api(action="wbsearchentities", search=name, language="en", type="item", limit=10).get("search", [])
    ents = _entities([h["id"] for h in hits]) if hits else {}
    want = _key(name)
    named = [e for e in ents.values() if want in {_key(_label(e))} | {_key(a["value"]) for a in e.get("aliases", {}).get("en", [])}]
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
        return any(_key(city) == _key(n) for n in near) or _key(city) in _key(desc)

    match = [e for e in named if in_city(e)]
    res = {"query": {"name": name, "city": city}, "fetched_on": net.today()}
    if len(match) == 1:
        return {**res, "status": "ok", **facts(match[0], places)}
    # Phase 42c: two items with the name in the city (e.g. the institute and its research park): when exactly one of
    # them is an educational institution by its own "instance of", that is the college; otherwise still a human's pick
    edu = [e for e in match if any(EDU.search(_label(places[k])) for k in _ids(e, "P31") if k in places)]
    if len(match) >= 2 and len(edu) == 1:
        return {**res, "status": "ok", "picked": "the only item of the name in this city that is an educational institution", **facts(edu[0], places)}
    pool = match or named
    return {**res, "status": "needs match" if len(match) >= 2 else "not found",
            "candidates": [{"wikidata": ITEM + e["id"], "label": _label(e), "description": (e.get("descriptions", {}).get("en") or {}).get("value", "")} for e in pool],
            "note": "two or more items match the name and city: pick by hand" if len(match) >= 2 else "no item has this name in this city"}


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
