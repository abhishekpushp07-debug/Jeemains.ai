"""Phase 56 (REQ-1222..1226, REQ-1228, REQ-1230): engineering v2 pages for the 5 pilots, by code templates only.

Reads: the verified facts (data/colleges/eng_v2/<id>.json, research/site_facts.py), the college's live stories (NIRF,
Wikidata, fees, contact, as today) and our Rank data (cutoffs.py: the same rows Rank shows). Writes: one new version of
each of the 11 sections as college.v3 tabs made of SEGMENTS (icon, title, 2-4 fact chips, a source line), the Facilities
grid, JoSAA rows that open Rank -> JEE Cut off, and the hero (type chip + 3 stat chips) on the About section.
Every word comes from templates/engineering_copy.json or is a verified fact's own value. Only the pilots are touched.

    python -m features.colleges.eng_v2 plan|apply [ids]
"""
import asyncio
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

DATA = Path(__file__).resolve().parents[2] / "data" / "colleges"
COPY = DATA / "templates" / "engineering_copy.json"
FACTS = DATA / "eng_v2"
FORMAT = "college.v3"
SEG_PER_TAB, MAX_TABS, SEG_PX = 3, 6, 400
_copy = None


def C() -> dict:
    global _copy
    _copy = _copy or json.loads(COPY.read_text())
    return _copy


def pilots() -> list:
    """Every v2 college: the Phase 56 pilots + the Phase 57 rollout (templates/engineering_copy.json)."""
    return C()["pilots"] + C().get("rollout", [])


def host(u: str) -> str:
    return re.sub(r"^www\.", "", urlparse(u).netloc.lower())


def _num(v: str) -> str:
    return "".join(re.findall(r"\d", v))


GENERIC = {"research", "centre", "center", "centres", "centers", "lab", "labs", "laboratory", "laboratories", "facility", "facilities", "central",
           "incubator", "incubation", "innovation", "makerspace", "the", "and", "of", "business", "incubators"}


def _canon(v: str) -> str:
    """"Health Centre" = "Health Center" (spelling), for duplicates only."""
    return re.sub(r"\bcentre", "center", v.lower()).strip(" .")


def clean(facts: list) -> dict:
    """key -> verified facts in show order (official first). Code rules only: one value for a number, no duplicates,
    no fest names under sports, no year-suffixed repeats, no residents number that is the students number."""
    by: dict = {}
    for f in sorted(facts, key=lambda f: f["from"] != "official"):
        by.setdefault(f["key"], []).append(f)
    from features.colleges.research.site_facts import NUMERIC
    out = {}
    fests = {x["value"].lower() for k in ("tech_fest", "cultural_fest") for x in by.get(k, [])}
    for k, fs in by.items():
        keep = []
        for f in fs:
            v = f["value"].strip(" .,;:")
            low = v.lower()
            if k == "sports_facility" and (low in fests or re.search(r"\bfest|bosm\b", low)):
                continue
            if k == "cultural_fest" and (re.search(r"sport", low) or low in {x["value"].lower() for x in by.get("tech_fest", [])}):
                continue
            if k == "tech_fest" and re.search(r"sport", low):  # a sports meet is not the technical fest (Phase 57 hand check)
                continue
            if k in ("research_centre", "lab_facility", "incubator", "makerspace") and set(re.findall(r"[a-z]+", low)) <= GENERIC:
                continue  # "Research center", "Labs": a generic word, not a name
            if any(_canon(low) == _canon(x["value"]) or (low.startswith(x["value"].lower() + " ") and re.fullmatch(r"\d{4}", low[len(x["value"]) + 1:])) for x in keep):
                continue
            keep = [x for x in keep if not (x["value"].lower().startswith(low + " ") and re.fullmatch(r"\d{4}", x["value"].lower()[len(low) + 1:]))]
            keep.append({**f, "value": v})
        if k in NUMERIC:
            keep = keep[:1]
        out[k] = keep
    if out.get("hostel_capacity") and out.get("students_count") and _num(out["hostel_capacity"][0]["value"]) == _num(out["students_count"][0]["value"]):
        out.pop("hostel_capacity")
    return out


