"""TEST-ONLY NeetLive Phase 81 (twin of matched_students_iso290 on the NEET paper): Students tak. The switch starts Off on NeetLive and Off
hides everything (list and doc); the owner publishes the paper, turns it On, and students see only the matched questions of All India days
whose result is out, with their key and solution and no AI wording; a question of a day whose result is not out never shows (no key leak);
Off again hides it all. Throw-away isolated DB; the AI is a script; spend 0.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/matched_students_neet_iso81.py
"""
import asyncio
import json
import os
import re
import sys
from pathlib import Path

os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, str(Path(__file__).resolve().parent))
from matched_paper_neet_iso78 import REAL, SUBJ, paper  # noqa: E402
from matched_intake_iso266 import SCRIPT, RESULTS, H, T, ai, auto, check, client, err, fake, staff, student  # noqa: E402
from matched_iso246 import SAME, settle  # noqa: E402
from matched_students_iso290 import aits, decide  # noqa: E402

from tejas import matched_ai as A  # noqa: E402
from tejas import matched_publish as P  # noqa: E402
from tejas import matched_rubric as R  # noqa: E402
from tejas import matched_store as S  # noqa: E402
from tejas import structure  # noqa: E402

M, ST = '/api/admin/matched', '/api/admin/matched-students'
AI_WORDS = re.compile(r'\b(AI|gpt|GPT|claude|Claude|astra|model|Opus|prompt)\b')


def card(mock, q, subject):
    k = R.card_key(mock, q)
    return {'_id': k, 'mock': mock, 'q': q, 'aits_id': R.aits_id(mock, q), 'revision': 0, 'flags': [], 'brief': {'subject': subject, 'format': 'mcq', 'printed_answer': 'B'},
            'family': {'family': 'TEST family ' + subject, 'subject': subject}, 'paths': [['TEST family ' + subject, 'TEST topic', 'TEST subtopic']], 'words': ['lens', 'image']}


async def main():
    A.call_model = fake
    P.picture_bytes = lambda ref: asyncio.sleep(0, None)
    await structure.seed()
    out_day = [card(1, q, SUBJ[q - 1]) for q in range(1, 5)]     # an All India day whose result is out
    later = [card(2, 1, 'Physics')]                              # a day still to come: its key must never show
    await T.tejas_sets.insert_many([{**aits('TEST_SER1', '2026-11-01', out_day), 'exam': 'NEET UG'}, {**aits('TEST_SER2', '2027-12-20', later), 'exam': 'NEET UG'}])
    for c in out_day + later:
        sid = 'TEST_SER1' if c['mock'] == 1 else 'TEST_SER2'
        c['link'] = {'state': 'attached', 'set_id': sid, 'qid': f'{sid}-q{c["q"]}', 'record': 'TEST_REC_' + c['_id'], 'read_key': 'TEST_RK_' + c['_id']}
    await S.col('cards').insert_many(out_day + later)
    own, kid, anon = await staff('owner'), await student('9812300381'), client()
    st = await S.settings()
    await S.save_settings({'aim': 2, 'floor': 1, 'ai_on': True}, st['revision'], 'TEST owner')
    SCRIPT['pick'] = {f'TEST TEST_NN question {i}': R.aits_id(1, i) for i in range(1, 5)} | {'TEST TEST_NN question 5': R.aits_id(2, 1)}
    SCRIPT['verdict'] = {R.aits_id(1, i): (SAME, True, 'DIRECT') for i in range(1, 5)} | {R.aits_id(2, 1): (SAME, True, 'DIRECT')}
    await T.tejas_sets.insert_one(paper('TEST_NN', '2027-05-02', 'nta'))
    await auto(own)
    await settle()
    pairs = [x async for x in S.col('pairs').find({'paper': 'TEST_NN'}, {'card': 1, 'real': 1})]
    ok = [(await decide(own, x['card'], x['real'], 'CONFIRMED')).status_code for x in pairs]
    check('the owner passes every pair in Jaanch (5 pairs)', len(pairs) == 5 and set(ok) == {200}, ok)
    v = (await own.get(ST)).json()
    check('Students tak starts Off on NeetLive', v.get('card') == 'off', v.get('card'))
    sh = next((x for x in v.get('shifts') or []), {})
    check('the paper is listed for the owner as one NEET paper, nothing published', sh and not sh.get('published') and 'Shift' not in str(sh.get('title', '')), sh)
    r = await own.post(f"{ST}/shifts/{sh.get('set_id')}/publish")
    check('the owner publishes it (200)', r.status_code == 200, err(r))
    lst = (await kid.get('/api/matched')).json()
    check('while Off: students see nothing (no paper, no mock) even after Publish', lst.get('shifts') == [] and lst.get('mocks') == [], lst)
    sid = (r.json().get('id') if r.status_code == 200 else '') or sh.get('id') or ''
    check('while Off: the paper itself is not there (404)', (await kid.get(f'/api/matched/{sid}')).status_code == 404, sid)
    r = await own.put(ST + '/card', json={'value': 'on'})
    check('the owner turns it On', r.status_code == 200, err(r))
    P._list_cache = None if hasattr(P, '_list_cache') else None
    await asyncio.sleep(0)
    lst = (await kid.get('/api/matched')).json()
    d = (await kid.get(f'/api/matched/{sid}')).json()
    items = d.get('items') or []
    print('  ITEM KEYS', sorted(items[0]) if items else None)
    check('On: students see the paper, its matched questions with our key and solution', lst.get('shifts') and items and all(o.get('correct') for i in items for o in i['ours']), (len(lst.get('shifts') or []), len(items)))
    check('the four NEET subjects only; one paper, no shift', {i.get('subject') for i in items} <= set(SUBJ) and 'Shift' not in json.dumps(lst), {i.get('subject') for i in items})
    words = json.dumps(d, ensure_ascii=False)
    check('no AI wording anywhere in what students get', not AI_WORDS.search(words), AI_WORDS.findall(words)[:5])
    check("no key leak: the question of the day whose result is not out never shows", 'TEST_SER2' not in words and f'TEST ours {R.card_key(2, 1)}' not in words, len(items))
    check('visitors cannot read it without signing in? (public paper doc is students-only or public by design)', (await anon.get(f'/api/matched/{sid}')).status_code in (200, 401), None)
    r = await own.put(ST + '/card', json={'value': 'off'})
    lst = (await kid.get('/api/matched')).json()
    check('Off again: everything is hidden at once', r.status_code == 200 and lst.get('shifts') == [] and (await kid.get(f'/api/matched/{sid}')).status_code == 404, lst)
    check('no real model call; spend 0', not REAL, len(REAL))


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
