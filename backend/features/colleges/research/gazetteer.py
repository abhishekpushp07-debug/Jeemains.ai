"""Phase 53 (CTO photo city rule): a cached gazetteer of Indian cities and districts from Wikidata, with spelling variants.

    python -m features.colleges.research.gazetteer build     # one SPARQL query (Wikidata Query Service), cached to the data file

`same(a, b)`: two place names are the same place (a shared item, a label/alias variant, or one is P131 inside the other).
`places_in(text)`: every gazetteer place named in a text (word-bounded, case-insensitive)."""
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

from features.colleges.research import net

OUT = Path(__file__).resolve().parents[3] / "data" / "colleges" / "gazetteer_in.json"
SPARQL = "https://query.wikidata.org/sparql"
# district of India, city, big city, million city, metropolis, municipal corporation, city in India, cantonment
CLASSES = "wd:Q1149652 wd:Q515 wd:Q1549591 wd:Q1637706 wd:Q200250 wd:Q1640785 wd:Q7930989 wd:Q2981348"
QUERY = """SELECT ?x ?l ?a ?p WHERE { VALUES ?c { %s } ?x wdt:P31 ?c; wdt:P17 wd:Q668.
 ?x rdfs:label ?l FILTER(lang(?l)="en") OPTIONAL { ?x skos:altLabel ?a FILTER(lang(?a)="en") } OPTIONAL { ?x wdt:P131 ?p } }""" % CLASSES
EXTRA = {  # spelling variants Wikidata does not list as aliases (CTO list); each pair is one place, both ways
    "ahmedabad": ["ahmadabad", "amdavad"], "mangaluru": ["mangalore"], "bengaluru": ["bangalore"], "mysuru": ["mysore"],
    "belagavi": ["belgaum"], "kolkata": ["calcutta"], "mumbai": ["bombay"], "chennai": ["madras"], "puducherry": ["pondicherry"],
    "thiruvananthapuram": ["trivandrum"], "kochi": ["cochin", "ernakulam"], "kozhikode": ["calicut"], "vadodara": ["baroda"],
    "gurugram": ["gurgaon"], "prayagraj": ["allahabad"], "varanasi": ["banaras", "benares"], "new delhi": ["delhi"],
    "kalaburagi": ["gulbarga"], "hubballi": ["hubli"], "thrissur": ["trichur"], "kollam": ["quilon"], "tiruchirappalli": ["trichy"],
    "bibinagar": ["bibi nagar"], "rae bareli": ["rai bareli", "raebareli"], "deoghar": ["deogarh"], "hyderabad": ["hyderbad"],  # our list spells it "Hyderbad" (#83)
}
INSIDE = {  # Phase 53 (iteration_73): a locality inside a city - the same place for photos, but one-way for search
    "secunderabad": ["hyderabad"], "musheerabad": ["hyderabad", "secunderabad"], "sion": ["mumbai"], "rohini": ["delhi"],
    "mullana": ["ambala"], "manipal": ["udupi"], "sevagram": ["wardha"], "sawangi": ["wardha"], "kelambakkam": ["chennai", "chengalpattu", "kanchipuram"],  # Chengalpattu district, carved out of Kanchipuram in 2019
}
STATES = {"andhra pradesh", "arunachal pradesh", "assam", "bihar", "chhattisgarh", "goa", "gujarat", "haryana", "himachal pradesh",
          "jharkhand", "karnataka", "kerala", "madhya pradesh", "maharashtra", "manipur", "meghalaya", "mizoram", "nagaland", "odisha",
          "orissa", "punjab", "rajasthan", "sikkim", "tamil nadu", "telangana", "tripura", "uttar pradesh", "uttarakhand", "west bengal",
          "jammu and kashmir", "jammu kashmir", "ladakh", "puducherry", "pondicherry", "chandigarh", "delhi", "lakshadweep", "andaman"}
SKIP = {"india", "city", "nagar", "district", "medical", "college", "hospital", "university", "government", "central", "north", "south",
        "east", "west", "new", "old", "national", "union", "cantonment", "gandhi", "nehru", "ambedkar", "patel", "tilak", "azad",
        "sardar", "vivekananda", "nalanda", "amrita", "manipal", "saveetha", "lady", "king", "george", "victoria", "royal"}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", (s or "").lower().replace(" district", ""))).strip()


