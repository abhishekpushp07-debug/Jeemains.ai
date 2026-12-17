"""Phase 60: figures. Per figure idea the engine tries, in order: (1) the chapter's harvest cache, (2) Wikimedia Commons,
(3) OpenStax (CC BY 4.0), (4) NROER, (5) NASA (public domain), (6) Google as a finder only, (7) AI (Nano Banana, no text).
Only Public domain, CC0, CC BY, CC BY-SA pass (REQ-1255). A cheap vision model only picks / rejects (REQ-1257); it never
writes card text. Chosen figures become WebP <= 80 KB, <= 1080 px, in object storage (REQ-1265)."""
import base64
import hashlib
import html
import io
import json
import re
from urllib.parse import quote

from .core import FIG_PREFIX, put_blob

VISION = ("gemini", "gemini-2.5-flash")
OS_PAGES = ["5-1-forces", "5-2-newtons-first-law", "5-3-newtons-second-law", "5-4-mass-and-weight", "5-5-newtons-third-law",
            "5-6-common-forces", "5-7-drawing-free-body-diagrams", "6-1-solving-problems-with-newtons-laws", "6-2-friction",
            "6-3-centripetal-force", "9-1-linear-momentum", "9-3-conservation-of-linear-momentum"]
OS_BOOK = "https://openstax.org/books/university-physics-volume-1/pages/"
BANNED = re.compile(r"pinterest|reddit|quora|ncert\.nic\.in", re.I)
ALLOWED = re.compile(r"^(public domain|pd\b|pd-|cc0|cc[ -]?by(-sa)?(\s*\d(\.\d)?)?(\s|$))", re.I)


def allowed_licence(s: str) -> bool:
    s = (s or "").strip()
    return bool(ALLOWED.match(s)) and not re.search(r"\bnc\b|\bnd\b|non-?commercial|no ?deriv", s, re.I)


def _text(h: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h or ""))).strip()


# ---------- (2) Wikimedia Commons: api.wikimedia.org search (robots allows it; commons /w/api.php is disallowed) ----------
def commons(run, query: str, n: int = 6) -> list[dict]:
    raw = run.fetch(f"https://api.wikimedia.org/core/v1/commons/search/page?q={quote(query)}&limit=12")
    if not raw:
        return []
    out = []
    for p in json.loads(raw).get("pages", []):
        c = commons_one(run, p)
        if c:
            out.append(c)
        if len(out) >= n:
            break
    return out


TOPICS = [(r"inclin|slope|ramp", "inclined plane"), (r"pulley|atwood", "Atwood machine"), (r"rocket|thrust", "rocket propulsion"),
          (r"collision|collide", "elastic collision"), (r"circular|banked|centripetal|curve|turn", "centripetal force"),
          (r"friction", "friction force"), (r"spring", "spring force"), (r"tension|rope|string|cable", "tension force"),
          (r"normal force|book on|on a table", "normal force"), (r"free.?body|fbd", "free body diagram"), (r"recoil|gun", "recoil"),
          (r"momentum|impulse", "momentum"), (r"equilibrium|balanced|lami|triangle", "static equilibrium"), (r"inertia|newton.?s first", "inertia"),
          (r"third law|action|reaction|pair", "Newton's third law"), (r"lift|elevator", "elevator physics"), (r"galileo", "Galileo inclined plane"),
          (r"weight|gravity|mg", "weight force"), (r"vector|resultant|component", "force vectors")]


def commons_multi(run, query: str, idea: str) -> list[dict]:
    """Commons full-text search is strict: the full query first, then shorter ones, then the physics topic (all cached)."""
    w = query.split()
    topic = next((t for rx, t in TOPICS if re.search(rx, (idea + " " + query).lower())), None)
    tries = [query, " ".join(w[:3]), *([topic, topic + " diagram"] if topic else []), " ".join(w[:2]) + " physics"]
    seen = set()
    for q in tries:
        if q in seen or len(q.split()) < 2:
            continue
        seen.add(q)
        c = commons(run, q)
        if c:
            return c
    return []