def chip(f: dict) -> str:
    t = C()["chip"].get(f["key"], "{v}")
    v = f["value"]
    if v.islower():  # "business incubators" -> "Business incubators" (a cased name such as "graVITas" stays as written)
        v = v[:1].upper() + v[1:]
    m = re.match(r"([A-Za-z-]+):\s*\{[vV]\}$", t)
    if m and m.group(1).lower().rstrip("s") in v.lower():  # "Books: 1,40,166 Books" -> "1,40,166 Books" (the value says it)
        return v[:1].upper() + v[1:]
    return t.replace("{V}", v[:1].upper() + v[1:]).replace("{v}", v)


def src_of(fs: list) -> list:
    """A segment's source line: the EXACT page of every chip (iteration_79: a chip from iitk.ac.in/cmhw must not cite the
    home page because both are on iitk.ac.in). A second page on the same host shows its first path part."""
    out = []
    for f in fs:
        if f["url"] in [s["url"] for s in out]:
            continue
        lab = C()["source_wiki"] if f["from"] == "wikipedia" else host(f["url"])
        if lab in [s["label"].split("/")[0] for s in out]:
            part = next((x for x in urlparse(f["url"]).path.split("/") if x), "")
            lab = f"{lab}/{part[:14]}" if part else lab
        out.append({"url": f["url"], "label": lab})
    return out


def seg(key: str, chips: list, sources: list, claim: bool = False, **fmt) -> dict | None:
    s = C()["segments"][key]
    title = s["title"]
    for k, v in fmt.items():
        title = title.replace("{" + k + "}", str(v))
    # standing rule (iteration_78): a chip equal to / contained in its segment label says nothing; no real chip -> no segment
    chips = [c for c in chips if c and c.strip().lower() not in title.lower()][:4]
    if not chips:
        return None
    return {"key": key, "icon": s["icon"], "title": title, "chips": chips, "sources": sources, **({"claim": True, "claim_label": C()["claim"]} if claim else {})}


def fseg(key: str, F: dict, keys: list, claim: bool = False, title_key: str | None = None) -> dict | None:
    fs = [f for k in keys for f in F.get(k, [])][:4]
    return seg(title_key or key, [chip(f) for f in fs], src_of(fs), claim=claim)


def seg_h(g: dict) -> int:
    """The same estimate as the app's segHeight (src/colleges/viewer/tabs.ts): a segment card's height at 340 px."""
    w, r = 0, 1
    for c in g["chips"]:
        cw = min(240, len(c) * 7.4 + 24)
        if w + cw > 240:
            r, w = r + 1, 0
        w += cw + 6
    sw, sr = 0, 1  # the source line: one link per page, it may wrap
    for x in g.get("sources", []):
        lw = len(x["label"]) * 6.6 + 24
        if sw + lw > 240:
            sr, sw = sr + 1, 0
        sw += lw
    return 28 + 32 + 8 + r * 34 + 26 + (sr - 1) * 22


def pack(segs: list, title: str) -> list:
    """Segments into tabs: up to 3 a tab while they fit SEG_PX (the 340 x 720 fit budget less the title and source rows)."""
    segs = [s for s in segs if s]
    tabs, cur, h = [], [], 0
    for g in segs:
        gh = seg_h(g) + (10 if cur else 0)
        if cur and (len(cur) >= SEG_PER_TAB or h + gh > SEG_PX):
            tabs.append({"kind": "segments", "segments": cur})
            cur, h, gh = [], 0, seg_h(g)
        cur.append(g)
        h += gh
    if cur:
        tabs.append({"kind": "segments", "segments": cur})
    tabs = tabs[:MAX_TABS]
    if tabs:
        tabs[0]["title"] = title
    return tabs


