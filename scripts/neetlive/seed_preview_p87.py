"""TEST-ONLY (NeetLive Phase 87, G10 I): the preview's fixtures for root's independent check of the NEET PYQ pages and NEET Guides.
- One TEST NEET PYQ paper "TEST NEET UG PYQ 2024 (Phase 87 fixture)" (12 questions, 3 a subject): 8 pass the check, 4 are held
  (no key, dropped, options missing, and one on "Roke gaye sawaal" by the owner's hold). Q1 has $…$ maths, Q4 Hindi text, Q3 its own solution,
  Q9 two accepted keys. Its title starts "TEST", so only the TEST-scope switch opens it; the real switches stay Off.
- Three TEST guides: "test-p87-neet-mock-plan" (.md, published), "test-p87-draft-note" (draft) and "test-p87-docx-hindi" (from a .docx with
  2 pictures in Emergent storage under neetlive/guides/pics, 1 table and a Hindi paragraph; published).
- Upload files for JRN-415 in /app/memory/neetlive/fixtures/: p87_upload.md, p87_upload.docx, p87_broken.pdf.
Run:    cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/seed_preview_p87.py
Remove: ... seed_preview_p87.py --remove   (also turns the TEST scope Off)
"""
import asyncio
import io
import os
import sys
import time

sys.path.insert(0, '/app/backend')
from tejas import guides as GD  # noqa: E402
from tejas.db import db  # noqa: E402

PID, TITLE, YEAR = 'TEST-p87-neet-pyq-2024', 'TEST NEET UG PYQ 2024 (Phase 87 fixture)', 2024
OUT = '/app/memory/neetlive/fixtures'
SLUGS = ['test-p87-neet-mock-plan', 'test-p87-draft-note', 'test-p87-docx-hindi']
O = {'A': 'TEST option one', 'B': 'TEST option two', 'C': 'TEST option three', 'D': 'TEST option four'}
ROWS = [  # (subject, text, answer, extra)
    ('Physics', 'TEST P87 Physics: a body starts from rest; with $v = u + at$, which option gives its speed after 2 s?', 'B', {}),
    ('Physics', 'TEST P87 Physics: this question has no answer key yet in the paper.', '', {}),
    ('Physics', 'TEST P87 Physics: a 2 kg mass is pushed with 10 N. Its acceleration is?', 'C',
     {'solution_kind': 'supplied_worked', 'solution': 'TEST own solution: using $F = ma$, a = 10 / 2 = 5 m/s^2.'}),
    ('Chemistry', 'TEST P87 Chemistry (हिंदी): निम्न में से कौन सा उत्कृष्ट गैस है? Which of these is a noble gas?', 'A', {}),
    ('Chemistry', 'TEST P87 Chemistry: this question was dropped from the paper by the key.', 'B', {'disposition': 'dropped'}),
    ('Chemistry', 'TEST P87 Chemistry: the pH of a neutral solution at 25 C is?', 'D', {}),
    ('Botany', 'TEST P87 Botany: the site of photosynthesis in a plant cell is?', 'B', {}),
    ('Botany', 'TEST P87 Botany: this question is held back by the owner (Roke gaye sawaal).', 'A', {}),
    ('Botany', 'TEST P87 Botany: two options are accepted by the answer key here.', 'A', {'disposition': 'multiple_accepted', 'accepted_answers': ['A', 'C']}),
    ('Zoology', 'TEST P87 Zoology: the functional unit of the kidney is?', 'A', {}),
    ('Zoology', 'TEST P87 Zoology: this question has only three options.', 'B', {'options': {'A': 'one', 'B': 'two', 'C': 'three', 'D': ''}}),
    ('Zoology', 'TEST P87 Zoology: the number of chambers in a human heart is?', 'C', {}),
]


def paper():
    qs = []
    for i, (sub, text, ans, extra) in enumerate(ROWS, 1):
        q = {'id': f'{PID}-q{i}', 'number': str(i), 'type': 'mcq', 'subject': sub, 'section': sub, 'chapter': '', 'text': text, 'options': dict(O),
             'answer': ans, 'solution': '', 'solution_kind': 'answer_key_only', 'render_mode': 'written', 'q_refs': [], 's_refs': [], 'approved': True,
             'issues': [], 'disposition': 'standard', 'accepted_answers': [], 'accessible_text': text}
        q.update(extra)
        qs.append(q)
    t = time.time()
    return {'id': PID, 'title': TITLE, 'display_title': TITLE, 'exam': 'NEET UG', 'status': 'published', 'test_kind': 'pyq', 'catalog_section_id': 'neet-ug:pyq',
            'pyq_year': YEAR, 'pyq_date': '', 'pyq_shift': 0, 'written': True, 'source': 'TEST', 'version': 1, 'revision': 1, 'audience': 'all',
            'allowed_emails': [], 'allowed_phones': [], 'expires': '', 'live_enabled': True, 'full_length': False, 'master_pyq': False, 'catalog_order': 98,
            'rules': {'correct': 4, 'incorrect': -1, 'unattempted': 0}, 'questions': qs, 'created_at': t, 'published_at': t, 'updated_at': t}


