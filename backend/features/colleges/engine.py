"""Phase 43a pocket h (REQ-1044..1054, 1057): the free-facts engine's code templates. A list entry + the toolkit's
answers -> a college.v3 draft. Every value is a fetched value (NIRF, Wikidata, our Rank data, MCC, official fee
documents, Commons) turned into tabs by code; NO model writes any text, and nothing is invented. A section with no
real fact is left out (it stays "coming soon" and the cover hides it), except Fees, which says "Not available" with
the Official website link (REQ-1045). Each tab carries its own sources and checked_on.

Sections (the plan order, v2.ORDER): campus (the variety picker's photos), campus_life (fests / clubs that are Wikidata
items), about (established, founder, campus area, students, Ph.D. numbers, motto, the one-line description, famous
alumni), rankings (NIRF 2023-2025, every category), courses (sanctioned intake), admission (Rank data / MCC 2025 R1 with
PwD rows apart), fees (a verified group fee, else Not available + Official website), placements (engineering: median
salary + % placed), opportunities (sponsored research + consultancy), contact (official website + map).
Hostel life, Updates (the shared exam feed shows anyway) and Clinical have no structured source: left out."""
import re

from features.colleges import lists as L, v2, v3
from features.colleges.pocket import CAT_ORDER, _tabs, _title, caption, credit, plain_name, short_of, type_of
from features.colleges.research import fees as F, net, nirf, official as O

# REQ-1051: Wikidata "instance of" -> our type, only where the label says it outright (anything else: "type unknown")
P31_TYPE = {"engineering": [(r"\bdeemed (to be )?university\b", "Deemed"), (r"\bprivate (university|college|engineering college|institute)\b", "Private"),
                            (r"\bstate (public )?university\b|\bstate technical university\b", "State Govt")],
            "medical": [(r"\bdeemed (to be )?university\b", "Deemed"), (r"\bprivate (university|medical college)\b", "Private"),
                        (r"\bgovernment medical college\b|\bpublic medical school\b", "Govt Medical"), (r"\bcentral university\b", "Central University"),
                        (r"\binstitutes? of national importance\b", "Institute of National Importance")]}  # Phase 48: the label says it outright


def wikidata_type(wd: dict, stream: str) -> tuple:
    """-> (type, "Wikidata instance of '<label>' (<item URL>)") or ("", None)."""
    kinds = (wd.get("instance_of") or {}).get("value") or []
    hits = {t: k for k in kinds for pat, t in P31_TYPE[stream] if re.search(pat, k, re.I)}
    if len(hits) == 1:  # two different types named (e.g. deemed + private): not conclusive
        t, k = next(iter(hits.items()))
        return t, f"Wikidata instance of '{k}' ({wd['wikidata']})"
    return "", None


def _crore(n: int) -> float:
    return round(n / 1e7, 1)