def _tab(d: dict, kind: str, title: str | None = None) -> list:
    return [t for t in (d.get("tabs") or []) if t.get("kind") == kind and (title is None or t.get("title") == title)]


def inr_lakh(n) -> str:
    return f"{n / 100000:.2f}".rstrip("0").rstrip(".")


# ---------- the 11 sections ----------
def about(c: dict, old: dict, F: dict) -> list:
    tiles = {f["label"]: f["value"] for t in _tab(old, "tiles") for f in t["facts"]}
    tsrc = _srcs([u for t in _tab(old, "tiles") for u in t.get("sources", [])])
    if not tsrc and official(c, old):  # About tiles without a source line: the college's own site (its record's facts)
        tsrc = [{"url": official(c, old), "label": host(official(c, old))}]
    basics = seg("basics", [f"Established {tiles['Established']}" if tiles.get("Established") else None, c.get("type"), ", ".join(x for x in (c.get("city"), c.get("state")) if x)], tsrc)
    people_f = [f for k in ("students_count", "faculty_count") for f in F.get(k, [])]
    phd = isinstance(tiles.get("Ph.D. (full time)"), int)
    psrc = src_of(people_f) + ([x for x in tsrc if "nirf" in x["label"]][:1] or tsrc[:1] if phd else [])
    people = seg("people", [chip(f) for f in people_f] + [f"Ph.D. scholars: {tiles['Ph.D. (full time)']:,}" if phd else None], psrc[:2])
    campus = fseg("campus", F, ["campus_area", "departments_count"])
    alum = [r["label"] for t in _tab(old, "list", "Famous alumni") for r in t["rows"]][:4]
    asrc = [{"url": u, "label": host(u)} for t in _tab(old, "list", "Famous alumni") for u in t.get("sources", [])][:1]
    return pack([basics, people, campus, seg("alumni", alum, asrc)], C()["sections"]["about"])


def rankings(c: dict, old: dict, F: dict) -> list:
    rows = [r for t in _tab(old, "ranks") for r in t["rows"]]
    by: dict = {}
    for r in rows:
        by.setdefault(r["type"], []).append(r)
    segs = []
    for typ, rs in sorted(by.items(), key=lambda kv: kv[0] != "NIRF Engineering"):
        rs = sorted(rs, key=lambda r: -int(r.get("year") or 0))
        chips = [f"{r['year']}: #{r['rank']}" if r.get("rank") not in (None, "Not ranked") else f"{r['year']}: not ranked" for r in rs][:4]
        segs.append(seg("nirf_eng" if typ == "NIRF Engineering" else "nirf_other", chips, [{"url": rs[0]["source"], "label": host(rs[0]["source"])}], type=typ))
    return pack(segs, C()["sections"]["rankings"])


def _short(b: str) -> str:
    return C()["branch_short"].get(b, b if len(b) <= 18 else b[:16].rstrip() + "…")


