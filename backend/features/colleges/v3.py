"""Phase 42a (REQ-1006, 1007, 1009): the college.v3 format. A college is its 12 sections in the plan order; each section
is 1–6 pre-split TABS of the Phase 41 kinds, and each tab carries its own sources[] and checked_on. The per-kind limits
come from limits.json, the same file the phone's fit guard (src/colleges/viewer/tabs.ts) reads, and every tab must also
pass the phone's height estimate (tab_height = tabHeight), so an accepted file always fits 340×720 with no scrolling.
All the v2 truth rules apply per tab (v2.py / check.py value helpers): sources on every fact tab, typed money with no
ranges / approx / USD, no AI-style or placeholder text, official domains for Updates links, free photo licences only,
"Not available" for unknowns. A failing tab holds its whole section ("coming soon"); the other sections go live.

Stored tab (JSON), common fields: kind, title, note, year, sources [urls], checked_on (YYYY-MM-DD)
    photo  picture {source, license?, credit?}, caption, text?        band  picture, title, points [1–3]
    text   title?, text                                              points title, points [1–4]
    tiles  title, facts [1–6]                                         ranks  title, rows [1–4] {type, rank, year, source}
    list   title, rows [1–5] {label, sub?, value?}, head?             table  title, facts [1–5], head?
    quota  title, quotas [names], on (index), rows [1–4]              route  title, steps [1–6]
    big    title, facts [1–3]                                         chips  title, chips [1–30]
    seats  title, seats {total, aiq?, state?}                         links  title, links [1–5] {icon, label, sub?, chip?, url?, date?}
A fact is {label, value}; a value is text, a number, {"inr": n}, {"lpa": x}, {"percent": n} or "Not available"."""
import json
import math
import re
from pathlib import Path

from features.colleges.check import NOT_RANKED, SHOWN, Bad, is_nf, links, lpa, money, whole, year
from features.colleges.v2 import COMMONS, FREE_DECLARED, IMAGE_URL, ORDER, QUOTAS, RANKINGS, STREAMS, TITLES, TYPES, _list, _obj, day, host, link, official, say
import datetime as dt

FORMAT = "college.v3"
LIMITS = json.loads((Path(__file__).with_name("limits.json")).read_text())
FIT_PX, BAND_PX, MAX_TABS = LIMITS["fit_px"], LIMITS["band_px"], LIMITS["max_tabs"]
KINDS, ITEMS, CHARS = LIMITS["v3"]["kinds"], LIMITS["v3"]["items"], LIMITS["v3"]["chars"]
ICONS = ("bell", "news", "phone", "mail", "globe", "pin")
PICTURE_KINDS = ("photo", "band")
MONEY_HI = 50_000_000  # the largest v2 money limit (bond penalty); a stipend label is capped like v2's stipend
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# ---------- the phone's formats (format.ts), so the height estimate sees the strings the phone shows ----------
def group(n) -> str:
    s = str(int(round(n)))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    return ",".join(([head] if head else []) + parts + [tail])


def inr(n) -> str:
    return f"₹{group(n)}"


def inr_short(n) -> str:
    t = lambda x: _trim(math.floor(x * 100 + 1e-6) / 100 if x < 10 else math.floor(x * 10 + 1e-6) / 10)
    if n >= 1e7:
        return f"₹{t(n / 1e7)} crore"
    if n >= 1e5:
        return f"₹{t(n / 1e5)} lakh"
    return inr(n)


def _trim(x: float) -> str:
    return str(int(x)) if x == int(x) else repr(x)


def show_day(s: str) -> str:
    y, m, *d = s.split("-")
    return f"{int(d[0])} {MONTHS[int(m) - 1]} {y}" if d else f"{MONTHS[int(m) - 1]} {y}"


def shown(v):
    """A checked value -> what the phone prints (None = quiet "Not available")."""
    if v == SHOWN or v is None:
        return None
    if isinstance(v, dict):
        if "inr" in v:
            return inr(v["inr"])
        if "lpa" in v:
            return f"{_trim(v['lpa'])} LPA"
        return f"{_trim(v['percent'])}%"
    if isinstance(v, (int, float)):
        return group(v)
    return v


