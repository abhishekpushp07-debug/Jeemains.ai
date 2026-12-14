"""Random audit of every authority's newest checked build: 50 cutoffs per (year, round), each closing rank looked up in the
source its row names (owner's rule: "50 random numbers per round").

For a sampled cutoff: the source document (wc_college_docs: its fingerprint) is opened from the local copy with that
fingerprint, else from object storage (docs.local); the closing rank must be printed, as a whole number, on the page the
row names (src.page / page_of_close), or anywhere in the document when the build kept no page. An HTML source (the
aggregator's page) is searched as text. Pages with no text (scans, read from pictures) are skipped and counted.
Results go to wc_college_audits (one document per build and run); nothing else is changed.

Run: python3 audit_all.py [<authority> ...]
"""
import datetime as dt
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from html import unescape
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
from docs import db, local  # noqa: E402

ROOTS = [Path(__file__).parent / "data", Path(__file__).parent.parent / "mcc" / "data"]
INDEX = Path(__file__).parent / "data" / "sha_index.json"
APP = {"Himachal Pradesh": r"2[456]01\d{4}", "Odisha": r"2[456]04\d{8}"}  # application nos. that join a list to merit lists


def sha_index():
    """sha256 -> local file, for every PDF / HTML under data/ (kept in data/sha_index.json by path, size, mtime)."""
    old = json.loads(INDEX.read_text()) if INDEX.exists() else {}
    new = {}
    for root in ROOTS:
        for p in root.rglob("*"):
            if p.suffix.lower() not in (".pdf", ".html", ".htm") or not p.is_file():
                continue
            st = p.stat()
            k = str(p)
            if k in old and old[k][1:] == [st.st_size, int(st.st_mtime)]:
                new[k] = old[k]
            else:
                new[k] = [hashlib.sha256(p.read_bytes()).hexdigest(), st.st_size, int(st.st_mtime)]
    INDEX.write_text(json.dumps(new))
    return {v[0]: Path(k) for k, v in new.items()}


