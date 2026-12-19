"""Owner (17 Dec): images come from the web first. The web-image lane: free queries built from the card itself (title, NCERT section,
keywords, figure caption), searched across the free sources in order — OpenStax (CC BY 4.0, figures indexed with their captions),
Openverse (CC0 / PDM / BY / BY-SA only: Flickr, Wikimedia, museums ...), Wikimedia Commons (wider queries) and NASA (public domain).
Up to 4 ranked candidates go to the cheap vision pick; the winner is re-hosted as WebP with author, licence and source URL.
Sources that are not usable from here (no API, 403, paid / closed keys) are reported by `sources()`; NCERT / CBSE figures are held.

    cd /app/backend && python -m features.witcards.engine.webimg --index            # build the OpenStax figure index ($0)
    cd /app/backend && python -m features.witcards.engine.webimg --repass --cap 3.0 # flow text boxes + AI images -> web images
"""
import argparse
import json
import re
from collections import Counter
from datetime import datetime, timezone
from urllib.parse import quote

from . import figures as F
from .core import CapReached, Run, db

OS_BOOKS = {"physics": ["university-physics-volume-1", "university-physics-volume-2", "university-physics-volume-3"],
            "chemistry": ["chemistry-2e"], "biology": ["biology-2e"],
            "maths": ["calculus-volume-1", "calculus-volume-2", "calculus-volume-3", "precalculus-2e"]}
FREE = re.compile(r"^(cc0|pdm|by|by-sa)$", re.I)
STOP = set("the a an of and or to in on for with by from is are be as at this that these those its it into than then their which when where "
           "how why what using used each per vs via can not only also more most less very between under over about after before".split())
TEXT_FAMILIES = ("flow", "compare", "steps", "table", "textbox")


def words(t: str) -> list[str]:
    return [w for w in re.findall(r"[a-z][a-z0-9\-]{1,}", (t or "").lower()) if w not in STOP and (len(w) > 2 or any(ch.isdigit() for ch in w))]


# ---------- (1) OpenStax: every figure of the syllabus books, with its caption ($0, cached) ----------
OS_REPOS = {"physics": "osbooks-university-physics-bundle", "chemistry": "osbooks-chemistry-bundle", "biology": "osbooks-biology-bundle",
            "maths": ["osbooks-calculus-bundle", "osbooks-college-algebra-bundle"]}
RAW = "https://raw.githubusercontent.com/openstax/{repo}/main/{path}"


def os_index(run, subjects=("physics", "chemistry", "biology", "maths")) -> int:
    """OpenStax's REX pages render figures in the browser (and /apps/archive is robots-disallowed), so the figures are indexed from
    OpenStax's own public CC BY 4.0 source repositories: each book's collection lists its modules; each module's CNXML gives every
    figure's image file, alt text and caption. A caption with a third-party "credit" is skipped (another licence)."""
    from dotenv import load_dotenv
    load_dotenv("/app/backend/.env")
    from features.sync.sources import GitHub
    gh = GitHub()
    col = db()["webimg_os"]
    n0 = col.estimated_document_count()
    for subj in subjects:
        repos = OS_REPOS[subj] if isinstance(OS_REPOS[subj], list) else [OS_REPOS[subj]]
        for repo in repos:
            tree = gh._get(f"/repos/openstax/{repo}/git/trees/main?recursive=1", "listing").json().get("tree", [])
            for cpath in [t["path"] for t in tree if t["path"].startswith("collections/") and t["path"].endswith(".xml")]:
                book = cpath.split("/")[-1].split(".")[0]
                if book not in OS_BOOKS[subj]:
                    continue
                cx = run.fetch(RAW.format(repo=repo, path=cpath)) or ""
                for mid in dict.fromkeys(re.findall(r'document="(m\d+)"', cx)):
                    xml = run.fetch(RAW.format(repo=repo, path=f"modules/{mid}/index.cnxml")) or ""
                    mtitle = F._text((re.search(r"<title>(.*?)</title>", xml, re.S) or [None, ""])[1])[:120]
                    for m in re.finditer(r"<figure[^>]*>(.*?)</figure>", xml, re.S):
                        body = m.group(1)
                        img = re.search(r'<image[^>]*src="\.\./\.\./media/([^"]+)"', body)
                        alt = re.search(r'<media[^>]*alt="([^"]*)"', body)
                        cap = F._text((re.search(r"<caption>(.*?)</caption>", body, re.S) or [None, ""])[1])
                        if not img or re.search(r"\bcredit\b", cap, re.I) or not re.search(r"\.(jpe?g|png|gif|webp)$", img.group(1), re.I):
                            continue
                        url = RAW.format(repo=repo, path="media/" + img.group(1))
                        text = f"{mtitle}. {cap} {alt.group(1) if alt else ''}"
                        col.update_one({"_id": url}, {"$set": {"subject": subj, "book": book, "module": mid, "title": mtitle,
                                                               "page": f"https://openstax.org/books/{book}", "src": f"https://github.com/openstax/{repo}/blob/main/modules/{mid}/index.cnxml",
                                                               "caption": text[:500], "words": sorted(set(words(text)))}}, upsert=True)
    return col.estimated_document_count() - n0