# ---------- the phone's height estimate (tabs.ts tabHeight), on the phone's tab ----------
def _lines(s, per: int) -> int:
    return max(1, math.ceil(len(s if s is not None else SHOWN) / per))


def tab_height(t: dict) -> int:
    """= tabHeight(t) in src/colleges/viewer/tabs.ts (tests/test_phase42a_v3.py runs both on the same tabs)."""
    k = t["kind"]
    head = ((_lines(t["title"], 22) * 24 + 14) if t.get("title") else 0) + (0 if k == "photo" else 30 + 14) + ((_lines(t["note"], 40) * 16 + 14) if t.get("note") else 0)
    if k in ("band", "points"):
        body = sum(_lines(p, 34) * 20 + 10 for p in t.get("points") or [])
    elif k == "text":
        body = _lines(t.get("text"), 34) * 22
    elif k == "tiles":
        f = t.get("facts") or []
        body = sum(max(38 + _lines(x["value"], 13) * 20 for x in f[i:i + 2]) + 10 for i in range(0, len(f), 2))
    elif k == "ranks":
        body = sum(max(64, _lines(r["label"], 18) * 20 + 24) + 8 for r in t.get("rows") or [])
    elif k == "list":
        body = (64 if t.get("head") else 0) + (46 if t.get("chips") else 0) + sum(
            max(48, _lines(r["label"], 22) * 20 + (_lines(r["sub"], 30) * 16 if r.get("sub") else 0) + 20) for r in t.get("rows") or []) + sum(
            max(44, _lines(f["label"], 18) * 20 + 22) for f in t.get("facts") or [])
    elif k == "route":
        body = sum(_lines(s, 28) * 20 + 22 for s in t.get("steps") or [])
    elif k == "big":
        body = sum(30 + _lines(f["value"], 14) * 34 + 10 for f in t.get("facts") or [])
    elif k == "chips":
        w, r = 0, 1
        for c in t.get("chips") or []:
            cw = len(c) * 7.6 + 30
            if w + cw > 272:
                r, w = r + 1, 0
            w += cw + 8
        body = r * 42
    elif k == "seats":
        body = 120
    elif k == "links":
        body = sum(max(52, _lines(l["label"], 24) * 20 + ((_lines(l.get("sub"), 30) * 16) if l.get("sub") or not l.get("url") else 0) + 20) + 8 + (30 if l.get("chip") else 0)
                   for l in t.get("links") or [])
    else:
        body = 0
    return 36 + head + body


# ---------- one stored tab -> the phone's tab (fields.ts readV3 does the same) ----------
def display(t: dict) -> dict:
    k = t["kind"]
    out = {"kind": "list" if k in ("table", "quota") else k}
    for f in ("title", "note", "text", "caption"):
        if t.get(f) and t[f] != SHOWN:
            out[f] = t[f]
    if t.get("year"):
        out["year"] = str(t["year"])
    if k in ("band", "points"):
        out["points"] = t["points"]
    if k in ("tiles", "big", "table"):
        out["facts"] = [{"label": f["label"], "value": shown(f["value"])} for f in t["facts"]]
    if t.get("head"):
        out["head"] = {"label": t["head"]["label"], "value": inr_short(t["head"]["value"]["inr"])}
    if k == "ranks":
        out["rows"] = [{"label": r["type"], "value": None if r["rank"] in (NOT_RANKED, SHOWN) else f"#{r['rank']}", "chip": str(r["year"]) if r.get("year") else None} for r in t["rows"]]
    if k in ("list", "quota"):
        out["rows"] = [{"label": r["label"], **({"sub": r["sub"]} if r.get("sub") else {}), **({"value": shown(r["value"])} if "value" in r else {})} for r in t["rows"]]
    if k == "quota":
        out["chips"], out["chipOn"] = t["quotas"], t["on"]
    if k == "route":
        out["steps"] = t["steps"]
    if k == "chips":
        out["chips"] = t["chips"]
    if k == "seats":
        out["seats"] = t["seats"]
    if k == "links":
        out["links"] = [{"label": l["label"], "sub": link_sub(l), "chip": l.get("chip"), "url": l.get("url")} for l in t["links"]]
    return out