def commons_one(run, p: dict) -> dict | None:
    """One search hit -> a candidate with its licence (from the robots-allowed file page), or None."""
    t = p.get("key", "")
    thumb = (p.get("thumbnail") or {}).get("url") or ""
    if not t.startswith("File:") or not thumb or not re.search(r"\.(png|jpe?g|svg|gif|webp)$", t, re.I):
        return None
    page = f"https://commons.wikimedia.org/wiki/{quote(t, safe=':')}"
    h = run.fetch(page)
    if not h:
        return None
    lic = [_text(x) for x in re.findall(r'class="licensetpl(?:_|&#95;)short"[^>]*>(.*?)</span>', h, re.S)]
    ok = next((x for x in lic if allowed_licence(x)), None)
    if not ok:
        run.rejected.append({"source": "commons", "url": page, "why": f"licence {lic[:2] or 'unknown'}"})
        return None
    aut = re.search(r'id="fileinfotpl(?:_|&#95;)aut"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
    author = _text(aut.group(1))[:80] if aut else "Wikimedia Commons contributor"
    base = re.sub(r"\?.*$", "", "https:" + thumb if thumb.startswith("//") else thumb).replace("thumb.wikimedia.org", "upload.wikimedia.org")
    # Wikimedia serves fixed thumbnail steps (250, 330, 500, 960, ...); the original for raster files, a 960 px PNG for SVG
    orig = re.sub(r"/thumb/(.+)/[^/]+$", r"/\1", base)
    big = re.sub(r"/\d+px-", "/960px-", base) if t.lower().endswith(".svg") else orig
    return {"source": "Wikimedia Commons", "kind": "free", "title": t[5:], "page": page, "licence": ok, "author": author,
                "small": re.sub(r"/\d+px-", "/330px-", base), "big": big, "fallback": re.sub(r"/\d+px-", "/500px-", base)}


# ---------- (3) OpenStax: the chapter's book pages (server-rendered); only OpenStax's own figures (no third-party credit) ----------
def openstax_pool(run) -> list[dict]:
    pool = []
    for slug in OS_PAGES:
        h = run.fetch(OS_BOOK + slug)
        if not h:
            continue
        for m in re.finditer(r'<figure[^>]*?(?:id="([^"]+)")?[^>]*>(.*?)</figure>', h, re.S):
            fid, body = m.group(1), m.group(2)
            src = re.search(r'<img[^>]*src="([^"]+)"', body)
            cap = _text(body)
            if not src or re.search(r"credit", cap, re.I):  # a third-party credit means another licence: skip
                continue
            url = src.group(1) if src.group(1).startswith("http") else "https://openstax.org" + src.group(1)
            pool.append({"source": "OpenStax", "kind": "free", "title": cap[:120], "page": OS_BOOK + slug + (f"#{fid}" if fid else ""),
                         "licence": "CC BY 4.0", "author": "OpenStax, University Physics Volume 1", "small": url, "big": url, "caption": cap})
    return pool


def openstax(pool: list[dict], idea: str, query: str, n: int = 4) -> list[dict]:
    words = {w for w in re.findall(r"[a-z]{4,}", (idea + " " + query).lower())}
    scored = sorted(((len(words & set(re.findall(r"[a-z]{4,}", c["caption"].lower()))), i) for i, c in enumerate(pool)), reverse=True)
    return [pool[i] for s, i in scored[:n] if s >= 2]


# ---------- (4) NROER, (5) NASA, (6) Google finder ----------
def nroer(run, query: str) -> list[dict]:
    run.fetch(f"https://nroer.gov.in/home/e-library/?q={quote(query)}")  # recorded as refused when the site does not answer
    return []  # NROER has no search API we may use; nothing is scraped beyond what robots.txt allows


def nasa(run, query: str, n: int = 3) -> list[dict]:
    raw = run.fetch(f"https://images-api.nasa.gov/search?q={quote(query)}&media_type=image")
    if not raw:
        return []
    out = []
    for it in json.loads(raw).get("collection", {}).get("items", [])[:n]:
        d = (it.get("data") or [{}])[0]
        href = next((ln["href"] for ln in it.get("links", []) if ln.get("rel") == "preview"), None)
        if href and d.get("nasa_id"):
            out.append({"source": "NASA", "kind": "free", "title": d.get("title", "")[:120], "page": f"https://images.nasa.gov/details/{quote(d['nasa_id'])}",
                        "licence": "Public domain (NASA)", "author": d.get("center") or "NASA", "small": href, "big": href})
    return out


def google(run, query: str) -> list[dict]:
    run.refuse("www.googleapis.com", "finder skipped: no Google Custom Search key configured (finder only, never a source)")
    return []


# ---------- the vision pick ----------
def _small_b64(raw: bytes) -> str | None:
    from PIL import Image
    try:
        im = Image.open(io.BytesIO(raw))
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[3])
        bg.thumbnail((384, 384))
        out = io.BytesIO()
        bg.save(out, "JPEG", quality=80)
        return base64.b64encode(out.getvalue()).decode()
    except Exception:
        return None