def openstax(subject: str, ws: set, n: int = 4) -> list[dict]:
    col = db()["webimg_os"]
    subj = {"maths": "maths", "chemistry": "chemistry", "biology": "biology"}.get(subject, "physics")
    hits = col.find({"subject": subj, "words": {"$in": sorted(ws)}}, {"caption": 1, "page": 1, "src": 1, "book": 1, "words": 1}).limit(600)
    scored = sorted(((len(ws & set(d["words"])), d) for d in hits), key=lambda x: -x[0])
    return [{"source": "OpenStax", "kind": "free", "title": d["caption"][:160], "page": d["src"], "licence": "CC BY 4.0",
             "author": f"OpenStax, {d['book'].replace('-', ' ').title()}", "small": d["_id"], "big": d["_id"], "score": s}
            for s, d in scored[:n] if s >= 2]


# ---------- (1b) NCERT figures (owner, 17 Dec: allowed with credit, tier 2) from the cached official chapter PDFs ($0) ----------
def ncert_index(run, prefixes=("jee-phy-", "jee-chem-", "jee-math-", "neet-bio-")) -> int:
    import io
    from pypdf import PdfReader
    from ..importer import chapter_index
    from .core import put_blob
    col = db()["webimg_ncert"]
    n0 = col.estimated_document_count()
    for ch, meta in chapter_index().items():
        nc = meta.get("ncert") or {}
        if not ch.startswith(prefixes) or not nc.get("url") or col.find_one({"chapter": ch}):
            continue
        raw = run.fetch(nc["url"], binary=True)
        if not raw:
            continue
        try:
            pages = PdfReader(io.BytesIO(raw)).pages
        except Exception:  # noqa: BLE001
            continue
        num, sec = str(nc.get("chapter") or ""), ""
        for pi, pg in enumerate(pages):
            text = pg.extract_text() or ""
            hs = re.findall(rf"\n({re.escape(num)}\.\d{{1,2}})\s+[A-Z]", "\n" + text) if num else []
            sec = hs[-1] if hs else sec
            caps = re.findall(r"(Fig(?:ure)?\.?\s*\d+\.\d+[^\n]{0,160})", text)
            try:
                imgs = [im for im in pg.images if len(im.data) > 6000]
            except Exception:  # noqa: BLE001
                imgs = []
            for k, im in enumerate(imgs[:6]):
                try:
                    w = F.to_webp(im.data)
                except Exception:  # noqa: BLE001
                    continue
                path = f"witcards/figures/harvest/ncert/{ch}/{pi}-{k}.webp"
                put_blob(path, w, "image/webp")
                cap = caps[min(k, len(caps) - 1)] if caps else ""
                col.update_one({"_id": f"{ch}:{pi}:{k}"}, {"$set": {"chapter": ch, "section": sec, "page_no": pi + 1, "blob": path, "caption": cap[:200],
                                                                     "words": sorted(set(words(cap + " " + text[:600]))), "pdf": nc["url"], "book": nc.get("book")}}, upsert=True)
    return col.estimated_document_count() - n0


def ncert(chapter: str, section: str, ws: set, n: int = 2) -> list[dict]:
    q = {"chapter": chapter, **({"section": section} if section else {})}
    scored = sorted(((len(ws & set(d["words"])), d) for d in db()["webimg_ncert"].find(q)), key=lambda x: -x[0])
    return [{"source": "NCERT", "kind": "owned", "title": d["caption"] or f"NCERT figure, p. {d['page_no']}", "page": f"{d['pdf']}#page={d['page_no']}",
             "image_url": d["pdf"], "licence": "unknown / used with credit", "author": "NCERT", "site": "NCERT", "blob": d["blob"], "small": d["blob"],
             "big": d["blob"], "score": s, "tier": 2} for s, d in scored[:n] if s >= 2]