class Texts:
    def __init__(self, d):
        self.d, self.by_sha, self.docs, self.open, self.merit, self.whole = d, sha_index(), {}, {}, {}, {}
        self.ocr_text = {}

    def source(self, doc_id):
        if doc_id not in self.docs:
            self.docs[doc_id] = self.d.wc_college_docs.find_one({"_id": doc_id})
        doc = self.docs[doc_id]
        if not doc or not doc.get("sha"):
            return None
        if doc_id not in self.open:
            p = self.by_sha.get(doc["sha"])
            if p is None:
                try:
                    p = local(doc)
                except Exception:
                    self.open[doc_id] = None
                    return None
            data = p.read_bytes()
            if data[:4] == b"%PDF":
                pdf = pymupdf.open(stream=data)
                if any(f[2] == "Type3" for f in pdf[0].get_fonts()):
                    # West Bengal's 2026 lists: Type3 glyphs, no text layer, read through the glyph table; a Type3 PDF the
                    # table cannot read (OJEE 2024's Skia PDFs, which carry text) is read as text
                    import wb
                    try:
                        runs = wb.glyph_runs(pdf)
                        self.open[doc_id] = ("glyph", [" ".join(w[4] for run in pg for w in wb.pieces(run)) for pg in runs])
                        return self.open[doc_id]
                    except Exception:
                        if sum(c.isalnum() for c in pdf[0].get_text()) < 50:
                            self.open[doc_id] = None
                            return None
                self.open[doc_id] = ("pdf", pdf)
            else:
                self.open[doc_id] = ("html", unescape(re.sub(r"<[^>]+>", " ", data.decode("utf-8", "ignore"))))
        return self.open[doc_id]

    def merit_link(self, authority, year, src, close):
        """Rows whose AIR the build took from merit lists by application no. (HP, Odisha 2025: the allotment list prints
        no AIR). HP: the row at the closing serial on the named page gives the application no.; that number's row in one
        of the authority's merit lists of that year must print the closing AIR (before the next application no.).
        Odisha (no serial kept): an application no. whose merit-list row prints the closing AIR must be printed in the
        allotment list. -> True / False / None (no application no. pattern or merit list / no number at that serial)."""
        app = APP.get(authority)
        if authority == "Arunachal Pradesh":  # 2025 Round 2 prints the state rank and marks, no AIR (ar_dhte.py)
            k = (authority, year)
            if k not in self.merit:
                ids = [x["_id"] for x in self.d.wc_college_docs.find({"authority": authority, "kind": "merit", "year": year}, {"_id": 1})]
                self.merit[k] = " ".join(" ".join((self.text(i, None) or "").split()) for i in ids)
            page = " ".join((self.text(src["doc"], src.get("page")) or "").split())
            sno = src.get("sno")
            return (re.search(rf"(?<![\d.]){sno} \d{{10}} ", page) is not None and  # its state rank, then a roll no.
                    re.search(rf"(?<![\d.]){sno} \d{{10}} [^\d]{{1,80}}? \d{{1,3}} {int(close)}(?!\d)", self.merit[k]) is not None)
        if not app and authority != "Punjab":
            return None
        k = (authority, year)
        if k not in self.merit:
            ids = [x["_id"] for x in self.d.wc_college_docs.find({"authority": authority, "kind": "merit-list",
                                                                  "year": {"$in": [year, str(year)]}}, {"_id": 1})]
            self.merit[k] = " ".join(" ".join((self.text(i, None) or "").split()) for i in ids)
        if not self.merit[k]:
            return None
        page = " ".join((self.text(src["doc"], src.get("page_of_close") or src.get("page")) or "").split())
        if authority == "Punjab":  # merit no., regd. no., roll no., marks, rank (NRI list: merit no., roll no., marks, rank)
            mno = src.get("merit_of_close")
            if mno:
                return (re.search(rf"(?<!\d){mno} \d{{6}} \d{{10}} \d{{1,3}} {int(close)}(?!\d)", self.merit[k]) is not None
                        and re.search(rf"(?<!\d){mno}(?!\d)", page) is not None)
            rolls = re.findall(rf"(?<!\d)\d{{1,4}} (\d{{10}}) \d{{1,3}} {int(close)}(?!\d)", self.merit[k])
            return any(r in page for r in rolls)
        sno = src.get("sno_of_close") or src.get("sno")
        if not sno:
            rows = re.findall(rf"(?<!\d)({app})(?:(?!{app}).){{0,200}}?(?<![\d,.]){int(close)}(?![\d.])", self.merit[k])
            return any(re.search(rf"(?<!\d){a}(?!\d)", page) for a in set(rows))
        m = None
        for pat in (rf"(?<!\d){sno} \d{{1,5}} ({app})(?!\d)", rf"(?<!\d){sno} ({app})(?!\d)"):
            m = m or re.search(pat, page)  # serial, merit no., application no. (or no merit no.)
        apps = set(re.findall(rf"(?<!\d)({app})(?!\d)", page))
        if not m and sno == 1 and len(apps) == 1:  # a one-seat list whose heading words sit between serial and number
            m = re.search(rf"(?<!\d)({app})(?!\d)", page)
        if not m:
            return None
        row = rf"(?<!\d){m.group(1)}(?:(?!{app}).){{0,200}}?(?<![\d,]){int(close)}(?!\d)"
        return re.search(row, self.merit[k]) is not None

    def up_row(self, doc_id, serial, close):
        """UP 2026: the college's page is not kept (it prints candidates' names), only its fingerprint. The page is
        asked for again from upneet.gov.in; the row at that serial must print the closing rank. -> (True / False,
        same page as read) or None (site not answering)."""
        import up
        doc = self.d.wc_college_docs.find_one({"_id": doc_id})
        if doc_id not in self.open:
            try:
                if not hasattr(self, "up_s"):
                    self.up_s = up.session()
                    self.up_page = self.up_s.get(up.B + "onallotmainCStatus.aspx", timeout=60, verify=False).text
                f = up.hidden(self.up_page)
                f.update({up.P + "DDL_Institute": doc["college"], up.P + "Submit": "Submit"})
                h = self.up_s.post(up.B + "onallotmainCStatus.aspx", data=f, timeout=120, verify=False).text
                rows = {}
                for x in up.read_a(h):  # serials may restart per course: every row at that serial
                    rows.setdefault(x["serial"], set()).add(x["rank"].strip())
                self.open[doc_id] = ("up", (rows, hashlib.sha256(h.encode()).hexdigest() == doc.get("sha")))
            except Exception:
                self.open[doc_id] = None
        if not self.open[doc_id]:
            return None
        rows, same = self.open[doc_id][1]
        return str(close) in rows.get(str(serial), set()), same

    def ocr(self, doc_id, page):
        """A scanned page read by tesseract (300 dpi grey, sparse text): the free reader's view of a page Claude read.
        None without a page or tesseract."""
        k = (doc_id, page)
        if k not in self.ocr_text:
            s = self.source(doc_id)
            self.ocr_text[k] = None
            if page and s and s[0] == "pdf" and 0 < page <= len(s[1]) and shutil.which("tesseract"):
                texts = []
                for turn in (0, 90, 270):  # a phone scan of a landscape table lies on its side (Manipur Stray)
                    pix = s[1][page - 1].get_pixmap(matrix=pymupdf.Matrix(300 / 72, 300 / 72).prerotate(turn),
                                                    colorspace=pymupdf.csGRAY)
                    pix.set_dpi(300, 300)  # tesseract reads the PNG's stated resolution: 72 dpi halves what it finds
                    png = pix.tobytes("png")
                    try:  # one thread: tesseract's own threads fight the readers running beside it (> 3 min a page);
                        # sparse text (psm 11): one block (psm 6) loses J&K's shaded rows entirely
                        out = subprocess.run(["tesseract", "stdin", "stdout", "--psm", "11"], input=png, capture_output=True,
                                             timeout=300, env=dict(os.environ, OMP_THREAD_LIMIT="1"))
                        texts.append(out.stdout.decode("utf-8", "ignore"))
                    except subprocess.TimeoutExpired:
                        pass
                    if len(re.findall(r"\d{4,}", texts[-1] if texts else "")) >= 10:
                        break  # upright enough: numbers read
                self.ocr_text[k] = "\n".join(texts) if texts else None
        return self.ocr_text[k]

    def text(self, doc_id, page):
        s = self.source(doc_id)
        if s is None:
            return None
        kind, obj = s
        if kind == "html":
            return obj
        if kind == "glyph":  # page texts read through the glyph table
            return (obj[page - 1] if 0 < page <= len(obj) else "") if page else " ".join(obj)
        if page:
            return obj[page - 1].get_text() if 0 < page <= len(obj) else ""
        if doc_id not in self.whole:  # a whole document is read once
            self.whole[doc_id] = " ".join(p.get_text() for p in obj)
        return self.whole[doc_id]


