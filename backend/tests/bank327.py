"""TEST-ONLY iteration 327 (Phase 2–3): Matched › Yaad and Matched from the whole database, end to end with stand-in AI. Isolated test DB
(kept), no real AI. Fixtures are written straight into the isolated DB: website tests (chapter, PYQ, AITS, a late one, a TEST copy),
the High Chance list, a Bloodline mock and one real 2027 paper with its four read questions.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/bank327.py
"""
import asyncio
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, RESULTS, check, client, mkstaff  # noqa: E402
from tejas import bank_match as BM  # noqa: E402
from tejas import bank_pick as P  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402

DB = H.TDB
IST = timezone(timedelta(hours=5, minutes=30))
BEFORE = datetime(2026, 10, 1, tzinfo=IST).timestamp()
AFTER = datetime(2027, 2, 1, tzinfo=IST).timestamp()
SENT = []


def J(r):
    try:
        b = r.json() or {}
        return b.get('data', b) if isinstance(b, dict) and b.get('_enveloped') else b
    except Exception:  # noqa: BLE001
        return {}


def q(qid, n, text, opts, ans, typ='mcq', subject='Physics'):
    return {'id': qid, 'number': n, 'subject': subject, 'section': subject, 'type': typ, 'text': text, 'render_mode': 'written',
            'options': dict(zip('ABCD', opts)) if opts else {}, 'answer': ans, 'solution': 'Worked: ' + text[:40], 'disposition': 'standard', 'topic': 'Kinematics'}


PROJ = 'A ball is thrown with speed 40 m/s at 30 degrees above the horizontal. Its time of flight is'
PROJ_REAL = 'A particle is projected with speed 20 m/s at 30 degrees above the horizontal. Its time of flight is'
LENS = 'A convex lens of focal length 20 cm forms a real image at 60 cm. The object distance is'
LENS_REAL = 'A convex lens of focal length 10 cm forms a real image at 30 cm. Find the object distance'
WAVE = 'Two waves of amplitude 3 and 4 superpose with phase difference 90 degrees. The resultant amplitude is'


def fp_of(text):
    t = text.lower()
    topic = 'projectile time of flight' if 'flight' in t else 'lens formula object distance' if 'lens' in t else 'wave superposition amplitude' if 'wave' in t else 'circular motion'
    return {'F1': topic, 'F2': 'given setup ' + topic, 'F3': 'NUMBERS', 'F4': 'find ' + topic, 'F5': 'VALUE', 'F6': 'apply formula ' + topic,
            'F7': 'use ' + topic, 'F8': topic + ' relation', 'F9': 'none', 'F10': 'STANDARD'}


def family_of(text):
    t = text.lower()
    return ('Kinematics', 'Projectile', 'Time of flight') if 'flight' in t else ('Ray optics', 'Lens', 'Lens formula') if 'lens' in t \
        else ('Waves', 'Superposition', 'Amplitude') if 'wave' in t else ('Kinematics', 'Circular', 'Speed')


def stand_in(system, text, images=()):
    SENT.append(text)
    data = json.loads(text)
    if system == YR.READ:
        f, tp, st = family_of(data['question_text'])
        return {'visual': {'type': 'None', 'description': ''}, 'paths': [{'family': f, 'topic': tp, 'subtopic_family': st, 'is_new': False}],
                'alt_families': [], 'fingerprint': fp_of(data['question_text']), 'key_agrees': True, 'problems': []}, {'model': 'stand-in-opus'}
    if system == BM.SHORTLIST:
        ids = [line.split(' | ')[0] for line in data['cards']]
        return {'picks': [{'card_id': i, 'why': 'stand-in'} for i in ids], 'none_reason': None}, {'model': 'stand-in-opus'}
    if system == BM.DEEP:
        stem = data['REAL']['stem'].lower()
        out = []
        for c in data['DATABASE']:
            same = ('flight' in stem and 'flight' in c['stem'].lower()) or ('lens' in stem and 'lens' in c['stem'].lower())
            v = 'SAME' if same else 'DIFFERENT'
            out.append({'card_id': c['card_id'], 'verdicts': {k: {'v': v, 'why': 'x'} for k in ('concept', 'given', 'asked', 'method', 'decisive_step', 'relations', 'structure')},
                        'same_data': False, 'transfer': {'answer': 'DIRECT' if same else 'NO', 'why': 'x'}, 'visual_checked': True, 'differences': []})
        return {'pairs': out}, {'model': 'stand-in'}
    raise AssertionError('unexpected prompt')


