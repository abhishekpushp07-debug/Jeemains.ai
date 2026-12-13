"""Biology pictures, pocket 2: Wikimedia Commons, read politely (one request at a time, every answer kept on disk so
nothing is fetched twice). Only pictures whose licence lets anyone reuse them are kept: public domain, CC0, CC BY and
CC BY-SA (never NC, ND or GFDL-only). Each keeps its author, licence and page, shown on every card made from it.
Servier Medical Art, Blausen Medical and much of OpenStax are on Commons too, with the same licence data.
"""
import asyncio
import hashlib
import html
import json
import re
import sys
from pathlib import Path

import httpx
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import common as C  # noqa: E402

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "WitcircleCardFactory/1.0 (https://jeelive.ai; NEET practice cards from openly licensed pictures, credited) python-httpx/0.27"}
CACHE = C.PILOT_SRC / "commons"
OPEN = re.compile(r"^(public domain|pd\b|pd-|cc0|cc[- ]by(-sa)?[- ]?\d)", re.I)
CLOSED = re.compile(r"\b(nc|nd)\b|non-?commercial|no ?deriv", re.I)
_gap = asyncio.Lock()


async def get(c: httpx.AsyncClient, params: dict) -> dict:
    key = hashlib.sha256(json.dumps(params, sort_keys=True).encode()).hexdigest()[:24]
    f = CACHE / "api" / f"{key}.json"
    if f.exists():
        return json.loads(f.read_text())
    async with _gap:
        for attempt in range(4):
            try:
                r = await c.get(API, params={**params, "format": "json", "formatversion": 2}, headers=UA, timeout=40)
                if r.status_code == 429 or r.status_code >= 500:
                    await asyncio.sleep(5 * (attempt + 1))
                    continue
                r.raise_for_status()
                data = r.json()
                break
            except (httpx.HTTPError, ValueError):
                await asyncio.sleep(3 * (attempt + 1))
        else:
            return {}
        await asyncio.sleep(0.25)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(data))
    return data


async def search(c, query: str, kind: str = "drawing", limit: int = 20) -> list:
    """File titles for a query; kind "drawing" = SVG only, "bitmap" = photos and scans."""
    q = f"{query} filetype:{kind}"
    data = await get(c, {"action": "query", "list": "search", "srnamespace": 6, "srsearch": q, "srlimit": limit})
    return [h["title"] for h in (data.get("query") or {}).get("search", [])]


def _plain(s: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s or "")).split())


async def info(c, titles: list, width: int = 1200) -> dict:
    """{title: {url, thumb, mime, w, h, licence, artist, page, desc, ok}} for up to 50 titles at a time."""
    out = {}
    for i in range(0, len(titles), 40):
        part = titles[i:i + 40]
        data = await get(c, {"action": "query", "titles": "|".join(part), "prop": "imageinfo",
                             "iiprop": "url|mime|size|extmetadata", "iiurlwidth": width})
        for p in (data.get("query") or {}).get("pages", []):
            ii = (p.get("imageinfo") or [{}])[0]
            m = ii.get("extmetadata") or {}
            lic = _plain((m.get("LicenseShortName") or {}).get("value"))
            artist = _plain((m.get("Artist") or {}).get("value")) or _plain((m.get("Credit") or {}).get("value")) \
                or _plain((m.get("Attribution") or {}).get("value")) or "Unknown author"
            out[p["title"]] = {"title": p["title"], "url": ii.get("url"), "thumb": ii.get("thumburl"), "mime": ii.get("mime"),
                               "w": ii.get("width") or 0, "h": ii.get("height") or 0, "licence": lic, "artist": artist,
                               "page": ii.get("descriptionurl"), "desc": _plain((m.get("ImageDescription") or {}).get("value"))[:400],
                               "ok": bool(lic and OPEN.match(lic) and not CLOSED.search(lic))}
    return out


