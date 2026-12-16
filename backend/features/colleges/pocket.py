"""Phase 42c pocket 20 (REQ-1027, Q-405, Q-406): the pocket runner. One list entry -> a college.v3 draft pre-filled
from the research toolkit, every value cited, every unknown left out (CLI only).

    python -m features.colleges.pocket engineering_top200 1 --dry      draft + check + a check-only import (writes nothing)
    python -m features.colleges.pocket medical_top200 1 --dry
    python -m features.colleges.pocket engineering_top200 7            ... + import into this preview + the QA sheet
    python -m features.colleges.pocket engineering_top200 1-25 --dry   Phase 43a: a batch in the background, one at a time,
        resumable (re-run = continue at the first unfinished), numbers-only report drafts/batch_<list>_<a>-<b>[_dry].json

Steps (each one timed in the report):
 1. the list entry (data/colleges/lists/<list>.json) and, when matched, our base college (id, short name, type, rank ids);
 2. the toolkit: NIRF rank + data sheet (sanctioned intake, median salary, Ph.D.), Wikidata (established, website,
    coordinates, state; CC0), our Rank data (engineering closing ranks) or MCC 2025 R1 (medical, verified rows only),
    Commons photo candidates (free licence, >= 1200 px, teen-safe);
 3. the draft, only from those values, by code templates (owner decision 14 Dec 2026: NO AI writing, no crawling of
    college websites), each tab with its sources and checked_on. Campus gets up to 4 photo tabs auto-picked from the
    Commons candidates (free licence, captioned from the file title, credited). Sections with no data are left out
    (they stay "coming soon"): no fees (official fee notices only: research/FEES.md), no Updates of its own (the shared
    exam feed shows anyway), no text of our own of any kind;
 4. the v3 checker, then the importer: --dry is check-only (nothing is written, no pictures fetched); without --dry the
    draft goes live in THIS preview only, then the QA sheet (features/colleges/qa.py) runs on it;
 5. the report: what was filled from where, what is unknown and why, problems, photo candidates, timings, the
    Q-405 count (pre-filled values without a source: must be 0) and the AI cost (0 today; cap $0.50 a college), also
    appended to drafts/cost_ledger.jsonl.
Out: backend/data/colleges/drafts/<list>_<n>_<id>.json (the draft) and ..._report.json (git-ignored, like the research
cache). The type is taken from our base list, or from the official name for IIT / NIT / IIIT / AIIMS / JIPMER / AFMC /
ESIC only; any other new college's type is left empty, so its head fails the check until a human gives it."""
import asyncio
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from features.colleges import lists as L
from features.colleges import v2, v3
from features.colleges.research import commons, mcc, net, nirf, rankdata, vision, wikidata

DATA = Path(__file__).resolve().parents[2] / "data" / "colleges"
DRAFTS = DATA / "drafts"
QA_PY = Path("/root/.qa/bin/python")
NAME_TYPE = [(r"^Indian Institute of Technology\b", "IIT"), (r"^National Institute of Technology\b", "NIT"),
             (r"^Indian Institute of Information Technology\b", "IIIT"), (r"^All India Institute of Medical Sciences\b", "AIIMS"),
             (r"^Jawaharlal Institute of Post\s*graduate Medical Education", "JIPMER"), (r"^Armed Forces Medical College\b", "AFMC"),
             (r"^ESIC\b|^Employees.? State Insurance Corporation", "ESIC")]
SHORT = [(r"^Indian Institute of Technology,?\s*", "IIT "), (r"^National Institute of Technology,?\s*", "NIT "),
         (r"^All India Institute of Medical Sciences,?\s*", "AIIMS "), (r"^Jawaharlal Institute of Post\s*graduate Medical Education (and|&) Research,?\s*", "JIPMER ")]
CAT_ORDER = ["OPEN", "GEN", "EWS", "OBC", "SC", "ST"]
PHOTOS = 4  # campus photo tabs a draft takes from the Commons candidates
AI_CAP_USD = 0.50  # owner decision: AI only as a last resort, at most $0.50 a college (the pocket uses none today)
LEDGER = "cost_ledger.jsonl"
VISION = True  # Phase 48 (CTO): every photo that passes the code rules gets the vision check (tests turn it off)


def caption(title: str, fallback: str) -> str:
    """A file title as a caption: no extension, no camera / date codes (words with digits), at most 60 characters."""
    t = re.sub(r"\.(jpe?g|png|tiff?|webp)$", "", title.replace("File:", ""), flags=re.I).replace("_", " ")
    t = " ".join(w for w in t.split() if not re.search(r"\d", w)).strip(" -,()")
    t = t if len(t) >= 4 else fallback
    return t if len(t) <= 60 else t[:60].rsplit(" ", 1)[0]


def credit(author) -> str:
    a = re.sub(r"\s+", " ", str(author or "")).strip()
    if not a:
        return "Wikimedia Commons"
    a = re.split(r"(?<=[a-z])\.\s", a)[0]
    return a if len(a) <= 120 else a[:120].rsplit(" ", 1)[0]


def _title(s: str) -> str:
    return s.title() if s and s.isupper() else s