def build() -> dict:
    net._wait("query.wikidata.org")
    r = net.S.get(SPARQL, params={"query": QUERY, "format": "json"}, timeout=120)
    r.raise_for_status()
    items: dict = {}
    for b in r.json()["results"]["bindings"]:
        q = b["x"]["value"].rsplit("/", 1)[1]
        e = items.setdefault(q, {"names": set(), "in": set()})
        for k in ("l", "a"):
            if k in b and len(norm(b[k]["value"])) >= 4:
                e["names"].add(norm(b[k]["value"]))
        if "p" in b:
            e["in"].add(b["p"]["value"].rsplit("/", 1)[1])
    data = {"source": SPARQL, "query": QUERY, "checked_on": net.today(), "extra_variants": EXTRA,
            "items": {q: {"names": sorted(e["names"] - SKIP), "in": sorted(e["in"])} for q, e in items.items() if e["names"] - SKIP}}
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    return data


@lru_cache(maxsize=1)
def _load() -> tuple:
    d = json.loads(OUT.read_text())
    by_name: dict = {}
    for q, e in d["items"].items():
        for n in e["names"]:
            by_name.setdefault(n, set()).add(q)
    for k, vs in {**EXTRA, **INSIDE}.items():  # a variant joins every item of its main spelling (and a new pseudo item when none)
        qs = by_name.get(k) or {f"x:{k}"}
        for n in [k, *vs]:
            by_name.setdefault(n, set()).update(qs)
    pat = re.compile(r"\b(" + "|".join(sorted((re.escape(n) for n in by_name), key=len, reverse=True)) + r")\b")
    return d, by_name, pat


def items_of(name: str) -> set:
    return set(_load()[1].get(norm(name), set()))


def same(a: str, b: str) -> bool:
    """One place: a shared item, or one item is P131 directly inside the other (a city inside its district)."""
    d, by_name, _ = _load()
    A, B = items_of(a), items_of(b)
    if not A or not B:
        return norm(a) == norm(b)
    if A & B:
        return True
    inside = lambda x, y: any(set(d["items"].get(i, {}).get("in", [])) & y for i in x)  # noqa: E731
    return inside(A, B) or inside(B, A)


def places_in(text: str) -> set:
    """Cities and districts named in a text; a state name alone is not a city (Phase 53: 'AIIMS Bhubaneswar, Odisha')."""
    return set(_load()[2].findall(norm(text))) - (STATES - {"chandigarh", "delhi", "puducherry", "pondicherry"})


@lru_cache(maxsize=512)
def own_names(city: str) -> frozenset:
    """Every gazetteer name that is the same place as `city` (its variants, its district, the cities in it)."""
    d, by_name, _ = _load()
    return frozenset({n for n in by_name if same(n, city)} | {norm(city)})


@lru_cache(maxsize=1024)
def variants(city: str) -> tuple:
    """Spelling variants of one place only (shared Wikidata item or the CTO list), for search: Ahmadabad -> ahmedabad, amdavad.
    Phase 54: "Kelambakkam, Chengalpattu District" -> the variants of each part."""
    if "," in city:
        parts = [x.strip() for x in city.split(",") if x.strip()]
        return tuple(sorted({v for x in parts for v in variants(x)} - {norm(x) for x in parts}))
    _, by_name, _ = _load()
    q = items_of(city)
    from difflib import SequenceMatcher
    c = norm(city)
    # one-word spellings close to the name (Wikidata also lists old names / nicknames: 'coel' for Aligarh is not a spelling)
    out = {n for n, qs in by_name.items() if qs & q and " " not in n and SequenceMatcher(None, n, c).ratio() >= 0.75} if q else set()
    out -= {n for n in out if any(n == k for k in INSIDE)}  # a locality is not the city's spelling (kelambakkam != chennai)
    for k, vs in EXTRA.items():
        if c in (k, *vs):
            out |= {k, *vs}
    out |= set(INSIDE.get(c, []))
    return tuple(sorted(out - {norm(city)}))


if __name__ == "__main__":
    if sys.argv[1:2] == ["build"]:
        x = build()
        print(len(x["items"]), "places")
