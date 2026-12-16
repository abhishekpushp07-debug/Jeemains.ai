"""Phase 39a (REQ-918..933, 937): the college.v2 format: one schema, two streams (engineering for JEE, medical for NEET),
12 stories per college. check_v2 runs the same truth rules as v1 (check.py's value helpers) story by story: a failing
story is held while the others go live, and a college with a head error is skipped. from_v1 maps live v1 sections into
v2 stories at read time, so nothing live today is lost. No picture is fetched here (see story_pictures.py)."""
import datetime as dt
import re
from urllib.parse import urlparse

from features.colleges.check import (NOT_RANKED, POINT_MAX, SHOWN, SUMMARY_MAX, Bad, is_nf, links, lpa, money, text, whole,
                                     year)

FORMAT = "college.v2"
STREAMS = ("engineering", "medical")
# The 12 stories in order. Story 9 is placements (engineering) or clinical (medical).
ORDER = {"engineering": ["campus", "campus_life", "hostel_life", "about", "rankings", "courses", "admission", "fees", "placements",
                         "opportunities", "updates", "contact"],
         "medical": ["campus", "campus_life", "hostel_life", "about", "rankings", "courses", "admission", "fees", "clinical",
                     "opportunities", "updates", "contact"]}
TITLES = {"campus": "Campus", "campus_life": "Campus Life", "hostel_life": "Hostel Life", "about": "About", "rankings": "Rankings",
          "courses": "Courses", "admission": "Admission & Cut offs", "fees": "Fees & Scholarships", "placements": "Placements & News",
          "clinical": "Clinical Exposure", "opportunities": "Opportunities", "updates": "Updates", "contact": "Contact"}
PICTURE_LED = {"campus", "campus_life", "hostel_life", "about", "placements", "clinical", "opportunities"}
PICS_NEED, PICS_MAX, BACKDROPS_MAX = 3, 6, 2  # picture-led: 3 needed (3–4 asked); data stories: 1–2 backdrops
TYPES = {"engineering": ["IIT", "NIT", "IIIT", "GFTI", "State Govt", "Private", "Deemed", "BITS", "Central University", "Institute of National Importance"],
         "medical": ["AIIMS", "JIPMER", "Govt Medical", "Central University", "ESIC", "AFMC", "Deemed", "Private", "Institute of National Importance"]}
RANKINGS = {"engineering": ["NIRF Engineering", "NIRF Overall", "QS World", "THE World", "India Today", "Outlook-ICARE", "NIRF Research", "NIRF University"],
            "medical": ["NIRF Medical", "NIRF Overall", "India Today Medical", "Outlook-ICARE", "The Week", "NIRF Research", "NIRF University"]}  # Phase 43a: + NIRF Research / University
NIRF = {"engineering": "NIRF Engineering", "medical": "NIRF Medical"}  # the index's "nirf" number
RANKINGS_NEED = 3
COUNSELLING = ["MCC", "State", "Deemed", "AIIMS", "JIPMER", "ESIC"]
QUOTAS = {"aiq15": "AIQ 15%", "aiq": "AIQ 15%", "allindia15": "AIQ 15%", "allindiaquota": "AIQ 15%", "state85": "State 85%",
          "state": "State 85%", "statequota": "State 85%", "management": "Management", "nri": "NRI", "ip": "IP"}
UPDATE_KINDS = ["exam_date", "form", "result", "admission", "notice"]
OFFICIAL = ("gov.in", "nic.in", "ac.in", "edu.in", "nta.ac.in")  # plus the college's own domain (contact.website)
NEWS_MAX, CARDS_MAX, CARD_POINTS = 5, 8, (1, 8)
# ChatGPT habits that are not facts (on top of v1's placeholder / "as an AI" rule).
AI_STYLE = re.compile(r"as of my (last )?(knowledge|training)|knowledge cut-?off|i hope this helps|here (is|are) (the|a|some) |certainly[!,]|"
                      r"feel free to|(please )?(verify|check) (with |on )?the (official|latest)|\bdelve\b|tapestry|nestled|in conclusion|"
                      r"it is (important|worth) (to note|noting)|rich (history|heritage) and|world-class (education|facilities)|"
                      r"vibrant (hub|community|campus life)|state-of-the-art", re.I)
