"""JLive Command feed handoff pack: one PDF from README, CONTRACT and the two messages (9 Dec 2026).
Run from /app:  PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python3 docs/jlive_command_feed/tools/make_pack.py
Writes docs/jlive_command_feed/JLive_Command_Feed_Handoff.pdf. Reads only the pack's own files; dev machine only, never a build step."""
import asyncio
from pathlib import Path

import markdown
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
PARTS = ['README.md', 'CONTRACT.md', 'MESSAGE_FOR_DASHBOARD.md', 'MESSAGE_FOR_APP.md']
PDF = ROOT / 'JLive_Command_Feed_Handoff.pdf'
CSS = """
@page { size: A4; margin: 15mm 14mm 16mm 14mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: 'DejaVu Sans', Arial, sans-serif; color: #111827; font-size: 9.6pt; line-height: 1.5; margin: 0; }
section { page-break-before: always; } section:first-of-type { page-break-before: auto; }
h1 { font-size: 18pt; color: #9F1239; margin: 0 0 4mm; padding-bottom: 2mm; border-bottom: 1.6mm solid #FECDD3; line-height: 1.2; }
h2 { font-size: 12.5pt; color: #881337; margin: 6mm 0 2mm; page-break-after: avoid; }
p, li { margin: 1.2mm 0; } ul, ol { padding-left: 6mm; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8.2pt; background: #FFF1F2; padding: .2mm 1mm; border-radius: 1mm; overflow-wrap: anywhere; }
pre { background: #1F2937; color: #F9FAFB; padding: 3mm; border-radius: 2mm; white-space: pre-wrap; font-size: 8pt; }
pre code { background: none; color: inherit; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 2mm 0 3mm; font-size: 8.4pt; page-break-inside: auto; }
th, td { border: 1px solid #FBCFE8; padding: 1.4mm 2mm; vertical-align: top; text-align: left; overflow-wrap: anywhere; }
th { background: #FFE4E6; }
th:first-child, td:first-child { overflow-wrap: normal; word-break: normal; min-width: 24mm; }
tr { page-break-inside: avoid; }
"""


def html():
    body = ''.join(f'<section>{markdown.markdown((ROOT / p).read_text(), extensions=["tables", "fenced_code"])}</section>' for p in PARTS)
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        page = await b.new_page()
        await page.set_content(html(), wait_until='load')
        await page.pdf(path=str(PDF), format='A4', print_background=True, display_header_footer=True,
                       header_template='<span></span>',
                       footer_template='<div style="font-size:7pt;width:100%;text-align:center;color:#9CA3AF">JLive Command feed · jeelive.ceo.execution.v1 · '
                                       '<span class="pageNumber"></span> / <span class="totalPages"></span></div>',
                       margin={'top': '15mm', 'bottom': '16mm', 'left': '14mm', 'right': '14mm'})
        await b.close()
    print(PDF, PDF.stat().st_size)


asyncio.run(main())
