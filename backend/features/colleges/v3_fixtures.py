"""Phase 42a: TEST-only college.v3 files, for the preview and the proofs (never real colleges; every name says TEST).
  v3_college(photos)          "TEST · Wit Cards V3 Sample" (test-v3): all 12 sections, 6 tabs each, every tab at its limits.
  fit_colleges(photos, n, s)  n "TEST · Wit Cards Fit Sample …" colleges of random checker-accepted tabs at the limits (Q-404).
A tab is drawn at the item and character caps and then shrunk, one item or a few characters at a time, until the checker
(v3.tab, which includes the phone's height estimate) accepts it: as big as an accepted tab can be."""
import copy
import random

from features.colleges import v3
from features.colleges.check import Bad
from features.colleges.v2 import ORDER, RANKINGS

SITE = "https://www.witcards-test-v3.ac.in"
SRC = [f"{SITE}/facts", "https://www.nirfindia.org/Rankings/2025/EngineeringRanking.html"]
C, I = v3.CHARS, v3.ITEMS
WORDS = "campus hostel library lab course seat block field court hall garden lake road gate canteen studio track club fest week".split()


def words(rnd: random.Random, n: int, tag: str) -> str:
    """Plain test words, exactly n characters, starting with a unique tag (no AI-style words)."""
    out = f"Test {tag}"
    while len(out) < n:
        out += " " + rnd.choice(WORDS)
    return out[:n].rstrip()


def _value(rnd, tag, kind):
    pick = rnd.random()
    if kind == "big":  # big numbers: money, a package, a percentage, a count
        return rnd.choice([{"inr": rnd.choice([5_000_000, 3_000_000, 125_000, 99_999])}, {"lpa": rnd.choice([299.99, 25.5, 12])}, {"percent": rnd.choice([100, 87])},
                           rnd.choice([18_000, 2_500_000]), "Not available"])
    if pick < 0.3:
        return {"inr": rnd.choice([50_000_000, 4_999_999, 1_15_000])}
    if pick < 0.45:
        return rnd.choice([12_345_678, 2_000])
    if pick < 0.55:
        return "Not available"
    return words(rnd, C["value"], f"V {tag[-4:]}")


def draw(kind: str, rnd: random.Random, tag: str, stream: str, section: str, pic: dict | None) -> dict:
    """One stored tab at the caps (before shrinking)."""
    t = {"kind": kind, "title": words(rnd, C["title"], f"{tag} title"), "sources": SRC, "checked_on": "2026-11-20"}
    if kind not in ("photo", "band") and rnd.random() < 0.5:
        t["note"] = words(rnd, C["note"], f"{tag} note")
    if kind in ("photo", "band"):
        t["picture"] = pic
    if kind == "photo":
        t.pop("title")
        t.update(caption=words(rnd, C["caption"], f"{tag} caption"), text=words(rnd, C["photo_text"], f"{tag} photo note"))
    elif kind == "text":
        t["text"] = words(rnd, C["text"] - 1, f"{tag} text") + "."
    elif kind in ("band", "points"):
        t["points"] = [words(rnd, C["point"], f"{tag} point {i}") for i in range(I[kind])]
    elif kind in ("tiles", "big", "table"):
        cap = C["tile_label" if kind == "tiles" else "big_label" if kind == "big" else "label"]
        t["facts"] = [{"label": words(rnd, cap, f"F{i} {tag}"), "value": _value(rnd, f"{tag} value {i}", kind)} for i in range(I[kind])]
        if kind == "table" and rnd.random() < 0.6:
            t["head"] = {"label": "Tuition / yr", "value": {"inr": rnd.choice([5_000_000, 1_15_000, 9_99_999])}}
    elif kind in ("list", "quota"):
        t["rows"] = [{"label": words(rnd, C["label"], f"{tag} row {i}"), "sub": words(rnd, C["sub"], f"{tag} sub {i}"), "value": _value(rnd, f"{tag} v{i}", kind)}
                     for i in range(I[kind])]
        if kind == "quota":
            t.update(quotas=["AIQ 15%", "State 85%", "Management", "NRI"], on=rnd.randrange(4))
    elif kind == "route":
        t["steps"] = [words(rnd, C["step"], f"{tag} step {i}") for i in range(I["route"])]
    elif kind == "chips":
        t["chips"] = [(f"T{i} " + words(rnd, C["chip"], tag))[: rnd.randint(5, C["chip"])].rstrip() for i in range(I["chips"])]
    elif kind == "ranks":
        t["rows"] = [{"type": ty, "rank": rnd.choice([1, 2000, "101-150", "Not ranked"]), "year": 2025, "source": SRC[1]} for ty in RANKINGS[stream][:I["ranks"]]]
    elif kind == "seats":
        t["seats"] = {"total": 20_000, "aiq": 3_000, "state": 17_000}
    elif kind == "links":
        urls = [f"{SITE}/notice/{tag.replace(' ', '-')}-{i}" for i in range(I["links"])]
        if section != "updates":
            urls[1:4] = ["tel:+91 22 2576 4567", "mailto:office@witcards-test-v3.ac.in", None]
        t["links"] = [{"icon": "bell" if section == "updates" else rnd.choice(v3.ICONS), "label": words(rnd, C["link_label"], f"{tag} link {i}"),
                       **({"chip": words(rnd, 10, "kind")} if rnd.random() < 0.5 else {}), "url": u,
                       **({"date": "2026-03-12"} if u and u.startswith("http") else {"sub": words(rnd, C["link_sub"], f"{tag} sub {i}")})} for i, u in enumerate(urls)]
    return t