# Phase 60 fix (iteration_82): the tightened bar, used for every pick and for the audit
BAR = ("Rules: REJECT hand-drawn or grid/graph-paper sketches; REJECT slide, screenshot or page captures (lecture slides, app or "
       "document screenshots, textbook scans); REJECT any baked-in sentence or caption text (single-letter labels like F, N, mg, θ are "
       "fine); REJECT non-English notation or words (e.g. F_H, F_G, Hangabtriebskraft); REJECT watermarks and blurry images; REJECT "
       "anything wrong in its physics; REJECT a figure whose depicted setup is not the idea's setup (a lift idea needs a lift, a rocket "
       "idea a rocket, an incline idea an incline, a hanging-mass idea a hanging mass). A clean diagram or a clear photo of that setup passes.")


def judge(run, idea: str, small_url: str) -> tuple[bool, str]:
    """The audit: one figure against the bar. Never writes card text."""
    raw = run.fetch(small_url, binary=True)
    b = _small_b64(raw) if raw else None
    if not b:
        return False, "image not readable"
    r = run.ai("vision", *VISION, VISION_SYS, f"The card's idea: {idea}\n{BAR}\n" + 'Does this figure pass? Reply {"pass": true|false, "why": "<= 12 words"}', images=[b], est=0.0015)
    ok = bool(re.search(r'"pass"\s*:\s*true', (r or "").replace("True", "true")))
    why = re.search(r'"why"\s*:\s*"([^"]*)"', r or "")
    return ok, why.group(1) if why else ""


def judge_set(run, cards: list[dict], labels: list[str] | None, small_url: str) -> tuple[bool, str, list[int]]:
    """Phase 60 final audit: one live figure (free or AI) against the bar AND against every card that shows it."""
    raw = run.fetch(small_url, binary=True)
    b = _small_b64(raw) if raw else None
    if not b:
        return False, "image not readable", list(range(len(cards)))
    lst = "\n".join(f"{i}) {c['title']}: {c['core'][:140]}" for i, c in enumerate(cards))
    lab = (f"The app draws these labels beside the figure (the image itself has no text, which is expected): {', '.join(labels)}.\n"
           if labels else "")
    prompt = (f"This figure is shown on these physics revision cards:\n{lst}\n{lab}{BAR}\nAlso check the physics a JEE student would "
              "see: arrows in the right directions and acting at the right points, weight through the centre, correct force pairs. "
              "A card is a misfit when the figure's setup is not the setup the card is about; a purely conceptual card (no specific "
              "setup) fits a figure that clearly illustrates its idea. "
              'Reply {"pass": true|false, "why": "<= 14 words", "misfit": [card numbers]}')
    r = run.ai("vision", *VISION, VISION_SYS, prompt, images=[b], est=0.001)
    t = (r or "").replace("True", "true")
    ok = bool(re.search(r'"pass"\s*:\s*true', t))
    why = re.search(r'"why"\s*:\s*"([^"]*)"', t)
    mis = re.search(r'"misfit"\s*:\s*\[([^\]]*)\]', t)
    idx = [int(x) for x in re.findall(r"\d+", mis.group(1))] if mis else []
    return ok, why.group(1) if why else "", [i for i in idx if 0 <= i < len(cards)]


VISION_SYS = "You pick figures for a physics revision card. You only choose or reject; you never write card text. Reply with JSON only."


def pick(run, idea: str, cands: list[dict]) -> dict | None:
    imgs, keep = [], []
    for c in cands[:4]:
        if BANNED.search(c["page"]):
            continue
        raw = run.fetch(c["small"], binary=True)
        b = _small_b64(raw) if raw else None
        if b:
            imgs.append(b)
            keep.append(c)
    if not imgs:
        return None
    prompt = (f"The card's idea: {idea}\nThere are {len(imgs)} candidate images, numbered 0..{len(imgs) - 1} in order. "
              f"{BAR} Pick the one that passes every rule and best fits the idea; if none passes, pick -1. "
              'Reply {"pick": <n or -1>, "why": "<= 12 words"}')
    r = run.ai("vision", *VISION, VISION_SYS, prompt, images=imgs, est=0.002)
    m = re.search(r'"pick"\s*:\s*(-?\d+)', r or "")
    i = int(m.group(1)) if m else -1
    return keep[i] if 0 <= i < len(keep) else None


