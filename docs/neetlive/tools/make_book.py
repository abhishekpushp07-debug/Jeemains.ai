"""NeetLive guide: one branded HTML + PDF book from README.md and chapters 01-11 (9 Dec 2026).
Run from /app:  PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python3 docs/neetlive/tools/make_book.py
Writes docs/neetlive/NeetLive_Build_Guide.html / .pdf, and the app agent's message alone as NeetLive_App_Agent_Ask.pdf.
Reads only the guide's own files."""
import asyncio
import re
from datetime import date
from pathlib import Path

import markdown
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
CHAPTERS = ['README.md', '01_RESULT.md', '02_MACHINE_MAP.md', '03_SUPER_ADMIN.md', '04_STUDENT_SIDE.md',
            '05_JEE_TO_NEET.md', '06_BRAND.md', '07_GATES.md', '08_SAFETY.md', '09_APP_AND_SYNC.md', '10_KEEPING_IN_STEP.md',
            '11_APP_AGENT_ASK.md']
HTML = ROOT / 'NeetLive_Build_Guide.html'
PDF = ROOT / 'NeetLive_Build_Guide.pdf'
ASK = '11_APP_AGENT_ASK.md'
ASK_HTML = ROOT / 'tools' / '_ask.html'
ASK_PDF = ROOT / 'NeetLive_App_Agent_Ask.pdf'

CSS = """
@page { size: A4; margin: 16mm 15mm 18mm 15mm; }
:root { --royal:#2350D9; --royal7:#1C3FB7; --royal8:#16318C; --pink2:#F8C8DC; --pink1:#FCE4EE; --pink0:#FFF4F8;
        --pinkink:#A3164F; --orange:#FA771E; --orange7:#C2410C; --red:#85070B; --navy:#0B122B; --ink:#111827; --muted:#5B6478; --line:#EEE4EA; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: 'Figtree', 'DejaVu Sans', Arial, sans-serif; color: var(--ink); font-size: 10.4pt; line-height: 1.5; margin: 0; }
.cover { height: 263mm; background: var(--navy); color: #fff; border-radius: 6mm; padding: 22mm 18mm; display: flex; flex-direction: column;
         justify-content: space-between; position: relative; overflow: hidden; page-break-after: always; }
.cover::before { content: ''; position: absolute; right: -40mm; top: -40mm; width: 140mm; height: 140mm; border-radius: 50%;
                 background: radial-gradient(circle, rgb(35 80 217 / .55), transparent 65%); }
.cover::after { content: ''; position: absolute; left: -40mm; bottom: -50mm; width: 150mm; height: 150mm; border-radius: 50%;
                background: radial-gradient(circle, rgb(248 200 220 / .30), transparent 65%); }
.cover > * { position: relative; z-index: 1; }
.cover img { width: 110mm; border: 0; border-radius: 0; margin: 0; }
.cover .eyebrow { color: var(--pink2); letter-spacing: .25em; font-size: 9pt; text-transform: uppercase; font-weight: 700; }
.cover h1 { font-size: 34pt; line-height: 1.05; margin: 6mm 0 4mm; color: #fff; border: 0; padding: 0; }
.cover .sub { font-size: 13pt; color: #E8EAF2; max-width: 150mm; }
.cover .chips span { display: inline-block; margin: 0 2mm 2mm 0; padding: 1.6mm 4mm; border-radius: 99px; font-size: 9pt; font-weight: 700; }
.cover .c1 { background: var(--pink2); color: var(--navy); } .cover .c2 { background: var(--royal); color: #fff; }
.cover .c3 { background: var(--orange); color: var(--navy); } .cover .c4 { background: var(--red); color: #fff; }
.cover .meta { color: #A9B1C9; font-size: 9.5pt; }
.toc { page-break-after: always; }
.toc h1 { margin-top: 0; }
.toc ol { list-style: none; padding: 0; margin: 0; counter-reset: c; }
.toc li { padding: 3.2mm 4mm; border-bottom: 1px solid var(--line); display: flex; gap: 5mm; align-items: baseline; }
.toc li:nth-child(odd) { background: var(--pink0); }
.toc .n { color: var(--royal); font-weight: 800; min-width: 10mm; }
.toc a { color: var(--ink); text-decoration: none; font-weight: 600; }
section.chapter { page-break-before: always; }
section.chapter:first-of-type { page-break-before: auto; }
h1 { font-size: 21pt; color: var(--royal8); margin: 0 0 4mm; padding-bottom: 2.5mm; border-bottom: 2.2mm solid var(--pink2); line-height: 1.15; }
h2 { font-size: 14.5pt; color: var(--royal7); margin: 8mm 0 2.5mm; padding-left: 3mm; border-left: 1.6mm solid var(--pink2); page-break-after: avoid; }
h3 { font-size: 11.5pt; color: var(--ink); margin: 5mm 0 2mm; page-break-after: avoid; }
h3 + p, h2 + p { page-break-before: avoid; }
p { margin: 1.6mm 0 2.4mm; }
a { color: var(--royal7); }
strong { color: #0B1430; }
ul, ol { margin: 1mm 0 2.5mm; padding-left: 6mm; }
li { margin: .6mm 0; }
hr { border: 0; border-top: 1px dashed var(--line); margin: 6mm 0; }
blockquote { margin: 3mm 0; padding: 3mm 5mm; background: var(--pink0); border-left: 1.4mm solid var(--orange); border-radius: 0 3mm 3mm 0; color: #273049; }
code { font-family: 'Roboto Mono', 'DejaVu Sans Mono', monospace; font-size: 8.6pt; background: var(--pink0); color: var(--pinkink);
       padding: .2mm 1.2mm; border-radius: 1.2mm; word-break: break-word; }
pre { background: var(--navy); color: #E8EAF2; padding: 4mm; border-radius: 3mm; font-size: 8.2pt; white-space: pre-wrap; page-break-inside: avoid; }
pre code { background: none; color: inherit; padding: 0; }
table { width: 100%; border-collapse: separate; border-spacing: 0; margin: 2.5mm 0 4mm; font-size: 8.7pt; border: 1px solid var(--line);
        border-radius: 2.5mm; overflow: hidden; }
thead th { background: var(--pink1); color: var(--royal8); text-align: left; font-weight: 800; }
th, td { padding: 1.8mm 2.4mm; border-bottom: 1px solid var(--line); vertical-align: top; }
tr { page-break-inside: avoid; }
tbody tr:nth-child(even) td { background: #FFFBFD; }
img { max-width: 100%; max-height: 228mm; display: block; margin: 2.5mm auto 4mm; border: 1px solid var(--line); border-radius: 2.5mm;
      page-break-inside: avoid; }
td img { margin: 0 auto; max-height: 90mm; }
.footnote { color: var(--muted); font-size: 8.5pt; }
"""

