"""TEST-ONLY (NeetLive Phase 42, REQ-350): the preview's G4 fixtures, through the owner's own API on the preview (TEST data only).
- keeps TEST_NEET_FIXTURE_MOCK_1 (made by seed_preview_neet_mock.py; only checked here)
- one TEST Draft mock: the base TEST NEET book uploaded and read (cut into questions), not Live
- one TEST PYQ 2025 Live: written + pasted (180 MCQ, key "ABCD"[(n−1) mod 4]) and set Live
- Chapter-wise stays Off (checked, never switched)
Idempotent (found by title). Run: cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/seed_preview_g4.py [--remove]
"""
import hashlib, os, sys, time
import httpx
from pymongo import MongoClient
sys.path.insert(0, '/app/backend/tests')
from neet_pdf_maker33 import make  # noqa: E402

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
DRAFT, PYQ = 'TEST NEET G4 Draft mock (fixture)', 'TEST NEET UG PYQ 2025 (fixture)'
SUBJ = ['Physics', 'Chemistry', 'Botany', 'Zoology']


def unwrap(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j


def paper():
    out = []
    for i, s in enumerate(SUBJ):
        out.append(s)
        for n in range(i * 45 + 1, i * 45 + 46):
            out += [f'{n}. TEST NEET 2025 {s} question {n}: choose the keyed option.', '(1) first', '(2) second', '(3) third', '(4) fourth']
    out.append('Answer Key')
    out.append('  '.join(f'{n}. ({(n - 1) % 4 + 1})' for n in range(1, 181)))
    return '\n'.join(out)


def draft(c):
    b = DB.tejas_books.find_one({'payload.title': DRAFT, 'removed': False})
    if not b:
        raw, _ = make('base')
        r = c.post('/api/admin/books', json={'filename': 'TEST_NEET_G4_draft.pdf', 'title': DRAFT, 'sha256': hashlib.sha256(raw).hexdigest(), 'size': len(raw),
                                             'rights_confirmed': True, 'section_id': 'neet-ug:mocks'})
        up = unwrap(r); assert r.status_code == 200, r.text[:300]
        for n in range(-(-len(raw) // up['chunk_size'])):
            part = raw[n * up['chunk_size']:(n + 1) * up['chunk_size']]
            assert c.put(f"/api/admin/books/{up['id']}/parts/{n}", params={'sha256': hashlib.sha256(part).hexdigest()}, content=part,
                         headers={'content-type': 'application/octet-stream'}).status_code == 200
        assert c.post(f"/api/admin/books/{up['id']}/complete").status_code in (200, 202)
        bid = up['id']
    else:
        bid = b['_id']
    for _ in range(120):
        b = DB.tejas_books.find_one({'_id': bid})
        if b['state'] in ('ready', 'attention_needed', 'failed'):
            break
        time.sleep(2)
    m = DB.tejas_book_mocks.find_one({'book_id': bid})
    return {'book': bid, 'book_state': b['state'], 'mock': m and m['_id'], 'mock_state': m and m.get('state'), 'questions': m and len(m.get('questions') or [])}


def pyq(c):
    s = DB.tejas_sets.find_one({'title': PYQ, 'archived': {'$ne': True}})
    if not s:
        r = c.post('/api/admin/master/types/neet-ug:pyq/written', json={'title': PYQ, 'year': 2025}); assert r.status_code == 200, r.text[:300]
        sid = unwrap(r)['id']
        r = c.post(f'/api/admin/master/written/{sid}/paste', json={'text': paper()}); assert r.status_code == 200, r.text[:300]
    else:
        sid = s['id']
    if DB.tejas_sets.find_one({'id': sid})['status'] != 'published':
        r = c.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': sid}], 'to': 'live'}); assert r.status_code == 200, r.text[:300]
        for _ in range(30):
            if DB.tejas_sets.find_one({'id': sid})['status'] == 'published':
                break
            time.sleep(1)
    s = DB.tejas_sets.find_one({'id': sid})
    return {'set': sid, 'status': s['status'], 'questions': len(s['questions']), 'year': s.get('year')}


def main():
    c = httpx.Client(base_url=BASE, timeout=120)
    r = c.post('/api/auth/login', json={'email': os.environ['ADMIN_EMAIL'], 'password': os.environ['ADMIN_PASSWORD']}); assert r.status_code == 200, r.status_code
    if '--remove' in sys.argv:
        ids = [s['id'] for s in DB.tejas_sets.find({'title': PYQ, 'archived': {'$ne': True}})]
        print('archive pyq', c.post('/api/admin/library/archive', json={'ids': ids}).status_code if ids else 'none')
        for b in DB.tejas_books.find({'payload.title': DRAFT, 'removed': False, 'archived': {'$ne': True}}):
            print('dismiss draft', c.post(f"/api/admin/master/uploads/book/{b['_id']}/dismiss").status_code)
        return
    fx = DB.tejas_sets.find_one({'id': 'TEST_NEET_FIXTURE_MOCK_1'}, {'status': 1})
    sec = DB.tejas_catalog_sections.find_one({'id': 'neet-ug:chapters'}, {'hidden': 1, 'shown': 1}) or {}
    print('fixture mock', fx and fx['status'])
    print('draft', draft(c))
    print('pyq', pyq(c))
    print('chapter-wise', {k: sec.get(k) for k in ('hidden', 'shown')})


if __name__ == '__main__':
    main()
