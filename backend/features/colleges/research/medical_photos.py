"""Phase 51 (pocket b, REQ-1177/1178, Q-495/496): medical photo SLOTS.

The vision check (the one allowed AI use, Phase 48) now also names the slot of each kept medical photo:
main building · academic · hospital · hostel · mess · library · sports · auditorium, or "reject". The Campus story is
rebuilt with the filled slots in that order, at most 2 per slot. Medical only; engineering is frozen.

Sources (same rules as always: own campus only, free licence + author from Commons, stored in object storage, never
hot-linked): the college's live Campus photos, its Wikidata P18 + own Commons category (P373) + sub-categories, and Commons
search hits that NAME the college. Openverse (pocket c) is not used: api.openverse.org/robots.txt disallows /v1/images/ for
every user agent, and we never bypass robots.txt.

No AI text: the model returns only an enum + three booleans; captions are the Commons file names, as before. Cached by
file title (data/colleges/vision_slots_cache.json), ledger kind "vision", cap $0.05 per college per run.

    python -m features.colleges.research.medical_photos plan  [ids...]   # slot report, no change (vision calls are paid once)
    python -m features.colleges.research.medical_photos apply [ids...]   # + store new photos, publish the slot-ordered Campus story
"""
import asyncio
import datetime as dt
import json
import os
import re
from functools import lru_cache
import sys
from pathlib import Path

from features.colleges.research import vision as V

DATA = Path(__file__).resolve().parents[3] / "data" / "colleges"
CACHE = DATA / "vision_slots_cache.json"
REPORT = Path("/app/memory/product/phase51/proof/slots51.json")
SLOTS = ["main building", "academic", "hospital", "hostel", "mess", "library", "sports", "auditorium"]
PER_SLOT, MAX_TABS, MAX_CHECKS = 2, 10, 30
PROMPT = ("You check one photo for a medical college guide. Answer with JSON only, no other text, exactly these keys: "
          '{"slot": one of "main building", "academic", "hospital", "hostel", "mess", "library", "sports", "auditorium", "reject"; '
          '"campus": true if the photo shows a college or hospital campus (its buildings, grounds or rooms), else false; '
          '"bright": true if the photo is well lit and clearly visible, else false; '
          '"people": true if people are the main subject, else false}. '
          'Use "main building" for the main, administrative or heritage building or the main gate; "academic" for a college, '
          'department or lecture block or a lecture hall; "hospital" for a hospital building, ward block, OPD or emergency '
          'building; "hostel" for a hostel building or room; "mess" for a mess, canteen or dining hall; "sports" for grounds, '
          'courts, a gym or a stadium; "auditorium" for an auditorium, convocation or events hall. Use "reject" for anything '
          'else: roads, trees, statues, signs, notices, events, documents, logos, people, medical procedures or anything graphic.')


def parse(text: str) -> dict | None:
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", (text or "").strip())
    try:
        d = json.loads(t)
    except ValueError:
        return None
    if not isinstance(d, dict) or set(d) != {"slot", "campus", "bright", "people"}:
        return None
    if d["slot"] not in SLOTS + ["reject"] or not all(isinstance(d[k], bool) for k in ("campus", "bright", "people")):
        return None
    return d


def keep(v: dict) -> bool:
    return v["slot"] != "reject" and v["campus"] and v["bright"] and not v["people"]