# ---------- (2) Openverse: the documented API with a registered client (robots.txt governs crawling, not API use) ----------
_ov = {"tok": None, "exp": 0.0, "pause": 0.0, "last": 0.0}


def _ov_token():
    import time
    import httpx
    if _ov["tok"] and time.time() < _ov["exp"] - 60:
        return _ov["tok"]
    cfg = db()["webimg_cfg"].find_one({"_id": "openverse"})
    if not cfg:
        return None
    r = httpx.post("https://api.openverse.org/v1/auth_tokens/token/", data={"grant_type": "client_credentials", "client_id": cfg["client_id"],
                                                                             "client_secret": cfg["client_secret"]}, timeout=30)
    if r.status_code != 200:
        return None
    _ov.update(tok=r.json()["access_token"], exp=time.time() + float(r.json().get("expires_in", 3600)))
    return _ov["tok"]


def openverse(run, q: str, n: int = 6) -> list[dict]:
    import time
    import httpx
    cache = db()["webimg_cache"]
    key = "ov:" + q.lower()
    hit = cache.find_one({"_id": key})
    if hit:
        rows = hit["rows"]
    else:
        if time.time() < _ov["pause"]:
            return []
        tok = _ov_token()
        if not tok:
            return []
        time.sleep(max(0.0, 1.2 - (time.time() - _ov["last"])))  # within the documented rate limits
        _ov["last"] = time.time()
        try:
            r = httpx.get("https://api.openverse.org/v1/images/", params={"q": q, "license": "cc0,pdm,by,by-sa", "page_size": 12, "mature": "false"},
                          headers={"Authorization": f"Bearer {tok}", "User-Agent": "WitCards/1.0 (figures@witcards.app)"}, timeout=30)
        except httpx.HTTPError:
            return []
        if r.status_code == 429:
            _ov["pause"] = time.time() + 90
            return []
        if r.status_code != 200:
            return []
        rows = r.json().get("results") or []
        cache.update_one({"_id": key}, {"$set": {"rows": rows}}, upsert=True)
    out = []
    for r in rows:
        lic = str(r.get("license") or "")
        if not FREE.match(lic):
            continue
        name = {"cc0": "CC0", "pdm": "Public domain"}.get(lic.lower(), f"CC {lic.upper()} {r.get('license_version') or ''}".strip())
        out.append({"source": f"Openverse · {r.get('source') or r.get('provider')}", "kind": "free", "title": (r.get("title") or "")[:120],
                    "page": r.get("foreign_landing_url") or r.get("url"), "licence": name, "author": (r.get("creator") or "unknown")[:80],
                    "small": r.get("thumbnail") or r.get("url"), "big": r.get("url")})
        if len(out) >= n:
            break
    return out


# ---------- (3) Wikipedia article images (English, then Hindi): the lead and body figures, licence from the file page ----------
def _wapi(url: str):
    """Wikipedia's documented API (robots.txt governs crawlers, not the API; Wikimedia's API etiquette: a UA with contact, cached)."""
    import httpx
    cache = db()["webimg_cache"]
    hit = cache.find_one({"_id": url})
    if hit:
        return hit["body"]
    try:
        r = httpx.get(url, headers={"User-Agent": "WitCards/1.0 (figures@witcards.app)"}, timeout=30, follow_redirects=True)
    except httpx.HTTPError:
        return None
    body = r.text if r.status_code == 200 else None
    if body:
        cache.update_one({"_id": url}, {"$set": {"body": body}}, upsert=True)
    return body


def wikipedia(run, q: str, n: int = 4) -> list[dict]:
    out = []
    for lang in ("en", "hi"):
        raw = _wapi(f"https://{lang}.wikipedia.org/w/api.php?action=query&list=search&srsearch={quote(q)}&srlimit=2&format=json")
        for hit in ((json.loads(raw).get("query") or {}).get("search") or [])[:2] if raw else []:
            ml = _wapi(f"https://{lang}.wikipedia.org/api/rest_v1/page/media-list/{quote(hit['title'].replace(' ', '_'))}")
            for it in (json.loads(ml).get("items") or [])[:6] if ml else []:
                if it.get("type") != "image" or not str(it.get("title", "")).startswith(("File:", "चित्र:")):
                    continue
                fname = "File:" + it["title"].split(":", 1)[1]
                thumb = ((it.get("srcset") or [{}])[0]).get("src") or ""
                c = F.commons_one(run, {"key": fname, "title": fname[5:], "thumbnail": {"url": thumb}})
                if c:
                    c["source"] = f"Wikipedia ({lang}) · Commons"
                    c["title"] = f"{hit['title']}: {c.get('title', '')}"[:160]
                    out.append(c)
                if len(out) >= n:
                    return out
        if out:
            break
    return out


