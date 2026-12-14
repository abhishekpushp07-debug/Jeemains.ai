"""TEST-ONLY iteration 276 (Phase 2, charan 6): Random sawaal "Zyada ×2" (the app's rule) and a chapter's own count ("exact",
switch shuffle_exact, Off as it starts); 2,000 papers drawn for the count report; My Tests kind= and per_page=; "Meri details"
with the account; PYQ picture "try again" readable; a test account out of class figures. Builds on levels_iso271's world in an
isolated test DB (kept; its name in /root/p2/kept_test_dbs.txt). No AI. Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/choice_six_iso276.py
"""
import asyncio
import json
import os
import sys
import time
import uuid
from collections import Counter
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from levels_iso271 import H, T, RESULTS, check, build, analysis
from choice_iso229 import client, err, student
from misfire_iso240 import settings

from tejas import choice
from tejas import choice_shuffle as SH

OUT = '/root/p2/choice276'
P12 = {'Physics': ['TEST_P1', 'TEST_P2']}


def ask(c, counts, chapters, more=None, exact=None, key=None):
    body = {'exam': 'jee-main', 'request_key': key or str(uuid.uuid4()), 'mode': 'shuffle', 'counts': dict(zip(('Physics', 'Chemistry', 'Mathematics'), counts)), 'chapters': chapters}
    if more is not None:
        body['more'] = more
    if exact is not None:
        body['exact'] = exact
    return c.post('/api/choice/papers', json=body)


async def paper(r):
    assert r.status_code == 200, (r.status_code, r.text[:300])
    return await T.tejas_choice_papers.find_one({'id': r.json()['set_id']})


def by_chapter(p):
    return dict(Counter(i['set_id'] for i in p['items']))


def tokens(p):
    return {i['token'] for i in p['items']}


async def sit(c, sid):
    await c.post(f'/api/sets/{sid}/preflight', json={})
    r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    assert r.status_code == 200, r.text[:300]
    done = await c.post(f"/api/attempts/{r.json()['id']}/submit")
    assert done.status_code in (200, 202), done.text[:300]


@lru_cache(maxsize=None)
def expect(a, b, n, wa, wb):
    """The exact mean count from A when n are drawn one at a time without putting back, A's questions at weight wa, B's at wb."""
    if n == 0 or a + b == 0:
        return 0.0
    pa = a * wa / (a * wa + b * wb)
    return pa * (1 + expect(a - 1, b, n - 1, wa, wb)) + (1 - pa) * expect(a, b - 1, n - 1, wa, wb)


def fake_live(a=40, b=60):
    qs = {f'A{i}': {'token': f'A{i}', 'set_id': 'A', 'subject': 'Physics'} for i in range(a)}
    qs.update({f'B{i}': {'token': f'B{i}', 'set_id': 'B', 'subject': 'Physics'} for i in range(b)})
    return {'questions': qs, 'chapters': {'A': {'subject': 'Physics', 'count': a}, 'B': {'subject': 'Physics', 'count': b}}}


def count_report():
    """2,000 papers for each case of the app's table (Physics, random part 10; new questions: A 40, B 60)."""
    live, rows = fake_live(), []
    for name, more, wa, wb in (('nothing marked', [], 1, 1), ('A is "Zyada"', ['A'], 2, 1), ('B is "Zyada"', ['B'], 1, 2), ('both marked', ['A', 'B'], 1, 1)):
        got = [sum(q['set_id'] == 'A' for q in SH.draw(live, {'Physics': 10}, {'Physics': ['A', 'B']}, {'Physics': more} if more else {}, {})) for _ in range(2000)]
        first = sum(SH.draw(live, {'Physics': 1}, {'Physics': ['A', 'B']}, {'Physics': more} if more else {}, {})[0]['set_id'] == 'A' for _ in range(2000)) / 2000
        rows.append({'case': name, 'papers': 2000, 'mean_from_A': round(sum(got) / 2000, 3), 'expected_mean_from_A': round(expect(40, 60, 10, wa, wb), 3),
                     'first_draw_share_A': round(first, 3), 'expected_first_draw_share_A': round(40 * wa / (40 * wa + 60 * wb), 3), 'spread': dict(sorted(Counter(got).items()))})
    return rows