def slot_check(key: str, raw_fn, cid: str) -> dict | None:
    """The slot verdict {slot, campus, bright, people, keep} for one photo, or None (outage / cap / bad answer)."""
    c = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    if key in c:
        return c[key]
    if V._spent.get(cid, 0.0) >= V.CAP_USD:
        return None
    from emergentintegrations.llm.chat import ImageContent, LlmChat, UserMessage
    import os

    async def ask(b64):
        from features.llm import provider as llm

        async def emergent():  # the exact Emergent LlmChat call (owner task: the automatic fallback)
            chat = LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id="vision-slot", system_message="You label photos. Reply with JSON only.").with_model(*V.MODEL)
            r = await chat.send_message_with_tools(UserMessage(text=PROMPT, file_contents=[ImageContent(image_base64=b64)]))
            return r.content or "", r.usage
        text, usage = await llm.complete(V.MODEL[1], "You label photos. Reply with JSON only.", [llm.user_message(PROMPT, [b64])], fallback=emergent, with_usage=True)
        return text or "", usage
    try:
        text, usage = V._run(ask(V._small(raw_fn())))
    except Exception as x:
        V._log(cid, key, 0, 0, 0.0, f"error: {type(x).__name__}")
        return None
    tin, tout = getattr(usage, "input_tokens", 0) or 0, getattr(usage, "output_tokens", 0) or 0
    usd = (tin * V.PRICE["in"] + tout * V.PRICE["out"]) or 0.001
    V._spent[cid] = V._spent.get(cid, 0.0) + usd
    V._calls[cid] = V._calls.get(cid, 0) + 1
    v = parse(text)
    V._log(cid, "slot:" + key, tin, tout, usd, "ok" if v else "unparsed")
    if not v:
        return None
    v = {**v, "keep": keep(v), "model": V.MODEL[1]}
    c = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    c[key] = v
    CACHE.write_text(json.dumps(c, indent=0, ensure_ascii=False))
    return v


def _named(title: str, c: dict) -> bool:
    from features.colleges import pictures as pp
    t = re.sub(r"[_\-]", " ", title).lower()
    tw = set(re.findall(r"[a-z]+", t))
    acr = {w.lower() for w in re.findall(r"\b[A-Z]{3,}\b", c.get("short") or "")}
    city = set(re.findall(r"[a-z]{4,}", (c.get("city") or "").lower()))
    short = c.get("short") or ""
    return (pp._full_key(c["name"]) in pp._full_key(t) or (len(short.split()) >= 2 and pp._full_key(short) in pp._full_key(t))
            or bool(acr & tw and city & tw) or any(pp._full_key(x) in pp._full_key(t) for x in c.get("parts", [])))


def name_parts(name: str, city: str) -> list:
    """'Madras Medical College and Government General Hospital' -> the two named places it joins; a generic part
    ('Government General Hospital') only with its city."""
    parts = [x.strip(" ,.") for x in re.split(r"\s+(?:and|&)\s+|,", name) if len(x.split()) >= 2]
    # Phase 52 (iteration_71): only a part that is itself a named place ("Safdarjung Hospital"); "Institute of Medical and
    # Technical Sciences" must not yield "Technical Sciences" (it matched a Polish technical school)
    parts = [x for x in parts if re.search(r"\b(hospital|college|institute|university)\b", x, re.I)]
    if len(parts) < 2:
        return []
    generic = re.compile(r"^(government|govt|general|district|civil|medical|college|hospital|research|institute|of|the|and|\s)+$", re.I)
    return [f"{x} {city}" if generic.match(x) else x for x in parts]


async def _college(db, cid: str) -> dict:
    from features.colleges.router import college_doc
    from features.colleges.research import wikidata
    doc = await college_doc(db, cid)
    from features.colleges.medical_present import fix_quotes
    who = {"id": cid, "name": fix_quotes(doc["name"]).replace("\u2019", "'"), "short": fix_quotes(doc["short"]).replace("\u2019", "'"), "city": doc.get("city") or "", "state": doc.get("state") or "", "type": doc.get("type")}
    who["parts"] = name_parts(doc["name"], who["city"])
    q = next((m.group(1) for s in doc.get("sources", []) if (m := re.search(r"wikidata\.org/wiki/(Q\d+)", s))), None)
    if q:
        who["qid"] = q
        try:
            who.update({k: v for k, v in wikidata.media(q).items() if v})
        except Exception:
            pass
    live = [r async for r in db["college_story_images"].find({"college_id": cid, "story": "campus", "live": True}, {"_id": 0}).sort("n", 1)]
    return {"who": who, "live": live}