FREE_DECLARED = re.compile(r"^(cc0|pd|public ?domain|cc[-\s]by([-\s]sa)?([-\s][\d.]+)?|godl[-\s]?india)$", re.I)
COMMONS = re.compile(r"^https://(commons\.wikimedia\.org/wiki/File:|upload\.wikimedia\.org/wikipedia/commons/)\S+$")
IMAGE_URL = re.compile(r"^https?://\S+\.(jpe?g|png|webp)(\?\S*)?$", re.I)


# ---------- values ----------
def say(v, field: str, hi: int):
    """text() plus the AI-style rule."""
    s = text(v, field, hi)
    if s != SHOWN and AI_STYLE.search(s):
        raise Bad(f"{field}: '{s[:60]}' AI ka likha bhashan lagta hai, asli jaankari nahi. Seedhi baat likho ya \"Not found\".")
    return s


def day(v, field: str, month_ok=False) -> str:
    s = str(v or "").strip()
    try:
        d = dt.date.fromisoformat(s + "-01" if month_ok and re.fullmatch(r"\d{4}-\d{2}", s) else s)
    except ValueError:
        raise Bad(f"{field}: tareekh YYYY-MM-DD chahiye, '{v}' mila.")
    if not dt.date(2015, 1, 1) <= d <= dt.date.today() + dt.timedelta(days=400):
        raise Bad(f"{field}: tareekh {s} theek nahi.")
    return s


def link(v, field: str) -> str:
    out = links([v], field) if not is_nf(v) else []
    if not out:
        raise Bad(f"{field}: link chahiye.")
    return out[0]


def host(u: str) -> str:
    return (urlparse(u).hostname or "").lower().removeprefix("www.")


def official(u: str, own: str) -> bool:
    h = host(u)
    return any(h == d or h.endswith("." + d) for d in OFFICIAL + ((own,) if own else ()))


def stipend(v, field: str):
    """The only monthly money field: "₹30,000/month" / 30000 -> 30000 (₹ per month)."""
    if is_nf(v):
        return SHOWN
    if isinstance(v, str):
        v = re.sub(r"\s*(per month|/month|/mo|a month|monthly|pm)\s*$", "", v.strip(), flags=re.I)
    return money(v, field, 300_000)


def _list(v, field: str) -> list:
    if is_nf(v) or v == []:
        return []
    if not isinstance(v, list):
        raise Bad(f"{field}: list [ ... ] chahiye.")
    return v


def _obj(v, field: str) -> dict:
    if not isinstance(v, dict):
        raise Bad(f"{field}: {{ ... }} object chahiye.")
    return v


# ---------- the story parts every story shares ----------
def cards(v, field: str) -> list:
    out, titles = [], set()
    items = _list(v, field)
    if len(items) > CARDS_MAX:
        raise Bad(f"{field}: {len(items)} cards, zyada se zyada {CARDS_MAX}.")
    for i, c in enumerate(items, 1):
        f = f"{field} #{i}"
        c = _obj(c, f)
        t = say(c.get("title"), f + ".title", 60)
        if t == SHOWN:
            raise Bad(f"{f}: card ka title chahiye.")
        if t.lower() in titles:
            raise Bad(f"{field}: '{t}' card do baar hai.")
        titles.add(t.lower())
        card = {"title": t}
        if "points" in c:
            pts = [say(p, f"{f}.points #{j + 1}", POINT_MAX) for j, p in enumerate(_list(c["points"], f + ".points"))]
            pts = [p for p in pts if p != SHOWN]
            if len({p.lower() for p in pts}) != len(pts):
                raise Bad(f"{f}.points: ek hi point do baar hai.")
            if not CARD_POINTS[0] <= len(pts) <= CARD_POINTS[1]:
                raise Bad(f"{f}.points: {len(pts)} points, {CARD_POINTS[0]} se {CARD_POINTS[1]} chahiye.")
            card["points"] = pts
        if "facts" in c:
            card["facts"] = facts(c["facts"], f + ".facts")
        if "points" not in card and "facts" not in card:
            raise Bad(f"{f}: \"points\" ya \"facts\" chahiye.")
        out.append(card)
    return out