async def zyada_and_exact(x):
    own = x['own']
    s, t, anon = await student('9811127601'), await student('9811127602'), client()
    r = await settings(own, shuffle=True, shuffle_more=True, daily_limit=50)
    a = (await s.get('/api/choice/bank', params={'exam': 'jee-main'})).json()
    check('exact Off (as it starts): door A has no shuffle_exact; the owner page says false', r.status_code == 200 and 'shuffle_exact' not in a and a.get('shuffle_more') is True
          and r.json()['settings']['shuffle_exact'] is False, (r.text[:200], a))
    r = await ask(s, (12, 0, 0), P12, exact={'Physics': {'TEST_P1': 5}})
    check('exact Off: an "exact" is refused with its sentence', r.status_code == 422 and err(r) == SH.EXACT_CLOSED, (r.status_code, err(r)))
    r = await settings(own, shuffle=True, shuffle_more=True, shuffle_exact=True, daily_limit=50)
    a = (await s.get('/api/choice/bank', params={'exam': 'jee-main'})).json()
    h = (await s.get('/api/choice/home')).json()
    check('exact On: door A and the website page say shuffle_exact true', r.status_code == 200 and a.get('shuffle_exact') is True and h.get('shuffle_exact') is True, a)
    r = await settings(own, shuffle=False, shuffle_more=True, shuffle_exact=True, daily_limit=50)
    a = (await s.get('/api/choice/bank', params={'exam': 'jee-main'})).json() if (await s.get('/api/choice/bank', params={'exam': 'jee-main'})).status_code == 200 else {}
    check('exact is read only while Random sawaal is On', 'shuffle_exact' not in a and 'shuffle_more' not in a, a)
    await settings(own, shuffle=True, shuffle_more=True, shuffle_exact=True, daily_limit=50)
    q = await paper(await ask(s, (12, 0, 0), P12, exact={'Physics': {'TEST_P1': 5}}))
    check('exact: P1 fixed at 5 gives exactly 5; the other 7 come from the random chapter only', by_chapter(q) == {'TEST_P1': 5, 'TEST_P2': 7}
          and q['shuffle'].get('exact') == {'Physics': {'TEST_P1': 5}}, (by_chapter(q), q['shuffle']))
    q = await paper(await ask(s, (12, 0, 0), P12, exact={'Physics': {'TEST_P1': 4, 'TEST_P2': 8}}))
    check('exact: every ticked chapter fixed: exactly their counts', by_chapter(q) == {'TEST_P1': 4, 'TEST_P2': 8}, by_chapter(q))
    q = await paper(await ask(s, (12, 0, 0), {'Physics': ['TEST_P1', 'TEST_P2', 'TEST_PO']}, more={'Physics': ['TEST_P1', 'TEST_P2']}, exact={'Physics': {'TEST_P2': 2}}))
    got = by_chapter(q)
    check('exact + Zyada: P2 fixed 2; P2 left out of "more"; the 10 others from P1 and PO', got.get('TEST_P2') == 2 and got.get('TEST_P1', 0) + got.get('TEST_PO', 0) == 10
          and q['shuffle']['more'] == {'Physics': ['TEST_P1']}, (got, q['shuffle']))
    q = await paper(await ask(s, (10, 0, 0), P12, more={'Physics': ['TEST_X', 'TEST_P1']}))
    check('a wrong id in "more" is left out, the paper is made', q['shuffle']['more'] == {'Physics': ['TEST_P1']} and sum(by_chapter(q).values()) == 10, q['shuffle'])
    live = await choice.pool()
    p2 = live['chapters']['TEST_P2']
    cases = [('more than the chapter has', (17, 0, 0), P12, {'Physics': {'TEST_P2': p2['count'] + 1}}, SH.EXACT_FEW.format(c=p2['title'])),
             ('zero', (12, 0, 0), P12, {'Physics': {'TEST_P2': 0}}, SH.EXACT_FEW.format(c=p2['title'])),
             ('a chapter not ticked', (12, 0, 0), {'Physics': ['TEST_P1']}, {'Physics': {'TEST_P2': 2}}, SH.EXACT_NOT_TICKED),
             ('counts above the subject', (5, 0, 0), P12, {'Physics': {'TEST_P1': 3, 'TEST_P2': 3}}, SH.EXACT_OVER),
             ('random part more than the random chapters hold', (20, 0, 0), {'Physics': ['TEST_P2', 'TEST_PO']}, {'Physics': {'TEST_P2': 2}}, SH.FEW.format(s='Physics', n=live['chapters']['TEST_PO']['count'])),
             ('every chapter fixed, the subject asks more', (13, 0, 0), P12, {'Physics': {'TEST_P1': 4, 'TEST_P2': 8}}, SH.FEW.format(s='Physics', n=0))]
    for name, counts, chapters, exact, say in cases:
        r = await ask(s, counts, chapters, exact=exact)
        check(f'exact refused: {name}', r.status_code == 422 and err(r) == say, (r.status_code, err(r), say))
    bad = [(await ask(s, (12, 0, 0), P12, exact=e)).status_code for e in ({'Physics': {'TEST_P1': '2'}}, {'Physics': {'TEST_P1': True}}, {'Physics': ['TEST_P1']}, {'Biology': {'x': 1}})]
    check('exact: "2" as words, true, a list or another subject is refused', bad == [422] * 4, bad)
    q = await paper(await ask(s, (0, 5, 0), {'Chemistry': ['TEST_C1']}, exact={'Physics': {'TEST_P1': 3}}))
    check('exact for a subject with no count: nothing to do', sum(by_chapter(q).values()) == 5 and 'exact' not in q['shuffle'], q['shuffle'])
    key = str(uuid.uuid4())
    one, two = await ask(s, (6, 0, 0), P12, exact={'Physics': {'TEST_P2': 3}}, key=key), await ask(s, (6, 0, 0), P12, exact={'Physics': {'TEST_P2': 3}}, key=key)
    check('the same request_key twice = the same paper', one.status_code == two.status_code == 200 and one.json()['set_id'] == two.json()['set_id'], (one.status_code, two.status_code, one.text[:200]))
    q1 = await paper(await ask(t, (8, 0, 0), {'Physics': ['TEST_P2']}, exact={'Physics': {'TEST_P2': 8}}))
    await sit(t, q1['id'])
    q2 = await paper(await ask(t, (8, 0, 0), {'Physics': ['TEST_P2']}, exact={'Physics': {'TEST_P2': 8}}))
    check('exact: new ones first in a fixed chapter (the other 8 of 16)', not tokens(q1) & tokens(q2) and q2['shuffle']['fresh'] == 8, len(tokens(q1) & tokens(q2)))
    await sit(t, q2['id'])
    q3 = await paper(await ask(t, (4, 0, 0), {'Physics': ['TEST_P2']}, exact={'Physics': {'TEST_P2': 4}}))
    check('exact: all had: still exact, the ones had longest ago first, never refused', len(q3['items']) == 4 and tokens(q3) <= tokens(q1) and q3['shuffle']['fresh'] == 0, q3['shuffle'])
    q4 = await paper(await ask(t, (10, 0, 0), P12, more={'Physics': ['TEST_P2']}))
    check('Zyada and new first: P2 all had, so all 10 are new ones of P1', by_chapter(q4) == {'TEST_P1': 10} and q4['shuffle']['fresh'] == 10, by_chapter(q4))
    check('no session: 401', (await ask(anon, (5, 0, 0), P12)).status_code == 401)
    rows = count_report()
    Path(OUT).mkdir(parents=True, exist_ok=True)
    Path(OUT + '/zyada_2000.json').write_text(json.dumps(rows, indent=1))
    for row in rows:
        check(f"2,000 papers, {row['case']}: mean from A {row['mean_from_A']} against {row['expected_mean_from_A']}, first draw {row['first_draw_share_A']} against {row['expected_first_draw_share_A']}",
              abs(row['mean_from_A'] - row['expected_mean_from_A']) < 0.15 and abs(row['first_draw_share_A'] - row['expected_first_draw_share_A']) < 0.04, row)