# ---------- (4) LibreTexts (Chemistry, Biology, Physics, Maths): the site search API, figures of the top pages, per-page licence ----------
LT = {"chemistry": "chem", "biology": "bio", "physics": "phys", "maths": "math"}


def libretexts(run, subject: str, q: str, n: int = 4) -> list[dict]:
    host = f"https://{LT.get(subject, 'chem')}.libretexts.org"
    raw = run.fetch(f"{host}/@api/deki/site/search?q={quote(q)}&limit=3&format=json") or ""
    out = []
    for page in re.findall(r"<uri\.ui>([^<]+)</uri\.ui>", raw)[:2]:
        h = run.fetch(page) or ""
        lic = (re.search(r'(CC BY(?:-NC)?(?:-SA)?(?:-ND)? ?\d\.\d|CC0|Public Domain)', h) or [None, ""])[1] if h else ""
        free = bool(re.fullmatch(r"CC BY(?:-SA)? ?\d\.\d|CC0|Public Domain", lic))
        author = (re.search(r'<meta name="author" content="([^"]+)"', h) or [None, "LibreTexts"])[1]
        for m in re.finditer(r'<img[^>]+src="([^"]+)"[^>]*?(?:alt="([^"]*)")?[^>]*>', h):
            src, alt = m.group(1), m.group(2) or ""
            if not re.search(r"/@api/deki/files/\d+", src) or re.search(r"(logo|icon|button|badge)", src + alt, re.I):
                continue
            url = src if src.startswith("http") else host + src
            out.append({"source": "LibreTexts", "kind": "free" if free else "owned", "title": (alt or page.rsplit("/", 1)[-1])[:160], "page": page,
                        "licence": lic if free else "unknown / used with credit", "author": author[:80], "site": "LibreTexts",
                        "small": url, "big": url, "image_url": url, "tier": 1 if free else 3})
            if len(out) >= n:
                return out
    return out


# ---------- queries and candidates ----------
def queries(title: str, section: str = "", keys: str = "", caption: str = "", subject: str = "") -> list[str]:
    """Free query building: the card's own title, its NCERT section heading, its keywords and its figure caption."""
    t = words(title)
    out = [" ".join(t[:5]), " ".join(t[:3]), " ".join(words(caption)[:4]), " ".join(words(section)[:4]),
           " ".join((t[:2] + words(keys)[:2])), " ".join(t[:2] + ([subject] if subject in ("physics", "chemistry", "biology") else []))]
    seen, res = set(), []
    for q in out:
        if len(q.split()) >= 2 and q not in seen:
            seen.add(q)
            res.append(q)
    return res[:5]


def candidates(run, subject: str, text: str, qs: list[str], chapter: str = "", section: str = "") -> list[dict]:
    ws = set(words(text))
    pool = openstax(subject, ws, n=6)
    for q in qs[:5]:  # Commons, many queries (Openverse is robots-disallowed for our fetcher)
        if len(pool) >= 14:
            break
        pool += F.commons(run, q, n=4)
    if subject in ("physics", "biology") and len(pool) < 12:
        pool += F.nasa(run, qs[0]) if qs else []
    if qs:
        pool += openverse(run, qs[0])
        pool += wikipedia(run, qs[1] if len(qs) > 1 else qs[0])
        if subject in LT:
            pool += libretexts(run, subject, qs[0])
    if chapter:
        pool += ncert(chapter, section, ws)  # tier 2: owned, with credit
    seen, uniq = set(), []
    blocked = {r["_id"] for r in db()["webimg_block"].find({"active": True, "kind": "image"}, {"_id": 1})}  # iteration 94: a taken-down image is never picked again
    for c in pool:
        if c.get("page") in blocked or c.get("small") in blocked or c.get("url") in blocked:
            continue
        if c.get("small") and c["small"] not in seen and not F.BANNED.search(c.get("page") or ""):
            seen.add(c["small"])
            c["score"] = c.get("score") or len(ws & set(words(c.get("title", ""))))
            c.setdefault("tier", 1)
            uniq.append(c)
    uniq.sort(key=lambda c: (-c["score"], c["tier"]))  # the same match quality: a free image always beats an owned one
    return [c for c in uniq if c["score"] >= 1][:12]


