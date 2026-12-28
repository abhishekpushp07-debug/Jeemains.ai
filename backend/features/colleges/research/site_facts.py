"""Phase 56 (REQ-1219..1221, REQ-1229): facts from a college's OWN official website (+ its Wikipedia article), CLI only.

a) Page finder: the home page, its sitemap and menu links; at most MAX_PAGES official pages per college (facilities,
   hostel, library, sports, health, departments, clubs / fests, placements, incubator), found through the site's own
   links. Web searches used: 0 (allowed: 1). Fetching is research/net.py: robots.txt, 1 request / s per host, cache,
   a refusal (401 / 403 / 429) is never got round. Never Reddit, Quora, aggregators or social media (host check).
b) Extraction + verifier + ledger: a Flash-class model (Emergent Universal Key) reads one page's text and fills ONLY the
   fixed schema SCHEMA, each value an exact quote. The verifier keeps a fact only when its quote is in the page text
   (whitespace / case normalised), its value is inside the quote (so every number of the value is in the quote), the
   value is <= 40 characters and carries no marketing adjective. Every call -> drafts/cost_ledger.jsonl; target $0.05
   per college, hard stop at $0.50. AI text never reaches the app: the app shows values through code templates.

    python -m features.colleges.research.site_facts run <college-id> [<college-id> ...]   (writes data/colleges/eng_v2/<id>.json)
    python -m features.colleges.research.site_facts verify <college-id>                    (re-verifies from the cache, no AI)
"""
import asyncio
import concurrent.futures
import datetime as dt
import html
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import quote as urlquote, urljoin, urlparse

from features.colleges.research import net

DATA = Path(__file__).resolve().parents[3] / "data" / "colleges"
OUT = DATA / "eng_v2"
XCACHE = Path(os.environ.get("SITE_FACTS_CACHE") or OUT / "_extract_cache.json")  # model answers by (model, college, url, page-text hash): a re-run pays $0
LEDGER = DATA / "drafts" / "cost_ledger.jsonl"
MODEL = ("gemini", "gemini-2.5-flash")
PRICE = {"in": 0.30 / 1e6, "out": 2.50 / 1e6}
TARGET_USD, CAP_USD = 0.05, 0.50
MAX_PAGES, MAX_SEARCHES = 10, 1
PAGE_CHARS = 32000  # text sent to the model per page (Phase 56: long facility pages)
CHUNK = 16000  # one call reads at most this much
BANNED_HOSTS = re.compile(r"reddit|quora|shiksha|careers360|collegedunia|collegedekho|getmyuni|facebook|instagram|twitter|x\.com|linkedin|youtube|wikipedia\.org", re.I)

# The pages we look for, by the words their menu link or URL carries (the site's own links only).
TOPICS = {
    "facilities": ["facilities", "facility", "amenities", "infrastructure", "campus-life", "campus life", "student-life", "student life"],
    "hostel": ["hostel", "hostels", "residence", "halls", "hall-management", "accommodation"],
    "library": ["library", "central-library", "librar"],
    "sports": ["sports", "sport", "gymkhana", "physical-education", "games"],
    "health": ["hospital", "health", "medical", "wellness", "dispensary"],
    "departments": ["departments", "department", "academic-units", "schools", "academic units"],
    "clubs": ["clubs", "club", "fest", "festivals", "student-activities", "activities", "societies", "cultural"],
    "placements": ["placement", "placements", "career", "training-and-placement", "tnp", "recruit"],
    "incubator": ["incubat", "innovation", "entrepreneur", "startup", "sine", "makerspace", "tbi"],
    "it": ["computer-centre", "computer centre", "computer center", "computer-center", "network", "wifi", "wi-fi", "it-services", "iitd-cc", "cc"],
    "amenities": ["amenities", "bank", "post-office", "post office", "shopping", "transport", "bus", "guest-house", "guest house"],
}
# which fact keys show that a topic's page did its job (a topic without them gets one more page while the budget lasts)
TOPIC_KEYS = {"hostel": {"hostels_count", "hostel_capacity", "mess_count", "food_outlet"}, "library": {"library_books", "library_ejournals", "library_area", "library_seats", "library_hours"},
              "sports": {"sports_facility"}, "health": {"health_centre", "health_beds", "health_service"}, "departments": {"department"},
              "clubs": {"club", "tech_fest", "cultural_fest"}, "placements": {"highest_package", "average_package", "placement_percent", "recruiter"},
              "incubator": {"incubator", "startups_count", "makerspace"}, "it": {"wifi", "bandwidth", "computer_centre"},
              "amenities": {"bank", "atm", "post_office", "shop", "transport"}, "facilities": {"lab_facility", "wifi", "transport", "bank", "shop", "sports_facility"}}