def admission(c: dict, old: dict, F: dict) -> tuple:
    """-> (tabs, top Open row). Rows from our Rank data (cutoffs.py), each with the link Rank opens (REQ-1228)."""
    from features.colleges import cutoffs as co
    A = C()["admission"]
    ids = c.get("rank_ids") or {}
    if not ids:
        return [], None
    exam, ref = next(iter(ids.items()))
    rows = list(co._exam_rows(exam, ref))
    src = _srcs(co._src(exam))
    score = exam == "bitsat"
    key = "closing_score" if score else "closing_rank"
    open_rows = [r for r in rows if r["category"] in ("GEN", "All", "GM")]  # GM: COMEDK's general merit
    top = (max if score else min)(open_rows, key=lambda r: r[key]) if open_rows else None
    route = seg("route", A.get(f"route_{exam}") or A["route_jee"], src)
    topseg = seg("top_branch", [_short(top["branch"]), f"{'Score' if score else 'Open close'}: {top[key]:,}", f"{top['exam']} {top['year']}"], src) if top else None
    tabs = pack([route, topseg], C()["sections"]["admission"])
    cats = ["All"] if score else [x for x in ("GEN", "EWS", "OBC-NCL", "SC", "ST", "GM") if any(r["category"] == x for r in rows)]
    for cat in cats:
        rs = sorted([r for r in rows if r["category"] == cat], key=lambda r: -r[key] if score else r[key])[:4]
        if sum(len(r["branch"]) > 30 for r in rs) >= 2:  # long two-line names: 3 rows still fit 340 x 720
            rs = rs[:3]
        if not rs or len(tabs) >= MAX_TABS:
            continue
        tabs.append({"kind": "list", "title": A["list_bitsat"] if score else A["list"].replace("{category}", "Open" if cat == "GEN" else cat), "year": rs[0]["year"],
                     "sources": [s["url"] for s in src],  # no note: 4 long rows fill a 340 x 720 page (the page footer says "estimate")
                     "rows": [{"label": r["branch"], "sub": A["sub"].replace("{category}", "Open" if cat == "GEN" else cat).replace("{round}", r["round"]), "value": r[key],
                               "link": {"exam": exam, "college": ref, "branch": r["branch"], "category": cat, "close": r[key]}} for r in rs]})
    return tabs, top


def _yrs(label: str) -> str:
    return re.sub(r"\s*\[(\d+) Years? Program\(s\)\]", r" \1-yr", label)


def _srcs(urls: list, n: int = 2) -> list:
    out = []
    for u in urls:
        if host(u) not in [x["label"] for x in out]:
            out.append({"url": u, "label": host(u)})
    return out[:n]


def courses(c: dict, old: dict, F: dict) -> list:
    progs = [f"{_yrs(r['label'])}: {r['value']:,} seats" for t in _tab(old, "list") for r in t.get("rows", []) if isinstance(r.get("value"), int)][:4]
    psrc = [{"url": u, "label": host(u)} for t in _tab(old, "list") for u in t.get("sources", [])][:1]
    if not progs:
        progs = [p for card in old.get("cards", []) for p in card.get("points", []) if len(p) <= 40][:4]
        psrc = [{"url": u, "label": host(u)} for u in old.get("sources", [])][:1]
    deps = F.get("department", [])
    dsegs = [seg("departments", [chip(f) for f in deps[i:i + 4]], src_of(deps[i:i + 4])) for i in range(0, min(len(deps), 16), 4)]
    return pack([seg("programmes", progs, psrc)] + dsegs, C()["sections"]["courses"])


def placements(c: dict, old: dict, F: dict) -> list:
    def rows(title):
        return [(r, t) for t in _tab(old, "list", title) for r in t["rows"]]
    lab = lambda r: _yrs(r["label"])
    placed = rows("Placed")
    med = rows("Median salary")
    yr = (re.search(r"(20\d\d-\d\d)", (placed or med or [({"sub": ""}, {})])[0][0].get("sub", "")) or [None, ""])[1]
    psrc = [{"url": u, "label": host(u)} for _, t in (placed or med)[:1] for u in t.get("sources", [])][:1]
    a = seg("placed", [f"{lab(r)}: {r['value']['percent']}%" for r, _ in placed if isinstance(r.get("value"), dict) and "percent" in r["value"]], psrc, year=yr)
    b = seg("median", [f"{lab(r)}: ₹{inr_lakh(r['value']['inr'])} L" for r, _ in med if isinstance(r.get("value"), dict) and r["value"].get("inr")], psrc, year=yr)
    claims = fseg("claims", F, ["highest_package", "average_package", "placement_percent"], claim=True)
    rec = fseg("recruiters", F, ["recruiter"], claim=True)
    return pack([a, b, claims, rec], C()["sections"]["placements"])