def raw_of(run, c: dict) -> bytes | None:
    from .core import get_blob
    if c.get("blob"):
        return get_blob(c["blob"])
    return run.fetch(c["big"], binary=True) or run.fetch(c.get("fallback") or c["small"], binary=True)


STRONG = ("gemini", "gemini-3.1-pro-preview")  # owner (17 Dec): close calls; cheaper per call than Claude Sonnet 5.5
RUBRIC = ("concept", "labels", "clarity", "clean", "looks")


LITE = None  # the key offers no vision model cheaper than the scorer itself (gemini-2.5-flash-lite: "Invalid model name"), so lever 4 is off


def _prescreen(run, idea: str, cands: list[dict]) -> list[dict]:
    from .core import get_blob
    imgs, keep = [], []
    for c in cands:
        raw = get_blob(c["blob"]) if c.get("blob") else run.fetch(c["small"], binary=True)
        b = F._small_b64(raw) if raw else None
        if b:
            imgs.append(b)
            keep.append(c)
    if len(keep) <= 4:
        return keep
    r = run.ai("vision", "gemini", LITE, F.VISION_SYS,
               f"The revision card: {idea}\n{len(imgs)} candidate images, numbered 0..{len(imgs) - 1}. Pick the 4 that best show exactly this "
               'concept, clearly, without watermark or logo. Reply JSON only: {"best": [n, n, n, n]}', images=imgs, est=0.0015, params={"max_tokens": 200})
    _j = _json(r)
    best = [int(n) for n in ((_j if isinstance(_j, list) else (_j or {}).get("best")) or []) if str(n).isdigit() and int(n) < len(keep)]
    best = list(dict.fromkeys(best))[:4]
    return [keep[n] for n in best] if len(best) >= 2 else keep[:8]


TOPN = [8]  # root (18 Dec): Biology preflight sends only the free-pre-ranked top 5 to vision
TERMS: set = set()  # NCERT terms of the chapter in hand (set by preverify); free pre-rank only


def prerank(idea: str, cands: list[dict], n: int) -> list[dict]:
    """Root (18 Dec): free ranking before vision - overlap of the candidate's title / caption / alt-text / page with the card's idea
    words (x2) and the chapter's NCERT terms; a free image beats an owned one at equal overlap."""
    ws = set(words(idea))
    def ov(c):
        cw = set(words(" ".join(str(c.get(k) or "") for k in ("title", "caption", "alt", "desc", "page"))))
        return 2 * len(ws & cw) + len(TERMS & cw)
    return sorted(cands, key=lambda c: (-ov(c), c.get("tier", 1)))[:n]


def score(run, idea: str, cands: list[dict]) -> list[dict]:
    """Owner (17 Dec): the BEST image, not the first that passes. Up to 8 candidates scored 0-10 on the rubric by the cheap vision model
    in one call: shows exactly this card's concept; labels / notation match NCERT and the card's numbers; clear at phone size; clean
    (no watermark, logo, coaching stamp, clutter); looks good."""
    from .core import get_blob
    if LITE and len(cands) > 4:  # lever 4 (root, 18 Dec): a cheaper vision model trims the thumbnails to 4; the rubric, bars and tiebreak below are unchanged
        cands = _prescreen(run, idea, cands[:12]) or cands
    imgs, keep = [], []
    if TOPN[0] < 8:
        cands = prerank(idea, cands, TOPN[0])
    for c in cands[:TOPN[0]]:
        raw = get_blob(c["blob"]) if c.get("blob") else run.fetch(c["small"], binary=True)
        b = F._small_b64(raw) if raw else None
        if b:
            imgs.append(b)
            keep.append(c)
    if not imgs:
        return []
    prompt = (f"The revision card: {idea}\nThere are {len(imgs)} candidate images, numbered 0..{len(imgs) - 1} in order. {F.BAR}\n"
              "Score EVERY image 0-10 on: concept (shows exactly THIS card's concept - a merely related image scores <= 5), labels (labels and "
              "notation match NCERT and the card's own numbers; 10 if it has no labels that conflict), clarity (clear and legible at phone size), "
              "clean (no watermark, logo, coaching-brand stamp or clutter), looks (looks good). Reply JSON only: "
              '{"scores": [{"n": 0, "concept": 0, "labels": 0, "clarity": 0, "clean": 0, "looks": 0, "why": "<= 12 words"}, ...]}')
    r = run.ai("vision", *F.VISION, F.VISION_SYS, prompt, images=imgs, est=0.004, params={"max_tokens": 1500})
    from .gold import _json
    out = []
    _j = _json(r)
    for x in ((_j if isinstance(_j, list) else (_j or {}).get("scores")) or []):  # a bare list reply is the scores list itself
        if not isinstance(x, dict):
            continue
        try:
            c = keep[int(x["n"])]
        except (KeyError, ValueError, IndexError, TypeError):
            continue
        sc = {k: float(x.get(k) or 0) for k in RUBRIC}
        out.append({**c, "scores": sc, "total": round(sum(sc.values()) / len(RUBRIC), 2), "why": str(x.get("why") or "")[:100]})
    return sorted(out, key=lambda c: (-c["total"], c.get("tier", 1)))