# The FIXED fact schema (REQ-1220): key -> what it means. Lists: one fact per item (the key repeats).
SCHEMA = {
    "campus_area": "campus area with its unit, e.g. '550 acres'",
    "students_count": "number of students on the rolls",
    "faculty_count": "number of faculty members",
    "departments_count": "number of academic departments / schools / centres",
    "department": "the name of one academic department or school that teaches students (one fact per department); never a centre, lab, facility, cell or building block",
    "hostels_count": "number of hostels / halls of residence",
    "hostel_capacity": "how many students the hostels house",
    "mess_count": "number of messes / dining halls",
    "food_outlet": "one named canteen, cafe, food court or night canteen",
    "library_books": "number of books / volumes in the library",
    "library_ejournals": "number of e-journals / e-resources / databases",
    "library_area": "library floor area with unit",
    "library_seats": "library reading seats",
    "library_hours": "library opening hours, e.g. '24x7' or '8 AM to midnight'",
    "lab_facility": "one named central lab / central facility / centre (not a department), e.g. 'Central Research Facility', 'CECASE'",
    "sports_facility": "one sports facility, e.g. 'swimming pool', 'gymnasium', 'cricket ground'; never yoga, meditation or wellness (those are health_service)",
    "health_centre": "the name of the campus hospital / health centre",
    "health_beds": "beds in the campus hospital / health centre",
    "health_service": "one health or wellness service, e.g. 'ambulance', 'pharmacy', 'counselling', 'yoga'",
    "wifi": "campus Wi-Fi / network coverage phrase, e.g. 'Wi-Fi enabled campus'",
    "bandwidth": "internet bandwidth with unit, e.g. '10 Gbps'",
    "computer_centre": "the name of the computer centre / IT service",
    "transport": "one campus transport service, e.g. 'campus buses', 'e-rickshaw', 'shuttle'",
    "bank": "one bank branch on campus (bank name)",
    "atm": "an ATM on campus (name or phrase)",
    "post_office": "a post office on campus",
    "shop": "one shop / market / store on campus, e.g. 'shopping complex', 'stationery shop'",
    "incubator": "the name of the incubator / innovation centre",
    "startups_count": "number of startups incubated",
    "makerspace": "the name of a makerspace / tinkering lab / fab lab",
    "club": "the name of one student club / society",
    "tech_fest": "the name of the technical festival",
    "cultural_fest": "the name of the cultural festival",
    "research_centre": "the name of one research centre / centre of excellence",
    "highest_package": "the highest placement package the college states, with unit",
    "average_package": "the average placement package the college states, with unit",
    "placement_percent": "the placement percentage the college states",
    "recruiter": "one named recruiting company",
}
NUMERIC = {"campus_area", "students_count", "faculty_count", "departments_count", "hostels_count", "hostel_capacity", "mess_count",
           "library_books", "library_ejournals", "library_area", "library_seats", "health_beds", "bandwidth", "startups_count",
           "highest_package", "average_package", "placement_percent"}
CLAIMS = {"highest_package", "average_package", "placement_percent", "recruiter"}  # REQ-1223: "As stated by the college"
ADJECTIVES = re.compile(r"state[- ]of[- ]the[- ]art|world[- ]class|\bbest\b|finest|excellent|premier|renowned|top[- ]notch|well[- ]equipped|spacious|"
                        r"beautiful|lush|vibrant|prestigious|ultra[- ]modern|sophisticated|\bunique\b|largest|biggest|outstanding|superb|exceptional|"
                        r"cutting[- ]edge|\bleading\b|\bmodern\b|\bgreat\b|amazing|\bfinest\b|\bideal\b|\bperfect\b|\bluxur", re.I)