async def fixtures():
    ch = [q('c1', 1, PROJ, ['2 s', '4 s', '6 s', '8 s'], 'B'), q('c2', 2, 'A body moves in a circle of radius 2 m with speed 4 m/s. Its acceleration is',
                                                                ['2', '4', '8', '16'], 'C'), q('c3', 3, WAVE, ['5', '7', '1', '12'], 'A')]
    await DB.tejas_sets.insert_many([
        {'id': 'TEST_ch1', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'chapter', 'title': 'Kinematics 1', 'published_at': BEFORE, 'questions': ch},
        {'id': 'TEST_pyq1', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'pyq', 'title': 'JEE Main 2025 · 22 Jan S1', 'published_at': BEFORE - 99,
         'questions': [q('p1', 7, WAVE, ['5', '7', '1', '12'], 'A')]},
        {'id': 'TEST_aits1', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'mock', 'title': 'AITS Mock 12', 'published_at': BEFORE,
         'series_date': '2026-10-01', 'questions': [q('a5', 5, LENS, ['15 cm', '30 cm', '45 cm', '60 cm'], 'B')]},
        {'id': 'TEST_late', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'chapter', 'title': 'Optics late', 'published_at': AFTER,
         'questions': [q('l1', 1, LENS_REAL + ' (late copy)', ['15 cm', '30 cm', '45 cm', '60 cm'], 'A')]},
        {'id': 'TEST_hidden', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'chapter', 'title': 'TEST copy', 'published_at': BEFORE,
         'questions': [q('h1', 1, PROJ_REAL, ['1 s', '2 s', '3 s', '4 s'], 'B')]},
        {'id': 'TEST_real', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'shift', 'title': 'JEE Main 2027 · 21 Jan S1', 'published_at': AFTER,
         'questions': [q('r1q', 1, PROJ_REAL, ['1 s', '2 s', '3 s', '4 s'], 'B'), q('r2q', 2, LENS_REAL, ['15 cm', '30 cm', '45 cm', '60 cm'], 'A'),
                       q('r3q', 3, 'A wave pulse travels on a string. Find its speed', ['1', '2', '3', '4'], 'A'), q('r4q', 4, 'Find the moment of inertia of a rod', ['1', '2', '3', '4'], 'D')]}])
    await DB.tejas_matched_cards.insert_one({'_id': 'M12Q05', 'link': {'state': 'attached', 'set_id': 'TEST_aits1', 'qid': 'a5', 'read_key': 'TEST_k5'},
                                             'family': {'family': 'Ray optics'},
                                             'read': {'state': 'done', 'key': 'TEST_k5', 'fingerprint': fp_of(LENS), 'words': ['lens', 'focal', 'object', 'distance'], 'at': BEFORE}})
    await DB.tejas_hc_settings.update_one({'_id': 'jee-main'}, {'$set': {'open': {'Physics': True}}}, upsert=True)
    await DB.tejas_hc_items.insert_one({'_id': 'TEST_hc1', 'subject': 'Physics', 'removed': False, 'added_at': BEFORE, 'import_title': 'HC Physics', 'source_number': 45,
                                        'question': {**q('hcq', 45, PROJ + ' (HC)', ['2 s', '4 s', '6 s', '8 s'], 'B'), 'source_label': 'PHY-045'}})
    await DB.tejas_choice_papers.insert_one({'_id': 'TEST_s200', 'id': 'TEST_s200', 'test_kind': 'score200', 'user_id': None, 'open': True, 'title': 'Bloodline · Mock 03',
                                             'created_at': BEFORE, 'score200': {'series': 'bloodline', 'kind': 'original'},
                                             'questions': [q('b7', 7, 'A disc rolls without slipping. Find its kinetic energy', ['1', '2', '3', '4'], 'C')]})
    await DB.tejas_matched_papers.insert_one({'_id': 'TEST_real', 'on': True, 'auto': True, 'origin': 'nta', 'date': '2027-01-21', 'shift': 1, 'questions': 4,
                                              'title': 'JEE Main 2027 · 21 Jan S1'})
    for n, (text, ans) in enumerate([(PROJ_REAL, 'B'), (LENS_REAL, 'A'), ('A wave pulse travels on a string. Find its speed', 'A'),
                                     ('Find the moment of inertia of a rod', 'D')], 1):
        f, tp, st = family_of(text)
        await DB.tejas_matched_reals.insert_one({'_id': f'TEST_real:r{n}q', 'paper': 'TEST_real', 'set_id': 'TEST_real', 'qid': f'r{n}q', 'number': n, 'subject': 'Physics',
                                                 'format': 'mcq', 'stage': 'done', 'created_at': AFTER,
                                                 'read': {'stem': text, 'options': [], 'paths': [{'family': f, 'topic': tp, 'subtopic_family': st}], 'alt_families': [],
                                                          'fingerprint': fp_of(text), 'words': sorted(set(text.lower().split())), 'solution': {'answer': ans}, 'at': AFTER}})