def pick(run, idea: str, cands: list[dict]) -> dict | None:
    """The winner must score >= 8 on concept AND clarity; a close call (top two within 1 point) goes to the stronger model."""
    ok = [c for c in score(run, idea, cands) if c["scores"]["concept"] >= 8 and c["scores"]["clarity"] >= 8 and c["scores"]["clean"] >= 6]
    if not ok:
        return None
    win, ru = ok[0], (ok[1] if len(ok) > 1 else None)
    if ru and win["total"] - ru["total"] <= 1:
        from .core import get_blob
        two = [F._small_b64(get_blob(c["blob"]) if c.get("blob") else run.fetch(c["small"], binary=True)) for c in (win, ru)]
        if all(two):
            r = run.ai("vision", *STRONG, F.VISION_SYS, f"The revision card: {idea}\nTwo candidate images, 0 and 1. Which shows THIS card's exact concept "
                       "better, with NCERT-matching labels, clearer at phone size and cleaner? Reply JSON only {\"pick\": 0 or 1, \"why\": \"<= 15 words\"}",
                       images=two, est=0.02, params={"max_tokens": 400})
            m = re.search(r'"pick"\s*:\s*([01])', r or "")
            why = (re.search(r'"why"\s*:\s*"([^"]*)"', r or "") or [None, ""])[1]
            if m and m.group(1) == "1":
                win, ru = ru, win
            win = {**win, "strong_why": why[:120]}
    win["runner_up"] = {k: ru.get(k) for k in ("source", "page", "total", "why")} if ru else None
    return win


def find(run, subject: str, idea: str, qs: list[str], chapter: str = "", section: str = "") -> dict | None:
    cands = candidates(run, subject, idea, qs, chapter, section)
    return pick(run, idea, cands[:12] if TOPN[0] < 8 else cands[:8]) if cands else None


def _with_scores(fig: dict, c: dict) -> dict:
    return {**fig, "score": c.get("scores"), "score_total": c.get("total"), "why": c.get("strong_why") or c.get("why"), "runner_up": c.get("runner_up")}


def figure_of(c: dict, key: str) -> dict:
    """The card's figure record; owned images store page + image URL, site, fetch date and the 'unknown / used with credit' licence."""
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if c.get("tier", 1) > 1:
        site = c.get("site") or c.get("author") or "source"
        return {"key": key, "kind": "owned", "source": site, "credit": f"Image: {site}, {c['page']}", "licence": "unknown / used with credit",
                "author": site, "source_url": c["page"], "image_url": c.get("image_url") or c.get("big"), "fetched": now, "family": "photo", "lane": "webimg"}
    return {"key": key, "kind": "free", "source": c["source"], "credit": f"{c['author']} · {c['licence']} · {c['source'].split(' · ')[0]}",
            "licence": c["licence"], "author": c["author"], "source_url": c["page"], "image_url": c.get("big"), "fetched": now, "family": "photo", "lane": "webimg"}


_SHAPE = re.compile(r"\d|structur|diagram|cycle|pathway|process|mechanism|step|stage|phase|flow|transport|circulat|layer|chamber|valve|graph|"
                    r"curve|versus|\bvs\b|movement|exchange|conduct|contract|divis|replicat|transcri|translat|cross|inherit|ratio|pyramid|"
                    r"chain|fork|operon|heart|nephron|kidney|lung|alveol|neuron|synap|eye|ear\b|flower|leaf|root|stem|cell|chromosom|dna|rna|"
                    r"membrane|organ|gland|muscle|bone|joint|skelet|vessel|artery|vein|capillar|tube|duct|ovary|testis|embryo|seed|fruit|"
                    r"gene|allele|enzyme|reaction|cascade|fusion|fertili|pollinat|migrat|shape|section|parts?\b|anatomy|location|"
                    r"compare|differen|types? of|classif|life ?cycle|feedback|regulat|signal|impulse|gradient|pressure|volume|rate", re.I)