def _stream(list_name: str) -> str:
    return "medical" if list_name.startswith("medical") else "engineering"


def _entry(list_name: str, n: int) -> dict:
    name = list_name if list_name.endswith("_top200") else f"{list_name}_top200"
    doc = json.loads((L.OUT / f"{name}.json").read_text())
    e = next((x for x in doc["colleges"] if x["pos"] == n), None)
    if not e:
        raise SystemExit(f"{name}: position {n} nahi hai (1-{len(doc['colleges'])}).")
    return {**e, "list": name}


async def _base(cid: str | None) -> dict | None:
    if not cid:
        return None
    from core.db import get_db
    return await get_db()["colleges"].find_one({"id": cid}, {"_id": 0, "id": 1, "name": 1, "short": 1, "type": 1, "rank_ids": 1, "city": 1, "state": 1})


def _tabs(make, rows: list, field: str, stream: str, section: str) -> tuple:
    """Rows -> checked tabs, as many rows a tab as the checker allows (one screen each); -> (tabs, problems)."""
    out, cur, problems = [], [], []

    def ok(part):
        return v3.tab(make(part, len(out)), f"{section} {field}", stream, "", section)

    for r in rows:
        try:
            ok(cur + [r])
            cur.append(r)
        except v3.Bad as e:
            if not cur:
                problems.append(f"{section}: {str(e)[:120]}")
                continue
            out.append(ok(cur))
            cur = [r]
    if cur:
        out.append(ok(cur))
    return out, problems


def _mcc_rows(e: dict, stream: str) -> dict:
    """This institute's verified MCC 2025 R1 MBBS closing ranks (all quotas), matched by name and city as the lists do."""
    r1 = mcc.read(L.MCC_R1, course="MBBS", quota="any")
    if r1["status"] != "ok":
        return {"status": "unreachable", "problem": r1.get("problem")}
    # one institute = its name and city as MCC writes them (the first two parts of its line); the rest of the line can carry
    # words of a wrapped column (e.g. "Quota"), so two strings with the same name + city are the same institute
    by: dict = {}
    for r in r1["closing_ranks"]:
        by.setdefault(L._mcc_name(r["institute"]), []).append(r)
    if e.get("mcc_institute"):
        hits = [k for k in by if k == L._mcc_name(e["mcc_institute"])]
    else:
        hits = [k for k in by if L.same(e, {"name": k[0], "city": k[1]})]
        if not hits and (p := plain_name(_title(e["name"]), _title(e["city"]))):  # Phase 43a: the name as MCC writes it
            hits = [k for k in by if L.same({**e, "name": p}, {"name": k[0], "city": k[1]})]
    if len(hits) != 1:
        return {"status": "needs match" if hits else "not in MCC round 1", "candidates": [", ".join(h) for h in hits[:5]], "source": L.MCC_R1, "fetched_on": r1.get("fetched_on")}
    return {"status": "ok", "institute": ", ".join(hits[0]), "raw": by[hits[0]][0]["institute"], "rows": by[hits[0]], "source": L.MCC_R1,
            "fetched_on": r1.get("fetched_on") or net.today(), "round": r1.get("title")}


async def research(e: dict, base: dict | None, stream: str, timings: dict) -> dict:
    got = {}
    t = time.time()
    if e.get("nirf_id"):
        got["nirf"] = nirf.sheet(stream, e["nirf_id"])
    else:
        got["nirf"] = {"status": "no data sheet", "note": "a rank-band / non-NIRF entry: NIRF publishes no data sheet link for it"}
    timings["nirf"] = round(time.time() - t, 1)
    t = time.time()
    if stream == "engineering":
        got["rank"] = (await rankdata.run(base["id"])) if base else {"status": "not in our base", "note": "no rank_ids: not a matched base college"}
    else:
        got["mcc"] = _mcc_rows(e, stream)
    timings["rank_or_mcc"] = round(time.time() - t, 1)
    t = time.time()
    got["history"] = nirf.history(stream, e["name"], e["city"], e.get("nirf_id"))  # Phase 43a: 2023-2025, every category
    timings["nirf_history"] = round(time.time() - t, 1)
    t = time.time()
    got["wikidata"] = find_wikidata(e, got.get("mcc"))
    timings["wikidata"] = round(time.time() - t, 1)
    t = time.time()
    if got["wikidata"].get("status") == "ok":  # Phase 43a: founder, motto, area, students, description, alumni, fests / clubs
        try:
            got["extras"] = wikidata.extras(got["wikidata"]["wikidata"].rsplit("/", 1)[1])
        except Exception as x:  # an API hiccup leaves the extras out (reported), never a guess
            got["extras"] = {"problem": f"{type(x).__name__}: {str(x)[:120]}"}
    timings["wikidata_extras"] = round(time.time() - t, 1)
    t = time.time()
    from features.colleges import photos as photos_switch
    if photos_switch.OFF:  # Phase 55 (owner order): no photo picker, Openverse, vision check or representative step
        got["commons"], got["photos"] = {"candidates": [], "problem": "photos off (Phase 55)"}, []
        timings["commons"] = 0.0
        return got
    who = {"name": e["name"], "short": e.get("short") or (base or {}).get("short") or short_of(e["name"]) or plain_name(_title(e["name"]), _title(e["city"])) or e["name"], "city": _title(e["city"])}
    if got["wikidata"].get("status") == "ok":  # Phase 47 (CTO): Wikidata P18 (trusted candidate) + P373 (own category first)
        try:
            who.update({k: v for k, v in wikidata.media(got["wikidata"]["wikidata"].rsplit("/", 1)[1]).items() if v})
        except Exception:  # an API hiccup: the plain search still runs
            pass
    try:
        got["commons"] = commons.candidates(who, 30)
    except Exception as x:  # a Commons outage must not stop the draft
        got["commons"] = {"candidates": [], "problem": f"{type(x).__name__}: {str(x)[:120]}"}
    used = await _live_files(base["id"]) if base else set()  # Phase 43b (JRN-588): a file already live in another section is not picked again
    got["photos"] = commons.pick([c for c in got["commons"].get("candidates", []) if c["file_page"] not in used], {**who, "id": e.get("id") or e["name"]}, PHOTOS, _cities(), vision=VISION)  # the variety picker (+ Phase 48 vision check)
    timings["commons"] = round(time.time() - t, 1)
    return got


