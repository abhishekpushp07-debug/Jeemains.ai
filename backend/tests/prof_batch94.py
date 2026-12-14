"""TEST-ONLY Phase 94: where the CPU of one batch save goes (cProfile, in-process, isolated DB). Run: bash /root/p2/solo.sh python -u tests/prof_batch94.py [put]"""
import asyncio, cProfile, os, pstats, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from neet180_iso23 import paper, RULES  # noqa: E402
from tejas import structure, exam_site  # noqa: E402
from answer_batch_iso94 import student, start, BH  # noqa: E402


async def main():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    exam_site.SITE['start_limit'] = None
    await mkstaff('owner', 'own94p')
    sid = await mkset('P94 prof', exam='NEET UG', catalog_section_id='neet-ug:neet-2027', test_kind='mock', full_length=True, questions=paper(), rules=dict(RULES),
                      live_enabled=True, catalog_order=1)
    c = await student(); a = await start(c, sid); q = [x['id'] for x in a['questions']]
    put = 'put' in sys.argv
    await c.post(f"/api/attempts/{a['id']}/answers/batch", json={'batch_id': str(uuid.uuid4()), 'answers': [{'question_id': q[179], 'value': 'A', 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())}]}, headers=BH)
    pr = cProfile.Profile(); pr.enable()
    for k in range(170):
        if put:
            r = await c.put(f"/api/attempts/{a['id']}/answers/{q[k]}", json={'value': 'ABCD'[k % 4], 'revision': 1, 'request_id': str(uuid.uuid4())})
        else:
            r = await c.post(f"/api/attempts/{a['id']}/answers/batch", json={'batch_id': str(uuid.uuid4()), 'answers': [{'question_id': q[k], 'value': 'ABCD'[k % 4], 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())}]}, headers=BH)
        assert r.status_code == 200, r.text
    pr.disable()
    st = pstats.Stats(pr); st.sort_stats('tottime').print_stats(18)


asyncio.run(main())