PROMPT = ("You extract facts from ONE web page of a college's official website for a fact sheet. Return JSON only: "
          '{"facts": [{"key": <one key from the schema>, "value": <the shortest exact words from the page that state the fact, at most 40 characters>, '
          '"quote": <one exact sentence or phrase copied character for character from the page that contains the value, at most 200 characters>}]}. '
          "Rules: copy, never rephrase; the value must appear inside the quote exactly; no adjectives or praise in the value; skip anything not "
          "clearly stated on this page; facts about this college only (not about other institutes); give EVERY schema fact the page states (facilities above all: hostels, mess, library, labs, sports, health, Wi-Fi, transport, bank / ATM / shops, incubator), at most 60 facts. Schema (key: meaning):\n")


def _norm(s: str) -> str:
    s = html.unescape(s or "").replace("\u2013", "-").replace("\u2014", "-").replace("\u2019", "'").replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s).strip().lower()


def text_of(data: bytes) -> str:
    t = data.decode("utf-8", "replace")
    t = re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1>", " ", t)
    t = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h\d|tr|td|th|section|article)>", ". ", t)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()


def root(host: str) -> str:
    """iitb.ac.in for www.iitb.ac.in / gymkhana.iitb.ac.in; vit.ac.in; nitt.edu; bits-pilani.ac.in."""
    parts = host.lower().split(".")
    n = 3 if len(parts) >= 3 and parts[-2] in ("ac", "edu", "org", "co", "gov", "res", "nic") and len(parts[-1]) == 2 else 2
    return ".".join(parts[-n:])


def own(url: str, site: str) -> bool:
    h = urlparse(url).netloc.lower().split(":")[0]
    return url.startswith(("http://", "https://")) and not BANNED_HOSTS.search(h) and (h == root(urlparse(site).netloc) or h.endswith("." + root(urlparse(site).netloc)))


def links_of(data: bytes, base: str) -> list:
    t = data.decode("utf-8", "replace")
    out = []
    for m in re.finditer(r'(?is)<a\b[^>]*href\s*=\s*["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', t):
        href, label = m.group(1).strip(), re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(2)))).strip()
        if href.lower().startswith(("mailto:", "tel:", "javascript:")):
            continue
        u = urljoin(base, href)
        if not re.search(r"\.(jpg|jpeg|png|gif|zip|docx?|xlsx?|pptx?|mp4)$", urlparse(u).path, re.I):
            out.append((u.split("#")[0], label[:80]))
    return out


def _has(w: str, s: str) -> bool:
    return bool(re.search(rf"(?<![a-z]){re.escape(w)}", s))  # at a word start: "sport" is not in "transportation"


def _score(url: str, label: str, words: list) -> int:
    path, lab = urlparse(url).path.lower(), label.lower()
    s = sum(3 for w in words if _has(w, lab)) + sum(2 for w in words if _has(w, path)) + sum(1 for w in words if _has(w, urlparse(url).netloc.lower()))
    return s - (2 if path.endswith(".pdf") else 0) - path.count("/") // 3 if s else 0


def _cands(data: bytes, base: str, site: str, skip: str | None) -> list:
    return [(u, l) for u, l in links_of(data, base) if own(u, site) and not (skip and re.search(skip, u, re.I))]  # BITS: other campuses left out


def sitemap(site: str, log: list) -> list:
    sm = urljoin(site, "/sitemap.xml")
    try:
        data, _ = net.fetch(sm)
        log.append({"url": sm, "topic": "sitemap"})
        return [(u, "") for u in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", data.decode("utf-8", "replace"))[:3000]]
    except net.Unreachable as x:
        log.append({"url": sm, "topic": "sitemap", "problem": str(x)})
        return []


def best(cands: list, words: list, seen: set) -> str | None:
    top = sorted(((_score(u, l, words), -len(u), u) for u, l in cands if u.rstrip("/") not in seen), reverse=True)
    return top[0][2] if top and top[0][0] > 0 else None


def find_pages(site: str, log: list, skip: str | None = None) -> list:
    """The first pick per topic from the home page's links + the sitemap (a dry look, used by the checks)."""
    data, _ = net.fetch(site)
    cands, seen, out = _cands(data, site, site, skip) + [(u, l) for u, l in sitemap(site, log) if own(u, site)], {site.rstrip("/")}, [("home", site)]
    for topic, words in TOPICS.items():
        if (u := best(cands, words, seen)) and len(out) < MAX_PAGES - 1:
            out.append((topic, u))
            seen.add(u.rstrip("/"))
    return out


def _run(coro):
    with concurrent.futures.ThreadPoolExecutor(1) as ex:
        return ex.submit(asyncio.run, coro).result(timeout=180)


async def _ask(text: str):
    from features.llm import provider as llm
    system = "You copy facts from web pages into a fixed JSON schema. Reply with JSON only."

    async def emergent():  # the exact Emergent LlmChat call (owner task: the automatic fallback)
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        chat = LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id=f"site-facts-{dt.datetime.now().timestamp()}",
                       system_message="You copy facts from web pages into a fixed JSON schema. Reply with JSON only.").with_model(*MODEL)
        r = await chat.send_message_with_tools(UserMessage(text=text))
        return r.content or "", r.usage
    out, usage = await llm.complete(MODEL[1], system, [llm.user_message(text)], fallback=emergent, with_usage=True)
    return out or "", usage


