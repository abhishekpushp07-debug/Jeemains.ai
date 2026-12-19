"""TEST-ONLY Phase 34 (root's storage question): every NeetLive storage request stays under its own root `neetlive/`.
No network: the storage session is replaced by a recorder. Run: cd /app/backend && set -a && . ./.env && set +a && python tests/storage_root_iso34.py
"""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv  # noqa: E402
load_dotenv(Path(__file__).resolve().parents[1] / '.env')   # the site's own STORAGE_ROOT, loaded as server.py loads it
import tejas_storage as S  # noqa: E402
from tejas import exam_site  # noqa: E402

RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f' :: {detail}'), flush=True)


class Rec:
    def __init__(self): self.urls = []

    def request(self, method, url, **kw):
        self.urls.append(url)
        class R:  # noqa: D401
            status_code, content, text, ok, headers = 200, b'ok', 'ok', True, {}
            def json(self): return {'path': url.split('/objects/', 1)[1]}
            def raise_for_status(self): pass
        return R()


def main():
    rec = Rec(); S._session = lambda: rec; S.init_storage = lambda force=False: 'TEST-KEY'
    check('NeetLive site names its storage root neetlive (site.json)', exam_site.SITE.get('storage_root') == 'neetlive', exam_site.SITE.get('storage_root'))
    check('this pod runs with STORAGE_ROOT=neetlive', S.STORAGE_ROOT == 'neetlive', S.STORAGE_ROOT)
    # Phase 114: NeetLive uses Supabase first when its settings are complete; Emergent (rooted under neetlive/) is the safety net checked here
    check('Supabase follows the settings on NeetLive (on only with URL, key and SUPABASE_BUCKET; no derived bucket name)', S.configured() == (S.setup_problem() is None) and (S.configured() or S.bucket_name() == (os.environ.get('SUPABASE_BUCKET') or '').strip()))
    for path in ('jeelive/books/TEST/original.pdf', 'jeelive/books/TEST/crops/x.png', 'jeemains/smart/TEST.pdf', 'tejas/files/TEST.png'):
        S.request('PUT', path, b'x', 'application/octet-stream')
        check(f'a write of "{path}" lands under neetlive/ (key neetlive/{path})', rec.urls[-1].endswith('/objects/neetlive/' + path), rec.urls[-1])
    S.request('GET', 'neetlive/jeelive/books/TEST/original.pdf')
    check('a stored reference (already rooted) is read where it was written, never re-rooted', rec.urls[-1].endswith('/objects/neetlive/jeelive/books/TEST/original.pdf'), rec.urls[-1])
    check('the storage health object sits under neetlive/', S.HEALTH_PATH.startswith('neetlive/'), S.HEALTH_PATH)
    n = len(rec.urls); saved = S.STORAGE_ROOT
    try:
        S.STORAGE_ROOT = ''
        try:
            S.request('PUT', 'jeelive/books/TEST/original.pdf', b'x'); refused = False
        except S.StorageError as e:
            refused = 'Storage is closed' in str(e)
        check('with STORAGE_ROOT missing, NeetLive refuses at once (nothing reaches the shared top level)', refused and len(rec.urls) == n, rec.urls[n:])
        site = dict(exam_site.SITE)
        exam_site.SITE.clear(); exam_site.SITE.update(exam_site.JEELIVE)
        S.request('PUT', 'jeelive/books/TEST/original.pdf', b'x')
        check('MACHINE default (JeeLive, no root) unchanged: writes its own top-level key', rec.urls[-1].endswith('/objects/jeelive/books/TEST/original.pdf'), rec.urls[-1])
        exam_site.SITE.clear(); exam_site.SITE.update(site)
    finally:
        S.STORAGE_ROOT = saved
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}')


main()