async def _live_files(cid: str) -> set:
    """The Commons file pages a college already shows live outside its Campus story (v1 slots + other stories)."""
    from core.db import get_db
    db = get_db()
    out = {r.get("source_page") async for r in db["college_images"].find({"college_id": cid, "live": True, "slot": {"$ne": "campus"}}, {"_id": 0, "source_page": 1})}
    out |= {r.get("source_page") async for r in db["college_story_images"].find({"college_id": cid, "live": True, "story": {"$ne": "campus"}}, {"_id": 0, "source_page": 1})}
    return {x for x in out if x}


def plain_name(name: str, city: str = "") -> str | None:
    """Phase 43a: the college's own name without an attached-hospital tail or a trailing ", <City>" ("Madras Medical
    College & Government General Hospital, Chennai" -> "Madras Medical College"), as other official lists write it."""
    n = re.sub(r",\s*" + re.escape(city) + r"\s*$", "", name, flags=re.I) if city else name
    n = re.sub(r"\s*(&|\band\b)\s+(Government\s+|Govt\.?\s+)?(General\s+)?Hospitals?\b.*$", "", n, flags=re.I).strip(" ,")
    return n if n and n != name else None


def _cities() -> set:
    """Every city word of the two 200-lists (a photo whose title names another of them shows another campus)."""
    out = set()
    for f in L.OUT.glob("*_top200.json"):
        for c in json.loads(f.read_text())["colleges"]:
            out |= set(re.findall(r"[a-z]{5,}", (c.get("city") or "").lower()))
    return out


def find_wikidata(e: dict, m: dict | None) -> dict:
    """Wikidata by the list's name, then by the same name as other official sources write it (the city in place of the
    name's last part, MCC's name): an exact label / alias in that city, as wikidata.find always requires."""
    city, name = _title(e["city"]), _title(e["name"])
    tries = [name]
    if "," in name:
        tries.append(re.sub(r",\s*[^,]+$", f", {city}", name))
    if city and L._key(city) not in L._key(name):
        tries.append(f"{name}, {city}")
    if m and m.get("status") == "ok":
        tries.append(L._mcc_name(m["institute"])[0])
    if (p := plain_name(name, city)):
        tries.append(p)
    if "," in name and wikidata.same_place(name.rsplit(",", 1)[1].strip(), city):  # Phase 47: "Jain University,Bangalore" in Bengaluru
        tries.append(name.rsplit(",", 1)[0].strip())
    # Phase 53: the same name as the other official sources spell it: "&" = "and", "Govt." = "Government", the NMC seat-matrix name
    esic = re.sub(r"^Employees'? State Insurance Corp(or)?ation\b|^ESIC\b", "ESIC", name, flags=re.I)  # Phase 54: Wikidata says "ESIC Medical College, Faridabad"
    for v in (name.replace("&", "and"), re.sub(r"\bGovt\b\.?", "Government", name, flags=re.I), re.sub(r"\s+(and|&)\s+Hospital\b", "", esic, flags=re.I)):
        if v != name:
            tries += [v, f"{v}, {city}"]
    from features.colleges.research import official
    q = ((official._load(official.TYPES).get("colleges") or {}).get(e.get("id") or "") or {}).get("quote") or ""
    if (mm := re.match(r"^(?:[A-Za-z &]+ )?[A-Z]{2}/\d{3}/[GP]/\d (.+?) (Government|Private|Society|Trust)$", q)):
        tries += [mm.group(1), re.sub(r",[^,]+$", "", mm.group(1))]
    first = None
    site = official.site_for(e.get("id"))  # Phase 43b: the official list's website, when Wikidata's place is not the city
    for q in dict.fromkeys(tries):
        w = wikidata.find(q, city, site)
        if w.get("status") == "ok":
            return {**w, "tried": list(dict.fromkeys(tries))}
        first = first if first and first.get("status") == "needs match" else w
    return {**first, "tried": list(dict.fromkeys(tries))}