def link_sub(l: dict):
    """A link row's quiet line: its own words, else "12 Mar 2026 · site.ac.in" (as Phase 41's Updates / News rows)."""
    if l.get("sub"):
        return l["sub"]
    if l.get("date") and l.get("url", "").startswith("http"):
        return f"{show_day(l['date'])} · {host(l['url'])}"
    return None


# ---------- the checker ----------
def _text(v, field: str, cap: str, need=False):
    s = say(v, field, CHARS[cap])
    if need and s == SHOWN:
        raise Bad(f"{field}: chahiye.")
    return s


def _items(v, field: str, kind: str, lo: int = 1) -> list:
    items = _list(v, field)
    if not lo <= len(items) <= ITEMS[kind]:
        raise Bad(f"{field}: {len(items)} cheezein, {lo} se {ITEMS[kind]} chahiye (ek tab ek screen).")
    return items


def value(v, field: str, label: str):
    """A fact / row value: text (no money in words), a number, {"inr": n}, {"lpa": x}, {"percent": n} or "Not available"."""
    if is_nf(v):
        return SHOWN
    if isinstance(v, bool):
        raise Bad(f"{field}: true/false nahi, asli value likho.")
    if isinstance(v, (int, float)):
        if v < 0:
            raise Bad(f"{field}: {v} theek nahi.")
        return v
    if isinstance(v, dict):
        if len(v) != 1 or next(iter(v)) not in ("inr", "lpa", "percent"):
            raise Bad(f"{field}: {{\"inr\": n}}, {{\"lpa\": x}} ya {{\"percent\": n}} mein se ek.")
        if "inr" in v:
            monthly = bool(re.search(r"month", label, re.I))
            if monthly and not re.search(r"stipend", label, re.I):
                raise Bad(f"{field}: mahine ka paisa sirf internship stipend ka chalega. Fees saal ki likho.")
            n = money(v["inr"], field, 300_000 if monthly else MONEY_HI)
            return SHOWN if n == SHOWN else {"inr": n}
        if "lpa" in v:
            n = lpa(v["lpa"], field, 300)
            return SHOWN if n == SHOWN else {"lpa": n}
        n = whole(v["percent"], field, 0, 100)
        return SHOWN if n == SHOWN else {"percent": n}
    if isinstance(v, str) and re.search(r"(₹|rs\.?\s*\d|inr|\$|usd|lakh|crore|lpa)", v, re.I):
        raise Bad(f"{field}: paisa text mein nahi. {{\"inr\": 120000}} ya {{\"lpa\": 12.5}} likho.")
    return _text(v, field, "value")


def _facts(v, field: str, kind: str) -> list:
    out = []
    for i, f in enumerate(_items(v, field, kind), 1):
        f = _obj(f, f"{field} #{i}")
        lab = _text(f.get("label"), f"{field} #{i}.label", {"tiles": "tile_label", "big": "big_label"}.get(kind, "label"), need=True)
        out.append({"label": lab, "value": value(f.get("value"), f"{field} #{i}.value", lab)})
    return out


def _rows(v, field: str, kind: str) -> list:
    out = []
    for i, r in enumerate(_items(v, field, kind), 1):
        r = _obj(r, f"{field} #{i}")
        lab = _text(r.get("label"), f"{field} #{i}.label", "label", need=True)
        row = {"label": lab}
        if not is_nf(r.get("sub")):
            row["sub"] = _text(r.get("sub"), f"{field} #{i}.sub", "sub")
        if "value" in r:
            row["value"] = value(r.get("value"), f"{field} #{i}.value", lab)
        out.append(row)
    return out


def _strings(v, field: str, kind: str, cap: str) -> list:
    out = [_text(p, f"{field} #{i}", cap, need=True) for i, p in enumerate(_items(v, field, kind), 1)]
    if len({p.lower() for p in out}) != len(out):
        raise Bad(f"{field}: ek hi baat do baar hai.")
    return out


