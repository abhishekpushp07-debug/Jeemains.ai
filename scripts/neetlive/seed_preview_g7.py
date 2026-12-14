"""TEST-ONLY (NeetLive Phase 74, REQ-390): the preview's G7 fixtures for root's independent G7 check. TEST data only; idempotent.
- High Chance: the four subject switches are global (no TEST-account mode; chapter-wise has one but stays Off), so the TEST Botany list is
  made through the owner's real upload ("Machine se kaato") and Botany stays Off. It is checked through the owner path: a closed subject's
  list is shown to the owner only (Super Admin > High Chance > Botany; GET /api/high-chance/subjects/Botany/questions as the owner).
- Score 650: not made. A Live mock is an open paper with a fixed id (s200-BL-01-r1) that any signed-in student can start, and the series
  switch is global, so it cannot be kept to TEST accounts. That lane is checked on an isolated database (tests/g7_s650_iso66.py).
Run:    cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/seed_preview_g7.py
Remove: cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/seed_preview_g7.py --remove
"""
import hashlib, math, os, sys, time
import fitz
sys.path.insert(0, os.path.dirname(__file__))
from seed_preview_g4 import unwrap  # noqa: E402
from seed_preview_g5 import DB, owner, student  # noqa: E402

TITLE = 'TEST G7 High Chance Botany (fixture)'
ADMIN = '/api/admin/high-chance/neet-ug'
SUBJ = ('Physics', 'Chemistry', 'Botany', 'Zoology')
HEAD, FOOT = 25, 830


def mcq(y, label, text, opts):
    return [(60, y, label), (200, y, 'Single-correct MCQ'), (60, y + 20, text),
            (60, y + 45, 'A'), (80, y + 45, opts[0]), (300, y + 45, 'B'), (320, y + 45, opts[1]),
            (60, y + 65, 'C'), (80, y + 65, opts[2]), (300, y + 65, 'D'), (320, y + 65, opts[3])]


def solution(label, text, answer):
    return [(60, HEAD, 'Worked solution'), (60, 80, label), (60, 100, text), (60, 130, 'Answer'), (60, 145, answer)]


BOOK = [
    [(60, HEAD, 'TEST G7 High Chance Botany')] + mcq(80, 'BOT-001', 'TEST G7 Which kingdom has cell walls of chitin?', ['Monera', 'Fungi', 'Plantae', 'Protista'])
    + mcq(220, 'BOT-002', 'TEST G7 Bryophytes are called the amphibians of', ['the sea', 'plant kingdom', 'the desert', 'the air']),
    [(60, HEAD, 'TEST G7 High Chance Botany'), (60, 80, 'UNIT 3'), (60, 95, 'Cell Structure and Function')]
    + mcq(130, 'BOT-003', 'TEST G7 The powerhouse of the cell is the', ['ribosome', 'nucleus', 'mitochondrion', 'vacuole'])
    + mcq(260, 'ZOO-001', 'TEST G7 A Zoology question inside the Botany PDF', ['a', 'b', 'c', 'd']),
    [(60, HEAD, 'TEST G7 Answer key'), (60, 80, 'QUESTION'), (200, 80, 'KEY'), (300, 80, 'RESULT'), (450, 80, 'PAGE'),
     (60, 100, 'BOT-001'), (200, 100, 'B'), (300, 100, 'Fungi'), (450, 100, '4'), (60, 120, 'BOT-002'), (200, 120, 'B'), (300, 120, 'plant kingdom'), (450, 120, '5'),
     (60, 140, 'BOT-003'), (200, 140, 'C'), (300, 140, 'mitochondrion'), (450, 140, '6'), (60, 160, 'ZOO-001'), (200, 160, 'A'), (300, 160, 'a'), (450, 160, '7')],
    solution('BOT-001', 'TEST G7 Fungi have chitin.', '(B) Fungi'),
    solution('BOT-002', 'TEST G7 They need water for fertilisation.', '(B) plant kingdom'),
    solution('BOT-003', 'TEST G7 Mitochondria make ATP.', '(C) mitochondrion'),
    solution('ZOO-001', 'TEST G7 zoology.', '(A) a'),
    [(60, HEAD, 'Question index'), (60, 80, 'UNIT 1 · Plant Kingdom'), (60, 100, '001'), (100, 100, '002'), (60, 140, 'UNIT 3 · Cell: The Unit of Life'), (60, 160, '003')],
]