async def my_tests(x):
    riya = x['riya']
    base = (await riya.get('/api/my/tests', params={'tab': 'completed'})).json()
    kinds = Counter(i.get('test_kind') for i in base['items'])
    rows = {}
    for k in ('misfire', 'pyq', 'choice', 'chapter'):
        d = (await riya.get('/api/my/tests', params={'tab': 'completed', 'kind': k})).json()
        rows[k] = (d['total'], {i.get('test_kind') for i in d['items']})
    check('My Tests kind=: each kind gives only its rows, as many as the plain list has', all(rows[k] == (kinds[k], {k} if kinds[k] else set()) for k in rows) and kinds['misfire'] == 1, (rows, kinds))
    check('My Tests: a kind it does not know is refused; without kind= it is as before (12 a page)', (await riya.get('/api/my/tests', params={'tab': 'completed', 'kind': 'nope'})).status_code == 422
          and len(base['items']) == min(12, base['total']))
    one = (await riya.get('/api/my/tests', params={'tab': 'completed', 'per_page': 1})).json()
    big = (await riya.get('/api/my/tests', params={'tab': 'completed', 'per_page': 100})).json()
    check('My Tests per_page=: 1 a page gives pages = total; 100 gives all; 101 is refused', len(one['items']) == 1 and one['pages'] == one['total'] == base['total']
          and len(big['items']) == base['total'] and (await riya.get('/api/my/tests', params={'per_page': 101})).status_code == 422, (one['pages'], one['total'], len(big['items'])))