def picture(v, field: str) -> dict:
    p = _obj(v, field)
    src, lic = str(p.get("source") or "").strip(), str(p.get("license") or "").strip()
    if lic and not FREE_DECLARED.match(lic):
        raise Bad(f"{field}: licence '{lic}' free nahi (sirf CC0 / PD / CC BY / CC BY-SA / GODL-India).")
    if not COMMONS.match(src) and (not IMAGE_URL.match(src) or not lic):
        raise Bad(f"{field}: Commons ki file nahi, aur free licence wala seedha photo link bhi nahi: licence check nahi ho sakta.")
    out = {"source": src}
    for k in ("license", "credit"):
        if p.get(k):
            out[k] = say(p[k], f"{field}.{k}", 200)
    return out


def _link(l: dict, field: str, own: str, updates: bool) -> dict:
    icon = l.get("icon")
    if icon not in ICONS:
        raise Bad(f"{field}.icon: '{icon}' nahi chalega. Inmein se: {', '.join(ICONS)}.")
    out = {"icon": icon, "label": _text(l.get("label"), field + ".label", "link_label", need=True)}
    for k in ("sub", "chip"):
        if not is_nf(l.get(k)):
            out[k] = _text(l.get(k), f"{field}.{k}", "link_sub" if k == "sub" else "chip")
    u = l.get("url")
    if is_nf(u):
        if updates:
            raise Bad(f"{field}.url: Updates ka har item official link ke saath.")
        out["url"] = None  # an inert "Not available" row
    elif isinstance(u, str) and u.startswith("tel:"):
        if not re.fullmatch(r"tel:\+?[\d\s()-]{8,20}", u):
            raise Bad(f"{field}.url: '{u}' phone number nahi.")
        out["url"] = u
    elif isinstance(u, str) and u.startswith("mailto:"):
        if not re.fullmatch(r"mailto:[^@\s]+@[^@\s]+\.[a-z]{2,}", u, re.I):
            raise Bad(f"{field}.url: '{u}' email nahi.")
        out["url"] = u
    else:
        out["url"] = link(u, field + ".url")
        if updates and not official(out["url"], own):
            raise Bad(f"{field}.url: '{host(out['url'])}' official domain nahi (gov.in, nic.in, ac.in, edu.in, nta.ac.in ya college ki apni website).")
    if not is_nf(l.get("date")):
        out["date"] = day(l.get("date"), field + ".date", month_ok=True)
    return out