def settled(src, close):
    """A scan's rank tesseract saw only as a wrapped cell, or whole in another official list of the same year (mn_ocr_check.py)."""
    f = Path(__file__).parent / "data" / src["doc"].split("_")[0] / "ocr_check.json"
    v = json.loads(f.read_text()).get(src["doc"]) if f.exists() else None
    return bool(v) and [src.get("page"), src.get("sno"), close] not in [m[:3] for m in v["unsettled"]]


def number_in(n, text):
    if not str(n).isdigit():  # a rank printed with a letter (Tamil Nadu's 7.5% quota ranks: "138A")
        return re.search(rf"(?<![\w.]){re.escape(str(n))}(?!\w)", text) is not None
    n = int(n)
    plain = rf"(?<![\d.,]){n}(?![\d,]|\.\d)"
    indian = f"{n:,}" if n >= 1000 else None  # "10,92,852" / "1,092,852": either grouping
    if re.search(plain, text):
        return True
    if indian:
        s = str(n)
        ind = s[:-3]
        groups = []
        while len(ind) > 2:
            groups.insert(0, ind[-2:])
            ind = ind[:-2]
        ind_fmt = ",".join(([ind] if ind else []) + groups) + "," + s[-3:]
        return indian in text or ind_fmt in text
    return False


