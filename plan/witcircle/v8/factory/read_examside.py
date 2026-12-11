"""Card factory steps 1-2 (collect, read) for NEET previous-year questions, source tier C: the chapter-wise lists at
questions.examside.com (question text, options, year, explanation) and the same chapter's free PDF at
pdf.questions.examgoal.com (its last pages are the answer key). Every page is fetched once and kept in src/examside/,
one request every 2 seconds.

Maths on the site is drawn by MathJax as SVG: every glyph is <use href="#MJX-TEX-N-4F"/> (the hex is the character)
inside <g transform="translate(x,y) scale(0.707)"> for a sub/superscript (y below 0 is a subscript, the root is
flipped). That is turned back into text with Unicode sub/superscripts. A formula with a fraction bar or a root is
marked "maths_complex" and held: it is not guessed.
"""
import hashlib
import html as H
import re
import time
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

import httpx
import pymupdf

from pdftext import SUB, SUP

SITE = "https://questions.examside.com"
PDF = "https://pdf.questions.examgoal.com/download/chapter/medical/neet/{subject}/{chapter}/en.pdf"
UA = {"User-Agent": "Mozilla/5.0 (Witcircle card factory; one request every 2 s)"}


def fetch(url: str, folder: Path, binary=False):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (hashlib.sha1(url.encode()).hexdigest()[:16] + (".pdf" if binary else ".html"))
    if not path.exists():
        for attempt in range(4):
            try:
                r = httpx.get(url, headers=UA, timeout=120, follow_redirects=True)
                if r.status_code == 200:
                    path.write_bytes(r.content)
                    break
            except httpx.HTTPError:
                pass
            time.sleep(5 * (attempt + 1))
        time.sleep(2)
    return (path.read_bytes() if binary else path.read_text(errors="replace")) if path.exists() else None


