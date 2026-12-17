"""TEST-ONLY Phase 102 A / Q-80 before number: how many of the 8 seeded broken NEET papers publish on a tree WITHOUT the content checker
(run it in the before tree /root/p2/wt105A, then in /app). Disposable DB. Prints BEFORE102 {"published": n, "of": 8, "cases": {...}}.
Run: cd <tree>/backend && python -u tests/content_before102.py"""
import asyncio, json, os, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H  # noqa: E402
from fastapi import HTTPException  # noqa: E402
from tejas import structure, exam_site  # noqa: E402
from tejas.content import publish_validated  # noqa: E402

SUBJ = ('Physics', 'Chemistry', 'Botany', 'Zoology')
RULES = {'minutes': 200, 'correct': 4, 'wrong': -1, 'skipped': 0, 'solution_release': 'after_submit', 'navigation': 'free', 'numeric_policy': 'integer_exact'}


def qs(tag):
    return [{'id': f'{tag}-q{n + 1}', 'number': n + 1, 'type': 'mcq', 'subject': SUBJ[n // 45], 'section': SUBJ[n // 45], 'options': {L: f'TEST {tag} option {L} {n + 1}' for L in 'ABCD'},
             'answer': 'ABCD'[n % 4], 'text': f'TEST {tag} {SUBJ[n // 45]} question {n + 1}', 'solution': 'TEST solution', 'solution_number': n + 1, 'approved': True} for n in range(180)]


def cases():
    out = {}
    q = qs('n179'); out['count 179'] = q[:179]
    q = qs('p46'); q[135]['subject'] = 'Physics'; out['46 Physics'] = q
    q = qs('key'); q[16]['answer'] = ''; out['key missing Q17'] = q
    q = qs('opt'); q[49]['options'].pop('D'); out['3 options Q50'] = q
    q = qs('pic'); q[59]['c_refs'] = [{'file_id': 'TEST-missing-file', 'part': 'q'}]; out['broken picture Q60'] = q
    q = qs('txt'); q[89]['text'] = ''; out['empty text Q90'] = q
    q = qs('dup'); q[120]['text'], q[120]['options'] = q[119]['text'], dict(q[119]['options']); out['duplicate Q120 / Q121'] = q
    q = qs('mark'); q[9]['scoring'] = {'correct': 4, 'wrong': 0, 'skipped': 0}; out['marking Q10'] = q
    return out


async def main():
    try:
        if os.environ.get('CB102_SITE') != 'jee':   # CB102_SITE=jee + tests/jee_site_run.py: stay on the JeeLive site (gate flag off)
            H.use_neet()
        await H.tdbmod.indexes(); await structure.seed()
        exam_site.SITE['released_holds'] = list(set((exam_site.SITE.get('released_holds') or []) + ['publication']))
        res = {}
        for name, q in cases().items():
            sid = f'b-{uuid.uuid4().hex[:6]}'
            await H.TDB.tejas_sets.insert_one({'id': sid, 'status': 'draft', 'audience': 'all', 'title': f'NEET Before {name}', 'version': 0, 'revision': 1, 'exam': 'NEET UG',
                                              'catalog_section_id': 'neet-ug:mocks', 'test_kind': 'mock', 'questions': q, 'rules': dict(RULES), 'source': 'TEST', 'attribution': 'TEST',
                                              'rights_upload': True, 'rights_publish': True, 'rights_report': True, 'created_at': 0})
            try:
                await publish_validated(sid, {'confirm': True}, {'id': 'TEST-owner', 'role': 'owner'})
                res[name] = 'published'
            except HTTPException as exc:
                res[name] = f'blocked {exc.status_code}: {str(exc.detail)[:70]}'
        print('BEFORE102', json.dumps({'content_check_flag': bool(exam_site.SITE.get('content_check')), 'published': sum(v == 'published' for v in res.values()), 'of': len(res), 'cases': res}, ensure_ascii=False), flush=True)
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)


if __name__ == '__main__':
    asyncio.run(main())