def has_text(run, raw: bytes) -> bool:
    b = _small_b64(raw)
    r = run.ai("vision", *VISION, VISION_SYS, 'Does this image contain any letters, words or numbers? Reply {"text": true|false}', images=[b], est=0.001) if b else ""
    return '"text": true' in (r or "").replace("True", "true")


# ---------- (7) AI, text-free ----------
def ai_prompt(idea: str) -> str:
    return ("A clean, modern flat illustration for a physics revision card, landscape 4:3, soft light background, crisp outlines, "
            f"gentle colours: {idea} Use simple shapes and coloured arrows where forces act. ABSOLUTELY NO TEXT: no letters, no words, "
            "no numbers, no symbols, no labels, no captions, no watermark, no signature.")


# ---------- WebP <= 80 KB, <= 1080 px ----------
def to_webp(raw: bytes) -> bytes:
    from PIL import Image
    im = Image.open(io.BytesIO(raw))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[3])
        im = bg
    else:
        im = im.convert("RGB")
    side = 1080
    while True:
        im2 = im.copy()
        im2.thumbnail((side, side))
        for q in (82, 72, 62, 52, 42):
            out = io.BytesIO()
            im2.save(out, "WEBP", quality=q, method=6)
            if out.tell() <= 80 * 1024:
                return out.getvalue()
        side = int(side * 0.8)


def store(chapter_short: str, raw: bytes) -> tuple[str, int]:
    w = to_webp(raw)
    key = f"{chapter_short}/{hashlib.sha256(w).hexdigest()[:16]}.webp"
    put_blob(FIG_PREFIX + key, w, "image/webp")
    return key, len(w)


KIT_SYS = "You review code-drawn physics diagrams for JEE / NEET revision cards. Reply with JSON only."


STRICT = True  # Phase 62 (root, iteration 88): the judge checks the card's specific claim and numbers


def judge_kit(run, card: dict, small_url: str) -> tuple[bool, str]:
    """Phase 61: one Figure Kit diagram judged ALONE with its own card. Short labels and notes are expected (the code draws
    them); the questions are fit, physics and a clean layout."""
    raw = run.fetch(small_url, binary=True)
    b = _small_b64(raw) if raw else None
    if not b:
        return False, "image not readable"
    from .texfix import tex_to_unicode as U
    claim = (f"\nThe card's worked example: {U(card.get('example') or '')[:420]}\nFormula: {card.get('formula') or '-'}\n"
             "(4) EXACT MATCH: every number, sign, direction, slope and curve shape in the diagram agrees with the card's own statement and "
             "example (e.g. a v-t line said to go from 2 m/s to 10 m/s in 4 s must be a straight rising line, not a curve; a reading shown "
             "must be the card's reading); any mismatch, or a different / neighbouring idea, fails. ") if STRICT else ""
    prompt = (f"Card: {U(card['title'])}. {U(card.get('gist') or '')}\n{U(card['core'])[:500]}{claim}\n\nThis diagram was drawn by code for this card. "
              "PASS only if all hold: (1) it shows THIS card's own idea or set-up (not a generic picture); (2) the physics is right "
              "(force arrows point the right way and act on the right body; a force pair acts on two different bodies, each pointing "
              "toward / away from the other body as the law says; weight points down; normal is perpendicular to the surface); (3) it is "
              "clean: no label sits on or touches another label, an arrow, a line or hatching; no label spans two bodies; no text is cut; "
              "an angle mark (θ) sits inside the angle it names; notation is standard with real subscripts (N, f, mg, T, F_air; never a "
              "visible '_' or a stray word after the symbol). A text-box flow passes only if the idea is genuinely non-visual and it lists "
              "key quantities / steps. "
              'Reply {"pass": true|false, "why": "<= 16 words"}')
    r = run.ai("vision", *VISION, KIT_SYS, prompt, images=[b], est=0.001)
    t = (r or "").replace("True", "true")
    why = re.search(r'"why"\s*:\s*"([^"]*)"', t)
    return bool(re.search(r'"pass"\s*:\s*true', t)), why.group(1) if why else ""