def facts(v, field: str) -> dict:
    out = {}
    for k, x in _obj(v, field).items():
        key = say(k, field, 40)
        if key.lower() in ("established", "founded") and not is_nf(x):
            if isinstance(x, bool) or not re.fullmatch(r"\d{4}", str(x).strip()) or not 1800 <= int(str(x).strip()) <= dt.date.today().year:
                raise Bad(f"{field}.{key}: saal (jaise 1964) chahiye, '{x}' mila.")
            out[key] = int(str(x).strip())
        elif isinstance(x, (int, float)) and not isinstance(x, bool):
            out[key] = x
        else:
            if isinstance(x, str) and re.search(r"(₹|rs\.?|inr|\$|usd|lakh|lpa)", x, re.I):
                raise Bad(f"{field}.{key}: paisa facts mein nahi. Fees / Placements story mein number ke saath likho.")
            out[key] = say(x, f"{field}.{key}", 80)
    return out


def pictures(v, field: str, story: str) -> tuple:
    """-> (accepted entries, dropped [{source, reason}]). Licences are checked again by the pictures pipeline."""
    keep, drop = [], []
    cap = PICS_MAX if story in PICTURE_LED else BACKDROPS_MAX
    for i, p in enumerate(_list(v, field), 1):
        f = f"{field} #{i}"
        src = p.get("source") if isinstance(p, dict) else p
        try:
            p = _obj(p, f)
            src = str(p.get("source") or "").strip()
            lic = str(p.get("license") or "").strip()
            if lic and not FREE_DECLARED.match(lic):
                raise Bad(f"licence '{lic}' free nahi (sirf CC0 / PD / CC BY / CC BY-SA / GODL-India).")
            if not COMMONS.match(src):
                if not IMAGE_URL.match(src) or not lic:
                    raise Bad("Commons ki file nahi, aur free licence wala seedha photo link bhi nahi: licence check nahi ho sakta.")
            cap_text = say(p.get("caption"), f + ".caption", 140)
            if cap_text == SHOWN:
                raise Bad("caption chahiye.")
            if any(k["source"] == src for k in keep):
                raise Bad("ye photo is story mein pehle se hai.")
            if len(keep) >= cap:
                raise Bad(f"is story mein {cap} se zyada photo nahi.")
            e = {"source": src, "caption": cap_text}
            for k in ("credit", "license"):
                if p.get(k):
                    e[k] = say(p[k], f"{f}.{k}", 200)
            keep.append(e)
        except Bad as e:
            drop.append({"source": src if isinstance(src, str) else str(src), "reason": str(e)})
    return keep, drop


def news(v, field: str) -> list:
    items = _list(v, field)
    if len(items) > NEWS_MAX:
        raise Bad(f"{field}: {len(items)} news, zyada se zyada {NEWS_MAX}.")
    out = []
    for i, n in enumerate(items, 1):
        f = f"{field} #{i}"
        n = _obj(n, f)
        h = say(n.get("headline"), f + ".headline", 140)
        if h == SHOWN:
            raise Bad(f"{f}: headline chahiye.")
        out.append({"headline": h, "date": day(n.get("date"), f + ".date", month_ok=True), "source": link(n.get("source"), f + ".source")})
    if len({n["headline"].lower() for n in out}) != len(out):
        raise Bad(f"{field}: ek hi news do baar hai.")
    return out


# ---------- the stories ----------
def _rankings(s: dict, stream: str) -> dict:
    allowed, out, seen = RANKINGS[stream], [], set()
    for i, r in enumerate(_list(s.get("items"), "rankings.items"), 1):
        f = f"rankings.items #{i}"
        r = _obj(r, f)
        t = r.get("type")
        if t not in allowed:
            raise Bad(f"{f}: '{t}' nahi chalega. {stream}: {', '.join(allowed)}.")
        if t in seen:
            raise Bad(f"rankings: '{t}' do baar hai.")
        seen.add(t)
        if str(r.get("rank", "")).strip().lower() == "not ranked":
            rank = NOT_RANKED
            y = None if is_nf(r.get("year")) else year(r.get("year"), f + ".year")
        else:
            rank = whole(r.get("rank"), f + ".rank", 1, 2000, band=True)
            if rank == SHOWN:
                continue  # "Not found": simply not shown
            y = year(r.get("year"), f + ".year")
        out.append({"type": t, "rank": rank, "year": y, "source": link(r.get("source"), f + ".source")})
    return {"items": out}


