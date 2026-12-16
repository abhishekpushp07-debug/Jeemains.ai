"""Phase 51 (pocket e, Q-498): the medical fee verifier.

    python -m features.colleges.research.medical_fees check     every medical fee row re-read and found verbatim

For each college in data/colleges/medical_fees.json: the document is read as TEXT through net.py (cached, robots
respected, a refusal is never worked around; a PDF page by page), HTML entities decoded and whitespace collapsed.
A row passes when its quote is in that text AND its amount, written the document's way, is inside the quote; the
year passes when its year_quote is found. The host must be official: a government / university domain, or the
college's own official website (its Contact link). Only verified colleges get a Fees section (verified_on is written
back by `check`).
"""
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from features.colleges.research import net

FILE = Path(__file__).resolve().parents[3] / "data" / "colleges" / "medical_fees.json"
GOV = re.compile(r"(^|\.)(gov\.in|nic\.in|ac\.in|edu\.in)$", re.I)
OWN = {"christian-medical-college-vellore": "cmch-vellore.edu", "amrita-vishwa-vidyapeetham-coimbatore-medical": "amrita.edu",
       "siksha-o-anusandhan-bhubaneswar-medical": "ims.ac.in", "saveetha-institute-of-medical-and-technical-sciences": "saveetha.com",
       "kasturba-medical-college-mangalore-mangaluru": "manipal.edu"}


def ocr_texts(url: str, page: int, dpis: list) -> tuple[list, list]:
    """CTO 2a: a scanned official PDF page, read by tesseract (free, no AI) at two DPIs -> (texts, page-image sha256s)."""
    import hashlib
    body, _ = net.fetch(url)
    texts, shas = [], []
    with tempfile.TemporaryDirectory() as d:
        pdf = Path(d) / "doc.pdf"
        pdf.write_bytes(body)
        for dpi in dpis:
            base = Path(d) / f"p{dpi}"
            subprocess.run(["nice", "pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page), "-png", "-singlefile", str(pdf), str(base)], check=True, timeout=120)
            png = base.with_suffix(".png")
            shas.append(hashlib.sha256(png.read_bytes()).hexdigest())
            subprocess.run(["nice", "tesseract", str(png), str(base), "--psm", "6"], check=True, timeout=180, capture_output=True)
            texts.append(base.with_suffix(".txt").read_text())
    return texts, shas  # the college's own site (its Contact / Wikidata P856 host)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(s)).strip().lower()


def text_of(url: str) -> str:
    body, _ = net.fetch(url)
    if body[:4] != b"%PDF":
        return re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", " ", body.decode("utf-8", "ignore")))
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(body)
        f.flush()
        info = subprocess.run(["pdfinfo", f.name], capture_output=True, timeout=60).stdout.decode("utf-8", "ignore")
        n = int(m.group(1)) if (m := re.search(r"Pages:\s+(\d+)", info)) else 1
        return "\n".join(subprocess.run(["nice", "pdftotext", "-layout", "-f", str(p), "-l", str(p), f.name, "-"], capture_output=True, timeout=60)
                         .stdout.decode("utf-8", "ignore") for p in range(1, n + 1))


def official(cid: str, url: str) -> bool:
    host = urlparse(url).netloc.lower().removeprefix("www.")
    own = OWN.get(cid)
    return bool(GOV.search(host)) or bool(own and (host == own or host.endswith("." + own)))


def amount_in(q: str, inr: int) -> bool:
    """The amount is one number of the quote, written the document's way ("3,000", "22,00,000", even "21,95000")."""
    return any(re.sub(r"\D", "", tok) == str(inr) for tok in re.findall(r"\d[\d,]*", q))


def check_one(cid: str, e: dict) -> dict:
    """Every quote (and the year quote, when the document states a year) must be found in EVERY reading of the document:
    the one text layer, or (a scan) both OCR passes, which must also both carry each row's column label."""
    out = {"official": official(cid, e["url"]), "rows": [], "year": False}
    try:
        if e.get("ocr"):
            texts, shas = ocr_texts(e["url"], e["ocr"]["page"], e["ocr"]["dpi"])
            out["page_image_sha256"] = shas
        elif e.get("render"):
            from features.colleges.research import render
            texts = [render.text(e["url"])]
        else:
            texts = [text_of(e["url"])]
    except (net.Unreachable, subprocess.SubprocessError) as x:
        return {**out, "error": str(x)[:160]}
    ts = [norm(t) for t in texts]
    out["year"] = all(norm(e["year_quote"]) in t for t in ts) if e.get("year_quote") else e.get("year") is None  # CTO 2c: no year stated
    for r in e["rows"]:
        q = norm(r["quote"])
        lab = all(norm(r["column"]) in t for t in ts) if r.get("column") else True
        out["rows"].append({"label": r["label"], "quote_found": all(q in t for t in ts), "amount_in_quote": amount_in(q, r["inr"]), "label_found": lab})
    out["ok"] = out["official"] and out["year"] and all(x["quote_found"] and x["amount_in_quote"] and x["label_found"] for x in out["rows"])
    return out


def check() -> dict:
    d = json.loads(FILE.read_text())
    rep = {cid: check_one(cid, e) for cid, e in d["colleges"].items()}
    for cid, r in rep.items():
        if r.get("ok"):
            d["colleges"][cid]["verified_on"] = net.today()
            if r.get("page_image_sha256"):
                d["colleges"][cid]["ocr"]["page_image_sha256"] = r["page_image_sha256"]
        else:
            d["colleges"][cid].pop("verified_on", None)
    FILE.write_text(json.dumps(d, indent=1, ensure_ascii=False))
    return rep


def verified() -> dict:
    """{college id: entry} of the verified entries (what the Fees section may show)."""
    return {k: v for k, v in json.loads(FILE.read_text())["colleges"].items() if v.get("verified_on")}


if __name__ == "__main__":
    if sys.argv[1:2] != ["check"]:
        print(__doc__)
        sys.exit(2)
    rep = check()
    print(json.dumps(rep, indent=1))
    sys.exit(0 if all(r.get("ok") for r in rep.values()) else 1)