def facilities(c: dict, old: dict, F: dict) -> list:
    K = C()["facility_keys"]
    segs = [fseg(k, F, K[k]) for k in C()["facility_order"]]
    G = C()["grid"]
    grid = {"kind": "grid", "title": G["title"], "note": f"{G['on']} · {host(official(c, old) or '')}".rstrip(" ·"),
            "grid": [{"key": k, "icon": C()["segments"][k]["icon"], "label": C()["segments"][k]["title"],
                      "on": any(f["from"] == "official" for kk in K[k] for f in F.get(kk, []))} for k in C()["facility_order"]],
            "sources": sorted({f["url"] for k in K.values() for kk in k for f in F.get(kk, []) if f["from"] == "official"})[:2]}
    rest = pack(segs, C()["sections"]["hostel_life"])
    if rest:
        rest[0].pop("title", None)
    return ([grid] + rest)[:MAX_TABS]


def official(c: dict, old: dict) -> str | None:
    return (json.loads((FACTS / f"{c['id']}.json").read_text()).get("site") if (FACTS / f"{c['id']}.json").exists() else None)


def campus_life(c: dict, old: dict, F: dict) -> list:
    fests = fseg("fests", F, ["tech_fest", "cultural_fest"])
    clubs = F.get("club", [])
    csegs = [seg("clubs", [chip(f) for f in clubs[i:i + 4]], src_of(clubs[i:i + 4])) for i in range(0, min(len(clubs), 8), 4)]
    return pack([fests] + csegs, C()["sections"]["campus_life"])


def research(c: dict, old: dict, F: dict) -> list:
    tiles = [f for t in _tab(old, "tiles") for f in t["facts"]]
    tsrc = [{"url": u, "label": host(u)} for t in _tab(old, "tiles") for u in t.get("sources", [])][:1]
    yr = (re.search(r"(20\d\d-\d\d)", " ".join(t.get("note", "") for t in _tab(old, "tiles"))) or [None, ""])[1]
    nirf = seg("research_nirf", [f"{f['label']}: {f['value']:,}" if isinstance(f["value"], int) else f"{f['label']}: {f['value']}" for f in tiles], tsrc, year=yr)
    inc = fseg("incubation", F, ["incubator", "startups_count", "makerspace"])
    cen = F.get("research_centre", [])
    csegs = [seg("centres", [chip(f) for f in cen[i:i + 4]], src_of(cen[i:i + 4])) for i in range(0, min(len(cen), 8), 4)]
    return pack([nirf, inc] + csegs, C()["sections"]["opportunities"])


def fees(c: dict, old: dict, F: dict) -> list:
    src = [{"url": u, "label": host(u)} for u in (old.get("sources") or [s for t in old.get("tabs", []) for s in t.get("sources", [])])][:1]
    if old.get("format") == FORMAT:  # a v3 Fees (VIT): its own rows, as chips
        rs = [r for t in _tab(old, "list") for r in t["rows"] if isinstance(r.get("value"), dict) and r["value"].get("inr")]
        segs = [seg("tuition", [f"{r['label']}: ₹{inr_lakh(r['value']['inr'])} L" for r in rs[i:i + 4]], src) for i in range(0, min(len(rs), 8), 4)]
        return pack(segs, C()["sections"]["fees"])
    if old.get("by_course"):  # COMEDK's official fee per course (Rank data), when the owner gave none
        vals = sorted({b["fee_per_year_inr"] for b in old["by_course"] if isinstance(b.get("fee_per_year_inr"), int)})
        ch = [C()["chip_fee_all"].replace("{lakh}", inr_lakh(vals[0]))] if len(vals) == 1 else [f"{_short(b['branch'])}: ₹{inr_lakh(b['fee_per_year_inr'])} L" for b in old["by_course"][:4]]
        return pack([seg("tuition", ch, src)], C()["sections"]["fees"])
    t = old.get("tuition_per_year_inr")
    tu = seg("tuition", [f"₹{inr_lakh(t)} L a year" if isinstance(t, int) else None, f"Year {old['year']}" if old.get("year") and isinstance(t, int) else None], src)
    oth = seg("other_fees", [f"Hostel & mess: ₹{inr_lakh(old['hostel_mess_per_year_inr'])} L" if isinstance(old.get("hostel_mess_per_year_inr"), int) else None,
                             f"One-time: ₹{inr_lakh(old['one_time_inr'])} L" if isinstance(old.get("one_time_inr"), int) else None], src)
    return pack([tu, oth], C()["sections"]["fees"])