def short_of(name: str) -> str | None:
    for pat, rep in SHORT:
        if re.match(pat, name, re.I):
            return (rep + re.sub(pat, "", name, flags=re.I)).strip()[:60]
    return None


def type_of(name: str, base: dict | None) -> tuple:
    if base and base.get("type"):
        return base["type"], "our base list"
    for pat, t in NAME_TYPE:
        if re.search(pat, name, re.I):
            return t, f"the official name ({t})"
    return "", None


def draft(e: dict, base: dict | None, stream: str, got: dict) -> tuple:
    """-> (college.v3 draft, filled[], unknown[], problems[], where the type came from)."""
    filled, unknown, problems, secs = [], [], [], {}
    today = net.today()
    nf, wd = got["nirf"], got["wikidata"]
    wd_ok = wd.get("status") == "ok"
    state = e.get("state") or (wd["state"]["value"] if wd_ok and wd.get("state") else "")
    raw = e.get("mcc_institute") or (got.get("mcc") or {}).get("raw")
    if not state and raw:  # the MCC PDF's own address line ends "..., <State>, <PIN>"
        m = re.search(r",\s*([A-Za-z &()]+?)\s*,\s*\d{6}\s*$", raw)
        state = re.sub(r"\s*\(NCT\)$", "", m.group(1).strip()) if m else ""
    typ, typ_from = type_of(e["name"], base)
    head = {"format": v3.FORMAT, "stream": stream, "name": (base or {}).get("name") or _title(e["name"]),
            **({"short_name": s} if (s := e.get("short") or (base or {}).get("short") or short_of(e["name"])) else {}),
            "city": (base or {}).get("city") or _title(e["city"]), "state": (base or {}).get("state") or state, "type": typ, "updated": today}
    if not typ:
        unknown.append("type: not in our base list and not given by the official name: a human picks it")
    if not head["state"]:
        unknown.append("state: no source gave it")
    # Rankings: the list's own NIRF 2025 row
    src = e["sources"][0]
    if e.get("nirf_rank") or e.get("nirf_band"):
        kind = v2.NIRF[stream]
        rank = e.get("nirf_rank") or e["nirf_band"]
        secs["rankings"] = [{"kind": "ranks", "title": "Rankings", "rows": [{"type": kind, "rank": rank, "year": nirf.YEAR, "source": src}],
                             "sources": [src], "checked_on": today}]
        filled.append(f"rankings: {kind} {nirf.YEAR} #{rank} ({src})")
    else:
        unknown.append("rankings: not ranked by NIRF 2025 in this discipline (the list rule is " + e["rule"] + ")")
    # About: established (Wikidata) + Ph.D. numbers (NIRF data sheet)
    facts, fsrc, notes = [], [], []
    if wd_ok and wd.get("established"):
        facts.append({"label": "Established", "value": wd["established"]["value"]})
        fsrc.append(wd["established"]["source"])
    else:
        unknown.append("about.Established: " + ("Wikidata " + wd.get("status", "?") if not wd_ok else "Wikidata has no inception date"))
    phd = nf.get("phd") or {}
    for k, lab in (("pursuing_full_time", "Ph.D. (full time)"), ("pursuing_part_time", "Ph.D. (part time)"), ("graduated_full_time", "Ph.D. graduates")):
        if k in phd:
            facts.append({"label": lab, "value": phd[k]["value"]})
            fsrc.append(phd[k]["source"])
            notes.append(phd[k].get("year"))
    if stream == "medical":  # Phase 52: a fact too long for its tile is left out (noted), instead of holding the whole About
        unknown += [f"about.{f['label']}: {len(str(f['value']))} letters, over the 24 a tile holds" for f in facts if len(str(f["value"])) > 24]
        keep = [len(str(f["value"])) <= 24 for f in facts]
        facts = [f for f, k in zip(facts, keep) if k]
        fsrc = [x for x, k in zip(fsrc, keep) if k] if len(fsrc) == len(keep) else fsrc
    if facts:
        yr = next((y for y in notes if y), None)
        secs["about"] = [{"kind": "tiles", "title": "At a glance", "facts": facts, **({"note": f"Ph.D.: NIRF {nirf.YEAR} data sheet, {yr}"} if yr else {}),
                          "sources": list(dict.fromkeys(fsrc)), "checked_on": today}]
        filled += [f"about.{f['label']}: {f['value']}" for f in facts]
    # Courses: sanctioned intake per programme (NIRF data sheet)
    intake = nf.get("intake") or []
    if intake:
        rows = [{"label": r["programme"], "sub": f"Sanctioned intake {r['year']}", "value": r["value"]} for r in intake]
        t, p = _tabs(lambda part, k: {"kind": "list", "title": "Sanctioned intake" + (" (contd.)" if k else ""), "rows": part,
                                      "note": f"NIRF {nirf.YEAR} data sheet", "sources": [intake[0]["source"]], "checked_on": today}, rows, "intake", stream, "courses")
        secs["courses"], problems = t, problems + p
        filled += [f"courses.{r['label']}: {r['value']}" for r in rows]
    elif e.get("nirf_id"):
        unknown.append("courses: the NIRF data sheet's intake table did not read")
    # Placements (engineering): median salary of placed graduates per programme (NIRF data sheet)
    med = nf.get("median_salary") or []
    if stream == "engineering" and med:
        rows = [{"label": r["programme"], "sub": f"Graduating {r['graduating_year']}", "value": {"inr": r["inr"]}} for r in med]
        t, p = _tabs(lambda part, k: {"kind": "list", "title": "Median salary" + (" (contd.)" if k else ""), "rows": part,
                                      "note": f"Placed graduates. NIRF {nirf.YEAR} data sheet", "sources": [med[0]["source"]], "checked_on": today}, rows, "median", stream, "placements")
        secs["placements"], problems = t, problems + p
        filled += [f"placements.{r['label']}: ₹{r['value']['inr']}" for r in rows]
    elif stream == "engineering":
        unknown.append("placements: no median salary from a NIRF data sheet")
    # Admission: our Rank data (engineering) / MCC 2025 R1 (medical)
    if stream == "engineering":
        rk = got["rank"]
        if rk.get("status") == "ok" and rk.get("admission_tabs"):
            pri = lambda t: next((i for i, c in enumerate(CAT_ORDER) if c in t["title"].split("·")[-1].upper()), 9) + (5 if "PWD" in t["title"].upper() else 0)
            groups: dict = {}
            for x in sorted(rk["admission_tabs"], key=pri):  # one tab per exam + category first (its best ranks), then the next ones
                groups.setdefault(x["title"], []).append(x)
            tabs = [g[i] for i in range(max(len(g) for g in groups.values())) for g in groups.values() if i < len(g)]
            secs["admission"] = tabs[:v3.MAX_TABS]
            if len(tabs) > v3.MAX_TABS:
                unknown.append(f"admission: {len(tabs) - v3.MAX_TABS} more closing-rank tabs than a section holds (left out: " + ", ".join(t["title"] for t in tabs[v3.MAX_TABS:])[:200] + ")")
            filled.append(f"admission: {sum(len(t['rows']) for t in secs['admission'])} closing ranks from our Rank data ({rk.get('year')})")
        else:
            unknown.append("admission: " + (rk.get("note") or rk.get("status", "no rank data")))
    else:
        m = got["mcc"]
        if m.get("status") == "ok":
            by: dict = {}
            for r in m["rows"]:
                by.setdefault(r["quota"], []).append(r)
            tabs = []
            cat = lambda c: (next((i for i, x in enumerate(CAT_ORDER) if c.upper().startswith(x)), 9) if c.upper().strip() != "OPEN" else -1) + (10 if "PWD" in c.upper() else 0)
            for q, rs in sorted(by.items(), key=lambda kv: (not re.match(r"open seat|all india", kv[0], re.I), kv[0])):
                rows = [{"label": r["category"], "sub": f"Round 1 · {r['seats_allotted']} seat{'s' if r['seats_allotted'] != 1 else ''} allotted", "value": r["closing_rank"]}
                        for r in sorted(rs, key=lambda r: (cat(r["category"]), r["closing_rank"]))]
                qn = q if re.search(r"quota", q, re.I) else f"{q} quota"
                t, p = _tabs(lambda part, k, qn=qn: {"kind": "list", "title": f"MCC {qn} closing ranks" + (" (contd.)" if k else ""), "year": 2025, "rows": part,
                                                   "note": "MBBS, MCC 2025 Round 1, by allotted seat. Estimate, not a guarantee.", "sources": [m["source"]], "checked_on": m["fetched_on"]},
                             rows, f"mcc {q}", stream, "admission")
                tabs += t
                problems += p
            secs["admission"] = tabs[:v3.MAX_TABS]
            if len(tabs) > v3.MAX_TABS:
                unknown.append(f"admission: {len(tabs) - v3.MAX_TABS} more MCC tabs than a section holds")
            filled.append(f"admission: {sum(len(t['rows']) for t in secs['admission'])} MCC 2025 R1 closing ranks ({m['institute'][:60]})")
        else:
            unknown.append(f"admission: MCC 2025 R1: {m.get('status')}" + (f" (candidates: {m['candidates'][:3]})" if m.get("candidates") else ""))
    # Contact: the website and the map point (Wikidata)
    links = []
    if wd_ok and wd.get("website"):
        links.append({"icon": "globe", "label": "Official website", "sub": v2.host(wd["website"]["value"]), "url": wd["website"]["value"]})
    if wd_ok and wd.get("coordinates"):
        c = wd["coordinates"]
        links.append({"icon": "pin", "label": "Map par dekho", "sub": f"{c['lat']}, {c['lon']}", "url": f"https://www.google.com/maps/search/?api=1&query={c['lat']},{c['lon']}"})
    if links:
        secs["contact"] = [{"kind": "links", "title": "Contact", "links": links, "sources": [wd["wikidata"]], "checked_on": today}]
        filled += [f"contact.{l['label']}: {l['url']}" for l in links]
    else:
        unknown.append("contact: Wikidata gave no website / coordinates" if wd_ok else f"contact: Wikidata {wd.get('status')}")
    # Campus: photos auto-picked by code (owner decision 14 Dec 2026): the best-ranked free-licence Commons files, captioned
    # from their own file titles and credited; the licence is checked again (and the file fetched) on a real import
    photos = []
    for c in got.get("commons", {}).get("candidates", []):
        if len(photos) >= PHOTOS:
            break
        cap = caption(c.get("caption_from_file_name") or c.get("title", ""), head.get("short_name") or head["name"])
        t = {"kind": "photo", "picture": {"source": c["file_page"], "license": c["license"], "credit": credit(c.get("author"))}, "caption": cap}
        try:
            v3.tab(t, "campus photo", stream, "", "campus")
            photos.append(t)
        except v3.Bad as x:
            problems.append(f"campus photo {c['file_page'][-60:]}: {str(x)[:100]}")
    if photos:
        secs["campus"] = photos
        filled.append(f"campus: {len(photos)} Commons photos (auto-picked, credited)")
    else:
        unknown.append("campus: no free-licence Commons photo passed the research rules")
    unknown += ["campus life / hostel life / opportunities: only from structured sources (Wikidata items for fests / clubs: next pocket); no writing",
                "fees: official fee notices only, by hand (research/FEES.md)", "updates: the college's own notices by hand; the shared exam feed shows anyway"]
    if stream == "medical":
        unknown.append("clinical: beds / OPD only from an official source, by hand")
    order = v2.ORDER[stream]
    doc = {**head, "sections": [{"key": k, "tabs": secs[k]} for k in order if k in secs]}
    return doc, filled, unknown, problems, typ_from


