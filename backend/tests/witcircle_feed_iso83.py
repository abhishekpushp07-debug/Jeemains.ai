"""TEST-ONLY Phase 83 (REQ-410–428, JRN-385–397): the Witcircle feed v1 on a disposable isolated NEET database, proven end to end
against the stand-in Witcircle server (tests/witcircle_standin.py). A TEST key exists only inside this process.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/witcircle_feed_iso83.py
"""
import asyncio, json, os, re, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff, drain, client  # noqa: E402
from publish_neet_iso35 import sit, student  # noqa: E402
from witcircle_standin import StandIn  # noqa: E402
from tejas import structure, exam_site  # noqa: E402
from tejas import feed_build as FB, feed_core as FC  # noqa: E402

TEST_KEY = 'TEST-witcircle-feed-key-' + uuid.uuid4().hex   # never a real key; this process only
SUBJ = ['Physics', 'Chemistry', 'Botany', 'Zoology']
BLOB = {}
NOW = time.time()
OUT = {}
FORBIDDEN = ('answer', 'solution', 'correct', 's_refs', 'q_refs', 'solution_pictures')


def fake_crop(source, ref):
    return b'\x89PNG-TEST-' + json.dumps(ref, sort_keys=True).encode()


FB.crop_bytes, FB.put_bytes, FB.get_bytes = fake_crop, BLOB.__setitem__, BLOB.__getitem__


def QID(tag, i):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f'{tag}-q{i}'))