# Medical-only file filter (engineering's pictures.SKIP stays frozen; its bare "graph" also hits "photograph"):
# title + description only, whole words.
MED_SKIP = re.compile(r"\b(logo|emblem|seal|crest|coat of arms|map|locator|diagram|chart|graph|document|certificate|letter|signature|"
                      r"stamp|portrait|selfie|crowd|group photo|team|ceremony|minister|award|speech|meeting|poster|banner|"
                      r"vaccine|ambulance|foundation stone|surgery|operation theat\w*|patients?|blood|wound|x-?ray|mri|ct scan|corpse|"
                      r"cadaver|dissection|protest|strike|rally|covid(-?19)?|pandemic|road|street|thali|breakfast|lunch|dinner|food|"
                      r"iit|engineering|tech park|biotech)\b|\.(svg|pdf|djvu|gif|tiff?)$", re.I)
# hand-checked (iteration_67): "Broacha bhu" is Broacha Hostel, a Faculty of Science hostel, not this medical college's
EXCLUDE = {"File:Broacha bhu.jpg"}
# a college whose Commons photos are of another campus than the one its MBBS is taught at (iteration_68)
NOT_THIS_CAMPUS = {"amrita-vishwa-vidyapeetham-coimbatore-medical": "Commons photos are of the Coimbatore campus; Amrita's MBBS is taught at Kochi"}
CODE_ONLY = re.compile(r"^(File:)?[\W\d_]*[A-Z0-9]{0,4}[\W\d_]*\.(jpe?g|png)$", re.I)  # "0J9A0195.jpg": a camera number, no subject
PARAMS = dict(prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=1280,
              iiextmetadatafilter="LicenseShortName|License|LicenseUrl|Artist|ImageDescription|Categories|NonFree|GPSLatitude|GPSLongitude")
# Phase 52 photo rule: nothing in the title, categories or Commons location may point outside India
ABROAD = re.compile(r"\b(poland|polish|germany|german|france|french|united states|usa|u\.s(?=\.)|england|united kingdom|scotland|ireland|"
                    r"pakistan|bangladesh|nepal|sri lanka|china|chinese|russia|ukraine|italy|spain|portugal|netherlands|belgium|"
                    r"switzerland|austria|czech|hungary|romania|greece|sweden|norway|denmark|finland|canada|australia|new zealand|"
                    r"japan|korea|indonesia|malaysia|singapore|thailand|vietnam|philippines|nigeria|kenya|egypt|turkey|iran|iraq|"
                    r"saudi|dubai|emirates|qatar|brazil|mexico|argentina|south africa|województwo|voivodeship)\b", re.I)


def abroad(text: str, m: dict) -> bool:
    """True when the title / categories name a place outside India or the file's own location is outside India."""
    try:
        lat, lon = float(m.get("GPSLatitude", {}).get("value")), float(m.get("GPSLongitude", {}).get("value"))
        if not (6.0 <= lat <= 37.5 and 68.0 <= lon <= 97.5):
            return True
    except (TypeError, ValueError):
        pass
    return bool(ABROAD.search(text)) or bool(re.search(r"[łśźżćńęąőűř]", text, re.I))


SCHOOL = re.compile(r"\bschool\b(?! of (medicine|medical))", re.I)  # Phase 53: 'AMU City School' is not the medical college


def _core(name: str) -> str:
    """A name without its places, punctuation and 'and hospital' tails: 'B. J. Medical College, Pune' -> 'bjmedicalcollege'."""
    from features.colleges.research import gazetteer as g
    n = g.norm(re.sub(r"\b(and|&)\s+(general\s+)?hosp\w*\.?|\bhosp\w*\.?", " ", name, flags=re.I))
    n = re.sub(r"\b(government|govt)\b", " ", n)  # 'B.J. Government Medical College, Pune' is the same name
    for pl in sorted(g.places_in(n), key=len, reverse=True):
        n = re.sub(rf"\b{re.escape(pl)}\b", " ", n)
    return re.sub(r"[^a-z]", "", n)


