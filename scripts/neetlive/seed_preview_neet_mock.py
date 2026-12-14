"""TEST-ONLY preview fixture (root, Phase 32 follow-up): one Live 180-question NEET UG mock, 45 a subject, MCQ, keys A–D.
Written straight to the preview DB (the iso-suite insert shape); it never calls the publish route, so the studio publish hold stays ON.
Idempotent (fixed id; question ids are stable uuid5 values — the attempt engine needs UUID question ids). Remove: python scripts/neetlive/seed_preview_neet_mock.py --remove
Run: cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/seed_preview_neet_mock.py
"""
import asyncio, csv, sys, time, uuid
from pathlib import Path
sys.path.insert(0, '/app/backend')
from tejas import structure  # noqa: E402
from tejas.db import sets  # noqa: E402
from tejas.safety import HELD_CAPABILITIES, Capability  # noqa: E402

ID, TITLE = 'TEST_NEET_FIXTURE_MOCK_1', 'TEST NEET UG Full Mock (fixture)'
KEY = Path('/app/memory/neetlive/TEST_FIXTURE_NEET_MOCK_KEY.csv')
SUBJ = ['Physics', 'Chemistry', 'Botany', 'Zoology']
CH = {'Physics': ['Kinematics', 'Optics', 'Current Electricity'], 'Chemistry': ['Mole Concept', 'Chemical Bonding', 'Equilibrium'],
      'Botany': ['Cell Biology', 'Plant Physiology', 'Genetics'], 'Zoology': ['Human Physiology', 'Animal Kingdom', 'Evolution']}
RULES = {'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0, 'navigation': 'free', 'numeric_policy': 'integer_exact', 'solution_release': 'after_submit'}


def questions():
    out = []
    for n in range(180):
        s, ch = SUBJ[n // 45], CH[SUBJ[n // 45]][n % 3]
        out.append({'id': str(uuid.uuid5(uuid.NAMESPACE_URL, f'{ID}/q{n + 1:03d}')), 'number': n + 1, 'type': 'mcq', 'subject': s, 'section': 'A',
                    'options': {'A': 'Option A', 'B': 'Option B', 'C': 'Option C', 'D': 'Option D'}, 'answer': 'ABCD'[n % 4],
                    'text': f'TEST {s} question {n % 45 + 1}: pick the keyed option.', 'solution': f'TEST key: {"ABCD"[n % 4]}.',
                    'topic': ch, 'chapter': ch, 'difficulty': ['Easy', 'Moderate', 'Hard'][n % 3]})
    return out


async def main():
    if '--remove' in sys.argv:
        r = await sets.delete_one({'id': ID, 'test_fixture': True})
        print('removed', r.deleted_count)
    else:
        qs = questions()
        doc = {'id': ID, 'title': TITLE, 'exam': 'NEET UG', 'exam_slug': 'neet-ug', 'status': 'published', 'audience': 'all', 'version': 1, 'revision': 1,
               'created_at': time.time(), 'catalog_section_id': 'neet-ug:mocks', 'test_kind': 'mock', 'full_length': True, 'live_enabled': True,
               'questions': qs, 'rules': dict(RULES), 'test_fixture': True, 'source': 'TEST fixture (not real content)'}
        await sets.replace_one({'id': ID}, doc, upsert=True)
        with KEY.open('w', newline='') as fh:
            w = csv.writer(fh); w.writerow(['number', 'subject', 'question_id', 'answer'])
            w.writerows((q['number'], q['subject'], q['id'], q['answer']) for q in qs)
        print('seeded', ID, len(qs), 'key', KEY)
    await structure.visibility(force=True)
    print('publish hold still ON', Capability.PUBLICATION in HELD_CAPABILITIES)


asyncio.run(main())