def audit(doc: dict) -> dict:
    """Q-405: every pre-filled value must sit in a tab with a source link (and a ranks row carries its own)."""
    tabs = [t for s in doc["sections"] for t in s["tabs"]]
    values = lambda t: len(t.get("facts", [])) + len(t.get("rows", [])) + len(t.get("links", [])) + (1 if t.get("text") else 0)
    bad = [t.get("title") for t in tabs if values(t) and not t.get("sources")]
    bad += [f"{t.get('title')}: {r.get('type')}" for t in tabs if t["kind"] == "ranks" for r in t["rows"] if not str(r.get("source", "")).startswith("http")]
    return {"tabs": len(tabs), "values": sum(values(t) for t in tabs), "without_source": len(bad), "where": bad}


HELD_OFFICIAL = Path(__file__).resolve().parents[2] / "data" / "colleges" / "held_official.json"  # Phase 45: "no longer admits" (official)
REPLACE: set = set()  # Phase 43b: `--replace=campus` - sections the builder deliberately replaces (a wrong / duplicate photo), never-downgrade aside


async def _import(text: str, file: str, dry: bool, replace: set = frozenset()) -> dict:
    from core.db import get_db
    from features.colleges import importer
    return await importer.import_text(get_db(), text, file, dry=dry, keep_richer=True, replace=set(replace))  # Phase 43a: never downgrade a live section