def parse(text: str) -> list:
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", (text or "").strip())
    try:
        d = json.loads(t)
    except ValueError:
        m = re.search(r"\{.*\}", t, re.S)
        try:
            d = json.loads(m.group(0)) if m else {}
        except ValueError:
            return []
    return [f for f in (d.get("facts") or []) if isinstance(f, dict) and isinstance(f.get("key"), str) and isinstance(f.get("value"), str) and isinstance(f.get("quote"), str)]


def verify(f: dict, page_text: str) -> str | None:
    """REQ-1221: None = keep; else the reason the fact is dropped."""
    k, v, q = f["key"], f["value"].strip(), f["quote"].strip()
    if k not in SCHEMA:
        return "key not in schema"
    if not v or len(v) > 40:
        return "value empty or > 40 characters"
    if _norm(q) not in _norm(page_text):
        return "quote not in page text"
    if _norm(v) not in _norm(q):
        return "value not inside its quote"
    if not set(re.findall(r"\d+", v)) <= set(re.findall(r"\d+", q)):
        return "a number of the value is not in the quote"
    if ADJECTIVES.search(v):
        return "adjective in value"
    if k in NUMERIC and not re.search(r"\d|lakh|crore|hundred|thousand", v, re.I):
        return "no number in a numeric fact"
    return None


def _ledger(cid, url, tin, tout, usd, status):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with open(LEDGER, "a") as fh:
        fh.write(json.dumps({"kind": "extract", "phase": 56, "college": cid, "page": url[:160], "model": MODEL[1], "ai_calls": 0 if status.startswith("error") else 1,
                             "tokens_in": tin, "tokens_out": tout, "usd": round(usd, 6), "status": status, "cap_usd": CAP_USD}) + "\n")


def extract(cid: str, url: str, text: str, spent: list, about: str = "", chars: int = PAGE_CHARS) -> tuple:
    """A long page is read in CHUNK-character parts (one call each, up to `chars` in all); every part's facts are verified
    against the WHOLE page text."""
    kept, dropped = [], []
    for i in range(0, min(len(text), chars), CHUNK):
        k, d = _extract1(cid, url, text, text[i:i + CHUNK], spent, about)
        kept += k
        dropped += d
    return kept, dropped


def _extract1(cid: str, url: str, text: str, body: str, spent: list, about: str) -> tuple:
    """One model call for one page -> (kept facts, dropped facts). Hard stop at CAP_USD."""
    if spent[0] >= CAP_USD:
        return [], [{"url": url, "reason": "cap reached, page not read"}]
    import hashlib
    ck = hashlib.sha1((MODEL[1] + about + url + body).encode()).hexdigest()
    cache = json.loads(XCACHE.read_text()) if XCACHE.exists() else {}
    if ck in cache:
        got = cache[ck]
        return _sort(got["facts"] if isinstance(got, dict) else got, url, text)
    ask = PROMPT + "\n".join(f"{k}: {v}" for k, v in SCHEMA.items()) + f"\n\nThe college: {about}\nPage URL: {url}\nPage text:\n{body}"
    try:
        out, usage = _run(_ask(ask))
    except Exception as x:  # noqa: BLE001 - an outage: this page gives no facts
        _ledger(cid, url, 0, 0, 0.0, f"error: {type(x).__name__}")
        return [], [{"url": url, "reason": f"model error {type(x).__name__}"}]
    tin, tout = getattr(usage, "input_tokens", 0) or 0, getattr(usage, "output_tokens", 0) or 0
    usd = tin * PRICE["in"] + tout * PRICE["out"] if (tin or tout) else (len(ask) / 3.5) * PRICE["in"] + (len(out) / 3.5) * PRICE["out"] * 4
    spent[0] += usd
    spent[1] += 1
    facts = parse(out)
    _ledger(cid, url, tin, tout, usd, "ok" if facts else "no facts")
    cache = json.loads(XCACHE.read_text()) if XCACHE.exists() else {}
    cache[ck] = {"url": url, "facts": facts, "usd": round(usd, 6)}
    XCACHE.write_text(json.dumps(cache, ensure_ascii=False))
    return _sort(facts, url, text)


