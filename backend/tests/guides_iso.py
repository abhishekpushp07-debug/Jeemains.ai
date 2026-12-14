"""TEST-ONLY (5 Dec, JEE Guides): the guides API end to end on the real app bound to a disposable DB (tests/book_publishing_iso170
harness: every tejas Mongo handle patched, none left on the real DB). Owner, reviewer and signed-out callers; the DB is dropped at the
end. Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/guides_iso.py
"""
import asyncio
import io
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, client, mkstaff  # noqa: E402
from tejas import guides as G  # noqa: E402

PASS, FAIL = [], []
A = """slug: test-mock-score-leak
description: TEST guide one description.
practice: Free JEE Main mock tests | /jee-main/free-mock-tests
practice: Bad link | javascript:alert(1)
# TEST Where your mock score leaks
First para with **bold** and [PYQ](/jee-main/pyq) and [x](javascript:alert(1)) and [ext](https://example.com/a) and <script>alert(1)</script>.
## Section two
- point one
- point two
1. step one
2. step two
Last para.
"""
B = "# TEST Two pass mock strategy\nPass one paragraph that explains the plan in a few words.\n"
SA, SB = 'test-mock-score-leak', 'test-two-pass-mock-strategy'


def check(name, ok, info=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(info)[:400]), flush=True)


def data(r):
    b = r.json()
    return b['data'] if isinstance(b, dict) and set(b) == {'data', 'error', 'meta'} else b


def segs(blocks):
    out = []
    for b in blocks:
        out += b.get('x', []) + [s for it in b.get('items', []) for s in it]
    return out


def word_file():
    import docx
    d = docx.Document()
    d.add_heading('TEST Word guide', level=1)
    p = d.add_paragraph('Plain words then '); p.add_run('bold part').bold = True
    d.add_heading('Part two', level=2)
    d.add_paragraph('an item', style='List Bullet')
    d.add_paragraph('a step', style='List Number')
    buf = io.BytesIO(); d.save(buf); return buf.getvalue()


