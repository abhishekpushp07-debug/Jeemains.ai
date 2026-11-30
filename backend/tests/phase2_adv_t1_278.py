"""TEST-ONLY (testing agent T1, Phase 2 QA, charan 8 adversarial): "Badle hue sawaal" doors, on the isolated harness of
tests/changed150_iso278.py (its seed + helpers; isolated tejas_isolated_* DB kept, name appended to /root/p2/kept_test_dbs.txt).
a stale / superset / non-offer / mixed 'old' lists      b anonymous + student + reviewer on every door
c undo soft, offered again, re-mark                      d dry run writes nothing; bad rows / bad files 422, nothing applied
e changed question: no old card level/tags before sheet; unchanged address keeps card even with a sheet row
f every collection except the feature's own unchanged    g a frozen (started) Student Choice paper keeps its questions
h charan 5-7 spot: tags door hides answers, Off -> 404 words
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/phase2_adv_t1_278.py
"""
import asyncio
import hashlib
import io
import json
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import changed150_iso278 as B  # noqa: E402  (imports the isolated harness first)
from changed150_iso278 import (CHANGED, LINKS, OID, NID, PID, OLD_LEVEL, NEW_LEVEL, H, T, RESULTS, check, choice, client, reseed, settings, sit,  # noqa: E402
                               staff, student, flip, frozen, no_ai, LV, S, A, rid, recs, send, sheet)
from openpyxl import load_workbook  # noqa: E402

OWN_COLS = {'tejas_question_records', 'tejas_question_versions', 'tejas_audits'}


async def snap():
    """sha of every collection in the isolated DB."""
    out = {}
    for n in sorted(await T.list_collection_names()):
        h = hashlib.sha256()
        async for d in T[n].find({}).sort('_id', 1):
            h.update(json.dumps(d, sort_keys=True, default=str).encode())
        out[n] = h.hexdigest()
    return out


def edit(raw, row, header, value):
    wb = load_workbook(io.BytesIO(raw))
    ws = wb['Question Tags']
    heads = [c.value for c in ws[1]]
    ws.cell(row=row, column=heads.index(header) + 1).value = value   # ws.cell(value=None) would leave the cell as it was
    o = io.BytesIO()
    wb.save(o)
    return o.getvalue()


async def nothing_applied():
    return (await S.col('new_cards').count_documents({}) == 0 and await S.col('settings').find_one({'_id': 'new_cards'}) is None)


def offer(v, m, q):
    return next((o for o in v['badle']['offers'] if (o['mock'], o['q']) == (m, q)), None)


def no_secret(obj):
    s = json.dumps(obj).lower()
    return not any(k in s for k in ('"answer"', '"options"', '"solution"', '"correct', '"printed_answer"', '"answer_key'))