@lru_cache(maxsize=1)
def _shared_cores() -> dict:
    """core -> the distinct places it is used at, over our lists and the MCC dataset (CTO: a GENERIC or shared name)."""
    from features.colleges.research import gazetteer as g
    from features.colleges.pocket import DATA
    out: dict = {}
    def put(name, city):
        key = min(g.items_of(city) or {g.norm(city)})
        out.setdefault(_core(name), set()).add(key)
    for f in (DATA / "lists").glob("*.json"):
        d = json.loads(f.read_text())
        for c in (d if isinstance(d, list) else d.get("colleges") or d.get("rows") or []):
            put(c.get("name", ""), c.get("city", ""))
    for i in json.loads((DATA / "neet" / "mcc_2025.json").read_text())["institutes"]:
        pl = sorted(g.places_in(i["name"]))
        put(i["name"], pl[-1] if pl else i["name"])
    return out


@lru_cache(maxsize=512)
def _generic(name: str) -> bool:
    """Shared when another place uses the same core, or a core that starts with it ('Christian Medical College Brown Road')."""
    core, S = _core(name), _shared_cores()
    if not core:
        return True
    places = set().union(*[v for k, v in S.items() if k.startswith(core) or (len(k) >= 12 and core.startswith(k))] or [set()])
    return len(places) > 1


def generic(who: dict) -> bool:
    return _generic(who["name"]) or (bool(who.get("short")) and _generic(who["short"]))


def own_category_is_this_campus(who: dict, sharing: list | None = None) -> bool:
    """Phase 53 (iteration_73): JIPMER Karaikal's item points at the main JIPMER category, which holds Puducherry photos.
    A Commons category counts as a college's own when it names its city, or when no other live college has it
    (`sharing`: the live colleges with this category, in list order: the first, the main campus, keeps it). Without
    `sharing` (adding photos), a shared-name college's category must name its city."""
    from features.colleges.research import gazetteer as g
    cat = (who.get("commons_category") or "").replace("_", " ")
    if not cat:
        return False
    if g.places_in(cat) & set(g.own_names(who["city"])):
        return True
    if sharing is not None:
        return len(sharing) <= 1 or sharing[0] == who.get("id")
    return not generic(who)


def city_rule(who: dict, title: str, cats: str, in_own: bool) -> str | None:
    """Phase 53 (CTO): no other city or district in the title / categories; a shared name also needs its own city or category."""
    from features.colleges.research import gazetteer as g
    own = set(g.own_names(who["city"])) | g.places_in(f"{who['name']} {who.get('short', '')}")
    named = g.places_in(f"{title} {cats}")
    other = named - own
    if other:
        return f"names another place: {', '.join(sorted(other)[:3])}"
    if generic(who) and not in_own and not (named & set(g.own_names(who["city"]))):
        return "shared college name, and the photo names neither this city nor comes from its own Commons category"
    if SCHOOL.search(title):
        return "a school, not the medical college"
    return None


def _files(who: dict) -> list:
    """(page, found_in) from P18, the own Commons category (+ aliases), one level of its sub-categories, and search."""
    from features.colleges import pictures as pp
    out = []
    if who.get("p18"):
        out += [(p, "p18") for p in pp._api(action="query", titles=f"File:{who['p18']}", **PARAMS).get("query", {}).get("pages", [])]
    cats = pp._categories(who)
    subs = []
    for cat in cats:
        out += [(p, "category") for p in pp._api(action="query", generator="categorymembers", gcmtitle=cat, gcmtype="file", gcmlimit=100, **PARAMS).get("query", {}).get("pages", [])]
        subs += [x["title"] for x in pp._api(action="query", list="categorymembers", cmtitle=cat, cmtype="subcat", cmlimit=20).get("query", {}).get("categorymembers", [])]
    for sub in subs[:12]:
        out += [(p, "sub-category") for p in pp._api(action="query", generator="categorymembers", gcmtitle=sub, gcmtype="file", gcmlimit=40, **PARAMS).get("query", {}).get("pages", [])]
    for q in [f'"{who["short"]}"', f'"{who["name"]}"'] + [f'"{x}"' for x in who.get("parts", [])]:
        out += [(p, "search") for p in pp._api(action="query", generator="search", gsrnamespace=6, gsrsearch=q, gsrlimit=40, **PARAMS).get("query", {}).get("pages", [])]
    return out