def _admission(s: dict, stream: str) -> dict:
    out = {"exams": [say(e, "admission.exams", 40) for e in _list(s.get("exams"), "admission.exams")], "rows": []}
    for i, r in enumerate(_list(s.get("rows"), "admission.rows"), 1):
        f = f"admission.rows #{i}"
        r = _obj(r, f)
        row = {"exam": say(r.get("exam"), f + ".exam", 40), "category": say(r.get("category"), f + ".category", 40),
               "closing_rank": whole(r.get("closing_rank"), f + ".closing_rank", 1, 2_500_000), "year": year(r.get("year"), f + ".year")}
        rnd = r.get("round")
        row["round"] = SHOWN if is_nf(rnd) else (f"Round {rnd}" if isinstance(rnd, int) and not isinstance(rnd, bool) and 1 <= rnd <= 10 else say(str(rnd), f + ".round", 20))
        if stream == "medical":
            if row["exam"] != "NEET UG":
                raise Bad(f"{f}.exam: medical mein \"NEET UG\" hi, '{row['exam']}' mila.")
            if r.get("counselling") not in COUNSELLING:
                raise Bad(f"{f}.counselling: '{r.get('counselling')}' nahi chalega. Inmein se: {', '.join(COUNSELLING)}.")
            q = QUOTAS.get(re.sub(r"[^a-z0-9]", "", str(r.get("quota", "")).lower()))
            if not q:
                raise Bad(f"{f}.quota: '{r.get('quota')}' nahi chalega. Inmein se: AIQ 15%, State 85%, Management, NRI, IP.")
            row.update({"counselling": r["counselling"], "quota": q})
        else:
            row["branch"] = say(r.get("branch"), f + ".branch", 120)
            if not is_nf(r.get("counselling")):
                row["counselling"] = say(r.get("counselling"), f + ".counselling", 40)
        out["rows"].append(row)
    return out


def _fees(s: dict, stream: str) -> dict:
    monthly = [k for k in s if re.search(r"month", k, re.I) and k != "stipend_per_month_inr"]
    if monthly:
        raise Bad(f"fees.{monthly[0]}: mahine ka paisa sirf internship stipend ka chalega. Fees saal ki likho.")
    out = {"hostel_per_year_inr": money(s.get("hostel_per_year_inr"), "fees.hostel_per_year_inr", 1_000_000),
           "mess_per_year_inr": money(s.get("mess_per_year_inr"), "fees.mess_per_year_inr", 1_000_000),
           "one_time_inr": money(s.get("one_time_inr"), "fees.one_time_inr", 3_000_000)}
    if stream == "medical":
        q = _obj(s.get("by_quota") or {}, "fees.by_quota")
        extra = [k for k in q if k not in ("govt", "management", "nri")]
        if extra:
            raise Bad(f"fees.by_quota: sirf govt, management, nri. '{extra[0]}' hatao.")
        out["by_quota"] = {k: money(q.get(k), f"fees.by_quota.{k}", 10_000_000 if k == "nri" else 5_000_000) for k in ("govt", "management", "nri")}
        b = s.get("bond")
        if is_nf(b):
            out["bond"] = SHOWN
        elif isinstance(b, str) and re.fullmatch(r"\s*no bond\s*\.?\s*", b, re.I):
            out["bond"] = "No bond"
        else:
            b = _obj(b, "fees.bond")
            yrs = b.get("years")
            if isinstance(yrs, bool) or not isinstance(yrs, (int, float)) or not 0 < yrs <= 10:
                raise Bad(f"fees.bond.years: 0 se 10 saal ka number chahiye, '{yrs}' mila.")
            out["bond"] = {"years": yrs, "penalty_inr": money(b.get("penalty_inr"), "fees.bond.penalty_inr", 50_000_000)}
        out["stipend_per_month_inr"] = stipend(s.get("stipend_per_month_inr"), "fees.stipend_per_month_inr")
    else:
        out["tuition_per_year_inr"] = money(s.get("tuition_per_year_inr"), "fees.tuition_per_year_inr", 5_000_000)
    return out