def updates(c: dict, old: dict, F: dict) -> list:
    return [{"kind": "links", "title": C()["sections"]["updates"], "links": [{"icon": "bell", "label": u["label"], "sub": u["sub"], "url": u["url"]} for u in C()["updates"]],
             "sources": [u["url"] for u in C()["updates"]][:1]}]


def hero(c: dict, secs: dict, top: dict | None, F: dict) -> dict:
    H = C()["hero"]
    chips = []
    rk = next((r for t in _tab({"tabs": secs.get("_old_rankings", [])}, "ranks") for r in t["rows"] if r["type"] == "NIRF Engineering" and r.get("year") == 2025 and isinstance(r.get("rank"), int)), None)
    if rk:
        chips.append({"key": "nirf", "label": H["nirf"].replace("{yy}", "25").replace("{rank}", str(rk["rank"])), "source": rk["source"]})
    if top:
        ex, ref = next(iter(c["rank_ids"].items()))
        score = ex == "bitsat"
        chips.append({"key": "cutoff", "label": (H["bitsat"] if score else H["josaa"]).replace("{branch}", _short(top["branch"])).replace("{close}", f"{top['closing_score' if score else 'closing_rank']:,}"),
                      "link": {"exam": ex, "college": ref, "branch": top["branch"], "category": top["category"]}})
    med = next((r for t in secs.get("_old_placements", []) if t.get("title") == "Median salary" for r in t["rows"] if isinstance(r.get("value"), dict) and r["value"].get("inr")), None)
    msrc = next((t.get("sources", [None])[0] for t in secs.get("_old_placements", []) if t.get("title") == "Median salary"), None)
    if med:
        chips.append({"key": "median", "label": H["median"].replace("{lakh}", inr_lakh(med["value"]["inr"])), "source": msrc})
    if len(chips) < 3 and F.get("campus_area"):
        chips.append({"key": "area", "label": H["area"].replace("{area}", F["campus_area"][0]["value"]), "source": F["campus_area"][0]["url"]})
    if len(chips) < 3 and not rk:  # Phase 57: no NIRF Engineering rank: the newest other NIRF rank
        oth = sorted((r for t in _tab({"tabs": secs.get("_old_rankings", [])}, "ranks") for r in t["rows"] if r["type"] in H["nirf_labels"] and isinstance(r.get("rank"), int)), key=lambda r: -int(r.get("year") or 0))
        if oth:
            r = oth[0]
            chips.insert(0, {"key": "nirf", "label": H["nirf_any"].replace("{label}", H["nirf_labels"][r["type"]]).replace("{yy}", str(r["year"])[2:]).replace("{rank}", str(r["rank"])), "source": r["source"]})
    if len(chips) < 3 and F.get("students_count"):
        chips.append({"key": "students", "label": H["students"].replace("{v}", F["students_count"][0]["value"]), "source": F["students_count"][0]["url"]})
    return {"type_chip": C()["type_chip"].get(c.get("type"), c.get("type")), "chips": chips[:3], "micro": C()["micro"]}


BUILD = {"about": about, "rankings": rankings, "courses": courses, "placements": placements, "hostel_life": facilities,
         "campus_life": campus_life, "opportunities": research, "fees": fees, "updates": updates}