async def drain():
    BM._state['running'] = False
    await BM.drain()


def pure():
    m = lambda card, rung, score=50, **k: {'card': card, 'rung': rung, 'score': score, **k}  # noqa: E731
    near = P.nearest([m('Y2', 'D', 90), m('Y1', 'B', 60), m('Y3', 'B', 60, transfer='DIRECT'), m('Y4', 'T', 99), m('Y5', 'F'), m('Y6', 'C2')])
    check('closest order: rung first, then score, then DIRECT; at most 4', [x['card'] for x in near] == ['Y3', 'Y1', 'Y6', 'Y2'], [x['card'] for x in near])
    best = [(f'r{i}', m(f'Y{i}', 'C2', 80 - i)) for i in range(60)]
    got = P.choose(best)
    check('more than 51 firm: the closest 51 shown, the rest kept as "aur bhi pakke"', len(got['chosen']) == 51 and len(got['more_firm']) == 9)
    few = [(f'r{i}', m(f'Y{i}', r)) for i, r in enumerate(['B'] * 30 + ['D'] * 3 + ['S'] * 2 + ['T'] * 2 + ['F'] * 5 + ['F'] * 2)]
    got = P.choose(few)
    check('fewer than 38: filled Same concept > subtopic > topic, then Same chapter only to reach 38 (red)', len(got['chosen']) == 38
          and got['filled'] == {'D': 3, 'S': 2, 'T': 2, 'F': 1} and got['red'], got['filled'])
    tie = P.ordered([('r1', m('Y1', 'B', 70)), ('r2', m('Y1', 'B', 70)), ('r3', m('Y9', 'B', 70))])
    check('a tie: a card not used yet goes first', [x[0] for x in tie] == ['r1', 'r3', 'r2'], tie)
    check('the same input in another order gives the same choice', P.signature(P.choose(best)['chosen']) == P.signature(P.choose(list(reversed(best)))['chosen']))


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    YR.CALLS.update(opus=stand_in, second=stand_in, figure=stand_in)
    pure()
    await fixtures()
    own, _ = await mkstaff('owner', 'bank327')
    stu = client()
    await stu.post('/api/auth/phone/signup', json={'phone': '9512345678', 'pin': '4826', 'confirm_pin': '4826'})
    r = await own.post('/api/admin/matched/yaad/sync')
    secs = {s['section']: s for s in J(r).get('sections', [])}
    print('SECTIONS', secs, flush=True)
    check('sync: every section counted (TEST copy left out)', r.status_code == 200 and secs['Chapter-wise']['cards'] == 4 and secs['PYQ']['cards'] == 5
          and secs['AITS']['cards'] == 1 and secs['High Chance']['cards'] == 1 and secs['Bloodline']['cards'] == 1, secs)
    wave = await DB.tejas_yaad_cards.find_one({'text': WAVE})
    check('the same question in two sections is one card with both places (oldest first)', [x['section'] for x in wave['locations']] == ['PYQ', 'Chapter-wise'],
          wave.get('locations'))
    aits = await DB.tejas_yaad_cards.find_one({'text': LENS})
    check('an AITS question already read by Matched keeps that reading (never read again)', aits['read'].get('reused') == 'aits' and aits['read']['state'] == 'done')
    check('no card from the TEST copy', not await DB.tejas_yaad_cards.count_documents({'locations.set_id': 'TEST_hidden'}))
    r = await own.put('/api/admin/matched/yaad/limits', json={'low': 2, 'high': 3})
    check('owner sets the shift limits (test: 2–3)', r.status_code == 200)
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': True}})
    await drain()
    for _ in range(3):
        if not await DB.tejas_bank_reals.count_documents({'stage': {'$in': ['queued', 'listed', 'shortlisted']}}) and not await DB.tejas_yaad_cards.count_documents({'read.state': 'unread'}):
            break
        await drain()
    st = J(await own.get('/api/admin/matched/yaad'))
    print('YAAD', {k: st.get(k) for k in ('cards', 'read', 'unread', 'failed', 'today', 'reals', 'note')}, flush=True)
    check('"Padhai chalao": every card read once (Opus stand-in); today\'s calls counted', st['unread'] == 0 and st['read'] == st['cards'] and st['today']['opus'] > 0)
    calls = st['today']['calls']
    v = J(await own.get('/api/admin/matched/bank/TEST_real'))
    rows = {x['number']: x for x in v.get('rows', [])}
    print('VIEW', v.get('checks'), [(n, [(m['name'], m['by'], m['sources'][0]) for m in x['nearest']]) for n, x in rows.items()], flush=True)
    r1 = rows[1]['nearest']
    check('Q1 (projectile): closest is a Same-question-level pair checked by both AI, sources oldest first, both copies listed',
          r1 and r1[0]['by'] == 'ai' and r1[0]['rung'] in ('A', 'B') and r1[0]['agree'] == 'CONFIRMED' and len(r1) >= 2, r1[:2])
    check('Q2 (lens): the AITS question matches; the copy put on the website after the shift never comes', rows[2]['nearest'] and rows[2]['nearest'][0]['sources'][0].startswith('AITS Mock 12')
          and all('Optics late' not in s for m in rows[2]['nearest'] for s in m['sources']), rows[2]['nearest'][:1])
    check('Q3 (wave pulse): only a tag rung (Same topic / chapter), shown with its real name', rows[3]['nearest'] and rows[3]['nearest'][0]['by'] == 'tags'
          and rows[3]['nearest'][0]['rung'] in ('S', 'T', 'F'), rows[3]['nearest'][:1])
    check('Q4: nothing near is shown as nothing (never "Not a match")', all(m['rung'] != 'E' for x in rows.values() for m in x['nearest']))
    check('the real paper never matches itself', all(m['sources'] and 'JEE Main 2027' not in s for x in rows.values() for m in x['nearest'] for s in m['sources']))
    check('Pakki jaanch all green: 4/4 read and checked, no Same chapter, all before the shift, count 2–3, same again', v['green'] and v['matched'] in (2, 3), v.get('checks'))
    v2 = J(await own.get('/api/admin/matched/bank/TEST_real'))
    check('the same list when read again', v2['signature'] == v['signature'])
    top = r1[0]
    r = await own.post('/api/admin/matched/bank/TEST_real/remove', json={'real': rows[1]['real'], 'card': top['card'], 'on': True})
    v3 = J(await own.get('/api/admin/matched/bank/TEST_real'))
    n1 = {x['number']: x for x in v3['rows']}[1]['nearest']
    check('"Hatao": that claim goes and the next closest takes its place', r.status_code == 200 and n1 and n1[0]['card'] != top['card'], n1[:1])
    await own.post('/api/admin/matched/bank/TEST_real/remove', json={'real': rows[1]['real'], 'card': top['card'], 'on': False})
    r = await own.post('/api/admin/matched/bank/TEST_real/publish', json={})
    print('PUBLISH', r.status_code, r.text[:300], flush=True)
    check('publish (checks green)', r.status_code == 200 and J(r).get('id') == '2027-01-21-s1', r.text[:200])
    raw = await stu.get('/api/matched/2027-01-21-s1')
    pub = J(raw)
    it = pub.get('items') or []
    out = Path('/app/docs/app_reply_v7/samples')
    if out.is_dir():   # the app team's sample of a whole-database shift, the exact body the app receives
        (out / '34_matched_whole_database_shift.json').write_text(json.dumps(
            {'request': 'GET /api/matched/2027-01-21-s1', 'body': None, 'status': raw.status_code, 'response': json.loads(raw.text),
             'note': 'TEST data. Same shape as an AITS shift; new per match: question_key (Yaad id), rung, score, locations. headline is new.'},
            indent=2, ensure_ascii=False))
    o = (it[0]['ours'] or [{}])[0] if it else {}
    print('APP ITEM', json.dumps(it[0] if it else {}, ensure_ascii=False)[:900], flush=True)
    check('the app\'s shift: headline, each JEE question with up to 4 of ours, each with source line, rung name, Yaad id and all places',
          pub.get('headline', '').startswith('4 mein se') and it and all(len(x['ours']) <= 4 for x in it) and o.get('source') and o.get('tag') in P.G.NAMES.values()
          and o.get('question_key', '').startswith('Y') and o.get('locations') and o.get('rung'), pub.get('headline'))
    lst = J(await stu.get('/api/matched'))
    check('the list carries the headline too', any(x.get('headline') for x in lst.get('shifts', [])))
    check('"Attempt all matched" paper made from the matches', bool(pub.get('paper_id')))
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': True}})
    await drain()
    st2 = J(await own.get('/api/admin/matched/yaad'))
    check('run again with nothing new: no AI call at all (read once, kept)', st2['today']['calls'] == calls, (calls, st2['today']['calls']))
    await DB.tejas_sets.insert_one({'id': 'TEST_ch2', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'chapter', 'title': 'Waves 2', 'published_at': BEFORE,
                                    'questions': [q('w1', 1, 'A wave pulse travels on a stretched string of tension T. Find its speed', ['1', '2', '3', '4'], 'A')]})
    await own.post('/api/admin/matched/yaad/sync')
    before = len(SENT)
    await drain()
    await drain()
    new_texts = SENT[before:]
    short = [json.loads(t) for t in new_texts if '"cards"' in t]
    print('NEW CALLS', len(new_texts), [len(s['cards']) for s in short], flush=True)
    check('a new card in Yaad: it is read once, and only the new card goes to the shortlist (old ones never again)',
          any('"question_text"' in t for t in new_texts) and short and all(len(s['cards']) == 1 for s in short), [len(s['cards']) for s in short])
    phone = '9512345678'
    check('no student data ever went to the AI', not any(phone in t or 'user_id' in t for t in SENT))
    check('the old AITS count is untouched (no AITS pairs written)', not await DB.tejas_matched_pairs.count_documents({}))
    r1, r2 = await stu.get('/api/admin/matched/yaad'), await stu.post('/api/admin/matched/bank/TEST_real/publish', json={})
    check('a student cannot open the owner doors', r1.status_code in (401, 403) and r2.status_code in (401, 403), (r1.status_code, r2.status_code))
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} bank327 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