def _placements(s: dict) -> dict:
    out = {"median_lpa": lpa(s.get("median_lpa"), "placements.median_lpa", 100), "highest_lpa": lpa(s.get("highest_lpa"), "placements.highest_lpa", 300),
           "percent_placed": whole(s.get("percent_placed"), "placements.percent_placed", 0, 100)}
    if isinstance(out["median_lpa"], float) and isinstance(out["highest_lpa"], float) and out["median_lpa"] > out["highest_lpa"]:
        raise Bad("placements: median package highest se zyada nahi ho sakta.")
    rec = [say(r, "placements.top_recruiters", 60) for r in _list(s.get("top_recruiters"), "placements.top_recruiters")]
    if len({r.lower() for r in rec}) != len(rec):
        raise Bad("placements.top_recruiters: ek naam do baar hai.")
    out["top_recruiters"] = [r for r in rec if r != SHOWN]
    out["news"] = news(s.get("news"), "placements.news")
    return out


def _clinical(s: dict) -> dict:
    sp = [say(x, "clinical.specialities", 60) for x in _list(s.get("specialities"), "clinical.specialities")]
    if len({x.lower() for x in sp}) != len(sp):
        raise Bad("clinical.specialities: ek naam do baar hai.")
    return {"hospital_name": say(s.get("hospital_name"), "clinical.hospital_name", 120), "beds": whole(s.get("beds"), "clinical.beds", 1, 20_000),
            "daily_opd": whole(s.get("daily_opd"), "clinical.daily_opd", 0, 200_000), "specialities": [x for x in sp if x != SHOWN],
            "news": news(s.get("news"), "clinical.news")}


def _updates(s: dict, own: str) -> tuple:
    keep, drop = [], []
    for i, u in enumerate(_list(s.get("items"), "updates.items"), 1):
        f = f"updates.items #{i}"
        try:
            u = _obj(u, f)
            if u.get("kind") not in UPDATE_KINDS:
                raise Bad(f"kind '{u.get('kind')}' nahi chalega. Inmein se: {', '.join(UPDATE_KINDS)}.")
            lk = link(u.get("link"), f + ".link")
            if not official(lk, own):
                raise Bad(f"'{host(lk)}' official domain nahi (gov.in, nic.in, ac.in, edu.in, nta.ac.in ya college ki apni website).")
            t = say(u.get("title"), f + ".title", 140)
            if t == SHOWN:
                raise Bad("title chahiye.")
            keep.append({"kind": u["kind"], "title": t, "date": day(u.get("date"), f + ".date"), "link": lk})
        except Bad as e:
            drop.append({"item": f, "reason": str(e)})
    return {"items": keep}, drop


def _contact(s: dict) -> dict:
    out = {"address": say(s.get("address"), "contact.address", 240), "admissions_office": say(s.get("admissions_office"), "contact.admissions_office", 160)}
    pin = s.get("pincode")
    if is_nf(pin):
        out["pincode"] = SHOWN
    elif not re.fullmatch(r"[1-9]\d{5}", str(pin).replace(" ", "")):
        raise Bad(f"contact.pincode: 6 ank ka pincode chahiye, '{pin}' mila.")
    else:
        out["pincode"] = str(pin).replace(" ", "")
    ph, em = s.get("phone"), s.get("email")
    if not is_nf(ph) and not re.fullmatch(r"\+?[\d\s()-]{8,20}", str(ph)):
        raise Bad(f"contact.phone: '{ph}' phone number nahi.")
    if not is_nf(em) and not (isinstance(em, str) and re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", em.strip(), re.I)):
        raise Bad(f"contact.email: '{em}' email nahi.")
    out["phone"] = SHOWN if is_nf(ph) else str(ph).strip()
    out["email"] = SHOWN if is_nf(em) else em.strip()
    out["website"] = SHOWN if is_nf(s.get("website")) else link(s.get("website"), "contact.website")
    m = s.get("map")
    if m is not None and not is_nf(m):
        m = _obj(m, "contact.map")
        lat, lng = m.get("lat"), m.get("lng")
        if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (lat, lng)) or not (6 <= lat <= 38 and 68 <= lng <= 98):
            raise Bad("contact.map: lat / lng India ke andar ke number chahiye.")
        out["map"] = {"lat": lat, "lng": lng}
    return out