LISTS = ("points", "facts", "rows", "steps", "chips", "links")
TEXTS = ("title", "note", "text", "caption")


def shrink(t: dict, stream: str, section: str, rnd: random.Random) -> dict:
    """Smaller and smaller until v3.tab accepts it (at most 400 steps)."""
    t = copy.deepcopy(t)
    for _ in range(400):
        try:
            v3.tab(t, "fixture", stream, "witcards-test-v3.ac.in", section)
            return t
        except Bad as e:
            if "ek screen" not in str(e):
                raise
        lst = [k for k in LISTS if len(t.get(k) or []) > 1]
        if lst and rnd.random() < 0.5:
            k = rnd.choice(lst)
            t[k] = t[k][:-1]
            if t["kind"] == "quota":
                t["on"] = min(t["on"], len(t["quotas"]) - 1)
            continue
        # else shorten the longest text a little (a field, or the longest item's label / text)
        cands = [(len(t[k]), k, None) for k in TEXTS if isinstance(t.get(k), str)]
        for k in LISTS:
            for j, x in enumerate(t.get(k) or []):
                if isinstance(x, str):
                    cands.append((len(x), k, j))
                elif isinstance(x, dict):
                    cands += [(len(x[f]), k, (j, f)) for f in ("label", "sub") if isinstance(x.get(f), str)]
        cands = [c for c in cands if c[0] > 24]
        if not cands:
            k = rnd.choice(lst)
            t[k] = t[k][:-1]
            continue
        n, k, j = max(cands, key=lambda c: c[0])
        if j is None:
            t[k] = t[k][: n - 6].rstrip()
        elif isinstance(j, int):
            t[k][j] = t[k][j][: n - 6].rstrip()
        else:
            t[k][j[0]][j[1]] = t[k][j[0]][j[1]][: n - 6].rstrip()
    raise ValueError(f"could not shrink {t['kind']}")


PLAN = {  # test-v3: the kinds each section shows, 6 tabs each (Phase 41's templates, at the limits)
    "campus": ["photo"] * 6, "campus_life": ["photo", "band", "band", "band", "points", "chips"], "hostel_life": ["photo", "band", "band", "points", "table", "text"],
    "about": ["photo", "tiles", "text", "points", "points", "big"], "rankings": ["ranks", "ranks", "points", "text", "table", "list"],
    "courses": ["list", "list", "table", "seats", "chips", "points"], "admission": ["route", "list", "quota", "quota", "quota", "points"],
    "fees": ["table", "table", "big", "list", "points", "text"], "placements": ["photo", "big", "chips", "links", "band", "points"],
    "clinical": ["photo", "big", "chips", "links", "band", "points"], "opportunities": ["photo", "band", "band", "band", "points", "links"],
    "updates": ["links", "links", "links", "points", "text", "list"], "contact": ["links", "links", "points", "text", "tiles"],  # the last section: 5 (the end tab is the 6th)
}


def _college(name: str, short: str, stream: str, sections: list) -> dict:
    return {"format": v3.FORMAT, "name": name, "short_name": short, "city": "Testpur", "state": "Test Pradesh", "stream": stream,
            "type": "Private" if stream == "engineering" else "Govt Medical", "updated": "2026-11-20", "sections": sections}


def _sections(stream: str, rnd: random.Random, photos: list, kinds_of) -> list:
    out, k = [], 0
    for key in ORDER[stream]:
        tabs = []
        for i, kind in enumerate(kinds_of(key)):
            pic = None
            if kind in ("photo", "band"):
                pic, k = photos[k % len(photos)], k + 1
            tabs.append(shrink(draw(kind, rnd, f"{key} {i}", stream, key, pic), stream, key, rnd))
        out.append({"key": key, "tabs": tabs})
    return out


def v3_college(photos: list) -> dict:
    """test-v3: every section 6 tabs at the limits (ORDER engineering; clinical's plan is used by a medical test only)."""
    rnd = random.Random(42)
    return _college("TEST · Wit Cards V3 Sample", "TEST V3", "engineering", _sections("engineering", rnd, photos, lambda key: PLAN[key]))


FIT_NAMES = ["Alpha", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot", "Golf", "Hotel", "India"]
RANDOM_KINDS = [k for k in v3.KINDS]


def fit_colleges(photos: list, n: int = 8, seed: int = 404) -> list:
    """Q-404: n colleges x 71 random tabs (12 sections of 6, Contact 5; all 14 kinds; medical every third college)."""
    rnd, out = random.Random(seed), []
    for j in range(n):
        stream = "medical" if j % 3 == 2 else "engineering"
        out.append(_college(f"TEST · Wit Cards Fit Sample {FIT_NAMES[j]}", f"TEST Fit {FIT_NAMES[j]}", stream,
                            _sections(stream, rnd, photos, lambda key: [rnd.choice(RANDOM_KINDS) for _ in range(5 if key == "contact" else 6)])))
    return out
