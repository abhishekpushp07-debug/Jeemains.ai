"""Phase 43b (REQ-1066..1069): official types and official fee documents, from two small curated files.

    python -m features.colleges.research.official check     every entry: its page re-read, every quote found

- data/colleges/types_official.json: a college's type only with the official page that states it (UGC's list of
  Deemed to be Universities, the Tamil Nadu DME's list of Government medical colleges ...). The engine reads it before
  Wikidata.
- data/colleges/fee_sources.json: at most ONE official fee page / PDF per college, every amount with the exact words of
  the document that state it.
An entry is used only when (1) its URL is on an official domain (gov.in / nic.in / ac.in / edu.in, or a host the file
names with the body it belongs to; never an aggregator), (2) research.net can read it as text (robots.txt respected,
cached, polite; a refused host is never worked around) and (3) every quote is in that text and every amount is in its
quote. Otherwise it is not used: the type stays unknown (held), the Fees section says Not available."""
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from features.colleges import v2
from features.colleges.research import net
from features.colleges.research.nirf import pdf_text

DATA = Path(__file__).resolve().parents[3] / "data" / "colleges"
TYPES, FEES = DATA / "types_official.json", DATA / "fee_sources.json"
SITES = DATA / "sites_official.json"  # Phase 44 (CTO bug 1)
OWN_SITE = re.compile(r"\.(ac\.in|edu\.in|edu)$")
OFFICIAL = re.compile(r"^https://([a-z0-9-]+\.)*(gov\.in|nic\.in|ac\.in|edu\.in)/", re.I)
AGGREGATOR = re.compile(r"shiksha|collegedekho|careers360|collegesearch|collegedunia|getmyuni|jagranjosh|medicalonline|indiatoday|wikipedia", re.I)


def _load(p: Path) -> dict:
    return json.loads(p.read_text()) if p.exists() else {"colleges": {}, "official_hosts": {}}


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\u2013", "-").replace("\u2014", "-")).strip().lower()


def host_ok(url: str, hosts: dict) -> bool:
    if AGGREGATOR.search(urlparse(url).netloc):
        return False
    return bool(OFFICIAL.match(url)) or (url.startswith("https://") and urlparse(url).netloc.lower() in hosts)


def text_of(url: str) -> str:
    """The document's text (a PDF's text layer, or a page without tags). Raises net.Unreachable."""
    data, _ = net.fetch(url)
    t = pdf_text(data) if data.startswith(b"%PDF") else re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", data.decode("utf-8", "replace")))
    return _norm(html.unescape(t))


def _amount_in(n: int, quote: str) -> bool:
    plain, west = str(n), f"{n:,}"
    head, tail = (plain[:-3], plain[-3:]) if len(plain) > 3 else ("", plain)
    indian = (re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head) + "," + tail) if head else tail
    return any(re.search(rf"(?<![\d,]){re.escape(x)}(?![\d,])", quote) for x in (plain, west, indian))


def verify(entry: dict, hosts: dict, quotes: list) -> dict:
    url = entry.get("source") or ""
    if not host_ok(url, hosts):
        return {"ok": False, "why": "not an official domain (or an aggregator)"}
    try:
        text = text_of(url)
    except net.Unreachable as e:
        return {"ok": False, "why": e.reason}
    if len(text) < 200:
        return {"ok": False, "why": "no text layer (a scan): never read off an image"}
    missing = [q for q in quotes if not q or _norm(q) not in text]
    return {"ok": not missing, "why": "every quote found in the official text" if not missing else f"{len(missing)} quote(s) not in the document: {missing[0][:80]}"}


def type_for(cid: str, stream: str) -> dict | None:
    """-> {type, shown, source, says} from types_official.json, verified; None when absent or not usable."""
    f = _load(TYPES)
    e = (f.get("colleges") or {}).get(cid or "")
    if not e or e.get("type") not in v2.TYPES[stream]:
        return None
    return e if verify(e, f.get("official_hosts") or {}, [e.get("quote")] + ([e["website_quote"]] if e.get("website") else []))["ok"] else None