def build(c: dict, live: dict) -> dict:
    """c: the college doc; live: story key -> its live data. -> story key -> new data (college.v3 + section_title)."""
    F = clean(json.loads((FACTS / f"{c['id']}.json").read_text())["facts"])
    out = {}
    for k, fn in BUILD.items():
        tabs = fn(c, live.get(k) or {}, F)
        if tabs:
            out[k] = tabs
    adm, top = admission(c, live.get("admission") or {}, F)
    if adm:
        out["admission"] = adm
    if live.get("contact", {}).get("format") == FORMAT:
        out["contact"] = live["contact"]["tabs"]
    today = dt.date.today().isoformat()
    for k, tabs in out.items():
        for t in tabs:
            t.setdefault("checked_on", today)
    from features.colleges import v3
    from features.colleges.router import QUICK

    def quick(k):
        old = live.get(k) or {}
        return v3.quick(k, old) if old.get("format") == FORMAT else QUICK.get(k, lambda d: {})(old) if old else {}
    data = {k: {"format": FORMAT, "v2e": True, "section_title": C()["sections"][k], "tabs": tabs, "quick": {a: b for a, b in quick(k).items() if b not in ([], {})}} for k, tabs in out.items()}
    # Compare / quick facts (iteration_77): the NIRF median the hero shows, as the old v3 quick fact
    med = next((r for t in (live.get("placements") or {}).get("tabs", []) if t.get("title") == "Median salary" for r in t["rows"] if isinstance(r.get("value"), dict) and r["value"].get("inr")), None)
    if med and "placements" in data and "median_lpa" not in data["placements"]["quick"]:
        data["placements"]["quick"]["median_lpa"] = round(med["value"]["inr"] / 100000, 1)
    for k in BUILD:  # no verified fact for an old section (fees: official only): it is not shown, never shown half old (Phase 58)
        if k not in data and k != "about" and live.get(k):
            data[k] = {"format": FORMAT, "v2e": True, "applicable": False, "section_title": C()["sections"][k], "tabs": [], "quick": quick(k)}
    data["about"]["hero"] = hero(c, {"_old_rankings": (live.get("rankings") or {}).get("tabs", []), "_old_placements": (live.get("placements") or {}).get("tabs", [])}, top, F)
    return data


async def run(apply: bool, ids: list) -> dict:
    from motor.motor_asyncio import AsyncIOMotorClient
    from features.colleges.importer import STORIES_COLL
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    rep = {}
    for cid in ids:
        assert cid in pilots(), cid  # REQ-1230: pilots only
        c = await db["colleges"].find_one({"id": cid}, {"_id": 0})
        # the source of each section: its newest version that is not a v2 build (a re-run never reads its own output)
        live = {}
        async for s in db[STORIES_COLL].find({"college_id": cid}, {"_id": 0}).sort("version", -1):
            if s["story"] not in live and s["story"] != "campus" and not (s["data"] or {}).get("v2e"):
                live[s["story"]] = s["data"]
        from features.colleges import v2
        v1 = {x["section"]: x["data"] async for x in db["college_sections"].find({"college_id": cid, "live": True}, {"_id": 0})}
        for k, d in (v2.from_v1(v1) if v1 else {}).items():  # what the v1 sections show today (fees, courses, campus life)
            live.setdefault(k, d)
        if not live.get("fees") and "comedk" in (c.get("rank_ids") or {}):  # the router's COMEDK fee (Rank data)
            from features.colleges.cutoffs import comedk_fees
            live["fees"] = comedk_fees(c["rank_ids"]["comedk"]) or {}
        data = build(c, live)
        rep[cid] = {k: len(v["tabs"]) for k, v in data.items()}
        if apply:
            now = dt.datetime.now(dt.timezone.utc).isoformat()
            for k, d in data.items():
                last = await db[STORIES_COLL].find_one({"college_id": cid, "story": k}, sort=[("version", -1)])
                await db[STORIES_COLL].update_many({"college_id": cid, "story": k, "live": True}, {"$set": {"live": False}})
                await db[STORIES_COLL].insert_one({"college_id": cid, "story": k, "version": (last or {}).get("version", 0) + 1, "live": True, "data": d,
                                                   "file": "phase56_eng_v2", "imported_at": now})
    return rep


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    ids = sys.argv[2:] or pilots()
    print(json.dumps(asyncio.run(run(sys.argv[1] == "apply", ids)), indent=1))