LAST_SKIPPED: list = []
BIO_WEB_CAP = 0.60  # root (18 Dec): hard cap on web scoring per Biology chapter


def definitional(idea: str) -> bool:
    """Root (18 Dec): a purely definitional idea (no structure, process or data) goes straight to a text box, no web search."""
    return not _SHAPE.search(idea)


def preverify(run, ch: str, ideas: list) -> dict:
    """Pre-flight: the ideas no template draws, each searched with free queries from the idea; {idea: chosen candidate}. Biology:
    definitional ideas skipped (listed in LAST_SKIPPED), free pre-rank to the top 5 for vision, web scoring hard-capped at $0.60."""
    subj = "chemistry" if "-chem-" in ch else "maths" if "-math-" in ch else "biology" if "-bio-" in ch else "physics"
    out = {}
    LAST_SKIPPED.clear()
    bio = subj == "biology"
    if bio:
        TOPN[0] = 5
        try:
            from .text2 import ncert_sections
            TERMS.clear()
            TERMS.update(w for t in (ncert_sections(run, ch) or {}).values() for w in words(str(t)[:20000]) if len(w) > 5)
        except Exception:  # noqa: BLE001 - the pre-rank also works on the idea words alone
            pass
    t0 = run.spent()
    try:
        for idea in ideas[:120 if bio else 60]:  # root (18 Dec): every Biology idea is searched before it settles for a text box
            if bio and definitional(idea):
                LAST_SKIPPED.append(idea)
                continue
            if bio and run.spent() - t0 >= BIO_WEB_CAP - 0.03:
                break
            try:
                c = find(run, subj, idea, queries(idea, subject=subj), ch)
            except CapReached:
                break
            out[idea] = {k: c.get(k) for k in ("source", "page", "licence", "author", "small", "big", "title", "blob", "tier", "site", "image_url", "total")} if c else None
    finally:
        TOPN[0] = 8
        TERMS.clear()
    return out


# ---------- the repass: text boxes and AI images -> web images ----------
def subject_of(ch: str) -> str:
    return "chemistry" if "-chem-" in ch else "maths" if "-math-" in ch else "biology" if "-bio-" in ch else "physics"


def text_share() -> dict:
    W = db()["witcards"]
    out = {}
    for d in W.aggregate([{"$match": {"hidden": {"$ne": True}}}, {"$group": {"_id": {"$arrayElemAt": [{"$split": ["$chapter_id", "-"]}, 1]},
                                                                              "n": {"$sum": 1}, "txt": {"$sum": {"$cond": [{"$in": ["$figure.family", list(TEXT_FAMILIES)]}, 1, 0]}}}}]):
        out[d["_id"]] = {"cards": d["n"], "text": d["txt"], "share": round(d["txt"] / d["n"], 3)}
    return out


SRCV = "v2"  # bump when a new source is added, so failed cards are searched again