def tab(t, field: str, stream: str, own: str, section: str) -> dict:
    """One stored tab -> the checked tab (raises Bad)."""
    t = _obj(t, field)
    k = t.get("kind")
    if k not in KINDS:
        raise Bad(f"{field}.kind: '{k}' nahi chalega. Inmein se: {', '.join(KINDS)}.")
    out = {"kind": k}
    if k != "text" or not is_nf(t.get("title")):
        if not (k == "photo" and is_nf(t.get("title"))):
            out["title"] = _text(t.get("title"), field + ".title", "title", need=k not in ("photo", "text"))
    if not is_nf(t.get("note")):
        out["note"] = _text(t.get("note"), field + ".note", "note")
    if not is_nf(t.get("year")):
        out["year"] = year(t.get("year"), field + ".year")
    if k in PICTURE_KINDS:
        out["picture"] = picture(t.get("picture"), field + ".picture")
    if k == "photo":
        out["caption"] = _text(t.get("caption"), field + ".caption", "caption", need=True)
        if not is_nf(t.get("text")):
            out["text"] = _text(t.get("text"), field + ".text", "photo_text")
    elif k == "text":
        out["text"] = _text(t.get("text"), field + ".text", "text", need=True)
    elif k in ("band", "points"):
        out["points"] = _strings(t.get("points"), field + ".points", k, "point")
    elif k in ("tiles", "big", "table"):
        out["facts"] = _facts(t.get("facts"), field + ".facts", k)
    elif k in ("list", "quota"):
        out["rows"] = _rows(t.get("rows"), field + ".rows", k)
    elif k == "route":
        out["steps"] = _strings(t.get("steps"), field + ".steps", "route", "step")
    elif k == "chips":
        out["chips"] = _strings(t.get("chips"), field + ".chips", "chips", "chip")
    elif k == "ranks":
        rows, seen = [], set()
        for i, r in enumerate(_items(t.get("rows"), field + ".rows", "ranks"), 1):
            f = f"{field}.rows #{i}"
            r = _obj(r, f)
            if r.get("type") not in RANKINGS[stream]:
                raise Bad(f"{f}.type: '{r.get('type')}' nahi chalega. {stream}: {', '.join(RANKINGS[stream])}.")
            if r["type"] in seen:
                raise Bad(f"{field}: '{r['type']}' do baar hai.")
            seen.add(r["type"])
            nr = str(r.get("rank", "")).strip().lower() == "not ranked"
            rank = NOT_RANKED if nr else whole(r.get("rank"), f + ".rank", 1, 2000, band=True)
            y = None if (nr or rank == SHOWN) and is_nf(r.get("year")) else year(r.get("year"), f + ".year")
            rows.append({"type": r["type"], "rank": rank, "year": y, "source": link(r.get("source"), f + ".source")})
        out["rows"] = rows
    elif k == "seats":
        s = _obj(t.get("seats"), field + ".seats")
        total = whole(s.get("total"), field + ".seats.total", 1, 20_000)
        if total == SHOWN:
            raise Bad(f"{field}.seats.total: kul seats chahiye.")
        out["seats"] = {"total": total, **{x: (None if is_nf(s.get(x)) else whole(s.get(x), f"{field}.seats.{x}", 0, total)) for x in ("aiq", "state")}}
    elif k == "links":
        out["links"] = [_link(_obj(l, f"{field}.links #{i}"), f"{field}.links #{i}", own, section == "updates")
                        for i, l in enumerate(_items(t.get("links"), field + ".links", "links"), 1)]
    if t.get("head") is not None and k in ("list", "table"):
        h = _obj(t["head"], field + ".head")
        hv = value(h.get("value"), field + ".head.value", str(h.get("label", "")))
        if not isinstance(hv, dict) or "inr" not in hv:
            raise Bad(f"{field}.head.value: headline sirf {{\"inr\": n}} paisa.")
        out["head"] = {"label": _text(h.get("label"), field + ".head.label", "label", need=True), "value": hv}
    if k == "quota":  # the v2 quota names only (AIQ 15%, State 85%, Management, NRI, IP): no made-up quota, and the chip row stays short
        out["quotas"] = [QUOTAS.get(re.sub(r"[^a-z0-9]", "", q.lower())) or "" for q in _strings(t.get("quotas"), field + ".quotas", "quotas", "chip")]
        if "" in out["quotas"] or len(set(out["quotas"])) != len(out["quotas"]):
            raise Bad(f"{field}.quotas: sirf AIQ 15%, State 85%, Management, NRI, IP (har ek ek baar).")
        on = t.get("on")
        if isinstance(on, bool) or not isinstance(on, int) or not 0 <= on < len(out["quotas"]):
            raise Bad(f"{field}.on: is tab ka quota (quotas mein uska number, 0 se).")
        out["on"] = on
    # sources and the date: every fact tab says where and when (a photo tab's source is its licensed file)
    srcs = links(t.get("sources"), field + ".sources")
    if k == "ranks":
        srcs = list(dict.fromkeys(srcs + [r["source"] for r in out["rows"]]))
    if k != "photo":
        if not srcs:
            raise Bad(f"{field}: source link nahi. Har tab ke saath official / bharosemand link do.")
        when = t.get("checked_on")
        if is_nf(when):
            raise Bad(f"{field}: \"checked_on\" (YYYY-MM-DD) chahiye: kab dekha.")
        out["checked_on"] = day(when, field + ".checked_on")
    out["sources"] = srcs
    h = tab_height(display(out))
    cap = BAND_PX if k == "band" else FIT_PX
    if k != "photo" and h > cap:
        raise Bad(f"{field}: ek screen mein nahi aayega (~{h} px, {cap} tak). Chhota karo ya do tab banao.")
    return out