async def run(list_name: str, n: int, dry: bool = True, qa: bool = True) -> dict:
    t0, timings = time.time(), {}
    e = _entry(list_name, n)
    stream = _stream(e["list"])
    base = await _base(e.get("id") if e.get("match") == "matched" else None)
    got = await research(e, base, stream, timings)
    t = time.time()
    from features.colleges import engine  # Phase 43a: the free-facts engine's templates (draft() above is the 42c runner's)
    doc, filled, unknown, problems, typ_from = engine.draft(e, base, stream, got)
    timings["draft"] = round(time.time() - t, 1)
    t = time.time()
    chk = v3.check_v3(doc)
    timings["check"] = round(time.time() - t, 2)
    cid = (base or {}).get("id") or e.get("id") or L.slug(doc.get("short_name") or doc["name"])
    DRAFTS.mkdir(parents=True, exist_ok=True)
    path = DRAFTS / f"{e['list']}_{n}_{cid}.json"
    text = json.dumps(doc, indent=1, ensure_ascii=False)
    path.write_text(text + "\n")
    t = time.time()
    closed = (json.loads(HELD_OFFICIAL.read_text()).get("colleges") or {}).get(e.get("id") or "") if HELD_OFFICIAL.exists() else None
    closed = None if closed and closed.get("kind") == "lifted" else closed  # Phase 54: a hold lifted by the held sweep (reason kept in the file)
    hold = (closed["reason"] if closed and closed.get("kind") == "owner_hold"  # Phase 47 (CTO): an owner's standing hold ("too thin ...")
            else f"no longer admits students (official site {closed['source_host']}): {closed['quote'][:120]}" if closed  # Phase 45 (CTO): a standing held reason
            else "the list says 'needs match': not imported (dry or not) until the match is settled with evidence" if e.get("match") == "needs match"
            else "type unknown: no official or structured source gives the type (REQ-1052); not imported" if not doc.get("type") else None)
    imp = {"colleges": [{"action": "refused", "errors": [hold], "stories": {}}]} if hold else await _import(
        text, path.name, dry, REPLACE - ({"campus"} if got["commons"].get("problem") or (got.get("photos") or {}).get("skipped", {}).get("vision_unchecked") or not (got["commons"].get("candidates") or any((got["commons"].get("dropped_by_research_rules") or {}).values())) else set()))  # held: never called. Phase 44: a Commons outage / an empty answer (nothing fetched) never replaces / withdraws the live photos
    timings["import"] = round(time.time() - t, 1)
    item = (imp.get("colleges") or [{}])[0]
    rep = {"list": e["list"], "pos": n, "entry": {k: e[k] for k in ("name", "city", "state", "rule", "match", "id", "sources") if k in e},
           "college_id": item.get("college_id") or cid, "dry": dry, "draft": str(path), "type_from": typ_from,
           "check": {"head_errors": chk["errors"], "sections": {k: ("ok" if r["ok"] else r["reason"]) for k, r in chk["sections"].items()}},
           "import": {"action": item.get("action"), "errors": item.get("errors"), "stories": {k: v.get("status") for k, v in (item.get("stories") or {}).items()}},
           "filled": filled, "unknown": unknown, "problems": problems + [f"nirf: {p}" for p in got["nirf"].get("problems", []) if isinstance(p, str)],
           "wikidata": {k: got["wikidata"].get(k) for k in ("status", "wikidata", "picked", "candidates", "note") if got["wikidata"].get(k)},
           "photo_candidates": [{k: c[k] for k in ("file_page", "license", "author", "width")} for c in got["commons"].get("candidates", [])],
           "commons_problem": got["commons"].get("problem"), "photo_dropped": got["commons"].get("dropped_by_research_rules"),
           "q405": audit(doc), "type": doc.get("type"), "timings_s": timings, "ai": {**vision.spent(e.get("id") or e["name"]), "cap_usd": AI_CAP_USD, "vision_cap_usd": vision.CAP_USD, "note": "Phase 48: the only AI use is the photo vision check (yes / no); every value is from the toolkit"}}
    if hold:  # never merged, never a second copy, never a guessed type (REQ-1052, 1056)
        rep["hold"] = hold
    rep["sections_with_facts"] = engine.fact_sections(doc)
    rep["photos"] = [{"file_page": c["file_page"], "sub_place": c["sub_place"], "found_in": c.get("found_in"), "license": c["license"], "author": c.get("author", "")[:80]}
                     for c in got.get("photos", {}).get("picked", [])]
    rep["photo_skipped"] = got.get("photos", {}).get("skipped")
    if not dry and qa and item.get("action") in ("matched", "created"):
        t = time.time()
        if QA_PY.exists():
            r = subprocess.run([str(QA_PY), "-m", "features.colleges.qa", rep["college_id"], "--exam", "neet" if stream == "medical" else "jee"],
                               cwd=Path(__file__).resolve().parents[2], capture_output=True, text=True, timeout=1800)
            rep["qa"] = {"exit": r.returncode, "tail": r.stdout.strip().splitlines()[-6:]}
        else:
            rep["qa"] = {"skipped": "no QA venv: python3 -m venv /root/.qa && /root/.qa/bin/pip install playwright pillow"}
        timings["qa"] = round(time.time() - t, 1)
    timings["total"] = round(time.time() - t0, 1)
    (DRAFTS / f"{e['list']}_{n}_{cid}_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n")
    with open(DRAFTS / LEDGER, "a") as f:  # the cost ledger: one line a run (AI calls and dollars; 0 while no AI is used)
        f.write(json.dumps({"at": net.today(), "list": e["list"], "pos": n, "college": cid, "dry": dry, "ai_calls": rep["ai"]["calls"], "usd": rep["ai"]["usd"], "cap_usd": AI_CAP_USD}) + "\n")
    return rep