class _Math(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.out, self.complex = [], [], False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "rect" or (tag == "use" and (a.get("href") or a.get("xlink:href") or "").endswith(("-221A", "-2211", "-222B"))):
            self.complex = True
        if tag == "g":
            t = a.get("transform", "")
            ty = re.search(r"translate\(\s*[-\d.]+\s*,\s*([-\d.]+)\s*\)", t)
            sc = re.search(r"scale\(([\d.]+)\)", t)
            self.stack.append((float(ty.group(1)) if ty else 0.0, float(sc.group(1)) if sc else 1.0))
        if tag == "use":
            ref = a.get("href") or a.get("xlink:href") or ""
            m = re.search(r"-([0-9A-F]+)$", ref)
            if m:
                ch = unicodedata.normalize("NFKC", chr(int(m.group(1), 16)))  # maths italic 𝑚 -> m
                small = [ty for ty, s in self.stack if s < 0.9]
                if small:
                    ch = ch.translate(SUB) if small[-1] < 0 or sum(ty for ty, _ in self.stack) < 0 else ch.translate(SUP)
                self.out.append(ch)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag == "g":
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag == "g" and self.stack:
            self.stack.pop()


def math_text(svg: str):
    p = _Math()
    p.feed(svg)
    return "".join(p.out), p.complex


def plain(fragment: str):
    """HTML of a question part -> (text, maths_complex, image sources)."""
    complex_ = False

    def repl(m):
        nonlocal complex_
        text, c = math_text(m.group(0))
        complex_ |= c
        return H.escape(text, quote=False)  # "t₁<t₂ or t₁>t₂" must not read as a tag when the tags are taken out
    images = re.findall(r'<img[^>]+src="([^"]+)"', fragment)
    s = re.sub(r"<mjx-container.*?</mjx-container>", repl, fragment, flags=re.S)

    def row(m):  # one table row on one line: "A. ERV (Expiratory Reserve Volume) · I. 2500−3000 mL"
        cells = [" ".join(H.unescape(re.sub(r"<[^>]+>", " ", c)).split()) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", m.group(0), re.S)]
        line = ""
        for c in (c for c in cells if c):  # "A." and "I." stay with their text: "A. ERV ... · I. 2500−3000 mL"
            line += (" " if re.fullmatch(r"[A-Z]{1,4}\.|\([a-z]{1,4}\)|[ivx]{1,4}\.", line.split(" · ")[-1].strip()) else " · " if line else "") + c
        return "\n" + line + "\n"
    s = re.sub(r"<tr.*?</tr>", row, s, flags=re.S)
    s = re.sub(r"<br\s*/?>|</p>|</li>", "\n", s)
    s = H.unescape(re.sub(r"<[^>]+>", "", s))
    s = "\n".join(" ".join(line.split()) for line in s.splitlines())
    return join_lines(re.sub(r"\n{2,}", "\n", s).strip()), complex_, images


NEW_LINE = re.compile(r"^(\(?[A-Ea-e]\)|\(?[ivxIVX]{1,4}\)|[A-E][.)]\s|[ivx]{1,4}[.)]\s|\d{1,2}[.)]\s|Column|Assertion|Reason|Statement|Choose|List|Codes|Options|Given)")


def join_lines(s: str) -> str:
    """The site keeps the printed paper's line ends: a line that only goes on with the sentence is joined again, while
    list items, table rows, statements and the "Choose ..." line keep their own lines."""
    out = []
    for line in s.splitlines():
        if out and line and not NEW_LINE.match(line) and " · " not in line and " · " not in out[-1] and not out[-1].endswith((":", "?")):
            out[-1] += ("" if out[-1].endswith("-") and not out[-1].endswith(" -") else " ") + line
        else:
            out.append(line)
    return "\n".join(out)


def question(page_html: str) -> dict | None:
    """The page's own question (its first question block)."""
    i = page_html.find('class="question-component card" data-question')
    if i < 0:
        return None
    j = page_html.find('class="question-component card" data-question', i + 50)
    seg = page_html[i: j if j > 0 else None]
    year = re.search(r'<div class="q-paper">(.*?)</div>', seg)
    kind = re.search(r'q-chip-type">(.*?)</span>', seg)
    stem = re.search(r'<div class="question q-prose"><!-- HTML_TAG_START -->(.*?)<!-- HTML_TAG_END -->', seg, re.S)
    opts = re.findall(r'<div class="option-content question"><!-- HTML_TAG_START -->(.*?)<!-- HTML_TAG_END -->', seg, re.S)
    expl = re.search(r'Explanation</h2>\s*<div class="question q-prose"><!-- HTML_TAG_START -->(.*?)<!-- HTML_TAG_END -->', seg, re.S)
    if not stem:
        return None
    s, c1, im1 = plain(stem.group(1))
    parts = [plain(o) for o in opts]
    e = plain(expl.group(1)) if expl else ("", False, [])
    return {"year": H.unescape(year.group(1)).strip() if year else "", "type": kind.group(1) if kind else "",
            "stem": s, "options": [p[0] for p in parts], "explanation": "" if e[1] or re.search(r"\u2061|−−−|\|", e[0]) else e[0],  # a fraction or root in it: written again from NCERT
            "maths_complex": c1 or any(p[1] for p in parts), "images": im1 + [i for p in parts for i in p[2]],
            "explanation_images": e[2]}


def chapter_urls(subject: str, chapter: str, folder: Path) -> list:
    page = fetch(f"{SITE}/past-years/medical/neet/{subject}/{chapter}", folder)
    urls = re.findall(r'href="(/past-years/medical/question/[^"]+)"', page or "")
    return list(dict.fromkeys(SITE + u for u in urls))


def answer_key(pdf_bytes: bytes) -> dict:
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    text = "\n".join(p.get_text() for p in doc)
    tail = text[text.rfind("Answer Key"):]
    return {int(n): a for n, a in re.findall(r"^(\d+)\.\s*([A-D](?:\s*,\s*[A-D])*|\S+)\s*$", tail, re.M)}


def pdf_questions(pdf_bytes: bytes) -> list:
    """[(number, year, text without maths)] in the PDF's order, to line the answer key up with the site's pages."""
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    text = "\n".join(p.get_text() for p in doc)
    body = text[: text.rfind("Answer Key")]
    out = []
    for m in re.finditer(r"^Q(\d+)\.\n(.*?)\n(.*?)(?=^Q\d+\.\n|\Z)", body, re.S | re.M):
        out.append((int(m.group(1)), m.group(2).strip(), " ".join(m.group(3).split())))
    return out