def _candidates(who: dict, live: list) -> list:
    """Live campus photos first, then P18 / own category / sub-categories, then search hits that name the college."""
    from features.colleges.research import commons, net
    from features.colleges import pictures as pp, storage
    from features.colleges.pocket import _cities
    out = [{"source": r["source"], "title": r["title"], "license": r["license"], "author": r["author"], "caption": r.get("caption") or r["title"],
            "raw": (lambda k=r["key_thumb"]: storage.get(k)), "from": "live"} for r in live
           if not MED_SKIP.search(r["title"]) and not CODE_ONLY.match(r["title"])]
    seen = {o["title"] for o in out}
    try:
        files = _files(who)
    except Exception:
        files = []
    try:
        files += _openverse_commons(who)
    except Exception:
        pass  # outage-safe
    own_all = set(re.findall(r"[a-z]{3,}", f"{who['name']} {who['short']} {who['city']} {who.get('state', '')}".lower()))
    elsewhere = {c for c in _cities() if c not in own_all and c not in commons.GENERIC_PLACE}
    for p, found in files:
        ii = (p.get("imageinfo") or [None])[0]
        if not ii or p["title"] in seen:
            continue
        seen.add(p["title"])
        m = ii.get("extmetadata", {})
        text = f"{p['title']} {pp._plain(m.get('ImageDescription', {}).get('value', ''))}"
        w, h = ii.get("width", 0), ii.get("height", 0)
        if ii.get("mime") not in ("image/jpeg", "image/png") or w < 1000 or h < 600 or w > 2.2 * h or MED_SKIP.search(text) or commons.UNSAFE.search(text):
            continue
        lic, author = pp.licence(m), pp._plain(m.get("Artist", {}).get("value", ""))
        if not lic or not author:
            continue
        tc = re.sub(r"[_\-]", " ", f"{p['title']} {pp._plain(m.get('Categories', {}).get('value', ''))}").lower()
        if abroad(f"{tc} {text}", m):
            continue
        if city_rule(who, p["title"], tc, found == "p18" or (found == "category" and own_category_is_this_campus(who))):
            continue
        if found in ("sub-category", "openverse") and not (_named(p["title"], who) or _named(tc, who)):
            continue  # the photo must name THIS college (own category / P18 files are the college's by definition)
        if set(re.findall(r"[a-z]{5,}", tc)) & elsewhere or (set(re.findall(r"[a-z]{3,}", tc)) & (commons.BRANCH_PLACES - own_all)):
            continue  # another campus of the same name (AIIMS Bhopal in an AIIMS search)
        if found == "search" and not _named(p["title"], who):
            continue
        if commons.PEOPLE.search(p["title"]) or commons.NOTICE.search(p["title"]) or CODE_ONLY.match(p["title"]) or re.fullmatch(r"File:[A-Z0-9]{4,}\.(jpe?g|png)", p["title"], re.I):
            continue
        out.append({"source": ii.get("descriptionurl"), "title": p["title"], "license": lic[0], "author": commons._credit(author[:200]),
                    "caption": re.sub(r"\.(jpe?g|png)$", "", p["title"].removeprefix("File:"), flags=re.I).replace("_", " ")[:140],
                    "raw": (lambda u=ii.get("thumburl") or ii["url"]: net.fetch(u)[0]), "from": found})
    return out + _openverse(who, seen, elsewhere, own_all)


def _openverse_commons(who: dict) -> list:
    """Openverse's Wikimedia results that name the college -> their Commons file pages (then the normal Commons checks)."""
    from features.colleges import pictures as pp
    from features.colleges.research import openverse
    ids = []
    for q in [who["short"], who["name"]] + who.get("parts", []):
        for r in openverse.search(q):
            m = re.search(r"curid=(\d+)", r.get("foreign_landing_url") or "")
            words = f"{r.get('title') or ''} {' '.join(t for t in r.get('tags', []) if t)}"
            if r.get("provider") == "wikimedia" and m and (_named(r.get("title") or "", who) or _named(words, who)) and m.group(1) not in ids:
                ids.append(m.group(1))
    out = []
    for i in range(0, len(ids), 40):
        out += [(p, "openverse") for p in pp._api(action="query", pageids="|".join(ids[i:i + 40]), **PARAMS).get("query", {}).get("pages", [])]
    return out