STRUCT = {"rankings": _rankings, "admission": _admission, "fees": _fees}
NUMBERED = {"rankings", "admission", "fees", "placements", "clinical", "courses"}


def _empty(v) -> bool:
    return v in (SHOWN, None, [], {}, "") or (isinstance(v, dict) and all(_empty(x) for x in v.values())) or (isinstance(v, list) and all(_empty(x) for x in v))


def story(key: str, s, stream: str, own: str) -> dict:
    """-> {"ok", "data" | "reason", "dropped": [...pictures / update items...], "flags": [...]}"""
    if isinstance(s, dict) and s.get("applicable") is False and key == "hostel_life":
        return {"ok": True, "skip": True, "data": {"applicable": False}, "dropped": [], "flags": []}
    s = _obj(s, key)
    body = {"summary": say(s.get("summary"), f"{key}.summary", SUMMARY_MAX) if "summary" in s else SHOWN, "cards": cards(s.get("cards"), f"{key}.cards")}
    pics, dropped = pictures(s.get("pictures"), f"{key}.pictures", key)
    flags = []
    if key in STRUCT:
        body.update(STRUCT[key](s, stream))
    elif key == "placements":
        body.update(_placements(s))
    elif key == "clinical":
        body.update(_clinical(s))
    elif key == "updates":
        u, drop = _updates(s, own)
        body.update(u)
        dropped += drop
    elif key == "contact":
        body.update(_contact(s))
    elif key == "courses" and "programs" in s:
        body["programs"] = []
        for i, p in enumerate(_list(s["programs"], "courses.programs"), 1):
            f = f"courses.programs #{i}"
            p = _obj(p, f)
            seats = _obj(p.get("seats") or {}, f + ".seats") if isinstance(p.get("seats"), dict) else {"total": p.get("seats")}
            body["programs"].append({"name": say(p.get("name"), f + ".name", 120), "duration_years": SHOWN if is_nf(p.get("duration_years")) else
                                     whole(p.get("duration_years"), f + ".duration_years", 1, 7),
                                     "seats": {k: whole(seats.get(k), f"{f}.seats.{k}", 0, 20_000) for k in ("total", "aiq", "state") if k in seats}})
    if key == "rankings" and len({r["type"] for r in body["items"]}) < RANKINGS_NEED:
        flags.append("fewer than 3 rankings")
    srcs = links(s.get("sources"), f"{key}.sources")
    # Rankings / news / updates carry a link on every item: those are sources too.
    srcs += [x.get("source") or x.get("link") for x in body.get("items", []) + body.get("news", []) if x.get("source") or x.get("link")]
    srcs = list(dict.fromkeys(srcs))
    content = {k: v for k, v in body.items()}
    if _empty(content):
        return {"ok": False, "reason": "Sab \"Not found\": story coming soon rahegi.", "dropped": dropped, "flags": flags}
    if not srcs:
        raise Bad(f"{key}: source link nahi. Har story ke saath official / bharosemand link do (numbers bina source ke nahi chhapte).")
    when = s.get("checked_on")
    if not is_nf(when):
        body["checked_on"] = day(when, f"{key}.checked_on")
    if not is_nf(s.get("year")):
        body["year"] = year(s.get("year"), f"{key}.year")
    dated = "checked_on" in body or "year" in body or key in ("updates", "rankings") and body.get("items")
    if not dated:
        raise Bad(f"{key}: \"year\" ya \"checked_on\" (YYYY-MM-DD) chahiye: kab ki jaankari hai.")
    body["sources"], body["pictures"] = srcs, pics
    return {"ok": True, "data": body, "dropped": dropped, "flags": flags}


