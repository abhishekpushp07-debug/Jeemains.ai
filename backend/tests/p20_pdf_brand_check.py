"""TEST-ONLY (Phase 20 tester): render the analysis PDF + share picture from a disposable-DB TEST attempt; scan PDF text for JeeLive names."""
import asyncio, os, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_fixture195 as F  # noqa: E402
from book_publishing_iso170 import H  # noqa: E402

async def main():
    import fitz
    from tejas import analysis_pdf
    f = await F.build()
    r, an = await F.analysis(f['hero'], f['hero_attempt'])
    doc = fitz.open(stream=analysis_pdf.render(an, {'mine': [], 'previous': None}), filetype='pdf')
    txt = '\n'.join(p.get_text() for p in doc)
    print('pages', len(doc), 'file', analysis_pdf.file_name(an))
    print('jeelive hits', re.findall(r'.{0,30}jee ?live.{0,30}', txt, re.I)[:5])
    print('neetlive count', len(re.findall('NeetLive', txt)), 'footer sample', [l for l in doc[-1].get_text().split('\n') if 'eet' in l][:3])
    png = analysis_pdf.share_png(an); Path('/tmp/p20_share.png').write_bytes(png); print('share bytes', len(png))

async def run():
    try:
        await main()
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)
asyncio.run(run())