CENTRE = re.compile(r"\bcent(re|er)s?\b|\blab(s|oratory|oratories)?\b|\bfacilit|\bcell\b|\bincubat|\bfoundation\b", re.I)
WELLNESS = re.compile(r"yoga|meditat|wellness|zumba|aerobic|counsel|mindful", re.I)


def refile(f: dict) -> dict | None:
    """Schema rules (iteration_77), code only: a centre / lab / facility never lands in Departments (it goes to Labs &
    centres); a bare acronym is no department name (an academic block list stays out); wellness never lands in Sports
    (it goes to Health). None = not kept."""
    k, v, q = f.get("key"), f.get("value", ""), f.get("quote", "")
    if k == "department":
        if re.search(r"\bblocks?\b", q, re.I) and not re.search(r"department|school", q, re.I):
            return None
        if CENTRE.search(v) or not re.search(r"[a-z]", v):
            return {**f, "key": "lab_facility"} if CENTRE.search(v) or re.fullmatch(r"[A-Z][A-Z&-]{3,}", v.strip(" .")) else None
    if k == "sports_facility" and WELLNESS.search(v):
        return {**f, "key": "health_service"}
    return f


def _sort(facts: list, url: str, text: str) -> tuple:
    facts = [g for g in (refile(f) for f in facts) if g]
    kept, dropped = [], []
    for f in facts:
        why = verify(f, text)
        rec = {"key": f["key"], "value": f["value"].strip(), "quote": f["quote"].strip(), "url": url}
        (dropped if why else kept).append({**rec, "reason": why} if why else rec)
    return kept, dropped


def wikipedia(title: str | None, log: list) -> tuple:
    """(article url, plain text) of the college's English Wikipedia article (CC BY-SA), read from /wiki/ (robots.txt allows it)."""
    if not title:
        return None, ""
    url = f"https://en.wikipedia.org/wiki/{title}"
    try:
        return url, wiki_text(net.fetch(url)[0])
    except net.Unreachable as x:
        log.append({"url": url, "problem": f"wikipedia: {x}"})
        return None, ""


def wiki_text(data: bytes) -> str:
    t = data.decode("utf-8", "replace")
    a, b = t.find('id="mw-content-text"'), t.find('id="catlinks"')
    t = t[a:b] if a > 0 and b > a else t
    t = re.sub(r'(?is)<sup[^>]*class="[^"]*reference[^"]*"[^>]*>.*?</sup>', "", t)  # [12] markers
    return text_of(t.encode())


def _dedupe(facts: list) -> list:
    seen, out = set(), []
    for f in facts:
        k = (f["key"], _norm(f["value"]))
        if k not in seen:
            seen.add(k)
            out.append(f)
    return out


def _page(cid, topic, url, spent, about, pages, kept, dropped, log) -> bytes | None:
    try:
        data, meta = net.fetch(url)
    except net.Unreachable as x:
        log.append({"url": url, "topic": topic, "problem": str(x)})
        return None
    if data.startswith(b"%PDF"):
        log.append({"url": url, "topic": topic, "problem": "a PDF, skipped"})
        return data
    text = text_of(data)
    _TEXTS[url] = (topic, text)
    pages.append({"topic": topic, "url": url, "chars": len(text), "fetched_on": meta.get("fetched_on")})
    if len(text) > 200:
        k, d = extract(cid, url, text, spent, about)
        kept += [{**f, "from": "official", "topic": topic} for f in k]
        dropped += d
    return data