async def download(c, url: str) -> bytes:
    f = CACHE / "files" / hashlib.sha256(url.encode()).hexdigest()[:24]
    if f.exists():
        return f.read_bytes()
    async with _gap:
        for attempt in range(4):
            try:
                r = await c.get(url, headers=UA, timeout=60, follow_redirects=True)
                if r.status_code == 429 or r.status_code >= 500:
                    await asyncio.sleep(5 * (attempt + 1))
                    continue
                r.raise_for_status()
                break
            except httpx.HTTPError:
                await asyncio.sleep(3 * (attempt + 1))
        else:
            return b""
        await asyncio.sleep(0.25)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(r.content)
    return r.content


HOSTS = {"cdc.gov": "CDC Public Health Image Library", "wellcomeimages.org": "Wellcome Images", "wellcomecollection.org": "Wellcome Collection",
         "usda.gov": "USDA", "nih.gov": "National Institutes of Health", "nasa.gov": "NASA", "fws.gov": "US Fish and Wildlife Service",
         "biodiversitylibrary.org": "Biodiversity Heritage Library", "openstax.org": "OpenStax"}


def author(raw: str) -> str:
    """The author as CC BY asks: the whole name, never cut. Commons' wiki forms are tidied: "The original uploader was
    X at English Wikipedia" -> "X (English Wikipedia)", "Y.svg: X; derivative work: Z (talk)" -> "X; derivative work: Z",
    "Photo Credit: Content Providers(s): CDC/..." -> "CDC/...", a bare link -> its address, a name said twice once."""
    a = raw or ""
    for host, name in HOSTS.items():  # the author given as a library's web address: the library's name
        if host in a.lower():
            return name
    a = re.sub(r"\s*\(\s*talk[^)]*\)|\s*\(\s*\)|\s*\[\d+\]|\bUser:|\bImage:\S+", "", a)
    a = re.sub(r"\s+,", ",", a)
    a = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", a))  # "Mariana Ruiz ( LadyofHats )" -> "Mariana Ruiz (LadyofHats)"
    a = re.sub(r"(?i)[,;]?\s+(which|who) (gave|helped|provided|lent)\b.*$", "", a)  # "… Hubert Seibring, Munich which gave me advice …"
    m = re.match(r"(?i)^this (illustration|image|photo(graph)?|picture|drawing|diagram) (was |has been )?(made|drawn|taken|created|produced) by\s+(.+)$", a)
    if m:  # "This illustration was made by Samuel Blanc. If you plan on using it, an email …" -> "Samuel Blanc" ("J. Smith" kept whole)
        a = re.split(r"(?i)\s*\.\s+(?=(if|please|you|for|contact|e-?mail|an|any|feel)\b)", m.group(5))[0].strip(" .")
    if re.search(r"[A-Za-z]{3}", a):  # a Hebrew / Arabic copy beside the Latin names; a name only in its own script stays
        a = re.sub(r"[\u0590-\u06ff\u0750-\u077f]+[\u0590-\u06ff\u0750-\u077f\s,.'\-]*", " ", a)
    a = re.sub(r"(?<![\w-])([A-Z]) (?!(and|or)\b)(?=[a-z]{2,})", r"\1", a)  # "M ath K night" (split by markup) -> "Math Knight"
    a = re.sub(r"\s{2,}", " ", a).strip(" ,;")
    a = re.sub(r"(?i)\s*(-\s*)?\b(author info|reusing images|conflicts of interest)\b.*$", "", a)  # Häggström's profile links
    a = re.sub(r"(?i)no machine-readable author provided\.\s*(.+?)\s+assumed\s*\(based on copyright claims\)\.?", r"\1", a)
    o = re.match(r"(?i)^\s*original\s*:\s*(.+?)\s*[;,]\s*(vector version|svg version|vectori[sz]ed( by)?|vectori[sz]ation)\s*:\s*(.+?)\s*$", a)
    if o:  # "Original: U.S. National Cancer Institute; Vectorization: Fred the Oyster" -> "…; vector version: Fred the Oyster"
        a = o.group(1) if o.group(1).lower() == o.group(4).lower() else f"{o.group(1)}; vector version: {o.group(4)}"
    v = re.match(r"(?i)^\s*(vector version|svg version|vectori[sz]ed( by)?|vectori[sz]ation)\s*:\s*(.+?)\s*[;,]?\s*original\s*:\s*(.+?)\s*$", a)
    if v:  # "Vector version: Lokal Profil Original: Tameeria" -> "Tameeria; vector version: Lokal Profil"
        a = v.group(4) if v.group(4).lower() == v.group(3).lower() else f"{v.group(4)}; vector version: {v.group(3)}"
    m = re.match(r"(?i)^\s*original\s*:\s*(.+?)\s*[/;,]\s*derivative( work)?\s*:\s*(.+?)\s*$", a)
    if m:  # "Original: X / Derivative: X" -> "X"; different people -> "X; derivative work: Y"
        a = m.group(1) if m.group(1).lower() == m.group(3).lower() else f"{m.group(1)}; derivative work: {m.group(3)}"
    a = re.sub(r"\s*/\s*;", ";", a)
    a = re.sub(r"\b([\w.+-]+)@[\w-]+\.[\w.]+\b", r"\1", a)  # "sgharvey@ymail.com": the person's name, not their address
    u = re.search(r"(?:https?://)?(?:www\.)?([a-z0-9-]+(?:\.[a-z0-9-]+)+)/\S*", a, re.I)
    if u and len(re.sub(r"[^A-Za-z]", "", a.replace(u.group(0), ""))) < 3:  # only a web address: the site's name
        a = u.group(1).rstrip("/")
    d = re.match(r"(?i)^(.+?);\s*derivative work:\s*(.+)$", a)
    if d and d.group(1).strip().lower() == d.group(2).strip().lower():  # "Peter coxhead; derivative work: Peter coxhead"
        a = d.group(1).strip()
    parts = [x.strip() for x in a.split(",")]
    if len(parts) > 1 and len({x.lower() for x in parts}) == 1:  # "CSIRO, CSIRO"
        a = parts[0]
    a = re.sub(r"(?i)photo credit\s*:\s*|content providers?\s*(\(s\))?\s*:\s*", "", a)
    a = re.sub(r"(?i)^the original uploader was\s+(.+?)\s+at\s+(\w+ wikipedia)\.?$", r"\1 (\2)", a.strip(" ,;."))
    a = re.sub(r"(?i)^(file:)?[^:;]+?\.(svg|png|jpe?g|gif|tiff?)\s*:\s*", "", a)  # "Alternation of generations.svg : X"
    a = re.sub(r"(?i)(file:)?[\w\-.()']+\.(svg|png|jpe?g|gif|tiff?)\s*:\s*\*?\s*;?", " ", a)
    a = re.sub(r"(?i)\s*,?\s*derivative work\s*:?\s*", "; derivative work: ", a)
    a = re.sub(r"https?://(www\.)?", "", a).replace("_", " ")
    parts = []
    for piece in [p.strip(" ,;*/") for p in a.split(";")]:
        if piece and piece not in parts:
            parts.append(piece)
    a = "; ".join(parts).replace("derivative work: derivative work:", "derivative work:")
    a = re.sub(r"^derivative work:\s*", "", a).rstrip("/ ")
    d = re.match(r"(?i)^(.+?);\s*derivative work:\s*(.+)$", a)
    if d and d.group(1).strip(" /").lower() == d.group(2).strip().lower():  # "Peter coxhead /; derivative work: Peter coxhead"
        a = d.group(1).strip(" /")
    words = a.split()
    if len(words) % 2 == 0 and words[:len(words) // 2] == words[len(words) // 2:]:
        a = " ".join(words[:len(words) // 2])  # "Unknown author Unknown author"
    return " ".join(a.split()) or "Unknown author"


def credit(i: dict) -> str:
    """What the card shows: the author (whole), the licence, and where the picture is from."""
    return f"{author(i['artist'])} · {i['licence']} · Wikimedia Commons"


def flat(data):
    """A picture on white: a transparent PNG (a molecule model, a drawing) converted straight to RGB turns its clear
    background black (iteration 226). `data`: bytes or an open image."""
    import io
    im = Image.open(io.BytesIO(data)) if isinstance(data, (bytes, bytearray)) else data
    if im.mode in ("RGBA", "LA", "PA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im)
    return im.convert("RGB")