def qset(tag, n=180, pic=None):
    qs = [{'id': QID(tag, i), 'number': i, 'type': 'mcq', 'subject': SUBJ[(i - 1) // 45], 'section': SUBJ[(i - 1) // 45], 'chapter': 'Feed chapter',
           'options': {k: f'{k} option {i}' for k in 'ABCD'}, 'answer': 'ABCD'[i % 4], 'text': f'NEET feed {tag} Q{i}', 'solution': f'Because {i}',
           **({'q_refs': [{'file_id': 'F1', 'page': 1, 'box': pic}], 's_refs': [{'file_id': 'F1', 'page': 2, 'box': pic}]} if pic and i == 1 else {})} for i in range(1, n + 1)]
    return qs


RULES = {'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0, 'navigation': 'free', 'numeric_policy': 'integer_exact', 'solution_release': 'after_submit'}


async def paper(sid, title, kind='mock', section='neet-ug:mocks', pic=None, **extra):
    qs = qset(sid, pic=pic)
    await H.TDB.tejas_sets.insert_one({'id': sid, 'status': 'published', 'audience': 'all', 'title': title, 'version': 1, 'revision': 1, 'created_at': NOW - 100,
                                      'exam': 'NEET UG', 'catalog_section_id': section, 'test_kind': kind, 'questions': qs, 'rules': RULES,
                                      'source': 'TEST', 'attribution': 'TEST', 'rights_confirmed': True, **extra})
    return qs


def unwrap(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) and 'data' in j else j


def scan(obj, words):
    """Every key or string anywhere in obj that matches one of words (exact key names; substrings in strings)."""
    hits = []
    def walk(o, path=''):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in words and not (k == 'correct' and isinstance(v, (int, float)) and not isinstance(v, bool)):   # a number is the +4 marking, not a correct flag
                    hits.append(path + '.' + k)
                walk(v, path + '.' + str(k))
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f'{path}[{i}]')
    walk(obj)
    return hits


async def doors(si):
    return ['/api/feed/v1'] + [f'/api/feed/v1/{f}' for f in FB.FEEDS]



def _no108(x):
    """Phase 108 D: the feed page adds the declared app_chapter / app_chapters beside official chapter names; the source build has none."""
    if isinstance(x, list):
        return [_no108(i) for i in x]
    if isinstance(x, dict):
        return {k: _no108(v) for k, v in x.items() if k not in ('app_chapter', 'app_chapters')}
    return x


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    FC.REFRESH_SECONDS = 0
    own, _ = await mkstaff('owner', 'own83')
    kid = await student('F83A')
    anon = client()
    await H.TDB.files.insert_one({'id': 'F1', 'path': 'TEST/original-private.pdf', 'kind': 'pdf'})
    p1 = await paper('FEED_P1', 'NEET Feed Mock 1', pic=[0, 0, 100, 100])
    await paper('FEED_P2', 'NEET Feed PYQ 2025', kind='pyq', section='neet-ug:pyq', pyq_year=2025)
    await paper('FEED_DRAFT', 'NEET Feed Draft', status='draft')
    await H.TDB.tejas_sets.update_one({'id': 'FEED_DRAFT'}, {'$set': {'status': 'draft'}})
    await paper('FEED_LIB', 'NEET Feed Library', owner_unlive=True)
    await paper('FEED_TEST', 'TEST NEET Feed hidden')
    await paper('FEED_FIX', 'NEET Feed fixture', test_fixture=True)
    await paper('FEED_RESTR', 'NEET Feed restricted', audience='restricted', allowed_phones=['9000000000'])
    # a series of our own: day 1 released, day 2 open but not released, day 3 not yet open
    from tejas.series_admin import series
    sec = (await H.TDB.tejas_catalog_sections.find_one({'exam_slug': 'neet-ug', 'kind': 'aits'}))['id']
    from datetime import datetime, timedelta, timezone
    from tejas.live_series import window
    ist = (datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).date()
    days = [(ist + timedelta(days=i - 1)).isoformat() for i in range(3)]   # yesterday (released), today (open, not released), tomorrow (not open)
    cfg = {'_id': 'feed-series', 'id': 'feed-series', 'title': 'All India NEET Feed Series', 'exam_slug': 'neet-ug', 'section_id': sec,
           'first_date': days[0], 'days': 3, 'open_time': '00:01', 'last_start': '20:59', 'close_time': '23:59', 'shown': True, 'builtin': False, 'created_at': NOW}
    await series.insert_one(dict(cfg))
    wins = [window(d) for d in days]
    for i in range(3):
        await paper(f'FEED_S{i + 1}', f'All India NEET Feed Test {i + 1:02d}', kind='series', section=sec, series_id='feed-series', series_date=days[i], series_window=wins[i])
    # Score 650, High Chance, a Yaad card
    s650 = qset('S650')
    await H.TDB.tejas_choice_papers.insert_one({'id': 's200-bl-01-r1', 'title': 'Bloodline Mock 01', 'test_kind': 'score200', 'user_id': None, 'open': True,
                                                'score200': {'series': 'bloodline', 'mock': 1, 'kind': 'original', 'version': 1}, 'questions': s650, 'rules': RULES})
    await H.TDB.tejas_hc_settings.update_one({'_id': 'neet-ug'}, {'$set': {'open': {'Botany': True}}}, upsert=True)
    for i, removed in ((1, False), (2, False), (3, True)):
        await H.TDB.tejas_hc_items.insert_one({'_id': f'hc-bot-{i:04x}', 'id': f'hc-bot-{i:04x}', 'subject': 'Botany', 'removed': removed, 'source_number': i,
                                              'question': {'id': f'hcq{i}', 'type': 'mcq', 'subject': 'Botany', 'text': f'HC Botany {i}', 'options': {k: k for k in 'ABCD'}, 'answer': 'A'}})
    await H.TDB.tejas_hc_items.insert_one({'_id': 'hc-phy-0001', 'id': 'hc-phy-0001', 'subject': 'Physics', 'question': {'id': 'hcp', 'type': 'mcq', 'subject': 'Physics', 'text': 'closed', 'answer': 'B'}})
    for cid, sid in (('Y' + 'a' * 20, 'FEED_P1'), ('Y' + 'b' * 20, 'FEED_DRAFT')):
        await H.TDB.tejas_yaad_cards.insert_one({'_id': cid, 'id': cid, 'exam': 'neet-ug', 'subject': 'Physics', 'type': 'mcq', 'text': 'card', 'options': ['1', '2', '3', '4'],
                                                'answer': ['A'], 'locations': [{'section': 'Mocks', 'set_id': sid, 'question_id': QID(sid, 2), 'number': 2}], 'card': {}})
    # a student sits Mock 1 (Q1..Q100 right)
    _, aid, _ = await sit(kid, 'FEED_P1', p1, lambda q: q['answer'] if q['number'] <= 100 else None)
    await drain(200)
    me = await H.TDB.tejas_attempts.find_one({'id': aid}, {'user_id': 1})
    done = await H.TDB.tejas_attempts.find_one({'id': aid}, {'_id': 0})
    tst = await student('F83T')
    tuid = (await H.TDB.tejas_phone_profiles.find_one({'name': 'TEST F83T'}) or {}).get('id')
    await H.TDB.tejas_phone_profiles.update_one({'id': tuid}, {'$set': {'test_account': True}})
    await H.TDB.tejas_attempts.insert_many([{**done, 'id': 'ATT-OPEN-DAY', 'set_id': 'FEED_S2', 'series_id': 'feed-series', 'start_key': 'k83-open-day', 'start_request_keys': ['k83-open-day']},
                                           {**done, 'id': 'ATT-TEST-ACCOUNT', 'user_id': tuid, 'start_key': 'k83-test-acc', 'start_request_keys': ['k83-test-acc']}])
    await H.TDB.tejas_hc_items.insert_one({'_id': 'hc-bot-0f0f', 'id': 'hc-bot-0f0f', 'subject': 'Botany', 'import_title': 'TEST G7 High Chance Botany (fixture)',
                                          'question': {'id': 'hct', 'type': 'mcq', 'subject': 'Botany', 'text': 'TEST import', 'options': {k: k for k in 'ABCD'}, 'answer': 'A'}})
    prof = await H.TDB.tejas_phone_profiles.find_one({'name': 'TEST F83A'}) or {}

    # JRN-385: no key → every door 503 {off: true}, signed and unsigned; the switch is Off by default
    os.environ.pop(FC.KEY_ENV, None)
    si = StandIn(anon, TEST_KEY)
    bad = []
    for p in await doors(si) + ['/api/feed/v1/NO_SUCH_Feed!']:
        for r in (await anon.get(p), await si.get(p)):
            if r.status_code != 503 or r.json() != {'off': True}:
                bad.append((p, r.status_code, r.text[:80]))
    check('no WITCIRCLE_FEED_KEY: every door (index + 14 feeds + a picture), signed and unsigned, is 503 {off: true} with no data', not bad
          and (await anon.get('/api/media/feed/v1/' + 'a' * 64 + '.png')).status_code == 503, bad[:3])
    r = await own.put('/api/admin/witcircle-feed', json={'on': True})
    check('without the key the owner cannot turn it On (409, says why); it stays Off', r.status_code == 409 and 'key' in r.text and not await FC.is_on(), r.text[:160])
    os.environ[FC.KEY_ENV] = TEST_KEY
    bad = [p for p in await doors(si) if (lambda r: r.status_code != 503 or r.json() != {'off': True})(await si.get(p))]
    check('TEST key set, switch Off (default): every door 503 {off: true}, even rightly signed', not bad and not await FC.is_on(), bad[:3])

    # REQ-428: the owner's card; students 403
    c = unwrap(await own.get('/api/admin/witcircle-feed'))
    check('Super Admin card: switch Off, "Key: set" here (TEST key), the key value never shown', c['on'] is False and c['key_set'] is True and TEST_KEY not in json.dumps(c), c)
    check('a student cannot read or press the card (403)', (await kid.get('/api/admin/witcircle-feed')).status_code == 403
          and (await kid.put('/api/admin/witcircle-feed', json={'on': True})).status_code == 403 and (await anon.get('/api/admin/witcircle-feed')).status_code == 401)
    r = await own.put('/api/admin/witcircle-feed', json={'on': True})
    check('the owner turns it On (audited)', r.status_code == 200 and await H.TDB.tejas_audits.count_documents({'action': 'Witcircle feed switch', 'detail': 'on'}) == 1, r.text[:200])

    # JRN-387 / Q-2: forged requests, ≥ 20 per door, never data
    leaks, n = [], 0
    for p in await doors(si):
        params = {'cursor': '0'} if p != '/api/feed/v1' else {}
        good = si.headers(p, params)
        forged = [{}, si.headers(p, params, key='wrong-key'), si.headers(p, params, ts=time.time() - 361), si.headers(p, params, ts=time.time() + 400),
                  {**good, 'X-Feed-Signature': good['X-Feed-Signature'][:-1] + ('0' if good['X-Feed-Signature'][-1] != '0' else '1')},
                  {**si.headers(p, params), 'X-Feed-Nonce': 'short'}, si.headers('/api/feed/v1/other', params), {**si.headers(p, params), 'X-Feed-Timestamp': 'abc'},
                  {k: v for k, v in si.headers(p, params).items() if k != 'X-Feed-Nonce'}, {k: v for k, v in si.headers(p, params).items() if k != 'X-Feed-Signature'}]
        forged += [si.headers(p, {'cursor': '5'}) for _ in range(3)]   # signed for another cursor than sent
        forged += [si.headers(p, params, key=TEST_KEY[:-1]) for _ in range(3)] + [si.headers(p, params, ts=time.time() - 3600) for _ in range(2)]
        forged += [si.headers(p, {**params, 'limit': '1'}), {**si.headers(p, params), 'X-Feed-Signature': ''}, {**si.headers(p, params), 'X-Feed-Nonce': 'x' * 65},
                   {**si.headers(p, params), 'X-Feed-Signature': 'z' * 64}]
        for h in forged:
            r = await anon.get(p, params=params, headers=h); n += 1
            if r.status_code != 401 or 'items' in r.text or 'feeds' in r.text:
                leaks.append((p, r.status_code))
        r1 = await anon.get(p, params=params, headers=good)
        r2 = await anon.get(p, params=params, headers=good); n += 2
        if r1.status_code != 200 or r2.status_code != 401:
            leaks.append((p, 'replay', r1.status_code, r2.status_code))
        for c_ in (own, kid):   # a signed-in browser session is never enough
            r = await c_.get(p, params=params); n += 1
            if r.status_code != 401:
                leaks.append((p, 'session', r.status_code))
    check(f'{n} forged / replayed / session requests over 15 doors ({n // 15} each, ≥ 20): every one 401, 0 with data; the genuine one 200 once', not leaks, leaks[:5])

    # JRN-388: a full pull rebuilds everything
    si = StandIn(anon, TEST_KEY)
    got = await si.pull_all()
    P = si.copy['papers']
    check('full pull: Live papers only (Mock, PYQ, the 2 opened series days); never Draft, Library, TEST-titled, TEST fixture, restricted or a day not open yet',
          set(P) == {'FEED_P1', 'FEED_P2', 'FEED_S1', 'FEED_S2'}, sorted(P))
    m1 = P.get('FEED_P1', {})
    by = {s: sum(1 for q in m1.get('questions', []) if q['subject'] == s) for s in SUBJ}
    check('a paper is 180 = 45 × Physics / Chemistry / Botany / Zoology, MCQ A–D, +4 / −1, 720', m1.get('count') == 180 and set(by.values()) == {45}
          and all(q['type'] == 'mcq' and sorted(q['options']) == list('ABCD') for q in m1['questions'])
          and (m1['rules']['correct'], m1['rules']['wrong']) == (4, -1) and m1['count'] * m1['rules']['correct'] == 720, (m1.get('count'), by))
    content = {f: si.copy[f] for f in ('papers', 'score650', 'high-chance', 'series', 'catalogue', 'matched-cards', 'chapter-wise', 'choice', 'misfire')}
    check('Q-1: no answer, solution, correct flag or private picture ref anywhere in the content feeds', not scan(content, FORBIDDEN), scan(content, FORBIDDEN)[:5])
    check('JRN-391 before release: the open series day 2 has no key; Mock / PYQ keys never go globally', set(si.copy['keys']) == {'FEED_S1'}, sorted(si.copy['keys']))
    k1 = si.copy['keys'].get('FEED_S1', {})
    check('after release (day 1): keys and solutions present', len(k1.get('questions', [])) == 180 and all(q['answer'] and q['solution'] for q in k1['questions']), len(k1.get('questions', [])))
    S = si.copy['series'].get('feed-series', {})
    check('series feed: the 3 days with times; a day\'s paper id only once its paper is fed', [x['set_id'] for x in S.get('slots', [])] == ['FEED_S1', 'FEED_S2', None]
          and all(x.get('opens_at') for x in S.get('slots', [])), [x.get('set_id') for x in S.get('slots', [])])
    sc = si.copy['score650'].get('s200-bl-01-r1', {})
    check('Score 650: the Live mock, 180 questions, no keys', sc.get('count') == 180 and sc.get('series') == 'bloodline', sc.get('count'))
    check('High Chance: only open subjects (Botany), never a removed question', set(si.copy['high-chance']) == {'hc-bot-0001', 'hc-bot-0002'}, sorted(si.copy['high-chance']))
    mc = si.copy['matched-cards']
    check('Matched cards: only cards placed on a fed paper (MCQ, 4-subject exam), with tags / level fields', set(mc) == {'Y' + 'a' * 20}
          and mc['Y' + 'a' * 20]['type'] == 'mcq' and 'fields' in mc['Y' + 'a' * 20], sorted(mc))
    cat = si.copy['catalogue']
    check('catalogue: the NEET UG exam and its sections', 'exam:neet-ug' in cat and any(k.startswith('section:') for k in cat), sorted(cat)[:6])
    res = si.copy['results'].get(aid, {})
    check('results: the attempt with its score (400 = 100 right), the original version listed, latest as default', (res.get('summary') or {}).get('score') == 400
          and res.get('default_version') == 'original' and res.get('score_versions', [{}])[0]['id'] == 'original', (res.get('summary') or {}).get('score'))
    check('an open series day\'s attempt waits for its result release; a test account\'s attempt and a TEST-imported High Chance question never go',
          'ATT-OPEN-DAY' not in si.copy['results'] and 'ATT-OPEN-DAY' not in si.copy['rank'] and 'ATT-TEST-ACCOUNT' not in si.copy['results']
          and 'ATT-TEST-ACCOUNT' not in si.copy['rank'] and 'hc-bot-0f0f' not in si.copy['high-chance'], sorted(si.copy['results']))
    rk = si.copy['rank'].get(aid, {})
    check('rank: the attempt data Rank needs (score, maximum, times) by pseudonym', rk.get('score') == 400 and rk.get('maximum') == 720 and rk.get('seconds') is not None, rk)
    pseud = res.get('student', '')
    flat = json.dumps(si.copy)
    pii = [w for w in (me['user_id'], prof.get('phone', 'x' * 9), 'TEST F83A', '4826', 'session') if w and w in flat]
    check('JRN-393: a student is only a pseudonym p_<32 hex>; no user id, phone, name, PIN or session anywhere in the feed', re.fullmatch(r'p_[0-9a-f]{32}', pseud or '')
          and not pii and rk.get('student') == pseud, pii)
    pics = sorted(si.copy['pictures'])
    checks = [await si.check_picture(si.copy['pictures'][s]['url']) for s in pics]
    check('Q-6 / JRN-390: every picture URL hash-named, 200, Cache-Control public, max-age=31536000, immutable, same bytes twice, hash = sha256(bytes)', pics
          and all(c_['hash_named'] and c_['ok'] and c_['immutable'] and c_['same'] and c_['hash_true'] for c_ in checks), [(s[:8], {k: v for k, v in c_.items() if k != 'bytes'}) for s, c_ in zip(pics, checks)][:3])
    q1 = m1['questions'][0]
    check('a question carries its picture as a hash URL; the original upload is never addressed', q1['pictures'] and q1['pictures'][0].startswith('/api/media/feed/v1/')
          and 'original-private' not in flat and (await anon.get(f'/api/attempts/{aid}/questions/{q1["id"]}/asset/question/0')).status_code == 401, q1.get('pictures'))
    before = await FB.build()
    mism = [(f, i) for f in before for i in set(before[f]) | set(si.copy.get(f, {})) if {**before[f].get(i, {}), 'id': i} != _no108(si.copy.get(f, {}).get(i))]
    check('Q-3: the stand-in\'s rebuilt copy equals the source after the full pull (0 mismatches)', not mism, mism[:5])
    r = await si.get('/api/feed/v1/papers', {'cursor': '0', 'limit': 500})
    r2 = await anon.get('/api/feed/v1/papers', params={'cursor': '0', 'limit': 500}, headers={**si.headers('/api/feed/v1/papers', {'cursor': '0', 'limit': 500}), 'If-None-Match': r.headers['etag']})
    check('ETag-friendly: the same page asked again with If-None-Match is 304', r2.status_code == 304, r2.status_code)

    # JRN-389 / JRN-392: a picture changes, a paper is added, another hidden, the owner corrects a key → the delta
    old_url = q1['pictures'][0]
    old_bytes = (await anon.get(old_url)).content
    await paper('FEED_P3', 'NEET Feed Mock 3')
    await H.TDB.tejas_sets.update_one({'id': 'FEED_P2'}, {'$set': {'owner_unlive': True}})
    exam_site.SITE['released_holds'] = ['publication', 'regrade']
    r = await own.post('/api/admin/key-corrections/FEED_P1', json={'changes': [{'question_id': QID('FEED_P1', 150), 'disposition': 'bonus_all'}], 'note': 'TEST: NTA final key.'})
    await drain(400)
    check('set-up: the owner\'s key correction is saved', r.status_code == 200, r.text[:200])
    await H.TDB.tejas_sets.update_one({'id': 'FEED_P1', 'questions.id': QID('FEED_P1', 1)}, {'$set': {'questions.$.q_refs': [{'file_id': 'F1', 'page': 1, 'box': [5, 5, 120, 120]}]}})
    cur = dict(si.cursors)
    got = await si.pull_all()
    check('delta papers: only the changed paper (new picture), the new one and a tombstone for the hidden one', sorted(got['papers']) == ['FEED_P1', 'FEED_P2', 'FEED_P3']
          and 'FEED_P2' not in si.copy['papers'] and int(si.cursors['papers']) > int(cur['papers']), got['papers'])
    new_url = si.copy['papers']['FEED_P1']['questions'][0]['pictures'][0]
    check('the changed picture has a new hash URL; the old URL still serves the old bytes', new_url != old_url and (await anon.get(old_url)).content == old_bytes
          and (await anon.get(new_url)).status_code == 200, (old_url[-20:], new_url[-20:]))
    res2 = si.copy['results'].get(aid, {})
    check('the delta carries the regraded result: latest version the default (404 = +4 bonus), the original still listed', got['results'] == [aid]
          and (res2.get('summary') or {}).get('score') == 404 and res2.get('default_version') != 'original' and res2['score_versions'][0]['id'] == 'original'
          and (res2.get('original_summary') or {}).get('score') == 400, (res2.get('summary') or {}).get('score'))
    check('unchanged feeds bring nothing back (Score 650, High Chance, series)', not got['score650'] and not got['high-chance'] and not got['series'], {k: v for k, v in got.items() if v})
    await H.TDB.tejas_sets.update_one({'id': 'FEED_S1'}, {'$set': {'version': 2, 'questions.0.answer': 'D'}})
    got = await si.pull_all()
    check('a released series paper\'s key correction: its keys record comes back with key_version 2 (and the old version listed)', got['keys'] == ['FEED_S1']
          and si.copy['keys']['FEED_S1']['key_version'] == 2, got['keys'])
    for run in range(3):
        fresh = StandIn(anon, TEST_KEY)
        await fresh.pull_all()
        mism = [(f, i) for f in fresh.copy for i in set(fresh.copy[f]) | set(si.copy.get(f, {})) if fresh.copy[f].get(i) != si.copy.get(f, {}).get(i)]
        check(f'Q-3 run {run + 1}: full + delta copy equals a fresh full pull (incl. key correction, removal): 0 mismatches', not mism, mism[:3])

    # Q-4: a delta page of 500 records, 50 sequential pulls (the ledger rebuilt at most every 30 s, as served)
    for i in range(600):
        await H.TDB.tejas_hc_items.insert_one({'_id': f'hc-bot-b{i:04x}', 'id': f'hc-bot-b{i:04x}', 'subject': 'Botany', 'source_number': 100 + i,
                                              'question': {'id': f'hcb{i}', 'type': 'mcq', 'subject': 'Botany', 'text': f'HC bulk {i}', 'options': {k: k for k in 'ABCD'}, 'answer': 'C'}})
    await si.pull('high-chance')
    FC.REFRESH_SECONDS = 30
    ms = []
    for _ in range(50):
        t0 = time.perf_counter()
        r = await si.get('/api/feed/v1/high-chance', {'cursor': '0', 'limit': 500})
        ms.append((time.perf_counter() - t0) * 1000)
    ms.sort()
    p95 = ms[int(len(ms) * 0.95) - 1]
    OUT['feed_p95_ms'] = round(p95, 1)
    check(f'Q-4: p95 per 500-record page over 50 pulls = {p95:.0f} ms (must ≤ 800)', r.json()['count'] == 500 and p95 <= 800, round(p95, 1))
    # Q-5: student answer saves while the stand-in pulls nonstop vs. quiet, interleaved (≥ 200 samples each)
    sids = []
    for i in range(3):
        rr = await kid.post('/api/sets/FEED_P3/start', json={'start_key': f'k83p-{i}-' + uuid.uuid4().hex[:8], 'device_checked': True})
        x = unwrap(rr)
        sids.append(x['id'])
        await kid.post(f'/api/attempts/{x["id"]}/begin', json={})
        if i < 2:
            pass
    qs3 = [QID('FEED_P3', n) for n in range(1, 181)]
    jobs = [(a_, q) for a_ in sids for q in qs3][:480]
    quiet, busy, stop = [], [], {'on': False}

    from starlette.requests import Request
    from tejas import feed_api as FA

    async def server_pull(feed):
        # the server's own work for one signed pull (the stand-in's client half runs on Witcircle's machine, not here)
        params = {'cursor': '0', 'limit': '500'}
        h = si.headers(f'/api/feed/v1/{feed}', params)
        scope = {'type': 'http', 'method': 'GET', 'path': f'/api/feed/v1/{feed}', 'query_string': b'cursor=0&limit=500', 'root_path': '',
                 'headers': [(k.lower().encode(), v.encode()) for k, v in h.items()], 'scheme': 'https', 'server': ('x', 443), 'client': ('1.2.3.4', 1)}
        r = await FA.feed_page(Request(scope), feed=feed, cursor=0, limit=500)
        assert r.status_code == 200, r.status_code

    async def puller():
        while stop['on']:
            try:
                if not os.environ.get('FEED_Q5_NULL'):
                    await server_pull('high-chance')
            except Exception:  # noqa: BLE001
                pass
            await asyncio.sleep(0.02)   # back to back, as a remote server can: one network round trip (~20 ms) between pulls
    for blk in range(0, len(jobs), 20):
        on = (blk // 20) % 2 == 1
        task = None
        if on:
            stop['on'] = True
            task = asyncio.create_task(puller())
        for a_, q in jobs[blk:blk + 20]:
            t0 = time.perf_counter()
            await kid.put(f'/api/attempts/{a_}/answers/{q}', json={'value': 'A', 'revision': 1, 'request_id': str(uuid.uuid4())})
            (busy if on else quiet).append((time.perf_counter() - t0) * 1000)
        if task:
            stop['on'] = False
            await task
    def p95_(v):
        v = sorted(v)
        return v[int(len(v) * 0.95) - 1]
    OUT['save_p95'] = (round(p95_(quiet), 1), round(p95_(busy), 1))
    print('SAVE p95 quiet / busy ms', OUT['save_p95'], 'samples', len(quiet), len(busy))
    check('Q-5: student answer saves while the stand-in pulls nonstop: ≥ 200 samples each, p95 within +5 % of quiet (in-process, so the same event loop)',
          len(quiet) >= 200 and len(busy) >= 200 and p95_(busy) <= p95_(quiet) * 1.05, OUT['save_p95'])

    # JRN-395 / JRN-397: a feed fault, the log, website students unaffected
    FC.REFRESH_SECONDS = 0
    real = FB.build
    async def broken():
        raise RuntimeError('TEST feed fault')
    FB.build = broken
    try:
        r = await si.get('/api/feed/v1/papers', {'cursor': '0'})
        s = await kid.get('/api/my/tests')
    finally:
        FB.build = real
    check('a feed fault: the feed answers 503 calmly and logs it; a website student page still answers 200', r.status_code == 503 and s.status_code == 200
          and await FC.LOG.count_documents({'outcome': 'error'}) >= 1, (r.status_code, s.status_code))
    rows = await FC.LOG.find({}, {'_id': 0}).to_list(None)
    sent = json.dumps(rows, default=str)
    ref = await FC.refusals(time.strftime('%Y-%m-%d', time.gmtime()))
    check('JRN-397: every signed request logged with time, door, cursor, count and outcome; refusals (off / 401) only counted per day; no key, signature or nonce anywhere',
          rows and all({'at', 'door', 'cursor', 'count', 'outcome'} <= set(x) for x in rows) and ref.get('off', 0) >= 30 and sum(v for k, v in ref.items() if k.startswith('401')) >= 300
          and not any(x['outcome'] in ('off',) or x['outcome'].startswith('401') for x in rows) and TEST_KEY not in sent and not re.search(r'[0-9a-f]{64}', sent), (len(rows), ref))
    c = unwrap(await own.get('/api/admin/witcircle-feed'))
    check('the owner card shows the last pull time and the error count, never the key', c['last_pull'] and c['errors_24h'] >= 1 and TEST_KEY not in json.dumps(c), {k: c[k] for k in ('on', 'key_set', 'last_pull', 'errors_24h')})
    r = await own.put('/api/admin/witcircle-feed', json={'on': False})
    check('Off again: every door 503 {off: true}', (await si.get('/api/feed/v1/papers', {'cursor': '0'})).status_code == 503)
    check('no real model call (spend 0)', not H.AI_CALLS.get('ask') and not H.AI_CALLS.get('solve'), dict(H.AI_CALLS))
    os.environ.pop(FC.KEY_ENV, None)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        os.environ.pop(FC.KEY_ENV, None)
    f = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