async def details(x):
    riya, arjun, anon = x['riya'], x['arjun'], client()
    url = '/api/profile/rank-details'
    p = {'at': 1000, 'jee': {'marks': '180', 'pct': '', 'rank': '', 'level': 'normal', 'category': 'OBC', 'female': True, 'pwd': False, 'state': 'Bihar'},
         'comedk': {'marks': '', 'rank': ''}, 'bitsat': {'score': '280'}}
    check('Meri details: nothing kept yet', (await riya.get(url)).json() == {'rank_details': None, 'at': 0})
    r = await riya.put(url, json={'rank_details': p, 'at': 1000})
    check('Meri details: saved and given back as kept', r.status_code == 200 and r.json() == {'rank_details': p, 'at': 1000}, r.text[:300])
    r = await riya.put(url, json={'rank_details': {**p, 'bitsat': {'score': '1'}}, 'at': 500})
    check('Meri details: an older "at" changes nothing; the answer is what is kept', r.status_code == 200 and r.json() == {'rank_details': p, 'at': 1000}, r.text[:300])
    check('Meri details: another account has its own (none)', (await arjun.get(url)).json() == {'rank_details': None, 'at': 0} and (await anon.get(url)).status_code == 401)
    r = await riya.put(url, json={'rank_details': None, 'at': 2000})
    check('Meri details: null with a newer "at" = removed', r.status_code == 200 and r.json() == {'rank_details': None, 'at': 2000} and (await riya.get(url)).json()['at'] == 2000)
    bad = [(await riya.put(url, json=b)).status_code for b in ({'rank_details': p, 'at': int(time.time() * 1000) + 3600_000}, {'rank_details': {**p, 'neet': {}}, 'at': 3000},
                                                               {'rank_details': {**p, 'jee': {**p['jee'], 'phone': '9811'}}, 'at': 3000}, {'rank_details': p}, {'rank_details': p, 'at': '3000'})]
    check('Meri details: a time far ahead, an unknown part or field, no "at" or "at" as words is refused', bad == [422] * 5, bad)
    r = await riya.put(url, json={'rank_details': p, 'at': 3000})
    check('Meri details: saved again after the removal', r.json() == {'rank_details': p, 'at': 3000})


async def pictures():
    from starlette.requests import Request
    from tejas_storage import StorageError
    handler = H.app.exception_handlers[StorageError]
    media = await handler(Request({'type': 'http', 'method': 'GET', 'path': '/api/media/pack/x/y.bin', 'headers': [], 'query_string': b''}), StorageError('TEST'))
    other = await handler(Request({'type': 'http', 'method': 'GET', 'path': '/api/sets/x', 'headers': [], 'query_string': b''}), StorageError('TEST'))
    check('PYQ pictures: an empty part is a 503 with Retry-After, never cached, its Retry-After readable from any page',
          media.status_code == 503 and media.headers.get('retry-after') == '3' and media.headers.get('cache-control') == 'no-store'
          and media.headers.get('access-control-expose-headers') == 'Retry-After' and media.headers.get('access-control-allow-origin') == '*', dict(media.headers))
    check('PYQ pictures: other routes keep their 503 as before', other.status_code == 503 and 'access-control-allow-origin' not in other.headers)
    c = client()
    r = await c.get('/api/health')
    check('the site\'s own pages may read Retry-After (CORS expose)', 'retry-after' in (r.headers.get('access-control-expose-headers') or '').lower(), dict(r.headers))


async def class_without_tests(x):
    own, riya, arjun = x['own'], x['riya'], x['arjun']
    _, a0 = await analysis(riya, x['aid'])
    me = (await arjun.get('/api/auth/me')).json()
    uid = (me.get('user') or me)['id']
    r = await own.post(f'/api/admin/students/{uid}/test-account')

    async def class_n(want):
        an = None
        for _ in range(60):
            _, an = await analysis(riya, x['aid'])
            if an and an['class'].get('n') == want:
                break
            await asyncio.sleep(0.5)
        return an
    a1 = await class_n(a0['class']['n'] - 1)
    check('test account: marked, the class is counted again without him (11 -> 10)', r.status_code == 200 and a0['class']['n'] == 11 and a1['class']['n'] == 10, (a0['class'].get('n'), a1 and a1['class'].get('n')))
    check('test account: the kept entry is not removed (only left out of the count)', await T.tejas_class_entries.count_documents({'user_id': uid}) >= 1)
    r = await own.delete(f'/api/admin/students/{uid}/test-account')
    a2 = await class_n(11)
    check('test account off: he is counted again (11)', r.status_code == 200 and a2['class']['n'] == 11, a2 and a2['class'].get('n'))


async def main():
    os.makedirs(OUT, exist_ok=True)
    assert not H.leftover_real_handles()
    x = await build()
    await zyada_and_exact(x)
    await my_tests(x)
    await details(x)
    await pictures()
    await class_without_tests(x)
    check('no real DB handle touched', not H.leftover_real_handles())


def keep_db():
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} choice_six_iso276 {int(time.time())}\n')
    print('TEST DB KEPT:', H.TEST_DB)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        keep_db()
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