def _openverse(who: dict, seen: set, elsewhere: set, own_all: set) -> list:
    """Phase 51 (CTO decision): Openverse through the registered client; each photo's licence + author confirmed on its
    own source page first. Outage-safe: no result, no candidates."""
    from features.colleges.research import commons, openverse
    out = []
    for q in [who["short"], who["name"]] + who.get("parts", []):
        for r in openverse.search(q):
            if r.get("provider") == "wikimedia":
                continue  # read as its Commons file (_openverse_commons)
            key = f"Openverse:{r['id']}"
            title = r.get("title") or ""
            words = f"{title} {' '.join(t for t in r.get('tags', []) if t)}"
            if key in seen or not title or MED_SKIP.search(title) or commons.PEOPLE.search(title) or commons.UNSAFE.search(words):
                continue
            if not (_named(title, who) or _named(words, who)):
                continue
            tc = words.lower()
            if set(re.findall(r"[a-z]{5,}", tc)) & elsewhere or (set(re.findall(r"[a-z]{3,}", tc)) & (commons.BRANCH_PLACES - own_all)):
                continue
            if (r.get("width") or 1600) < 1000 or (r.get("height") or 900) < 600 or not openverse.licence_name(r):
                continue
            seen.add(key)
            ok, why = openverse.confirmed(r)
            if not ok:
                continue
            out.append({"source": r["foreign_landing_url"], "title": key, "license": openverse.licence_name(r), "author": r["creator"],
                        "caption": title[:140], "from": f"openverse:{r.get('source') or r.get('provider')}",
                        "openverse": {"image_url": r["url"], "title": title, "license_url": r.get("license_url")},
                        "raw": (lambda u=r["url"]: _pp_download(u))})
    return out


def _pp_download(u: str) -> bytes:
    from features.colleges import pictures as pp
    return pp._download(u)


def resolve(entry: dict) -> dict:
    """story_pictures.process resolver: an Openverse photo (licence already confirmed on its page) or a Commons file."""
    from features.colleges import story_pictures as sp
    o = entry.get("openverse")
    if not o:
        return sp.commons(entry)
    return {"bytes": _pp_download(o["image_url"]), "title": o["title"], "author": entry["credit"], "license": entry["license"],
            "license_url": o.get("license_url"), "source_page": entry["source"]}


# the file name, when it plainly names the place, settles the slot among kept photos ("Ward Block" is the hospital)
HINT = [("hospital", re.compile(r"\b(ward|opd|hospital|emergency|trauma|casualty)\b", re.I)), ("hostel", re.compile(r"\bhostels?\b", re.I)),
        ("library", re.compile(r"\blibrary\b", re.I)), ("auditorium", re.compile(r"\bauditorium|convocation hall\b", re.I)),
        ("mess", re.compile(r"\b(mess|canteen|cafeteria|dining)\b", re.I)), ("sports", re.compile(r"\b(stadium|sports|ground|gym(nasium)?|court)\b", re.I))]


def slot_of(c: dict, v: dict) -> str:
    return next((s for s, rx in HINT if rx.search(c["title"])), v["slot"])


def clean_caption(t: str) -> str:
    t = re.sub(r"\bIMG\b[\s_\d]*|\b\d{6,}\b|\s\d{1,3}$", "", t.removeprefix("File:"))
    t = re.sub(r"\s*\(\s*\)", "", re.sub(r"\.(jpe?g|png)$", "", t, flags=re.I))  # Phase 54: "College (1234)" -> "College", not "College ()"
    return re.sub(r"\s{2,}", " ", t).strip(" -_,")


def choose(cands: list, verdicts: dict) -> list:
    by, keys = {s: [] for s in SLOTS}, set()
    for c in cands:
        v = verdicts.get(c["title"])
        k = re.sub(r"[\d_\s]+", "", re.sub(r"\.(jpe?g|png)$", "", c["title"].lower()))  # "..._02" and "..._03": one photo
        if not v or not v["keep"] or k in keys or c["title"] in EXCLUDE:
            continue
        s = slot_of(c, v)
        if len(by[s]) < PER_SLOT:
            keys.add(k)
            by[s].append({**c, "slot": s, "caption": clean_caption(c["caption"])})
    return [c for s in SLOTS for c in by[s]][:MAX_TABS]