async def main():
    assert not H.leftover_real_handles()
    A.call_model = no_ai
    choice.reset()
    await reseed()
    await B.seed()
    own, rev, riya = await staff('owner'), await staff('reviewer'), await student('9811127861')
    anon = client()
    v = (await own.post(LINKS + '/run')).json()
    check('setup: 150 offers', v['badle']['offers_total'] == 150, v['badle'].get('offers_total'))
    for k in ('chapters', 'aits'):
        assert (await flip(own, k, True)).status_code == 200
    LV.forget()
    old_aid, _ = await sit(riya, 'TEST278_OLDCH', {0: 'A'})
    # g: a Student Choice paper of old chapter-wise questions, started (frozen) before any mark
    assert (await settings(own, pick=True)).status_code == 200
    picks = [choice.token_of('TEST278_OLDCH', OID(m, q)) for m, q in ((4, 27), (4, 28), (4, 29))]
    r = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'question_ids': picks})
    assert r.status_code in (200, 201), r.text[:300]
    cp_id = r.json()['set_id']
    cp_aid, _ = await sit(riya, cp_id, {0: 'A'})
    cp0 = await T.tejas_choice_papers.find_one({'id': cp_id}, {'_id': 0})
    fz0 = await frozen('TEST278_OLDCH', old_aid)
    s0 = await snap()

    # b: doors
    o427 = offer(v, 4, 27)
    codes = {}
    for who, c in (('anon', anon), ('student', riya), ('reviewer', rev)):
        codes[who] = ((await c.post(LINKS + '/old-versions', json={'items': [{'id': o427['id'], 'old': o427['old']}]})).status_code,
                      (await c.post(LINKS + '/old-versions/undo', json={'id': o427['id']})).status_code,
                      (await send(c, sheet(CHANGED[:3]), False)).status_code, (await send(c, sheet(CHANGED[:3]), True)).status_code,
                      (await c.get(LINKS)).status_code)
    check('b anon 401, student/reviewer 403 on old-versions, undo, new-sheet (dry and real) and the list',
          codes['anon'] == (401,) * 5 and codes['student'] == (403,) * 5 and codes['reviewer'] == (403,) * 5, codes)
    check('b after refused calls nothing changed anywhere', await snap() == s0 and await nothing_applied(), '')

    # a: stale lists
    aud0 = await T.tejas_audits.count_documents({})
    tries = {
        'wrong hash': [{'id': o427['id'], 'old': ['0' * 40]}],
        'superset': [{'id': o427['id'], 'old': o427['old'] + ['f' * 40]}],
        'unchanged record (Q29)': [{'id': rid(4, 29), 'old': ['a' * 40]}],
        'unknown id': [{'id': 'z' * 40, 'old': o427['old']}],
        'other offer\'s copy': [{'id': o427['id'], 'old': offer(v, 4, 28)['old']}],
    }
    got = {k: (await own.post(LINKS + '/old-versions', json={'items': it})).status_code for k, it in tries.items()}
    check('a every stale/foreign list refused 409', set(got.values()) == {409}, got)
    check('a nothing written by refused lists (no version, no audit, records same)', await T.tejas_question_versions.count_documents({}) == 0
          and await T.tejas_audits.count_documents({}) == aud0 and await snap() == s0, '')
    r = await own.post(LINKS + '/old-versions', json={'items': [{'id': o427['id'], 'old': o427['old'] * 2}]})
    check('a the same copy listed twice is the same list (accepted)', r.status_code == 200 and r.json()['badle']['done_total'] == 1, r.text[:200])
    r = await own.post('/api/admin/links/jee-main/old-versions', json={'items': [{'id': o427['id'], 'old': o427['old']}], 'extra': 1})
    check('a unknown body field refused 422 (strict contract)', r.status_code == 422, r.status_code)

    # e: after split, before sheet
    LV.forget()
    lk = await LV.lookup([PID(4, 27), NID(4, 27), OID(4, 27), PID(4, 29), PID(4, 28)])
    check('e split, before sheet: new copies (paper + Organic Mix) no level ("no_new_card"), old copy its old card, unchanged Q29 its card, unsplit Q28 Medium "differs"',
          lk[PID(4, 27)][:2] == (None, 'no_new_card') and lk[NID(4, 27)][:2] == (None, 'no_new_card') and lk[OID(4, 27)][0] == OLD_LEVEL[27]
          and lk[PID(4, 29)][0] == 'extremely_hard' and lk[PID(4, 28)][:2] == (None, 'differs'), lk)
    assert (await flip(own, 'tags', True)).status_code == 200
    LV.forget()
    om = await riya.get('/api/question-tags/TEST278_OM1')
    print('INFO OM1 tags before sheet:', om.status_code, om.text[:160])
    ids = {x['question_id']: x['tags'] for x in ((om.json() or {}).get('questions') or [])} if om.status_code == 200 else {}
    check('e tags door: the split new question shows no tags (never the old card\'s words)', om.status_code in (200, 404) and NID(4, 27) not in ids
          and not any('old topic' in json.dumps(t) for t in ids.values()), (om.status_code, ids.get(NID(4, 27))))
    oc = await riya.get('/api/question-tags/TEST278_OLDCH')
    print('INFO OLDCH tags:', oc.status_code, oc.text[:300])
    check('h tags door never carries answers/options/solutions', oc.status_code == 200 and no_secret(om.json()) and no_secret(oc.json()),
          [k for k in (oc.json().get('questions') or [{}])[0].keys()])
    check('h tags door for anon: not wider than for a student', (await anon.get('/api/question-tags/TEST278_OLDCH')).status_code in (200, 401, 403)
          and no_secret((await anon.get('/api/question-tags/TEST278_OLDCH')).json()), '')
    assert (await flip(own, 'tags', False)).status_code == 200
    r = await riya.get('/api/question-tags/TEST278_OLDCH')
    check('h tags door Off: 404 "Is paper ke tags abhi nahi hain."', r.status_code == 404 and 'Is paper ke tags abhi nahi hain.' in r.text, (r.status_code, r.text[:120]))

    # d: dry run + bad sheets
    s1, aud1, mark1 = await snap(), await T.tejas_audits.count_documents({}), (await LV.state())['mark']
    good = sheet(CHANGED, extra=[(4, 29)])
    r = await send(own, good, True)
    check('d dry run (151 rows incl. an unchanged Q29 row): 200 dry_run, writes nothing (no new_cards, no settings, no audit, no level mark, all collections same)',
          r.status_code == 200 and r.json().get('dry_run') is True and await nothing_applied() and await T.tejas_audits.count_documents({}) == aud1
          and (await LV.state())['mark'] == mark1 and await snap() == s1, (r.status_code, r.text[:300]))
    print('INFO dry run says:', r.json().get('message'))
    def blank_addr(raw, row):
        for h in ('AITS ID', 'Mock', 'Question'):
            raw = edit(raw, row, h, None)
        return raw
    rh = B.MS.RATING_HEADERS[B.R.INPUTS[0]]
    bads = {'Mock 0': edit(good, 9, 'Mock', 0), 'Question text': edit(good, 10, 'Question', 'abc'), 'Question 99': edit(edit(good, 11, 'Question', 99), 11, 'AITS ID', 'AITS-M04-Q99'),
            'AITS ID+Mock+Question blank': blank_addr(good, 12), 'AITS ID bad form': edit(good, 13, 'AITS ID', 'XYZ'),
            'Difficulty /100 = 150': edit(good, 7, 'Difficulty /100', 150), 'Difficulty /100 = -5': edit(good, 8, 'Difficulty /100', -5),
            f'rating "{rh}" = 150': edit(good, 14, rh, 150), f'rating "{rh}" blank': edit(good, 15, rh, None)}
    res = {}
    for k, raw in bads.items():
        for dry in (True, False):
            rr = await send(own, raw, dry)
            res[f'{k} dry={dry}'] = rr.status_code
            if rr.status_code != 422:
                break
        print('INFO bad row', k, rr.status_code, rr.text[:230])
    check('d one bad row (Mock 0, text Question, Q99, blank address, bad AITS ID, score out of 0-100 or blank): refused 422 (dry and real), nothing applied',
          all(c == 422 for c in res.values()), {k: v for k, v in res.items() if v != 422})
    info = {k: (await send(own, edit(good, 5, k, None), True)).status_code for k in ('Mock', 'Question')}
    print('INFO only Mock or only Question blank (AITS ID still names the address):', info)
    if not await nothing_applied():   # a bad row slipped through "Lagao": put the isolated store back so the rest still means something
        await S.col('new_cards').delete_many({'_id': {'$in': [B.R.card_key(m, q) for m, q in CHANGED + [(4, 29)]]}})
        await S.col('settings').delete_one({'_id': 'new_cards'})
    big = await send(own, b'PK' + b'0' * (10 * 2**20), True)
    xls = await send(own, good, True, 'TEST_sheet.xls')
    csv = await send(own, b'Mock,Question\n1,26\n', True, 'TEST.csv')
    junk = await send(own, b'not a zip at all', True, 'TEST.xlsx')
    empty = await send(own, b'', True, 'TEST.xlsx')
    check('d >10 MB, .xls name, .csv, junk .xlsx, empty file: all 422 with words', [x.status_code for x in (big, xls, csv, junk, empty)] == [422] * 5,
          [(x.status_code, x.text[:80]) for x in (big, xls, csv, junk, empty)])
    check('d after bad files nothing applied', await nothing_applied(), '')

    # e: sheet applied with 1 address split: unsplit keeps Medium, unchanged keeps card
    r = await send(own, good, False)
    check('e "Lagao" 151 rows: 200', r.status_code == 200 and r.json()['rows'] == 151, (r.status_code, r.text[:300]))
    LV.forget()
    lk = await LV.lookup([PID(4, 27), NID(4, 27), OID(4, 27), PID(4, 29), OID(4, 29), PID(4, 28), OID(4, 28), NID(4, 28)])
    check('e after sheet: split address new copies NEW level, old copy still OLD level', lk[PID(4, 27)][0] == NEW_LEVEL[27] and lk[NID(4, 27)][0] == NEW_LEVEL[27]
          and lk[OID(4, 27)][0] == OLD_LEVEL[27], {k: lk[k] for k in (PID(4, 27), NID(4, 27), OID(4, 27))})
    check('e unchanged address Q29 keeps its old card even though the sheet has a row for it (score 50)', lk[PID(4, 29)][0] == 'extremely_hard' and lk[OID(4, 29)][0] == 'extremely_hard',
          (lk[PID(4, 29)], lk[OID(4, 29)]))
    check('e an address not yet marked: neither copy takes the new sheet\'s level (still Medium "differs")', all(lk[x][:2] == (None, 'differs') for x in (PID(4, 28), OID(4, 28), NID(4, 28))),
          {k: lk[k] for k in (PID(4, 28), OID(4, 28), NID(4, 28))})

    # c: undo is soft, offered again, re-mark
    v = (await own.get(LINKS)).json()
    d = next(x for x in v['badle']['done'] if (x['mock'], x['q']) == (4, 27))
    r = await own.post(LINKS + '/old-versions/undo', json={'id': d['id']})
    keep = await T.tejas_question_versions.find_one({'_id': d['id']})
    vv = r.json()
    check('c undo: 200, record kept with off:true, address offered again', r.status_code == 200 and keep and keep['off'] is True and offer(vv, 4, 27) is not None
          and vv['badle']['done_total'] == 0, (r.status_code, keep and keep.get('off')))
    r = await own.post('/api/admin/links/no-such-exam/old-versions/undo', json={'id': d['id']})
    r2 = await own.post(LINKS + '/old-versions/undo', json={'id': 'q' * 40})
    check('c undo unknown exam 404, unknown id 404', (r.status_code, r2.status_code) == (404, 404), (r.status_code, r2.status_code))
    stale = await own.post(LINKS + '/old-versions', json={'items': [{'id': o427['id'], 'old': ['1' * 40]}]})
    check('c after undo a stale list is still 409', stale.status_code == 409, stale.status_code)
    o = offer(vv, 4, 27)
    r = await own.post(LINKS + '/old-versions', json={'items': [{'id': o['id'], 'old': o['old']}]})
    LV.forget()
    lk = await LV.lookup([PID(4, 27), OID(4, 27)])
    check('c marking again works: one decision doc (off:false), levels back', r.status_code == 200 and await T.tejas_question_versions.count_documents({}) == 1
          and (await T.tejas_question_versions.find_one({'_id': d['id']}))['off'] is False and lk[PID(4, 27)][0] == NEW_LEVEL[27] and lk[OID(4, 27)][0] == OLD_LEVEL[27], lk)

    # a: mixed list (one good, one stale)
    v = (await own.get(LINKS)).json()
    g, s_ = offer(v, 5, 26), offer(v, 5, 27)
    r = await own.post(LINKS + '/old-versions', json={'items': [{'id': g['id'], 'old': g['old']}, {'id': s_['id'], 'old': ['0' * 40]}]})
    print('INFO mixed list ->', r.status_code, (r.json() or {}).get('message') if r.status_code == 200 else r.text[:200])
    v2 = (await own.get(LINKS)).json()
    check('a mixed list (1 fresh + 1 stale): all or none, 409 and neither is marked (the owner opens the page again)', r.status_code == 409
          and offer(v2, 5, 27) is not None and offer(v2, 5, 26) is not None, r.text[:200])

    # rest + f/g
    v = (await own.get(LINKS)).json()
    r = await own.post(LINKS + '/old-versions', json={'items': [{'id': x['id'], 'old': x['old']} for x in v['badle']['offers']]})
    check('all remaining marked: 150 done', r.status_code == 200 and r.json()['badle']['done_total'] == 150, r.text[:200])
    s2 = await snap()
    moved = sorted(k for k in s0 if s0[k] != s2.get(k))
    allowed = OWN_COLS | {n for n in s0 if n.startswith('matched') or 'matched' in n or n.endswith('settings') or 'level' in n}
    print('INFO collections changed across mark/undo/sheet:', moved)
    bad_moves = [k for k in moved if k not in allowed and any(w in k for w in ('set', 'attempt', 'ledger', 'pack', 'paper', 'book', 'timer', 'score', 'result', 'misfire', 'user', 'answer'))]
    check('f no paper, test, attempt, ledger, score, timer or frozen paper collection changed', not bad_moves, bad_moves)
    check('f old chapter attempt/test frozen exactly', await frozen('TEST278_OLDCH', old_aid) == fz0, '')
    cp1 = await T.tejas_choice_papers.find_one({'id': cp_id}, {'_id': 0})
    check('g started Student Choice paper keeps its questions (same doc)', cp1 == cp0 and len(cp1.get('questions') or []) == 3, '')
    check('no real DB handle touched', not H.leftover_real_handles())


def keep_db():
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} phase2_adv_t1_278 {int(time.time())}\n')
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