# ---------- Phase 43a pocket i (REQ-1059..1063): batch mode ----------
def _state_path(list_name: str, a: int, b: int, dry: bool) -> Path:
    name = list_name if list_name.endswith("_top200") else f"{list_name}_top200"
    return DRAFTS / f"batch_{name}_{a}-{b}{'_dry' if dry else ''}.json"


def _alive(pid) -> bool:
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, TypeError, ValueError):
        return False


def row_of(rep: dict, secs: float) -> dict:
    """One college's numbers-only batch row."""
    st = rep["import"].get("stories") or {}
    errs = rep["import"].get("errors") or ([] if rep.get("hold") or rep.get("dry") or rep["import"].get("action") != "skipped" else ["import skipped"])
    return {"pos": rep["pos"], "college": rep["college_id"], "status": "held" if rep.get("hold") else ("failed" if errs else "done"),  # Phase 45: truthful
            "errors": errs,
            "sections_live": 0 if rep.get("hold") else sum(v in ("ok (check only)", "published", "unchanged") for v in st.values()),
            "sections_kept": sum(v == "kept" for v in st.values()), "sections_with_facts": len(rep.get("sections_with_facts", [])),
            "tabs": rep["q405"]["tabs"], "sourced_facts": rep["q405"]["values"] - rep["q405"]["without_source"], "without_source": rep["q405"]["without_source"],
            "photos": len(rep.get("photos", [])), "held": rep.get("hold"), "reason": rep.get("hold"), "ai_calls": rep["ai"]["calls"], "usd": rep["ai"]["usd"], "seconds": round(secs, 1)}