def book_pdf():
    doc = fitz.open()
    for i, lines in enumerate(BOOK, 1):
        p = doc.new_page()
        for x, y, t in lines:
            p.insert_text((x, y), t, fontsize=10)
        p.insert_text((60, FOOT), f'TEST G7 page {i}', fontsize=8)
    raw = doc.tobytes()
    doc.close()
    return raw


def shut(o):
    d = unwrap(o.get(ADMIN))
    return {s['name']: s['open'] for s in d['subjects']}, d


def make_book(o):
    row = DB.tejas_books.find_one({'payload.title': TITLE, 'removed': False}) or DB.tejas_books.find_one({'title': TITLE, 'removed': False})
    if row:
        return row['_id']
    raw = book_pdf()
    r = o.post('/api/admin/books', json={'filename': TITLE + '.pdf', 'title': TITLE, 'sha256': hashlib.sha256(raw).hexdigest(), 'size': len(raw), 'edition': '',
                                         'rights_confirmed': True, 'section_id': 'neet-ug:mocks', 'high_chance': 'Botany', 'hc_whole': True, 'hc_reader': 'machine'})
    assert r.status_code == 200, r.text[:300]
    b = unwrap(r)
    ch = b['chunk_size']
    for n in range(math.ceil(len(raw) / ch)):
        part = raw[n * ch:(n + 1) * ch]
        pr = o.put(f"/api/admin/books/{b['id']}/parts/{n}", params={'sha256': hashlib.sha256(part).hexdigest()}, content=part, headers={'content-type': 'application/octet-stream'})
        assert pr.status_code == 200, pr.text[:300]
    assert o.post(f"/api/admin/books/{b['id']}/complete").status_code == 200
    return b['id']


def main():
    o = owner()
    before, _ = shut(o)
    assert not any(before.values()), f'a High Chance subject is open on the preview: {before}'
    if '--remove' in sys.argv:
        for row in DB.tejas_books.find({'$or': [{'payload.title': TITLE}, {'title': TITLE}], 'removed': False}, {'_id': 1}):
            r = o.post(f"{ADMIN}/pdfs/book/{row['_id']}/remove", json={'expected_revision': shut(o)[1]['revision']})
            print('removed', row['_id'], r.status_code, unwrap(r).get('message', r.text[:160]) if r.status_code != 200 else '')
        print('subjects', shut(o)[0])
        return
    bid = make_book(o)
    for _ in range(120):
        st = DB.tejas_books.find_one({'_id': bid})['state']
        if st in ('published', 'failed', 'held'):
            break
        time.sleep(1)
    items = list(DB.tejas_hc_items.find({'import_id': bid, 'removed': False}, {'_id': 0, 'source_label': 1, 'chapter': 1, 'question.answer': 1}).sort('position', 1))
    held = [h.get('label') for h in DB.tejas_hc_held.find({'book_id': bid})]
    print('book', bid, 'state', st, 'items', [(i.get('source_label'), i['chapter'], i['question']['answer']) for i in items], 'held', held)
    lst = o.get('/api/high-chance/subjects/Botany/questions')
    print('owner path: Botany list', lst.status_code, len((unwrap(lst) or {}).get('items', [])), 'questions')
    outsider, _ = student('9000062999', '6299', None)
    print('non-TEST student: Botany list', outsider.get('/api/high-chance/subjects/Botany/questions').status_code,
          'bank open', {k: v['open'] for k, v in unwrap(outsider.get('/api/high-chance/bank', params={'exam': 'neet-ug'}))['subjects'].items()})
    after, d = shut(o)
    print('switches', after, 'chapter-wise', d.get('chapterwise'))
    assert not any(after.values())


if __name__ == '__main__':
    main()