def run(cid: str, site: str, title: str | None, about: str, skip: str | None = None) -> dict:
    """REQ-1219: home page + sitemap, then one page per topic from the site's own links (links found on every page read
    join the pool); a topic whose page gave none of its facts gets one more page while the 10-page budget lasts."""
    log, spent, kept, dropped, pages = [], [0.0, 0], [], [], []
    requests_used = 0
    home = _page(cid, "home", site, spent, about, pages, kept, dropped, log)
    requests_used += 1
    cands = [] if home is None else _cands(home, site, site, skip) + [(u, l) for u, l in sitemap(site, log) if own(u, site) and not (skip and re.search(skip, u, re.I))]
    requests_used += 1
    seen = {site.rstrip("/")}
    todo = [] if home is None else list(TOPICS)  # REQ-1233: a refused site is recorded; Wikipedia is still read + [t for t in TOPICS if t in TOPIC_KEYS]  # a second pass for the topics still empty
    done = set()
    for topic in todo:
        if requests_used >= MAX_PAGES:
            break
        if topic in done and (TOPIC_KEYS.get(topic, set()) & {f["key"] for f in kept}):
            continue
        u = best(cands, TOPICS[topic], seen)
        if not u:
            continue
        seen.add(u.rstrip("/"))
        done.add(topic)
        data = _page(cid, topic, u, spent, about, pages, kept, dropped, log)
        requests_used += 1
        if data and not data.startswith(b"%PDF"):
            cands += _cands(data, u, site, skip)
    wurl, wtext = wikipedia(title, log)
    if wtext:
        _TEXTS[wurl] = ("wikipedia", wtext)
        pages.append({"topic": "wikipedia", "url": wurl, "chars": len(wtext), "license": "CC BY-SA 4.0"})
        k, d = extract(cid, wurl, wtext, spent, about, chars=60000)
        kept += [{**f, "from": "wikipedia", "topic": "wikipedia"} for f in k if f["key"] not in CLAIMS]
        dropped += d
    kept += _union(about)
    return _save(cid, site, title, pages, log, kept, dropped, spent, requests_used)


_TEXTS: dict = {}  # url -> (topic, page text) of the pages read this run


def _union(about: str) -> list:
    """Every earlier model answer for the SAME page text (the extraction cache, any part size this phase used), verified
    again against today's page text: a re-run only adds verified facts, it never depends on one answer's luck."""
    import hashlib
    cache = json.loads(XCACHE.read_text()) if XCACHE.exists() else {}
    out = []
    for url, (topic, text) in _TEXTS.items():
        parts = {text[:14000], text[:32000], text[:30000], text[:60000]} | {text[i:i + CHUNK] for i in range(0, min(len(text), 60000), CHUNK)}
        for body in parts:
            got = cache.get(hashlib.sha1((MODEL[1] + about + url + body).encode()).hexdigest())
            got = got["facts"] if isinstance(got, dict) else got
            if got:
                k, _ = _sort(got, url, text)
                out += [{**f, "from": "wikipedia" if topic == "wikipedia" else "official", "topic": topic} for f in k if not (topic == "wikipedia" and f["key"] in CLAIMS)]
    return out


def _save(cid, site, title, pages, log, kept, dropped, spent, requests_used=1) -> dict:
    kept = [{**f, "claim": f["key"] in CLAIMS} for f in _dedupe(kept)]
    rec = {"college": cid, "site": site, "wikipedia": title, "built_on": net.today(), "model": MODEL[1], "searches": 0, "official_requests": requests_used,
           "official_pages": len([p for p in pages if p["topic"] != "wikipedia"]), "pages": pages, "problems": log,
           "facts": kept, "dropped": dropped, "cost": {"calls": spent[1], "usd": round(spent[0], 5), "target": TARGET_USD, "cap": CAP_USD}}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{cid}.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False))
    return rec