def repass(cap: float, subjects=("phy", "chem"), limit: int = 2000) -> dict:
    W = db()["witcards"]
    run = Run("webimg-repass-" + datetime.now(timezone.utc).strftime("%m%d%H%M"), cap=cap, bucket="webimg")  # the cap is per run, not cumulative
    run.tag = "webimg-repass"
    rx = "^jee-(" + "|".join(subjects) + ")-"
    todo = list(W.find({"hidden": {"$ne": True}, "webimg_tried": {"$ne": SRCV}, "chapter_id": {"$regex": rx}, "$or": [{"figure.family": "flow"}, {"figure.kind": "ai"}]},
                       {"_id": 0, "id": 1, "title": 1, "core": 1, "chapter_id": 1, "ncert": 1, "figure": 1, "figure_prev": 1}))[:limit]
    used = {d["figure"]["source_url"] for d in W.find({"figure.source_url": {"$exists": True}}, {"figure.source_url": 1})}
    used_keys = {d["figure"]["key"] for d in W.find({"figure.key": {"$exists": True}}, {"figure.key": 1})}  # one image file, one card (app-wide)
    done, by_src, samples, stopped = 0, Counter(), [], None
    for d in todo:
        subj = subject_of(d["chapter_id"])
        nc = d.get("ncert") or ""
        sec = str(nc.get("section") if isinstance(nc, dict) else nc)
        qs = queries(d["title"], sec, d.get("core", "")[:200], (d.get("figure") or {}).get("caption", ""), subj)
        try:
            c = find(run, subj, f"{d['title']}. {d.get('core', '')[:220]}", qs, d["chapter_id"], re.sub(r"^.*?(\d+\.\d+).*$", r"\1", sec) if re.search(r"\d+\.\d+", sec) else "")
        except CapReached as e:
            stopped = str(e)
            break
        W.update_one({"id": d["id"]}, {"$set": {"webimg_tried": SRCV}})  # a re-run never re-pays for a card these sources already failed
        if not c or c["page"] in used:
            continue
        raw = raw_of(run, c)
        if not raw:
            continue
        try:
            key, size = F.store(d["chapter_id"].split("-", 3)[-1][:12], raw)
        except Exception:  # noqa: BLE001  an image Pillow cannot read is skipped
            continue
        if key in used_keys:  # the same picture reached through another page
            continue
        used_keys.add(key)
        fig = _with_scores(figure_of(c, key), c)
        W.update_one({"id": d["id"]}, {"$set": {"figure": fig, "figure_prev": {**d["figure"], "_prev": d.get("figure_prev")}},
                                       "$push": {"figure_history": {"at": datetime.now(timezone.utc).isoformat(), "event": "web image replaced " + str(d["figure"].get("family") or d["figure"].get("kind"))}}})
        used.add(c["page"])
        done += 1
        by_src[c["source"].split(" · ")[0]] += 1
        if len(samples) < 10:
            samples.append({"id": d["id"], "title": d["title"], "source": c["source"], "page": c["page"], "licence": c["licence"], "key": key,
                            "score": c.get("total"), "why": c.get("strong_why") or c.get("why"), "runner_up": c.get("runner_up")})
    return {"targets": len(todo), "replaced": done, "by_source": dict(by_src), "samples": samples, "stopped": stopped,
            "spent": round(Run.spent_bucket("webimg"), 4)}


def sources() -> dict:
    return {"working": ["OpenStax (CC BY 4.0, figures indexed from OpenStax's public book source repositories)", "Wikimedia Commons API", "NASA Images API",
                        "Wikipedia article images (en, then hi) via the documented MediaWiki/REST API", "LibreTexts (per-page licence; unclear = owned with credit)",
                        "Openverse API (registered client; rate-limited 429 until the client's email is verified)"],
            "not usable": {"CK-12": "robots.txt disallows all crawling", "Khan Academy": "no static image pages reachable without a browser", "BioNinja": "no robots/site answer",
                           "OpenStax web pages": "figures render in the browser; /apps/archive is robots-disallowed (indexed from the source repositories instead)",
                           "Google Custom Search": "403 Permission denied (closed to new keys)", "Pixabay / Pexels / Unsplash": "no free key configured",
                           "NIH / NIGMS": "403 / no answer", "NOAA Photo Library": "403", "USGS": "no image search API (404)",
                           "CDC PHIL": "no API (ASP.NET search pages only)", "Servier Medical Art": "no API; its images are reached through Commons / Openverse",
                           "Bioicons": "no search API", "PhET": "screenshots need a browser", "Pinterest / Reddit / Quora": "discovery only, no API; never a source",
                           "Google Images / Pinterest / Reddit / Quora / coaching sites": "no search access we may use (CSE closed; no public image-search API; robots)"},
            "owned": ["NCERT figures from the cached official chapter PDFs (tier 2, credit 'Image: NCERT, <PDF link>')"]}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", action="store_true")
    ap.add_argument("--repass", action="store_true")
    ap.add_argument("--cap", type=float, default=3.0)
    ap.add_argument("--subjects", default="phy,chem")
    ap.add_argument("--limit", type=int, default=2000)
    a = ap.parse_args()
    ap2 = a
    if a.index:
        print("NCERT", ncert_index(Run("webimg-ncert", cap=0, bucket="webimg")), flush=True)
        print("INDEX", os_index(Run("webimg-index", cap=0, bucket="webimg")), db()["webimg_os"].estimated_document_count(), flush=True)
    if a.repass:
        before = text_share()
        r = repass(a.cap, tuple(a.subjects.split(",")), a.limit)
        print("REPASS", json.dumps({**r, "share_before": before, "share_after": text_share()}), flush=True)