async def run(db, ids: list, apply: bool) -> dict:
    from features.colleges import importer, story_pictures as sp
    import datetime as dt
    rep = {}
    from features.colleges.pocket import DATA
    pos = {c["id"]: c["pos"] for c in json.loads((DATA / "lists" / "medical_top200.json").read_text())["colleges"]}
    infos = {cid: await _college(db, cid) for cid in ids}
    sharing: dict = {}
    for cid in sorted(ids, key=lambda c: pos.get(c, 999)):
        cat = (infos[cid]["who"].get("commons_category") or "").lower().replace("_", " ")
        if cat:
            sharing.setdefault(cat, []).append(cid)
    for cid in ids:
        info = infos[cid]
        cands = [] if cid in NOT_THIS_CAMPUS else _candidates(info["who"], info["live"])
        verdicts, checked = {}, 0
        for c in cands:
            if checked >= MAX_CHECKS:
                break
            v = slot_check(c["title"], c["raw"], cid)
            checked += 1
            if v:
                verdicts[c["title"]] = v
        picked = choose(cands, verdicts)
        live_titles = {r["title"] for r in info["live"]}
        withdrawn = sorted(live_titles - {p["title"] for p in picked})  # a rejected / wrong-subject / over-slot live photo leaves the Campus story (versions kept)
        row = {"candidates": len(cands), "checked": checked, "slots": {s: [p["title"] for p in picked if p["slot"] == s] for s in SLOTS},
               "withdrawn": withdrawn, "usd": V.spent(cid)["usd"]}
        if apply and picked:
            now = dt.datetime.now(dt.timezone.utc).isoformat()
            asked = [{"source": p["source"], "license": p["license"], "credit": p["author"], "caption": p["caption"],
                      **({"openverse": p["openverse"]} if p.get("openverse") else {})} for p in picked]
            got = await sp.process(db, cid, "campus", asked, resolve, now)
            dropped = {d["source"] for d in got["dropped"]}
            tabs = [{"kind": "photo", "picture": {"source": p["source"], "license": p["license"], "credit": p["author"]}, "caption": p["caption"], "sources": [], "slot": p["slot"]}
                    for p in picked if p["source"] not in dropped]
            if tabs:
                row["status"] = await importer.publish(db, cid, "campus", {"format": "college.v3", "tabs": tabs, "sources": []}, "phase51-slots", now, importer.STORIES_COLL, "story")
            row["dropped"] = got["dropped"]
        elif apply and info["live"]:  # nothing passes any more: the Campus story is withdrawn (every version kept)
            await db[importer.STORIES_COLL].update_many({"college_id": cid, "story": "campus"}, {"$set": {"live": False}})
            await db[sp.STORY_IMAGES].update_many({"college_id": cid, "story": "campus"}, {"$set": {"live": False}})
            row["status"] = "withdrawn"
        row["filled"] = [s for s in SLOTS if row["slots"][s]]
        rep[cid] = row
        print(cid, row["filled"], row["usd"], flush=True)
    return rep