def reverify(cid: str) -> dict:
    """The verifier again, from the cached pages only (no AI, no network): every kept fact must still pass."""
    rec = json.loads((OUT / f"{cid}.json").read_text())
    texts = {}
    for p in rec["pages"]:
        b, _ = net.fetch(p["url"])
        texts[p["url"]] = wiki_text(b) if p["topic"] == "wikipedia" else text_of(b)
    bad = [(f["key"], f["value"], why) for f in rec["facts"] if (why := verify(f, texts.get(f["url"], "")))]
    return {"college": cid, "facts": len(rec["facts"]), "failing": bad}


def reattribute(cid: str) -> dict:
    """Phase 58 (iteration_79 trust rule): every fact keeps the EXACT page its quote came from. Each kept fact is checked
    against ITS page's cached text only; a fact whose quote is on another fetched page of the same college moves there,
    any other fact is dropped. No network, no AI."""
    rec = json.loads((OUT / f"{cid}.json").read_text())
    texts = {}
    for p in rec["pages"]:
        try:
            b, _ = net.fetch(p["url"])
        except net.Unreachable:
            continue
        texts[p["url"]] = (p["topic"], wiki_text(b) if p["topic"] == "wikipedia" else text_of(b))
    kept, moved, dropped = [], 0, 0
    for f in rec["facts"]:
        if f["url"] in texts and verify(f, texts[f["url"]][1]) is None:
            kept.append(f)
            continue
        alt = next((u for u, (t, x) in texts.items() if verify(f, x) is None and (t == "wikipedia") == (f["from"] == "wikipedia")), None)
        if alt:
            kept.append({**f, "url": alt, "topic": texts[alt][0], "moved_from": f["url"]})
            moved += 1
        else:
            dropped += 1
            rec["dropped"].append({**f, "reason": "quote not on its page or any other fetched page (Phase 58 re-check)"})
    rec["facts"] = kept
    (OUT / f"{cid}.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False))
    return {"college": cid, "facts": len(kept), "reattributed": moved, "dropped": dropped}


PILOTS = {  # Phase 56 pilot: id -> (official site, Wikipedia article, who the facts are about, URLs left out)
    "iit-bombay": ("https://www.iitb.ac.in/", "Indian_Institute_of_Technology_Bombay", "IIT Bombay (Indian Institute of Technology Bombay), Powai, Mumbai", None),
    "iit-delhi": ("https://home.iitd.ac.in/", "Indian_Institute_of_Technology_Delhi", "IIT Delhi (Indian Institute of Technology Delhi), Hauz Khas, New Delhi; not its Abu Dhabi campus", r"abudhabi|abu-dhabi"),
    "nit-trichy": ("https://www.nitt.edu/", "National_Institute_of_Technology,_Tiruchirappalli", "NIT Tiruchirappalli (National Institute of Technology Tiruchirappalli)", None),
    "bits-pilani": ("https://www.bits-pilani.ac.in/", "Birla_Institute_of_Technology_and_Science,_Pilani", "BITS Pilani, the Pilani campus only; skip facts about the Goa, Hyderabad, Dubai or Mumbai campuses or BITS as a whole", r"/(goa|hyderabad|dubai|mumbai)(/|-|$)|goa\.|hyderabad\.|dubai\."),
    "vellore-institute-of-technology-vellore": ("https://vit.ac.in/", "Vellore_Institute_of_Technology", "VIT Vellore (Vellore Institute of Technology), the Vellore campus only; skip facts about its Chennai, AP (Amaravati) or Bhopal campuses", r"chennai|vitap|bhopal"),
}


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[3] / ".env")
    cmd, ids = sys.argv[1], sys.argv[2:]
    for cid in ids:
        if cmd == "reattribute":
            print(json.dumps(reattribute(cid)))
            continue
        if cmd == "verify":
            print(json.dumps(reverify(cid)))
            continue
        if cid in PILOTS:
            site, title, about, skip = PILOTS[cid]
        else:  # Phase 57 rollout: eng_v2_batch.py prep wrote who / where
            b = next(json.loads(x.read_text())[cid] for x in sorted(OUT.glob("_batch5*.json")) if cid in json.loads(x.read_text()))
            site, title, about, skip = b["site"], b["title"], b["about"], None
        r = run(cid, site, title, about, skip)
        print(json.dumps({"college": cid, "official_pages": r["official_pages"], "facts": len(r["facts"]), "dropped": len(r["dropped"]), "cost": r["cost"],
                          "problems": len(r["problems"])}))