async def batch(list_name: str, a: int, b: int, dry: bool) -> dict:
    """Every college a..b, one at a time; resumable (a re-run starts at the first position not in the state file); a
    failing or held college is recorded with its reason and the batch goes on. The state file is the numbers-only report."""
    DRAFTS.mkdir(parents=True, exist_ok=True)
    path = _state_path(list_name, a, b, dry)
    st = json.loads(path.read_text()) if path.exists() else {"list": list_name, "range": [a, b], "dry": dry, "started": time.strftime("%Y-%m-%d %H:%M:%S"), "rows": []}
    if st.get("pid") and st["pid"] != os.getpid() and _alive(st["pid"]) and not st.get("finished"):
        raise SystemExit(f"batch already running (pid {st['pid']}): {path}")
    st.update(pid=os.getpid(), finished=None, resumed_at=st.get("resumed_at", []) + ([len(st["rows"]) + a] if st["rows"] else []))
    path.write_text(json.dumps(st, indent=1, ensure_ascii=False) + "\n")  # the pid at once: a second runner is refused
    seen = {r["pos"] for r in st["rows"]}
    for n in range(a, b + 1):
        if n in seen:
            continue
        t = time.time()
        try:
            rep = await run(list_name, n, dry=dry, qa=not dry)
            row = row_of(rep, time.time() - t)
        except (Exception, SystemExit) as x:  # one college's failure never stops the batch
            why = f"{type(x).__name__}: {str(x)[:160]}"
            row = {"pos": n, "college": None, "status": "failed", "held": why, "reason": why, "ai_calls": 0, "usd": 0.0, "seconds": round(time.time() - t, 1)}
        st["rows"].append(row)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(st, indent=1, ensure_ascii=False) + "\n")
        tmp.replace(path)  # written after every college: a stop loses at most the college in progress
    rows = st["rows"]
    st["totals"] = {"colleges": len(rows), "done": sum(r["status"] == "done" for r in rows), "held": sum(r["status"] == "held" for r in rows),
                    "failed": sum(r["status"] == "failed" for r in rows), "ai_calls": sum(r["ai_calls"] for r in rows), "usd": round(sum(r["usd"] for r in rows), 2),
                    "seconds": round(sum(r["seconds"] for r in rows), 1), "max_usd_per_college": max((r["usd"] for r in rows), default=0.0)}
    st["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    path.write_text(json.dumps(st, indent=1, ensure_ascii=False) + "\n")
    return st


def main(argv: list) -> int:
    args = [a for a in argv if not a.startswith("--")]
    rng = re.fullmatch(r"(\d+)-(\d+)", args[1]) if len(args) == 2 else None
    if rng:
        a, b, dry = int(rng.group(1)), int(rng.group(2)), "--dry" in argv
        if "--fg" in argv:  # the background child (or a foreground run)
            st = asyncio.run(batch(args[0], a, b, dry))
            print(json.dumps(st["totals"]))
            return 0
        path = _state_path(args[0], a, b, dry)
        DRAFTS.mkdir(parents=True, exist_ok=True)
        log = open(path.with_suffix(".log"), "a")
        p = subprocess.Popen([sys.executable, "-m", "features.colleges.pocket", *argv, "--fg"], cwd=Path(__file__).resolve().parents[2],
                             stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        print(f"batch started in the background: pid {p.pid}; report {path}; log {path.with_suffix('.log')}")
        return 0
    if len(args) != 2 or not args[1].isdigit() or "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0 if "-h" in argv or "--help" in argv else 2
    REPLACE.update(k for a in argv if a.startswith("--replace=") for k in a.split("=", 1)[1].split(",") if k)
    rep = asyncio.run(run(args[0], int(args[1]), dry="--dry" in argv, qa="--no-qa" not in argv))
    print(f"{rep['list']} #{rep['pos']}: {rep['entry']['name']} -> {rep['college_id']} ({'DRY: nothing written' if rep['dry'] else 'imported into this preview'})")
    print(f"  check: head {'OK' if not rep['check']['head_errors'] else rep['check']['head_errors']}; sections " +
          ", ".join(f"{k} {'ok' if v == 'ok' else 'HELD'}" for k, v in rep["check"]["sections"].items()))
    print(f"  import: {rep['import']['action']} {rep['import']['stories']}")
    print(f"  filled {len(rep['filled'])}, unknown {len(rep['unknown'])}, photo candidates {len(rep['photo_candidates'])}, problems {len(rep['problems'])}")
    print(f"  Q-405 values without a source: {rep['q405']['without_source']} of {rep['q405']['values']}")
    print(f"  time: {rep['timings_s']}; AI: {rep['ai']['calls']} calls, ${rep['ai']['usd']} (cap ${rep['ai']['cap_usd']})")
    print(f"  draft: {rep['draft']}")
    if rep.get("hold"):
        print(f"  HOLD: {rep['hold']}")
    return 0 if not rep["check"]["head_errors"] and rep["q405"]["without_source"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