FOOTER = ('<div style="width:100%;font-size:7.5pt;color:#A3164F;padding:0 15mm;display:flex;justify-content:space-between;'
          'font-family:DejaVu Sans,Arial,sans-serif;"><span>NeetLive.ai build guide</span>'
          '<span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')


def chapter_id(name):
    return 'ch-' + name[:-3].lower()


def to_html(name):
    text = (ROOT / name).read_text(encoding='utf-8')
    body = markdown.markdown(text, extensions=['tables', 'fenced_code', 'sane_lists'])
    for other in CHAPTERS:
        body = body.replace(f'href="{other}"', f'href="#{chapter_id(other)}"')
    title = re.search(r'<h1>(.*?)</h1>', body)
    return body, re.sub(r'^\d+\.\s*', '', re.sub('<[^>]+>', '', title.group(1))) if title else name


def build():
    parts, toc = [], []
    for i, name in enumerate(CHAPTERS):
        body, title = to_html(name)
        parts.append(f'<section class="chapter" id="{chapter_id(name)}">{body}</section>')
        toc.append(f'<li><span class="n">{"Start" if i == 0 else f"{i:02d}"}</span><a href="#{chapter_id(name)}">{title}</a></li>')
    cover = f"""<div class="cover">
  <div><img src="brand/logo_wide_transparent.png" alt="Neetlive.ai"></div>
  <div><div class="eyebrow">The build guide</div>
    <h1>NeetLive.ai, built from the JeeLive.ai machine</h1>
    <div class="sub">The map, the understanding, the gates and the result. Same machine, NEET content, a new brand.
      The code is the JeeLive GitHub repository; this guide tells the new agent what it is for and how to prove each step.</div></div>
  <div><div class="chips"><span class="c1">Baby pink</span><span class="c2">Royal blue</span><span class="c3">Orange</span><span class="c4">Royal red</span></div>
    <div class="meta">Written {date.today().strftime('%-d %b %Y')} by the agent that built JeeLive · pictures from a disposable copy of the JeeLive preview, no real student shown</div></div>
</div>"""
    contents = f'<div class="toc"><h1>Contents</h1><ol>{"".join(toc)}</ol>' \
               '<p class="footnote">The appendix (A1 to A6: every JEE word by file, every module, route, collection, screen file and test) ' \
               'is in <code>docs/neetlive/appendix/</code> in the repository; it is generated by <code>tools/make_inventory.py</code> and ' \
               're-run in the NeetLive copy after every gate.</p></div>'
    html = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>NeetLive.ai build guide</title>' \
           f'<style>{CSS}</style></head><body>{cover}{contents}{"".join(parts)}</body></html>'
    HTML.write_text(html, encoding='utf-8')
    body, _ = to_html(ASK)
    head = '<div style="background:#0B122B;border-radius:4mm;padding:6mm 8mm;margin-bottom:6mm">' \
           '<img src="../brand/logo_wide_transparent.png" alt="Neetlive.ai" style="width:60mm;border:0;margin:0"></div>'
    body = body.replace('src="brand/', 'src="../brand/')
    ASK_HTML.write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>NeetLive: for the JeeLive app agent</title>'
                        f'<style>{CSS}</style></head><body>{head}{body}</body></html>',
                        encoding='utf-8')


async def pdf():
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        page = await browser.new_page()
        for src, out in ((HTML, PDF), (ASK_HTML, ASK_PDF)):
            await page.goto(src.as_uri(), wait_until='load')
            await page.wait_for_timeout(800)
            await page.pdf(path=str(out), format='A4', print_background=True, display_header_footer=True,
                           header_template='<div></div>', footer_template=FOOTER,
                           margin={'top': '16mm', 'bottom': '18mm', 'left': '15mm', 'right': '15mm'})
        await browser.close()
    ASK_HTML.unlink()


if __name__ == '__main__':
    build()
    asyncio.run(pdf())
    print(f'book: {HTML.name}, {PDF.name} ({PDF.stat().st_size // 1024} KB), {ASK_PDF.name} ({ASK_PDF.stat().st_size // 1024} KB)')