def picture(colour, label):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (320, 160), colour)
    ImageDraw.Draw(im).text((16, 64), label, fill='white')
    b = io.BytesIO(); im.save(b, 'PNG')
    return b.getvalue()


def make_docx():
    import docx
    d = docx.Document()
    d.add_heading('TEST P87: NEET UG Biology revision table', level=1)
    d.add_paragraph('TEST guide made from a Word file: two pictures, one table and a Hindi paragraph, for the Phase 87 fidelity check.')
    d.add_picture(io.BytesIO(picture('#0d5c4a', 'TEST picture 1')))
    d.add_heading('Subjects at a glance', level=2)
    t = d.add_table(rows=3, cols=2)
    for r, (a, b) in enumerate([('Subject', 'Questions'), ('Botany', '45'), ('Zoology', '45')]):
        t.cell(r, 0).text, t.cell(r, 1).text = a, b
    d.add_paragraph('हिंदी अनुच्छेद: नियमित अभ्यास से NEET की तैयारी मज़बूत होती है। रोज़ एक मॉक टेस्ट दें।')
    d.add_picture(io.BytesIO(picture('#7a3e12', 'TEST picture 2')))
    d.add_paragraph('slug: test-p87-docx-hindi')
    b = io.BytesIO(); d.save(b)
    return b.getvalue()


MD = """slug: test-p87-neet-mock-plan
kicker: TEST NEET GUIDES
# TEST P87: a four-week NEET UG mock plan
TEST guide: sit one full NEET UG mock a week, then read every wrong answer the same day.
## Week by week
- Week 1: Physics and Chemistry basics
- Week 2: Botany and Zoology NCERT lines
1. Sit the mock
2. Mark every mistake
"""
DRAFT = """slug: test-p87-draft-note
# TEST P87: a draft note that must not be public
TEST draft guide: it stays a draft, so /guides never lists it.
"""


async def save_guide(text, publish):
    meta, blocks = GD.parse(text)
    t = time.time()
    await GD.guides.update_one({'_id': meta['slug']}, {'$set': {**meta, 'blocks': blocks, 'source': text, 'status': 'published' if publish else 'draft',
                               'updated_at': t, 'by': 'TEST-p87', 'deleted_at': None, 'created_at': t, 'published_at': t if publish else None}}, upsert=True)
    return meta['slug']


async def seed():
    await GD.guides.delete_many({'_id': {'$regex': '^test-p87-'}})   # back to the seeded three (a tester's upload goes)
    await db.tejas_sets.replace_one({'id': PID}, paper(), upsert=True)   # key version 1 again
    await db.tejas_set_versions.delete_many({'set_id': PID})
    await db.tejas_seo_holds.delete_many({'_id': {'$regex': f'^{PID}:'}})
    await db.tejas_seo_holds.update_one({'_id': f'{PID}:{PID}-q8'}, {'$set': {'by': 'TEST-p87', 'at': time.time()}}, upsert=True)
    data = make_docx()
    found = {}
    text = GD.docx_markdown(data, lambda sha, ext, raw: found.setdefault(sha, (ext, raw)))
    text = 'slug: test-p87-docx-hindi\nkicker: TEST NEET GUIDES\n' + text.replace('slug: test-p87-docx-hindi', '')
    for sha, (ext, raw) in found.items():
        GD.put_pic(sha, ext, raw)
        await GD.pics.update_one({'_id': sha}, {'$setOnInsert': {'path': GD.pic_path(sha, ext), 'type': ext, 'size': len(raw), 'at': time.time(), 'by': 'TEST-p87'}}, upsert=True)
    print('guides:', await save_guide(MD, True), await save_guide(DRAFT, False), await save_guide(text, True), '| docx pictures stored:', len(found))
    os.makedirs(OUT, exist_ok=True)
    open(f'{OUT}/p87_upload.docx', 'wb').write(data)
    open(f'{OUT}/p87_upload.md', 'w').write(MD.replace('test-p87-neet-mock-plan', 'test-p87-upload-md').replace('a four-week', 'an uploaded four-week'))
    open(f'{OUT}/p87_broken.pdf', 'wb').write(b'%PDF-1.4 TEST broken file\n')
    print('paper:', PID, '12 questions (8 ready, 4 held) · upload files in', OUT)


async def remove():
    await db.tejas_sets.delete_one({'id': PID})
    await db.tejas_set_versions.delete_many({'set_id': PID})
    await db.tejas_seo_holds.delete_many({'_id': {'$regex': f'^{PID}:'}})
    await GD.guides.delete_many({'_id': {'$regex': '^test-p87-'}})   # every TEST guide, also one a tester uploaded under its own slug
    await GD.guides.delete_many({'_id': {'$in': SLUGS + ['test-p87-upload-md', 'test-p87-pasted', 'test-p87-pasted-draft', 'test-p87-neet-ug-biology-revision-table']}})
    await db.tejas_site_flags.update_one({'_id': 'seo_test'}, {'$set': {'pyq': False, 'google_pages': False, 'by': 'TEST-p87-remove'}}, upsert=True)
    print('removed: paper, holds, TEST guides; TEST scope Off (guide pictures stay in storage by hash, unaddressed once their guides are gone)')


if __name__ == '__main__':
    asyncio.run(remove() if '--remove' in sys.argv else seed())
