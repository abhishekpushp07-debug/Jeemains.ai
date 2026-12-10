"""TEST-ONLY: Run Your Institute Phase 3 pocket 2 (lecture courses, resume, order, video titles, YouTube Live inside JeeLive) in a disposable DB.
Run: cd /app/backend && python tests/institute_ph3_courses_iso.py   (MONGO_URL/DB_NAME untouched; only this run's test DB is dropped at the end).
No outside call: the oEmbed fetch is replaced by a stub."""
import asyncio, sys, uuid
from pathlib import Path
from urllib.parse import quote

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.db import now  # noqa: E402
from tejas.institute import inst_courses as C, inst_online as OL, inst_setup as T, inst_store as S, inst_timetable as TT  # noqa: E402

YT, YT2 = 'dQw4w9WgXcQ', 'aBcDeFgHiJk'
CALLS = []


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


def cls(iid, batch, subject, teacher, day, start, end):
    return {'id': str(uuid.uuid4()), 'institute_id': iid, 'batch_id': batch, 'subject_id': subject, 'teacher_id': teacher, 'room_id': None,
            'date': day, 'start': start, 'end': end, 'status': 'scheduled', 'series_id': None, 'created_at': now()}


async def fake_oembed(kind, url):
    CALLS.append(url)
    if 'aBcDeFgHiJk' in url:
        return 401, None
    if 'vimeo.com/222222222' in url:
        raise httpx.ConnectError('offline')
    return 200, {'title': '  Rotation   explained ', 'author_name': 'TEST Channel'}


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    C.fetch_oembed = fake_oembed
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, _, _ = await user()
    (mg, mg_id, mg_ph), (t, t_id, t_ph), (t2, t2_id, t2_ph), (s1, s1_id, _), (s2, s2_id, _), (s3, s3_id, _) = [await user() for _ in range(6)]
    for c, n in ((s1, 'TEST Riya'), (s2, 'TEST Aman'), (s3, 'TEST Kabir'), (t, 'TEST Mehta Sir')):
        await c.put('/api/profile/display-name', json={'name': n})
    iid = body(await a.post('/api/institutes', json={'name': 'Courses Academy', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, ol = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'online'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    chem = body(await a.post(su + '/subjects', json={'name': 'Chemistry'}))['item']
    for c, ph, role in ((mg, mg_ph, 'manager'), (t, t_ph, 'teacher'), (t2, t2_ph, 'teacher')):
        await a.post(pe + '/staff', json={'phone': ph, 'role': role}); await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    await a.put(su + '/assignments', json={'batch_id': eb['id'], 'subject_id': phy['id'], 'teacher_ids': [t2_id]})
    for c in (s1, s2):
        await c.post('/api/institutes/join', json={'code': mb['code']})
    await s3.post('/api/institutes/join', json={'code': eb['code']})
    check('video Off: the course page is refused (404)', (await s1.get(ol + '/course')).status_code == 404)
    await part(own, 'video', True)
    lb = ol + '/lectures'
    add = [(t, 'Rotation, part 1', f'https://youtu.be/{YT}', [mb['id']], phy['id'], 'Rotational Motion'),
           (t, 'Rotation, part 2', 'https://vimeo.com/111111111', [mb['id']], phy['id'], 'rotational   motion'),
           (t, 'Kinematics 1', 'https://vimeo.com/111111112', [mb['id']], phy['id'], 'Kinematics'),
           (mg, 'Mole concept', 'https://vimeo.com/111111113', [mb['id']], chem['id'], 'Mole Concept'),
           (t, 'Doubt session', 'https://vimeo.com/111111114', [mb['id']], phy['id'], ''),
           (t2, 'Evening rotation', 'https://vimeo.com/111111115', [eb['id']], phy['id'], 'Rotational Motion'),
           (mg, 'Orientation', 'https://vimeo.com/111111116', [mb['id']], None, '')]
    L = []
    for n, (c, title, url, bids, sub, chap) in enumerate(add):
        r = await c.post(lb, json={'title': title, 'url': url, 'batch_ids': bids, 'chapter': chap, **({'subject_id': sub} if sub else {})})
        assert r.status_code == 200, r.text
        L.append(body(r)['item']['id'])
        await OL.lectures.update_one({'id': L[-1]}, {'$set': {'created_at': 1_700_000_000 + n * 100}})
    l1, l2, l3, l4, l5, l6, l7 = L
    # ---- the course page
    v = body(await s1.get(ol + '/course'))
    check('subjects: Chemistry, Physics, then Other lectures, with counts (Evening lecture not counted)',
          [(s['name'], s['lectures'], s['watched']) for s in v['subjects']] == [('Chemistry', 1, 0), ('Physics', 4, 0), ('Other lectures', 1, 0)], v['subjects'])
    check('with no subject asked, the first subject is shown', v['subject'] == chem['id'] and [c['name'] for c in v['chapters']] == ['Mole Concept'])
    v = body(await s1.get(f"{ol}/course?subject={phy['id']}"))
    ch = {c['key']: c for c in v['chapters']}
    check('Physics chapters in teaching order, "Other lectures" last; two spellings are one chapter',
          [c['name'] for c in v['chapters']] == ['Rotational Motion', 'Kinematics', 'Other lectures'] and ch['rotational motion']['lectures'] == 2, v['chapters'])
    check('a new chapter starts at its first lecture', ch['rotational motion']['next']['id'] == l1 and ch['rotational motion']['started'] is False
          and ch['rotational motion']['thumb'].startswith('https://i.ytimg.com/'))
    check('a bad subject value is refused (422)', (await s1.get(f'{ol}/course?subject=physics')).status_code == 422)
    q = lambda sub, chap: f"{ol}/course/chapter?subject={sub}&chapter={quote(chap)}"  # noqa: E731
    d = body(await s1.get(q(phy['id'], 'Rotational  MOTION')))
    check('the chapter (any spelling) lists its lectures in order, with my progress fields',
          [i['id'] for i in d['items']] == [l1, l2] and d['chapter']['name'] == 'Rotational Motion' and d['items'][0]['mine'] == {'opened_at': None, 'watched_at': None, 'at': None, 'length': None}, d)
    check("Kabir's Rotational Motion has only the Evening lecture", [i['id'] for i in body(await s3.get(q(phy['id'], 'Rotational Motion')))['items']] == [l6])
    check('a chapter with nothing for me is not here (404)', (await s1.get(q(phy['id'], 'Optics'))).status_code == 404)
    check('"Other lectures" of Physics and of no subject', [i['id'] for i in body(await s1.get(q(phy['id'], '')))['items']] == [l5]
          and [i['id'] for i in body(await s1.get(q('none', '')))['items']] == [l7])
    # ---- progress, resume, watched at 90%
    pg = lambda lid: f'{lb}/{lid}/progress'  # noqa: E731
    r = await s1.post(pg(l1), json={'at': 120, 'length': 600})
    check('progress is kept (not watched at 20%)', r.status_code == 200 and body(r) == {'at': 120, 'watched_at': None}, r.text[:200])
    await s1.post(pg(l2), json={'at': 10, 'length': 900})
    v = body(await s1.get(f"{ol}/course?subject={phy['id']}"))
    check('"Continue watching" has part 1 at 2:00 (part 2 at 10 s is too early to list)', [(x['id'], x['at'], x['length']) for x in v['continue']] == [(l1, 120, 600)], v['continue'])
    check('...and the chapter shows as started', v['chapters'][0]['started'] is True and v['chapters'][0]['watched'] == 0)
    check('the lecture itself carries where to resume', body(await s1.get(f'{lb}/{l1}'))['item']['mine']['at'] == 120)
    r = await s1.post(pg(l1), json={'at': 545, 'length': 600})
    check('at 90% it counts as watched by itself', r.status_code == 200 and body(r)['watched_at'])
    w1 = body(r)['watched_at']
    r = await s1.post(pg(l1), json={'at': 30, 'length': 600})
    vw = await OL.views.find_one({'lecture_id': l1, 'user_id': s1_id})
    check('watching again from the start keeps it watched (and the best is kept)', body(r)['watched_at'] == w1 and vw['best_pct'] == 91 and vw['watched_by'] == 'player')
    check('a time past the end is cut to the end', body(await s1.post(pg(l3), json={'at': 999, 'length': 300}))['at'] == 300)
    v = body(await s1.get(f"{ol}/course?subject={phy['id']}"))
    check('the chapter: 1 of 2 watched, next is part 2; Physics 2 of 4 watched', v['chapters'][0]['watched'] == 1 and v['chapters'][0]['next']['id'] == l2
          and [s['watched'] for s in v['subjects'] if s['id'] == phy['id']] == [2] and l1 not in [x['id'] for x in v['continue']], v['chapters'][0])
    check('a teacher does not send progress (403)', (await t.post(pg(l1), json={'at': 10, 'length': 60})).status_code == 403)
    check("Kabir cannot send progress for a Morning lecture (404)", (await s3.post(pg(l1), json={'at': 10, 'length': 60})).status_code == 404)
    check('a zero length or an extra field is refused (422)', (await s1.post(pg(l1), json={'at': 1, 'length': 0})).status_code == 422
          and (await s1.post(pg(l1), json={'at': 1, 'length': 60, 'watched': True})).status_code == 422)
    # ---- staff numbers
    v = body(await t.get(f"{ol}/course?subject={phy['id']}"))
    ch = {c['key']: c for c in v['chapters']}
    check("the teacher's chapter shows 25% watched (1 of 2 students x 2 lectures); no student fields",
          ch['rotational motion']['watched_pct'] == 25 and ch['rotational motion']['lectures'] == 2 and 'watched' not in ch['rotational motion'] and v['continue'] == [], ch)
    v = body(await mg.get(f"{ol}/course?subject={phy['id']}"))
    check("the manager sees the Evening lecture too: 3 lectures, 1 of 5 = 20%", {c['key']: (c['lectures'], c['watched_pct']) for c in v['chapters']}['rotational motion'] == (3, 20))
    d = body(await t.get(q(phy['id'], 'Rotational Motion')))
    check("the teacher's chapter list: watch counts and who may move", [(i['stats'], i['can_edit']) for i in d['items']] == [({'students': 2, 'watched': 1}, True), ({'students': 2, 'watched': 0}, True)], d['items'])
    # ---- teaching order
    mv = lambda c, lid, way: c.post(f'{lb}/{lid}/move', json={'dir': way})  # noqa: E731
    r = await mv(t, l2, 'up')
    check('the teacher moves part 2 up', r.status_code == 200 and body(r)['place'] == 1 and [i['id'] for i in body(await s1.get(q(phy['id'], 'Rotational Motion')))['items']] == [l2, l1], r.text[:200])
    r = await mv(t, l2, 'up')
    check('...again: already first (409)', r.status_code == 409 and 'first' in r.text)
    check('the chapter keeps its first spelling after the move', body(await s1.get(q(phy['id'], 'Rotational Motion')))['chapter']['name'] == 'Rotational Motion')
    check('a student cannot move lectures (403)', (await mv(s1, l1, 'up')).status_code == 403)
    check('another batch\'s teacher cannot even see it (404)', (await mv(t2, l1, 'up')).status_code == 404)
    check('a wrong direction is refused (422)', (await mv(t, l1, 'left')).status_code == 422)
    r = await mv(mg, l6, 'up')
    check('the manager moves the Evening lecture between them', r.status_code == 200 and [i['id'] for i in body(await mg.get(q(phy['id'], 'Rotational Motion')))['items']] == [l2, l6, l1])
    await mv(t, l1, 'up')
    check('the teacher moves past the next lecture HE sees (other batches keep their place)',
          [i['id'] for i in body(await mg.get(q(phy['id'], 'Rotational Motion')))['items']] == [l1, l2, l6]
          and [i['id'] for i in body(await s1.get(q(phy['id'], 'Rotational Motion')))['items']] == [l1, l2])
    r = await t.post(lb, json={'title': 'Rotation, part 3', 'url': 'https://vimeo.com/111111117', 'batch_ids': [mb['id']], 'subject_id': phy['id'], 'chapter': 'Rotational Motion'})
    l8 = body(r)['item']['id']
    check('a lecture added later goes to the end of its chapter', [i['id'] for i in body(await s1.get(q(phy['id'], 'Rotational Motion')))['items']] == [l1, l2, l8])
    check('moves are in the log', await S.logbook.count_documents({'institute_id': iid, 'what': 'lecture moved'}) >= 3)
    # ---- the pasted link's own title (stubbed oEmbed: no outside call)
    vi = lambda c, u: c.get(f"{ol}/video-info?url={quote(u, safe='')}")  # noqa: E731
    r = await vi(t, f'https://www.youtube.com/watch?v={YT}&t=5')
    check('a YouTube link brings its own title (cleaned)', r.status_code == 200 and body(r)['title'] == 'Rotation explained' and body(r)['blocked'] is False
          and body(r)['label'] == 'YouTube', r.text[:200])
    n = len(CALLS)
    await vi(t, f'https://youtu.be/{YT}')
    check('...the same video again is answered from memory (no second call)', len(CALLS) == n)
    r = await vi(t, f'https://youtu.be/{YT2}')
    check('a private YouTube video is flagged: students could not play it', body(r)['blocked'] is True and body(r)['title'] is None)
    r = await vi(t, 'https://vimeo.com/222222222')
    check('when the service cannot be reached, the link still checks out (no title)', r.status_code == 200 and body(r)['title'] is None and body(r)['blocked'] is False)
    n = len(CALLS)
    r = await vi(t, 'https://drive.google.com/file/d/1AbCdEfGhIjKlMnOpQrStUvWxYz012345/view')
    check('a Drive link is checked without any outside call', body(r)['label'] == 'Google Drive' and len(CALLS) == n)
    check('a link that is not a video is refused (422)', (await vi(t, 'https://evil.com/x')).status_code == 422)
    check('students do not use the link checker (403)', (await vi(s1, f'https://youtu.be/{YT}')).status_code == 403)
    # ---- YouTube Live plays inside JeeLive
    ist = TT.ist_now()
    m = ist.hour * 60 + ist.minute
    assert 10 <= m <= 1440 - 70, f'run outside 00:00-00:10 and 22:50-24:00 IST (now {m} min)'
    today = ist.date().isoformat()
    c_yt, c_meet, c_ch = (cls(iid, mb['id'], phy['id'], t_id, today, m - 5, m + 55) for _ in range(3))
    await TT.classes.insert_many([dict(c) for c in (c_yt, c_meet, c_ch)])
    for c, url in ((c_yt, f'https://www.youtube.com/live/{YT}'), (c_meet, 'https://meet.google.com/abc-defg-hij'), (c_ch, 'https://www.youtube.com/@physicswallah/live')):
        r = await t.put(f"{ol}/classes/{c['id']}/link", json={'url': url})
        assert r.status_code == 200, r.text
    sv = {c['id']: c['link'] for c in body(await s1.get(ol + '/classes'))['items']}
    check('a YouTube Live video plays inside (inline), Meet and a channel page open outside', sv[c_yt['id']]['inline'] is True and sv[c_meet['id']]['inline'] is False
          and sv[c_ch['id']]['inline'] is False and 'url' not in sv[c_yt['id']])
    r = await s1.post(f"{ol}/classes/{c_yt['id']}/join")
    check("Join on the YouTube Live gives the no-cookie player built from the video's id", body(r)['embed'] == f'https://www.youtube-nocookie.com/embed/{YT}?rel=0&autoplay=1', r.text[:200])
    check('Join on Meet has no player (it opens Meet)', body(await s1.post(f"{ol}/classes/{c_meet['id']}/join"))['embed'] is None)
    check("the Today line knows the live plays inside", [x['inline'] for x in body(await s1.get(f'/api/institutes/{iid}/today'))['online']['live'] if x['class_id'] == c_yt['id']] == [True])
    # ---- a removed subject's lectures move to "Other lectures"; a removed lecture leaves the course
    await T.subjects.update_one({'id': chem['id']}, {'$set': {'status': 'removed'}})
    v = body(await s1.get(ol + '/course'))
    check('a removed subject\'s lecture shows under Other lectures', [(s['name'], s['lectures']) for s in v['subjects']] == [('Physics', 5), ('Other lectures', 2)], v['subjects'])
    await t.post(f'{lb}/{l8}/remove')
    check('a removed lecture leaves its chapter', [i['id'] for i in body(await s1.get(q(phy['id'], 'Rotational Motion')))['items']] == [l1, l2])
    # ---- switch Off
    await part(own, 'video', False)
    check('switched Off: course, chapter, progress and move are refused (404); nothing deleted',
          all(x.status_code == 404 for x in (await s1.get(ol + '/course'), await s1.get(q(phy['id'], 'Kinematics')), await s1.post(pg(l1), json={'at': 1, 'length': 9}),
                                              await mv(t, l1, 'down'))) and await OL.lectures.count_documents({'institute_id': iid}) == 8)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB:  # only this run's disposable test database
            await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in P.RESULTS if not r[1]]
        print(f'TOTAL {len(P.RESULTS)} PASS {len(P.RESULTS) - len(f)} FAIL {len(f)}')


asyncio.run(run())