def site_for(cid: str | None) -> str | None:
    """The official website the official type page itself gives (UGC's list names each deemed university's site)."""
    f = _load(TYPES)
    e = (f.get("colleges") or {}).get(cid or "")
    return e["website"] if e and e.get("website") and type_for(cid, next(s for s in v2.TYPES if e["type"] in v2.TYPES[s])) else None


def site_entry(cid: str | None) -> dict | None:
    """Phase 44 (CTO bug 1): the college's own website when Wikidata's matched item gave none: the official type page's
    (site_for), else sites_official.json (Wikidata P856 of the only item named as the college / the UGC list row),
    re-checked now (P856 still says it / the quote is in the official text), own domain only. -> {site, source, how} or None."""
    if (s := site_for(cid)):
        return {"site": s, "source": _load(TYPES)["colleges"][cid]["source"], "how": "official list"}
    f = _load(SITES)
    e = (f.get("colleges") or {}).get(cid or "")
    if not e or AGGREGATOR.search(e["site"]) or (e["how"] != "official list" and not OWN_SITE.search(re.sub(r"^www\.", "", urlparse(e["site"]).netloc.lower()))):
        return None  # Wikidata: .ac.in / .edu.in / .edu only; the official list's row names the college's own site (Phase 45)
    if e["source"].startswith("https://www.wikidata.org/wiki/Q"):
        from features.colleges.research import wikidata as W
        qid = e["source"].rsplit("/", 1)[-1]
        try:
            vals = W._vals(W._entities([qid], props="claims").get(qid) or {}, "P856")
        except Exception:  # noqa: BLE001 - Wikidata unreachable now: not re-checked, so not used
            return None
        ok = any(v.rstrip("/") == e["site"].rstrip("/") for v in vals)
    else:
        ok = verify(e, f.get("official_hosts") or {}, [e.get("quote")])["ok"]
    return {"site": e["site"], "source": e["source"], "how": e["how"]} if ok else None


def _fee_quotes(e: dict) -> tuple:
    items = ([e["head"]] if e.get("head") else []) + list(e.get("rows") or [])
    bad = [x.get("label", "?") for x in items if not isinstance(x.get("inr"), int) or not _amount_in(x["inr"], x.get("quote") or "")]
    return [x.get("quote") for x in items], bad


def fee_for(cid: str) -> dict:
    """-> the engine's fee ({group, label, year, source, title, head?, rows, note}) or {"why": ...} when not usable."""
    f = _load(FEES)
    e = (f.get("colleges") or {}).get(cid or "")
    if not e:
        return {"why": "no official fee document listed in fee_sources.json"}
    quotes, bad = _fee_quotes(e)
    if bad or not e.get("rows"):
        return {"why": f"an amount is not in its own quote: {bad[:2]}" if bad else "no rows"}
    v = verify(e, f.get("official_hosts") or {}, quotes)
    if not v["ok"]:
        return {"why": v["why"]}
    return {"group": "own fee document", "label": e["label"], "year": e["year"], "source": e["source"], "title": e.get("title") or "Fees", "note": e.get("note"),
            **({"head": {"label": e["head"]["label"], "value": {"inr": e["head"]["inr"]}}} if e.get("head") else {}),
            "rows": [{"label": r["label"], **({"sub": r["sub"]} if r.get("sub") else {}), "value": {"inr": r["inr"]}} for r in e["rows"]]}


def main(argv: list) -> int:
    if argv[:1] != ["check"]:
        print(__doc__)
        return 0 if argv[:1] in (["-h"], ["--help"]) else 2
    t, f = _load(TYPES), _load(FEES)
    for cid, e in t["colleges"].items():
        v = verify(e, t.get("official_hosts") or {}, [e.get("quote")])
        print(f"type {cid}: {e['type']} {'OK' if v['ok'] else 'NOT USED'} ({v['why'][:100]})")
    for cid in f["colleges"]:
        r = fee_for(cid)
        print(f"fee {cid}: " + (f"OK {r['year']}, {len(r['rows'])} rows" if "rows" in r else f"NOT USED ({r['why'][:100]})"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