async def main():
    check('no tejas handle left on the real DB', not H.leftover_real_handles(), H.leftover_real_handles())
    check('guides collection is on the test DB', G.guides.database.name == H.TEST_DB, G.guides.database.name)
    anon = client()
    own, _ = await mkstaff('owner', 'gd')
    rev, _ = await mkstaff('reviewer', 'gdr')

    r = await anon.get('/api/guides'); check('empty public list', r.status_code == 200 and data(r)['total'] == 0, r.text)
    r = await anon.get('/api/guides/sitemap.xml')
    check('empty sitemap is xml without urls', r.status_code == 200 and 'xml' in r.headers.get('content-type', '') and '<url>' not in r.text, r.text)
    for who, c, want in (('signed out', anon, (401, 403)), ('reviewer', rev, (403,))):
        r = await c.post('/api/admin/guides', json={'text': B, 'publish': True}); check(f'{who} cannot save', r.status_code in want, r.status_code)
        r = await c.get('/api/admin/guides'); check(f'{who} cannot list the desk', r.status_code in want, r.status_code)
        r = await c.put(f'/api/admin/guides/{SA}/status', json={'status': 'published'}); check(f'{who} cannot publish', r.status_code in want, r.status_code)
    r = await anon.get('/api/guides'); check('nothing saved by refused callers', data(r)['total'] == 0, r.text)

    r = await own.post('/api/admin/guides', json={'text': 'No heading at all, only a plain paragraph here.'})
    check('no "# heading" -> 422 with the fix', r.status_code == 422 and 'Heading' in r.text, r.text)
    r = await own.post('/api/admin/guides', json={'text': '# Only a heading line here\n'})
    check('heading only -> 422 asks for a paragraph', r.status_code == 422 and 'paragraph' in r.text, r.text)

    r = await own.post('/api/admin/guides', json={'text': A}); d = data(r)
    check('owner saves a draft', r.status_code == 200 and d['slug'] == SA and d['status'] == 'draft' and d['updated'] is False, r.text)
    r = await anon.get(f'/api/guides/{SA}'); check('a draft is not public', r.status_code == 404, r.status_code)
    r = await own.get('/api/admin/guides'); d = data(r)
    check('desk lists the draft', d['total'] == 1 and d['published'] == 0 and d['items'][0]['status'] == 'draft', d)
    r = await own.get(f'/api/admin/guides/{SA}'); g = data(r)
    s = segs(g['blocks'])
    check('bold kept as a bold segment', any(x['t'] == 'b' and x['v'] == 'bold' for x in s), s)
    check('site link kept', any(x['t'] == 'a' and x['href'] == '/jee-main/pyq' for x in s), s)
    check('https link kept', any(x['t'] == 'a' and x['href'] == 'https://example.com/a' for x in s), s)
    check('javascript: link becomes plain text', not any('javascript' in (x.get('href') or '') for x in s) and any(x == {'t': 's', 'v': 'x'} for x in s), s)
    check('<script> stays text, never markup', any('<script>alert(1)</script>' in x['v'] and x['t'] == 's' for x in s), s)
    check('practice keeps only the safe link', g['practice'] == [{'text': 'Free JEE Main mock tests', 'href': '/jee-main/free-mock-tests'}], g['practice'])
    check('meta: description, title, kicker', g['description'] == 'TEST guide one description.' and g['title'].endswith('| NeetLive.ai')
          and g['kicker'] == 'NEET GUIDES' and   # Phase 31 word map (was JEE GUIDES)
          g['h1'] == 'TEST Where your mock score leaks', g)
    kinds = [b['t'] for b in g['blocks']]
    check('blocks: p, h2, ul(2), ol(2), p', kinds == ['p', 'h2', 'ul', 'ol', 'p'] and len(g['blocks'][2]['items']) == 2 and len(g['blocks'][3]['items']) == 2, kinds)

    r = await own.put(f'/api/admin/guides/{SA}/status', json={'status': 'published'}); check('owner publishes', r.status_code == 200, r.text)
    r = await anon.get(f'/api/guides/{SA}'); p = data(r)
    check('published guide is public with blocks, no source', r.status_code == 200 and p['blocks'] == g['blocks'] and 'source' not in p and p['more'] == [], r.text[:300])
    r = await anon.get('/api/guides'); d = data(r)
    check('public list: 1, cards without blocks', d['total'] == 1 and 'blocks' not in d['items'][0], d)
    r = await anon.get('/api/guides?full=true'); d = data(r)
    check('full list carries blocks + practice for the build', d['items'][0]['blocks'] == g['blocks'] and d['items'][0]['practice'] == g['practice'], d)
    r = await anon.get('/api/guides/sitemap.xml')
    OWN_T = __import__('tejas.site', fromlist=['origin']).origin()  # NeetLive Phase 6: own host from FRONTEND_URL
    check('sitemap lists /guides and the guide', f'{OWN_T}/guides/{SA}</loc>' in r.text and f'{OWN_T}/guides</loc>' in r.text and '<lastmod>' in r.text, r.text)

    r = await own.post('/api/admin/guides', json={'text': B, 'publish': True}); d = data(r)
    check('publish-on-save', r.status_code == 200 and d['slug'] == SB and d['status'] == 'published', r.text)
    r = await anon.get('/api/guides'); d = data(r)
    check('two public, newest first', d['total'] == 2 and d['items'][0]['slug'] == SB, [i['slug'] for i in d['items']])
    r = await anon.get(f'/api/guides/{SA}'); check('"more" links the other guide', [m['slug'] for m in data(r)['more']] == [SB], data(r)['more'])

    r = await own.post('/api/admin/guides', json={'text': A.replace('# TEST Where', '# TEST Updated where')}); d = data(r)
    check('same slug again updates and stays published', d['updated'] is True and d['status'] == 'published', d)
    r = await anon.get(f'/api/guides/{SA}'); check('public sees the update at once', data(r)['h1'] == 'TEST Updated where your mock score leaks', data(r)['h1'])

    r = await own.put(f'/api/admin/guides/{SB}/status', json={'status': 'draft'}); check('unpublish', r.status_code == 200, r.text)
    r = await anon.get(f'/api/guides/{SB}'); check('unpublished guide leaves the site', r.status_code == 404, r.status_code)
    r = await anon.get('/api/guides/sitemap.xml'); check('...and the sitemap', SB not in r.text and SA in r.text, r.text)

    r = await own.delete(f'/api/admin/guides/{SA}'); check('hide', r.status_code == 200, r.text)
    r = await anon.get(f'/api/guides/{SA}'); check('hidden guide is gone from the site', r.status_code == 404, r.status_code)
    r = await own.get('/api/admin/guides'); check('hidden guide leaves the desk', [i['slug'] for i in data(r)['items']] == [SB], data(r))
    raw = await H.TDB.tejas_guides.find_one({'_id': SA}); check('hide keeps the record (deleted_at)', raw and raw.get('deleted_at'), raw and raw.get('deleted_at'))
    r = await own.post('/api/admin/guides', json={'text': A}); d = data(r)
    check('saving a hidden slug again brings it back as a draft', d['status'] == 'draft' and d['updated'] is False, d)
    r = await own.delete('/api/admin/guides/no-such-guide'); check('hide unknown -> 404', r.status_code == 404, r.status_code)

    r = await anon.get('/api/guides/Bad_Slug!'); check('bad slug -> 422/404', r.status_code in (404, 422), r.status_code)
    r = await own.post('/api/admin/guides', json={'text': '# Big\n' + 'x ' * 85_000}); check('over 160 KB refused', r.status_code in (413, 422), r.status_code)

    r = await own.post('/api/admin/guides/docx', files={'file': ('g.docx', word_file(), 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')})
    t = data(r).get('text', '') if r.status_code == 200 else ''
    check('Word file -> article text', r.status_code == 200 and '# TEST Word guide' in t and '**bold part**' in t and '## Part two' in t and '- an item' in t and '1. a step' in t, r.text[:400])
    r2 = await own.post('/api/admin/guides', json={'text': t, 'publish': True}); check('Word text saves', r2.status_code == 200 and data(r2)['slug'] == 'test-word-guide', r2.text)
    r = await own.post('/api/admin/guides/docx', files={'file': ('bad.docx', b'not a word file at all', 'application/octet-stream')})
    check('broken Word file -> 422', r.status_code == 422, r.status_code)
    r = await rev.post('/api/admin/guides/docx', files={'file': ('g.docx', word_file(), 'application/octet-stream')}); check('reviewer cannot read Word files here', r.status_code == 403, r.status_code)
    n = await H.TDB.tejas_audit.count_documents({'resource': 'guide'}) if 'tejas_audit' in await H.TDB.list_collection_names() else -1
    print('audit rows', n, flush=True)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        check('suite ran to the end', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_book170_') and H.TEST_DB != os.environ.get('DB_NAME'):  # only this run's own throwaway DB
            await H.tdbmod.client.drop_database(H.TEST_DB)
            print('dropped', H.TEST_DB, flush=True)
    print(f'TOTAL PASS {len(PASS)} FAIL {len(FAIL)}', flush=True)
    sys.exit(1 if FAIL else 0)

asyncio.run(run())