async def recheck(db, ids: list) -> dict:
    """Phase 52: the photo rule on every LIVE medical Campus photo; a failing photo is withdrawn (never added).
    Outage-safe: when Commons can't be read, the photo stays."""
    from features.colleges import importer, pictures as pp, story_pictures as sp
    import datetime as dt
    rep = {}
    from features.colleges.pocket import DATA
    pos = {c["id"]: c["pos"] for c in json.loads((DATA / "lists" / "medical_top200.json").read_text())["colleges"]}
    infos = {cid: await _college(db, cid) for cid in ids}
    sharing: dict = {}
    for cid in sorted(ids, key=lambda c: pos.get(c, 999)):
        cat = (infos[cid]["who"].get("commons_category") or "").lower().replace("_", " ")
        if cat:
            sharing.setdefault(cat, []).append(cid)
    for cid in ids:
        info = infos[cid]
        who, live = info["who"], info["live"]
        if not live:
            continue
        own_cat = (who.get("commons_category") or "").lower().replace("_", " ")
        bad = {}
        for r in live:
            t = r["title"] if r["title"].startswith("File:") else None
            if not t:
                continue  # not a Commons file (e.g. an Openverse photo): its page was confirmed at import
            try:
                pg = pp._api(action="query", titles=t, **PARAMS)["query"]["pages"][0]
                m = pg["imageinfo"][0].get("extmetadata", {})
            except Exception:
                continue  # outage-safe
            cats = pp._plain(m.get("Categories", {}).get("value", "")).lower().replace("_", " ")
            text = f"{t} {cats} {pp._plain(m.get('ImageDescription', {}).get('value', ''))}"
            in_own = bool(own_cat) and own_cat in cats and own_category_is_this_campus(who, sharing.get(own_cat, []))
            if abroad(text, m):
                bad[t] = "points outside India"
            elif city_rule(who, t.replace("_", " "), cats, in_own):
                bad[t] = city_rule(who, t.replace("_", " "), cats, in_own)
            elif MED_SKIP.search(t) or t in EXCLUDE:
                bad[t] = "title breaks the medical photo rule"
            elif not (in_own or _named(t, who) or _named(cats, who)):
                bad[t] = "does not name this college (and is not in its own Commons category)"
        rep[cid] = {"checked": len(live), "withdrawn": bad}
        if bad:
            camp = await db[importer.STORIES_COLL].find_one({"college_id": cid, "story": "campus", "live": True}, {"_id": 0})
            keep = [x for x in camp["data"]["tabs"] if not any((x.get("picture") or {}).get("source") == r["source"] and r["title"] in bad for r in live)]
            now = dt.datetime.now(dt.timezone.utc).isoformat()
            if keep:
                asked = [{"source": x["picture"]["source"], "license": x["picture"].get("license"), "credit": x["picture"].get("credit"), "caption": x.get("caption")} for x in keep]
                await sp.process(db, cid, "campus", asked, resolve, now)
                rep[cid]["status"] = await importer.publish(db, cid, "campus", {**camp["data"], "tabs": keep}, "phase52-photo-rule", now, importer.STORIES_COLL, "story")
            else:
                await db[importer.STORIES_COLL].update_many({"college_id": cid, "story": "campus"}, {"$set": {"live": False}})
                await db[sp.STORY_IMAGES].update_many({"college_id": cid, "story": "campus"}, {"$set": {"live": False}})
                rep[cid]["status"] = "withdrawn"
        print(cid, rep[cid], flush=True)
    return rep


async def live_medical(db) -> list:
    from features.colleges.router import build_index
    return [c["id"] for c in await build_index(db, "medical") if c.get("has_content") and c["id"] != "test-medical"]


def main(argv: list) -> int:
    from features.colleges import photos
    if photos.OFF:  # Phase 55 (owner order): college photos are off; this step does not run
        print("photos are off (Phase 55 owner order): nothing to do")
        return 0
    if argv[:1] == ["recheck"]:
        from core.db import get_db
        db = get_db()

        async def rc():
            return await recheck(db, argv[1:] or await live_medical(db))
        out = asyncio.run(rc())
        d = Path(os.environ.get("PHOTO_RULE_OUT", "/app/memory/product/phase53/proof"))  # one file per run (Phase 52 note: never overwrite)
        d.mkdir(parents=True, exist_ok=True)
        (d / f"photo_rule_{dt.datetime.now(dt.timezone.utc):%Y%m%d_%H%M%S}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return 0
    if not argv or argv[0] not in ("plan", "apply"):
        print(__doc__)
        return 2
    from core.db import get_db
    db = get_db()
    async def go():
        return await run(db, argv[1:] or await live_medical(db), argv[0] == "apply")
    rep = asyncio.run(go())
    old = json.loads(REPORT.read_text()) if REPORT.exists() else {}
    REPORT.write_text(json.dumps({**old, **rep}, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