def section(key: str, s, stream: str, own: str) -> dict:
    """-> {"ok", "data" | "reason"}: one section of 1–6 tabs (Contact, the last, 1–5: the end tab is its 6th); one bad tab
    holds the section."""
    s = _obj(s, key)
    tabs = _list(s.get("tabs"), f"{key}.tabs")
    cap = MAX_TABS - 1 if key == ORDER[stream][-1] else MAX_TABS
    if not 1 <= len(tabs) <= cap:
        raise Bad(f"{key}.tabs: {len(tabs)} tabs, 1 se {cap} chahiye" + (" (aakhri section: 6th tab end card hai)." if cap < MAX_TABS else "."))
    out = [tab(t, f"{key}.tabs #{i}", stream, own, key) for i, t in enumerate(tabs, 1)]
    seen = [t["picture"]["source"] for t in out if "picture" in t]
    if len(set(seen)) != len(seen):
        raise Bad(f"{key}: ek hi photo do tab mein hai (har photo tab ki apni photo).")
    return {"ok": True, "data": {"format": FORMAT, "tabs": out, "sources": list(dict.fromkeys(u for t in out for u in t["sources"]))}}


def check_v3(c: dict) -> dict:
    """-> {"head", "errors", "sections": {key: result}} (the v2 head rules; sections in the 12-section order)."""
    errors, head, stream = [], None, c.get("stream")
    try:
        if c.get("format") != FORMAT:
            raise Bad(f"\"format\" \"{FORMAT}\" hona chahiye, '{c.get('format')}' mila.")
        if stream not in STREAMS:
            raise Bad(f"stream '{stream}' nahi chalega: \"engineering\" (JEE) ya \"medical\" (NEET).")
        head = {"name": say(c.get("name"), "name", 160), "short": say(c.get("short_name") or c.get("name"), "short_name", 60),
                "city": say(c.get("city"), "city", 60), "state": say(c.get("state"), "state", 40), "stream": stream}
        if SHOWN in (head["name"], head["city"], head["state"]):
            raise Bad("name, city aur state teeno zaroori hain.")
        if c.get("type") not in TYPES[stream]:
            raise Bad(f"type '{c.get('type')}' nahi chalega. {stream}: {', '.join(TYPES[stream])}.")
        head["type"] = c["type"]
        u = str(c.get("updated", "")).strip()
        try:
            d = dt.date.fromisoformat(u)
        except ValueError:
            raise Bad(f"updated: tareekh YYYY-MM-DD chahiye, '{u}' mila.")
        if d > dt.date.today():
            raise Bad(f"updated: {u} aage ki tareekh hai.")
        head["updated"] = u
        if re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", str(c.get("id") or "")) and len(c["id"]) <= 60:
            head["id"] = c["id"]  # Phase 43a: a new college keeps its list id (the importer creates it under this id)
    except Bad as e:
        errors.append(str(e))
        head = None
    raw = c.get("sections")
    if not isinstance(raw, list):
        errors.append("\"sections\" [ ... ] nahi mila.")
        raw = []
    order = ORDER.get(stream, ORDER["engineering"])
    keys = [s.get("key") if isinstance(s, dict) else None for s in raw]
    known = [k for k in keys if k in order]
    if known != sorted(known, key=order.index):
        errors.append(f"sections plan ke order mein chahiye: {', '.join(order)}.")
    contact = next((s for s in raw if isinstance(s, dict) and s.get("key") == "contact"), {})
    site = next((l.get("url") for t in contact.get("tabs") or [] if isinstance(t, dict) for l in t.get("links") or []
                 if isinstance(l, dict) and l.get("icon") == "globe" and isinstance(l.get("url"), str) and l["url"].startswith("http")), None)
    own = host(site) if site else ""
    results = {}
    for i, s in enumerate(raw):
        key = keys[i] or f"#{i + 1}"
        try:
            if key in results:
                raise Bad(f"'{key}' do baar hai.")
            if key not in order:
                raise Bad(f"'{key}' {stream} ka section nahi. Ye 12 hi: {', '.join(order)}.")
            results[key] = section(key, s, stream, own)
        except Bad as e:
            results.setdefault(key, {"ok": False, "reason": str(e)})
    return {"head": head, "errors": errors, "sections": results}