def main():
    d = db()
    want = set(sys.argv[1:])
    latest = {}
    for b in d.wc_college_builds.find({"ok": True}, {"authority": 1, "at": 1}):
        a = b.get("authority")
        if a and (not want or a in want) and (a not in latest or b["at"] > latest[a]["at"]):
            latest[a] = b
    tx = Texts(d)
    rnd = random.Random(20261214)
    for a, b in sorted(latest.items()):
        rows = list(d.wc_college_cutoffs.find({"build": b["_id"]}, {"year": 1, "round": 1, "close": 1, "src": 1, "version": 1,
                                                                    "air_from": 1}))
        by = defaultdict(list)
        for r in rows:
            by[(r.get("year"), r.get("round"))].append(r)
        res, bad, rounds = Counter(), [], {}
        for key in sorted(by, key=str):
            sample = rnd.sample(by[key], min(50, len(by[key])))
            got = Counter()
            for r in sample:
                src = r.get("src") or {}
                close = r.get("close")
                if close is None or not src.get("doc"):
                    got["no closing rank / source on the row"] += 1
                    continue
                if "pictures" in (r.get("version") or ""):
                    ocr = tx.ocr(src["doc"], src.get("page") or src.get("page_of_close"))
                    if ocr is None:
                        got["skipped (scan, read from pictures)"] += 1
                    elif number_in(close, ocr):
                        got["scan: found on its page by OCR (tesseract), a reader apart from Claude's"] += 1
                    elif settled(src, close):
                        got["scan: tesseract saw it as a wrapped cell / in another official list (ocr_check.json)"] += 1
                    else:
                        got["scan: OCR does not show it (to look at)"] += 1
                        bad.append({"year": key[0], "round": key[1], "close": close, "src": src, "why": "OCR does not show it"})
                    continue
                if "row" in src and src["doc"].startswith("up_"):
                    res_up = tx.up_row(src["doc"], src["row"], close)
                    if res_up is None:
                        got["skipped (official site not answering)"] += 1
                    elif res_up[0]:
                        got["official page asked again: its row prints the rank" + ("" if res_up[1] else " (page changed since)")] += 1
                    else:
                        got["NOT FOUND"] += 1
                        bad.append({"year": key[0], "round": key[1], "close": close, "src": src,
                                    "why": "row differs on the page asked again" + ("" if res_up[1] else " (page changed since)")})
                    continue
                page = src.get("page") or src.get("page_of_close")
                text = tx.text(src["doc"], page)
                if text is None:
                    got["skipped (source not found)"] += 1
                    continue
                if len(text.strip()) < 50:
                    ocr = tx.ocr(src["doc"], page)  # a scanned page the build read some other way (Delhi's image pages)
                    if ocr is None:
                        got["skipped (scan page, no text)"] += 1
                    elif number_in(close, ocr):
                        got["scan: found on its page by OCR (tesseract), a reader apart from Claude's"] += 1
                    else:
                        got["scan: OCR does not show it (to look at)"] += 1
                        bad.append({"year": key[0], "round": key[1], "close": close, "src": src, "why": "OCR does not show it"})
                    continue
                af = r.get("air_from") or {"printed": 1}
                af = {af: 1} if isinstance(af, str) else af  # Punjab R1: "merit list 15.08.2026"
                from_merit = set(af) - {"printed"}
                linked = tx.merit_link(a, key[0], src, close) if from_merit else None
                if linked:
                    got["state rank (and marks) on its page; that merit-list row prints the rank" if a == "Arunachal Pradesh" else
                        "application no. at its serial on its page; its merit-list row prints the rank" if a != "Punjab" else
                        "merit no. (NRI: roll no.) on its page; that merit-list row prints the rank"] += 1
                elif "printed" in af and number_in(close, text):
                    got["found on its page" if page else "found in its document"] += 1
                elif not from_merit and tx.merit_link(a, key[0], src, close):  # a build that kept no air_from (Odisha 2025)
                    got["an application no. in its list; that number's merit-list row prints the rank"] += 1
                else:
                    got["NOT FOUND"] += 1
                    bad.append({"year": key[0], "round": key[1], "close": close, "src": src,
                                "why": "not printed" if not from_merit else
                                {None: "no application no. at that serial", False: "merit-list row differs"}[linked]})
            rounds[f"{key[0]} {key[1]}"] = dict(got)
            res.update(got)
        print(f"{a[:24]:24} {b['_id']:24} {len(rows):6} cutoffs {dict(res)}", bad[:3] if bad else "", flush=True)
        d.wc_college_audits.insert_one({"build": b["_id"], "authority": a, "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                                        "kind": "random 50 per (year, round): closing rank in its source", "result": dict(res),
                                        "rounds": rounds, "bad": bad[:100]})


if __name__ == "__main__":
    main()