def draft(e: dict, base: dict | None, stream: str, got: dict) -> tuple:
    """-> (college.v3 draft, filled[], unknown[], problems[], where the type came from)."""
    filled, unknown, problems, secs = [], [], [], {}
    today = net.today()
    nf, wd, ex = got.get("nirf") or {}, got.get("wikidata") or {}, got.get("extras") or {}
    wd_ok = wd.get("status") == "ok"
    state = e.get("state") or (wd["state"]["value"] if wd_ok and wd.get("state") else "")
    raw = e.get("mcc_institute") or (got.get("mcc") or {}).get("raw")
    if not state and raw:  # the MCC PDF's own address line ends "..., <State>, <PIN>"
        m = re.search(r",\s*([A-Za-z &()]+?)\s*,\s*\d{6}\s*$", raw)
        state = re.sub(r"\s*\(NCT\)$", "", m.group(1).strip()) if m else ""
    if not state and e.get("id"):  # Phase 53: the verified official type row's state column (NMC seat matrix: "Maharashtra MH/002/G/1 …")
        state = (O.type_for(e["id"], stream) or {}).get("state") or ""
    # Phase 47 (CTO): e["short"] = the short name from the college's own official home page brand line (list entry + short_source)
    short = e.get("short") or (base or {}).get("short") or short_of(e["name"]) or plain_name(_title(e["name"]), _title(e["city"])) or (
        re.sub(r"\s*\([^)]*\)", "", _title(e["name"])).strip() if len(e["name"]) > 60 else None)  # Phase 45: "(Deemed-to-be-university)" off a > 60-letter name
    cid = (base or {}).get("id") or e.get("id")
    typ, typ_from = type_of(e["name"], base)
    off = None
    if not typ and (off := O.type_for(cid, stream)):  # Phase 43b (REQ-1066): the curated official type, before Wikidata
        typ, typ_from = off["type"], f"official: {off['says']} ({off['source']})"
    if not typ and wd_ok:
        typ, typ_from = wikidata_type(wd, stream)
    head = {"format": v3.FORMAT, "stream": stream, "name": (base or {}).get("name") or _title(e["name"]),
            **({"short_name": short} if short else {}),
            "city": (base or {}).get("city") or _title(e["city"]), "state": (base or {}).get("state") or state, "type": typ, "updated": today,
            **({"id": e["id"]} if e.get("match") == "new" and e.get("id") else {})}  # one id everywhere: the list's
    if not typ:
        unknown.append("type unknown: not in our base list, not given by the official name, and Wikidata's 'instance of' names no type outright")
    if not head["state"]:
        unknown.append("state: no source gave it")
    site = wd["website"]["value"] if wd_ok and wd.get("website") else None
    site_src = None
    if not site and (o_site := (O.site_entry(cid) or (short and O.site_entry(L.slug(short))))):  # Phase 45: a new college's public id is its short name's  # Phase 44: an official source's website, when Wikidata gave none
        site, site_src = o_site["site"], o_site["source"]
    W = wd.get("wikidata")

    # ---- campus: up to 4 photos of different subjects (the variety picker), credited, captioned from their titles
    photos = []
    for c in (got.get("photos") or {}).get("picked", []):
        t = {"kind": "photo", "picture": {"source": c["file_page"], "license": c["license"], "credit": credit(c.get("author"))},
             "caption": caption(c.get("caption_from_file_name") or c.get("title", ""), head.get("short_name") or head["name"])}
        try:
            v3.tab(t, "campus photo", stream, "", "campus")
            photos.append(t)
        except v3.Bad as x:
            problems.append(f"campus photo {c['file_page'][-60:]}: {str(x)[:100]}")
    if photos:
        secs["campus"] = photos
        filled.append(f"campus: {len(photos)} Commons photos ({', '.join(c['sub_place'] for c in got['photos']['picked'])[:120]})")
    else:
        unknown.append("campus: no free-licence Commons photo passed the research rules")

    # ---- campus life: fests / clubs that are Wikidata items of their own
    fc = ex.get("fests_clubs") or []
    if fc:
        rows = [{"label": f["name"][:60], "sub": f["kind"][:60]} for f in fc]
        t, p = _tabs(lambda part, k: {"kind": "list", "title": "Fests & clubs" + (" (contd.)" if k else ""), "rows": part,
                                      "sources": [f["source"] for f in fc], "checked_on": today}, rows, "fests", stream, "campus_life")
        secs["campus_life"], problems = t, problems + p
        filled += [f"campus_life.{r['label']}" for r in rows]
    else:
        unknown.append("campus life: no fest / club is a Wikidata item of its own")

    # ---- about
    about = []
    facts, fsrc = [], []
    if off:  # the type with the official page that states it (shown in the tab's sources)
        facts.append({"label": "Type", "value": off["shown"]})
        fsrc.append(off["source"])
    if wd_ok and wd.get("established"):
        facts.append({"label": "Established", "value": str(wd["established"]["value"])})  # a year, never "1,958"
        fsrc.append(wd["established"]["source"])
    else:
        unknown.append("about.Established: " + ("Wikidata " + wd.get("status", "?") if not wd_ok else "Wikidata has no inception date"))
    if ex.get("campus_area"):
        a = ex["campus_area"]
        facts.append({"label": "Campus", "value": f"{v3.group(a['value']) if a['value'] >= 1000 else a['value']} {a['unit']}"})
        fsrc.append(a["source"])
    if ex.get("students"):
        facts.append({"label": "Students" + (f" ({ex['students']['year']})" if ex["students"].get("year") else ""), "value": ex["students"]["value"]})
        fsrc.append(ex["students"]["source"])
    phd = nf.get("phd") or {}
    yr = next((phd[k].get("year") for k in phd if phd[k].get("year")), None)
    for k, lab in (("pursuing_full_time", "Ph.D. (full time)"), ("pursuing_part_time", "Ph.D. (part time)"), ("graduated_full_time", "Ph.D. graduates")):
        if k in phd and len(facts) < v3.ITEMS["tiles"]:
            facts.append({"label": lab, "value": phd[k]["value"]})
            fsrc.append(phd[k]["source"])
    if facts:
        about.append({"kind": "tiles", "title": "At a glance", "facts": facts, **({"note": f"Ph.D.: NIRF {nirf.YEAR} data sheet, {yr}"} if yr and phd else {}),
                      "sources": list(dict.fromkeys(fsrc)), "checked_on": today})
    rows = []
    if ex.get("founder") and len(ex["founder"]["value"]) <= v3.CHARS["label"]:
        rows.append({"label": ex["founder"]["value"], "sub": "Founder"})
    motto = ex.get("motto")
    if motto and len(motto["value"]) <= v3.CHARS["label"]:
        rows.append({"label": motto["value"], "sub": "Motto" + (f" ({motto['language']})" if motto.get("language") and motto["language"] != "en" else "")})
    if rows:
        about.append({"kind": "list", "title": "Founder & motto" if len(rows) == 2 else rows[0]["sub"].split(" (")[0], "rows": rows, "sources": [ex["wikidata"]], "checked_on": today})
    d = (ex.get("description") or {}).get("value")
    if d and len(d) >= 12:
        about.append({"kind": "text", "title": "In one line", "text": d[0].upper() + d[1:], "note": "Wikidata's description", "sources": [ex["wikidata"]], "checked_on": today})
    al = ex.get("alumni") or []
    if al:
        arows = [{"label": a["name"][:60], **({"sub": a["occupation"][:60]} if a.get("occupation") else {})} for a in al]
        t, p = _tabs(lambda part, k: {"kind": "list", "title": "Famous alumni" + (" (contd.)" if k else ""), "rows": part,
                                      "note": "Wikidata: educated here, most-linked first", "sources": [a["source"] for a in al], "checked_on": today},
                     arows, "alumni", stream, "about")
        about += t
        problems += p
    if about:
        secs["about"] = about[:v3.MAX_TABS]
        filled += [f"about.{f['label']}: {f['value']}" for f in facts] + [f"about.{r['sub']}: {r['label']}" for r in rows] + ([f"about.alumni: {len(al)}"] if al else [])

    # ---- rankings: NIRF 2023-2025 in every category it appears in (one tab a year); the list's row when nothing else
    hist = (got.get("history") or {}).get("rows") or []
    if not hist and (e.get("nirf_rank") or e.get("nirf_band")):
        hist = [{"type": v2.NIRF[stream], "rank": e.get("nirf_rank") or e["nirf_band"], "year": nirf.YEAR, "source": e["sources"][0]}]
    by_year: dict = {}
    for r in hist:
        by_year.setdefault(r["year"], []).append({"type": r["type"], "rank": r["rank"], "year": r["year"], "source": r["source"]})
    if by_year:
        secs["rankings"] = [{"kind": "ranks", "title": f"NIRF {y}", "rows": rs[:v3.ITEMS["ranks"]], "sources": list(dict.fromkeys(r["source"] for r in rs)), "checked_on": today}
                            for y, rs in sorted(by_year.items(), reverse=True)]
        filled += [f"rankings: {r['type']} {r['year']} #{r['rank']}" for r in hist]
    else:
        unknown.append("rankings: not in any NIRF 2023-2025 list")

    # ---- courses: sanctioned intake per programme (NIRF data sheet)
    intake = nf.get("intake") or []
    if intake:
        rows = [{"label": r["programme"], "sub": f"Sanctioned intake {r['year']}", "value": r["value"]} for r in intake]
        t, p = _tabs(lambda part, k: {"kind": "list", "title": "Sanctioned intake" + (" (contd.)" if k else ""), "rows": part,
                                      "note": f"NIRF {nirf.YEAR} data sheet", "sources": [intake[0]["source"]], "checked_on": today}, rows, "intake", stream, "courses")
        secs["courses"], problems = t, problems + p
        filled += [f"courses.{r['label']}: {r['value']}" for r in rows]
    else:
        unknown.append("courses: no NIRF data sheet intake" + ("" if e.get("nirf_id") else " (a band / non-NIRF entry has no data sheet link)"))

    # ---- admission
    if stream == "engineering":
        rk = got.get("rank") or {}
        if rk.get("status") == "ok" and rk.get("admission_tabs"):
            pri = lambda t: next((i for i, c in enumerate(CAT_ORDER) if c in t["title"].split("·")[-1].upper()), 9) + (5 if "PWD" in t["title"].upper() else 0)
            groups: dict = {}
            for x in sorted(rk["admission_tabs"], key=pri):
                groups.setdefault(x["title"], []).append(x)
            contd = lambda t, i: {**t, "title": t["title"] + " (contd.)"} if i and len(t["title"]) + 9 <= v3.CHARS["title"] else t  # Phase 43b: a repeat says so
            tabs = [contd(g[i], i) for i in range(max(len(g) for g in groups.values())) for g in groups.values() if i < len(g)]
            secs["admission"] = tabs[:v3.MAX_TABS]
            filled.append(f"admission: {sum(len(t['rows']) for t in secs['admission'])} closing ranks from our Rank data ({rk.get('year')})")
        else:
            unknown.append("admission: " + (rk.get("note") or rk.get("status", "no rank data")))
    else:
        m = got.get("mcc") or {}
        if m.get("status") == "ok":
            by: dict = {}
            for r in m["rows"]:
                by.setdefault(r["quota"], []).append(r)
            tabs = []
            cat = lambda c: (10 if "PWD" in c.upper() else 0) + (-1 if re.sub(r"-PWD$", "", c.upper()) == "OPEN" else next((i for i, x in enumerate(CAT_ORDER) if c.upper().startswith(x)), 9))
            for q, rs in sorted(by.items(), key=lambda kv: (not re.match(r"open seat|all india", kv[0], re.I), kv[0])):
                rows = [{"label": r["category"], "sub": f"Round 1 · {r['seats_allotted']} seat{'s' if r['seats_allotted'] != 1 else ''} allotted", "value": r["closing_rank"]}
                        for r in sorted(rs, key=lambda r: (cat(r["category"]), r["closing_rank"]))]
                qn = q if re.search(r"quota", q, re.I) else f"{q} quota"
                t, p = _tabs(lambda part, k, qn=qn: {"kind": "list", "title": f"MCC {qn} closing ranks" + (" (contd.)" if k else ""), "year": 2025, "rows": part,
                                                   "note": "MBBS, MCC 2025 R1. PwD rows apart. Estimate, not a guarantee.", "sources": [m["source"]], "checked_on": m["fetched_on"]},
                             rows, f"mcc {q}", stream, "admission")
                tabs += t
                problems += p
            secs["admission"] = tabs[:v3.MAX_TABS]
            if len(tabs) > v3.MAX_TABS:
                unknown.append(f"admission: {len(tabs) - v3.MAX_TABS} more MCC tabs than a section holds")
            filled.append(f"admission: {sum(len(t['rows']) for t in secs['admission'])} MCC 2025 R1 closing ranks ({m['institute'][:60]})")
        else:
            unknown.append(f"admission: MCC 2025 R1: {m.get('status')}")

    # ---- fees: a verified group-level official fee, else "Not available" with the Official website link
    if "fee" in got:
        fee = got["fee"]
    else:  # Phase 43b (REQ-1068): the college's own listed official fee document first, then a group fee
        own = O.fee_for(cid)
        fee = own if "rows" in own else (F.for_college({**head, "stream": stream}) if typ else None)
        if "rows" not in own:
            unknown.append(f"fees (own document): {own['why']}")
    if fee:
        secs["fees"] = [{"kind": "list", "title": fee.get("title") or "Yearly fees", **({"head": fee["head"]} if fee.get("head") else {}),
                         "rows": [{"label": r["label"], **({"sub": r["sub"]} if r.get("sub") else {}), "value": r["value"]} for r in fee["rows"]],
                         "note": n if len(n := f"Academic year {fee['year']}. {fee.get('note') or ''}".strip()) <= v3.CHARS["note"] else f"Academic year {fee['year']}.",
                         "year": int(str(fee["year"])[:4]),
                         "sources": [fee["source"]], "checked_on": today}]
        filled.append(f"fees: {fee['group']} ({fee['label']}, {fee['year']})")
    elif site:
        secs["fees"] = [{"kind": "links", "title": "Fees", "links": [{"icon": "globe", "label": "Fees: Not available", "sub": f"See {v2.host(site)}", "url": site}],
                         "sources": [site], "checked_on": today}]
        unknown.append("fees: no official fee document readable as text (research/fees.py): Not available + Official website")
    else:
        unknown.append("fees: no official fee document and no official website")

    # ---- placements (engineering): median salary + % placed (placed / graduated), per programme
    med, placed = nf.get("median_salary") or [], nf.get("placed") or []
    if stream == "engineering" and (med or placed):
        tabs = []
        if placed:
            rows = [{"label": r["programme"], "sub": f"{v3.group(r['placed'])} of {v3.group(r['graduated'])} graduates, {r['graduating_year']}", "value": {"percent": r["percent"]}} for r in placed]
            t, p = _tabs(lambda part, k: {"kind": "list", "title": "Placed" + (" (contd.)" if k else ""), "rows": part,
                                          "note": f"Placed ÷ graduated in minimum time. NIRF {nirf.YEAR} data sheet", "sources": [placed[0]["source"]], "checked_on": today}, rows, "placed", stream, "placements")
            tabs += t
            problems += p
            filled += [f"placements.placed {r['programme']}: {r['percent']}%" for r in placed]
        if med:
            rows = [{"label": r["programme"], "sub": f"Graduating {r['graduating_year']}", "value": {"inr": r["inr"]}} for r in med]
            t, p = _tabs(lambda part, k: {"kind": "list", "title": "Median salary" + (" (contd.)" if k else ""), "rows": part,
                                          "note": f"Placed graduates. NIRF {nirf.YEAR} data sheet", "sources": [med[0]["source"]], "checked_on": today}, rows, "median", stream, "placements")
            tabs += t
            problems += p
            filled += [f"placements.median {r['programme']}: ₹{r['inr']}" for r in med]
        secs["placements"] = tabs[:v3.MAX_TABS]
    elif stream == "engineering":
        unknown.append("placements: no NIRF data sheet placement table")

    # ---- opportunities: sponsored research + consultancy (NIRF data sheet, latest financial year)
    rs = nf.get("research") or {}
    facts = []
    for k, lab in (("sponsored_projects", "Sponsored projects"), ("funding_agencies", "Funding agencies"), ("sponsored_amount_inr", "Research (₹ crore)"),
                   ("consultancy_projects", "Consultancy projects"), ("consultancy_amount_inr", "Consultancy ₹ crore")):
        if k in rs and rs[k]["value"] > 0:
            facts.append({"label": lab, "value": _crore(rs[k]["value"]) if k.endswith("_inr") else rs[k]["value"]})
    if facts:
        fy = next(iter(rs.values()))["year"]
        secs["opportunities"] = [{"kind": "tiles", "title": "Research & consultancy", "facts": facts, "note": f"Financial year {fy}. NIRF {nirf.YEAR} data sheet",
                                  "sources": [next(iter(rs.values()))["source"]], "checked_on": today}]
        filled += [f"opportunities.{f['label']}: {f['value']}" for f in facts]
    else:
        unknown.append("opportunities: no sponsored research / consultancy table in a NIRF data sheet")
    if any("patents" in str(p) for p in nf.get("notes", [])):
        unknown.append("patents: Not available (the NIRF data sheets carry no patent table)")

    # ---- contact
    links = []
    if site:
        links.append({"icon": "globe", "label": "Official website", "sub": v2.host(site), "url": site})
    if wd_ok and wd.get("coordinates"):
        c = wd["coordinates"]
        links.append({"icon": "pin", "label": "Map par dekho", "sub": f"{c['lat']}, {c['lon']}", "url": f"https://www.google.com/maps/search/?api=1&query={c['lat']},{c['lon']}"})
    if links:
        secs["contact"] = [{"kind": "links", "title": "Contact", "links": links, "sources": [x for x in dict.fromkeys([site_src, W if wd_ok else None]) if x], "checked_on": today}]
        filled += [f"contact.{l['label']}: {l['url']}" for l in links]
    else:
        unknown.append("contact: Wikidata gave no website / coordinates" if wd_ok else f"contact: Wikidata {wd.get('status')}")
    unknown += ["hostel life / updates: no structured source (the shared exam feed shows anyway)"] + (["clinical: beds / OPD only from an official source"] if stream == "medical" else [])
    doc = {**head, "sections": [{"key": k, "tabs": secs[k]} for k in v2.ORDER[stream] if k in secs]}
    return doc, filled, unknown, problems, typ_from


def fact_sections(doc: dict) -> list:
    """Q-413: the sections with at least one real fact (a Fees 'Not available' link alone is not a fact)."""
    return [s["key"] for s in doc["sections"] if not (s["key"] == "fees" and all(t["kind"] == "links" for t in s["tabs"]))]