# ---------- the cover (REQ-1012): the quick facts a v3 section gives, in the v2 shapes the cover / Compare read ----------
def quick(key: str, data: dict) -> dict:
    if data.get("v2e"):  # Phase 56: an engineering v2 pilot section keeps the quick facts its source section gave (Compare, quick facts)
        return data.get("quick") or {}
    tabs, out = data.get("tabs", []), {}
    facts = {f["label"]: f["value"] for t in tabs for f in t.get("facts", [])}
    if key == "rankings":
        out["items"] = [r for t in tabs if t["kind"] == "ranks" for r in t["rows"]]
    if key == "about" and any(k.lower() in ("established", "founded") for k in facts):
        out["cards"] = [{"title": "At a glance", "facts": {k: v for k, v in facts.items() if k.lower() in ("established", "founded")}}]
    if key == "courses":
        seats = next((t["seats"] for t in tabs if t["kind"] == "seats"), None)
        if seats:
            out["programs"] = [{"name": "MBBS", "seats": seats}]
    if key == "placements" and isinstance(facts.get("Median"), dict) and "lpa" in facts["Median"]:
        out["median_lpa"] = facts["Median"]["lpa"]
    if key == "clinical" and isinstance(facts.get("Beds"), (int, float)):
        out["beds"] = facts["Beds"]
    if key == "contact":  # Phase 43a (REQ-1048): the official website, for the "Official website" link on every section
        site = next((l["url"] for t in tabs for l in t.get("links", []) if l.get("icon") == "globe" and str(l.get("url") or "").startswith("http")), None)
        if site:
            out["website"] = site
    if key == "fees":
        head = next((t["head"] for t in tabs if t.get("head")), None)
        if head:
            out["tuition_per_year_inr"] = head["value"]["inr"]
    return out


def title_of(key: str) -> str:
    return TITLES[key]


# ---------- Phase 43a (REQ-1055): how many sourced facts a section carries (the never-downgrade rule) ----------
V2_SCALARS = ("summary", "tuition_per_year_inr", "hostel_mess_per_year_inr", "hostel_per_year_inr", "mess_per_year_inr", "one_time_inr", "stipend_per_month_inr",
              "median_lpa", "highest_lpa", "percent_placed", "beds", "daily_opd", "hospital_name", "website", "phone", "email", "address", "map")


def sourced_facts(data: dict | None) -> int:
    """Values that sit under a source link: a v3 section counts each tab's facts / rows / links / points / steps / chips /
    text (photo tabs: their licensed file); a v1 / v2 section counts its values only when it has sources at all."""
    d = data or {}
    if d.get("format") == FORMAT:
        n = 0
        for t in d.get("tabs", []):
            if t.get("kind") == "photo" or t.get("picture"):
                n += 1
            if not t.get("sources"):
                continue
            n += sum(len(t.get(k) or []) for k in ("facts", "rows", "points", "steps", "chips")) + (1 if t.get("text") else 0) + (1 if t.get("seats") else 0)
            n += sum(1 for l in t.get("links") or [] if SHOWN not in str(l.get("label", "")))  # a "Fees: Not available" link is no fact
        return n
    if not d.get("sources"):
        return 0
    n = sum(len(c.get("facts") or {}) + len(c.get("points") or []) for c in d.get("cards", []) if isinstance(c, dict))
    n += sum(len(d.get(k) or []) for k in ("items", "programs", "rows", "news", "top_recruiters", "specialities", "exams"))
    n += sum(1 for k in V2_SCALARS if d.get(k) not in (None, "", SHOWN, "Not found", [], {}))
    n += len(d.get("by_quota") or {})
    return n
