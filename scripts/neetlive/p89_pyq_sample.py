"""TEST-ONLY (NeetLive Phase 90 D/E, JRN-427): the owner card's 10 sample PYQ pages with the TEST scope On, signed out, as no-JS HTML:
each key = the paper's current ledger key, no JEE / IIT / JoSAA / BITSAT / Maths / exam-shift word, no phone, no id; with "TEST: Google pages" On they
are in the PYQ sitemap and indexable; the scope Off again -> gone (404, empty sitemap). Real switches are never touched.
Run: cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/p89_pyq_sample.py"""
import html
import os
import re
import sys

import httpx
from pymongo import MongoClient

sys.path.insert(0, '/app/backend')
from tejas.seo_pyq_neet import EXAM_SHIFT  # noqa: E402

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
WORDS = re.compile(r'\b(JEE|IIT|JoSAA|BITSAT|COMEDK|Maths|Mathematics)\b', re.I)
PHONE = re.compile(r'(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)')
UUID = re.compile(r'\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b', re.I)
RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append(bool(ok))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f' :: {str(detail)[:300]}'))


def main():
    db = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
    own = httpx.Client(base_url=BASE, timeout=60)
    own.post('/api/auth/login', json={'email': os.environ['ADMIN_EMAIL'], 'password': os.environ['ADMIN_PASSWORD']}).raise_for_status()
    anon = httpx.Client(base_url=BASE, timeout=60)
    real0 = own.get('/api/admin/seo/neet').json()['data']['switches']
    check('real switches Off before (never touched here)', real0 == {'google_pages': False, 'pyq': False}, real0)
    try:
        own.put('/api/admin/seo/test-scope', json={'pyq': True, 'google_pages': True}).raise_for_status()
        v = own.get('/api/admin/seo/neet').json()['data']
        sample = v['sample']
        check('the owner card gives 10 sample pages, all TEST', len(sample) == 10 and all(s['test'] for s in sample), [(s['path'], s['test']) for s in sample])
        sm = anon.get('/api/pages/neet-ug/pyq/sitemap.xml').text
        bad = []
        for s in sample:
            year, n = re.fullmatch(r'/neet-ug/pyq/(\d{4})/q(\d+)', s['path']).groups()
            r = anon.get('/api/pages' + s['path'])
            p = db.tejas_sets.find_one({'exam': 'NEET UG', 'test_kind': 'pyq', 'status': 'published', 'pyq_year': int(year)}, sort=[('published_at', -1)])
            q = next(x for x in p['questions'] if str(x['number']) == n)
            want = sorted(q['accepted_answers'] if q.get('disposition') == 'multiple_accepted' else [q['answer']])
            text = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>', ' ', r.text)))
            head = (re.search(r'<title>([^<]*)', r.text).group(1) + ' ' + (re.search(r'name="description" content="([^"]*)', r.text) or [None, ''])[1])
            probs = []
            if r.status_code != 200:
                probs.append(r.status_code)
            if 'Answer: ' + ' or '.join(f'({k})' for k in want) not in r.text:
                probs.append(('key', want))
            for rx in (WORDS, EXAM_SHIFT, PHONE, UUID):
                if rx.search(text + ' ' + head):
                    probs.append(rx.search(text + ' ' + head).group(0))
            if 'noindex' in r.text or f'https://neetlive.ai{s["path"]}</loc>' not in sm:
                probs.append('index / sitemap')
            if probs:
                bad.append((s['path'], probs))
        check('JRN-427: 10 sample pages: 200, the key = the paper\'s current ledger key, indexable and in the sitemap', not [b for b in bad if any(p in ('index / sitemap',) or isinstance(p, (int, tuple)) for p in b[1])], bad)
        check('JRN-427: 10 sample pages: no JEE / exam-shift word, phone or id (text, title, description)', not [b for b in bad if any(isinstance(p, str) and p != 'index / sitemap' for p in b[1])], bad)
    finally:
        own.put('/api/admin/seo/test-scope', json={'pyq': False, 'google_pages': False}).raise_for_status()
    sm = anon.get('/api/pages/neet-ug/pyq/sitemap.xml').text
    gone = anon.get('/api/pages/neet-ug/pyq/2024/q1').status_code
    check('JRN-427: TEST scope Off again -> the pages 404 and the sitemap is empty', '<loc>' not in sm and gone == 404, (gone, sm[:120]))
    check('real switches still Off', own.get('/api/admin/seo/neet').json()['data']['switches'] == real0)
    print(f'TOTAL {len(RESULTS)} PASS {sum(RESULTS)} FAIL {len(RESULTS) - sum(RESULTS)}')


if __name__ == '__main__':
    main()