def check_v2(c: dict) -> dict:
    """-> {"head", "errors", "stories": {key: result}}. Unknown / wrong-stream stories are held with a reason."""
    errors, head = [], None
    stream = c.get("stream")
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
    except Bad as e:
        errors.append(str(e))
        head = None
    raw = c.get("stories")
    if not isinstance(raw, dict):
        errors.append("\"stories\" { ... } nahi mila.")
        raw = {}
    order = ORDER.get(stream, ORDER["engineering"])
    site = (raw.get("contact") or {}).get("website") if isinstance(raw.get("contact"), dict) else None
    own = host(site) if isinstance(site, str) and site.startswith("http") else ""
    results = {}
    for key, s in raw.items():
        try:
            if key not in order:
                other = "clinical" if key == "placements" else "placements" if key == "clinical" else None
                raise Bad(f"'{key}' {stream} ki story nahi" + (f" ({stream} mein '{other}' hoti hai)." if other else f". Ye 12 hi: {', '.join(order)}."))
            results[key] = story(key, s, stream, own)
        except Bad as e:
            results[key] = {"ok": False, "reason": str(e), "dropped": [], "flags": []}
    return {"head": head, "errors": errors, "stories": results}


# ---------- REQ-937: live v1 sections read as v2 stories ----------
V1_RANK = {"NIRF": "NIRF Engineering", "India Today": "India Today", "QS World": "QS World"}


def from_v1(secs: dict) -> dict:
    """{v1 section: data} -> {v2 story: data}. Only what v1 had; the rest stays "coming soon"."""
    out = {}

    def src(*names):
        return list(dict.fromkeys(u for n in names for u in secs.get(n, {}).get("sources", [])))

    def pts(title, n):
        p = secs.get(n, {}).get("points")
        return [{"title": title, "points": p}] if isinstance(p, list) and p else []

    if "about" in secs or "special" in secs:
        a = secs.get("about", {})
        cs = pts("Highlights", "about") + ([{"title": "Quick facts", "facts": a["facts"]}] if a.get("facts") else []) + pts("Why it's special", "special")
        out["about"] = {"summary": a.get("summary", secs.get("special", {}).get("summary", SHOWN)), "cards": cs, "sources": src("about", "special")}
    if "rankings" in secs:
        r = secs["rankings"]
        first = (r.get("sources") or [None])[0]
        out["rankings"] = {"summary": SHOWN, "cards": [], "sources": r.get("sources", []),
                           "items": [{"type": V1_RANK[k], "rank": v["rank"], "year": v.get("year"), "source": first}
                                     for k, v in r.items() if k in V1_RANK and isinstance(v, dict) and v.get("rank") != SHOWN]}
    for n in ("courses", "campus_life"):
        if n in secs:
            out[n] = {"summary": secs[n].get("summary", SHOWN), "cards": pts(TITLES[n], n), "sources": src(n)}
    if "admission" in secs or "cutoffs" in secs:
        a, cu = secs.get("admission", {}), secs.get("cutoffs", {})
        out["admission"] = {"summary": a.get("summary", cu.get("summary", SHOWN)), "cards": pts("How to get in", "admission"), "exams": a.get("exams", []),
                            "rows": cu.get("rows", []), "sources": src("admission", "cutoffs")}
    if "fees" in secs or "scholarships" in secs:
        f = secs.get("fees", {})
        out["fees"] = {"summary": SHOWN, "cards": pts("Scholarships", "scholarships") + ([{"title": "Fee by branch", "facts": {
                           r["branch"]: r["fee_per_year_inr"] for r in f["by_course"][:12]}}] if f.get("by_course") else []),
                       "tuition_per_year_inr": f.get("tuition_per_year_inr", SHOWN),
                       "hostel_mess_per_year_inr": f.get("hostel_mess_per_year_inr", SHOWN), "one_time_inr": f.get("one_time_admission_inr", SHOWN),
                       **({"year": f["year"]} if f.get("year") else {}), "sources": src("fees", "scholarships")}
    if "placements" in secs:
        p = secs["placements"]
        out["placements"] = {"summary": SHOWN, "cards": [], **{k: p.get(k, SHOWN) for k in ("median_lpa", "highest_lpa", "percent_placed")},
                             "top_recruiters": p.get("top_recruiters", []), "news": [], **({"year": p["year"]} if p.get("year") else {}),
                             "sources": p.get("sources", [])}
    return out
