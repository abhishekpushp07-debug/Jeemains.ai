"""TEST-ONLY: Run Your Institute Phase 3 pocket 1 (online classes: class links, Join, recorded lectures) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_ph3_online_iso.py   (MONGO_URL/DB_NAME untouched; only this run's test DB is dropped at the end)."""
import asyncio, sys, uuid
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.db import now  # noqa: E402
from tejas.institute import inst_online as OL, inst_store as S, inst_timetable as TT  # noqa: E402

YT = 'dQw4w9WgXcQ'


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


def cls(iid, batch, subject, teacher, day, start, end, series=None, status='scheduled'):
    return {'id': str(uuid.uuid4()), 'institute_id': iid, 'batch_id': batch, 'subject_id': subject, 'teacher_id': teacher, 'room_id': None,
            'date': day, 'start': start, 'end': end, 'status': status, 'series_id': series, 'created_at': now()}


def parse_ok(fn, raw):
    try:
        return fn(raw)
    except Exception as e:  # noqa: BLE001
        return getattr(e, 'status_code', e)


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, _, _ = await user()
    (mg, mg_id, mg_ph), (t, t_id, t_ph), (t2, t2_id, t2_ph), (cs, _, cs_ph), (s1, s1_id, _), (s2, s2_id, _), (s3, s3_id, _), (x, _, _) = [await user() for _ in range(8)]
    for c, n in ((s1, 'TEST Riya Sharma'), (s2, 'TEST Aman Verma'), (s3, 'TEST Kabir'), (t, 'TEST Mehta Sir')):
        await c.put('/api/profile/display-name', json={'name': n})
    iid = body(await a.post('/api/institutes', json={'name': 'Online Classes Academy', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, ol = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'online'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    chem = body(await a.post(su + '/subjects', json={'name': 'Chemistry'}))['item']
    await part(own, 'roles', True)
    for c, ph, role in ((mg, mg_ph, 'manager'), (t, t_ph, 'teacher'), (t2, t2_ph, 'teacher'), (cs, cs_ph, 'counsellor')):
        await a.post(pe + '/staff', json={'phone': ph, 'role': role}); await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    await a.put(su + '/assignments', json={'batch_id': eb['id'], 'subject_id': phy['id'], 'teacher_ids': [t2_id]})
    for c in (s1, s2):
        await c.post('/api/institutes/join', json={'code': mb['code']})
    await s3.post('/api/institutes/join', json={'code': eb['code']})
    # ---- classes (fixtures straight into the timetable's own collections; the timetable code itself is not under test here)
    ist = TT.ist_now()
    m, today = ist.hour * 60 + ist.minute, ist.date().isoformat()
    assert 10 <= m <= 1440 - 130, f'run outside 00:00-00:10 and 21:50-24:00 IST (now {m} min)'
    tomorrow, yesterday = (ist.date() + timedelta(days=1)).isoformat(), (ist.date() - timedelta(days=1)).isoformat()
    sid = str(uuid.uuid4())
    await TT.series.insert_one({'id': sid, 'institute_id': iid, 'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_id': t_id, 'status': 'active', 'created_at': now()})
    c_now = cls(iid, mb['id'], phy['id'], t_id, today, m - 5, m + 55, sid)
    c_tom = cls(iid, mb['id'], phy['id'], t_id, tomorrow, m, m + 60, sid)
    c_done = cls(iid, mb['id'], phy['id'], t_id, yesterday, 600, 660, sid)
    c_later = cls(iid, mb['id'], chem['id'], t_id, today, m + 60, m + 120)
    c_eve = cls(iid, eb['id'], phy['id'], t2_id, today, m - 5, m + 55)
    c_off = cls(iid, mb['id'], phy['id'], t_id, today, m + 10, m + 40, status='cancelled')
    c_sub = cls(iid, mb['id'], phy['id'], t2_id, today, m - 5, m + 55)  # Mehta Sir's batch, taken today by the other teacher as a substitute
    await TT.classes.insert_many([dict(c) for c in (c_now, c_tom, c_done, c_later, c_eve, c_off, c_sub)])
    link = lambda c: f"{ol}/classes/{c['id']}/link"  # noqa: E731
    # ---- the switch
    check('video Off: online classes refused (404)', (await t.get(ol + '/classes')).status_code == 404 and (await s1.get(ol + '/lectures')).status_code == 404)
    check('video Off: no online line on Today', 'online' not in body(await s1.get(f'/api/institutes/{iid}/today')))
    r = await part(own, 'video', True)
    check('Super Admin turns online classes On (named in the list)', body(r)['settings']['parts']['video'] is True and 'video' in body(r)['settings']['part_names'])
    # ---- link checks (pure)
    check('a Meet link without https:// is accepted and saved with https', parse_ok(OL.live_link, 'meet.google.com/abc-defg-hij') == {'url': 'https://meet.google.com/abc-defg-hij', 'label': 'Google Meet'})
    check('an http Zoom link is saved as https', parse_ok(OL.live_link, 'http://us02web.zoom.us/j/8123456789?pwd=abc')['url'] == 'https://us02web.zoom.us/j/8123456789?pwd=abc')
    bad = ['https://evil.com/x', 'javascript:alert(1)', 'https://meet.google.com.evil.com/x', 'https://user@meet.google.com/xyz-abcd-efg', 'https://meet.google.com:8443/x',
           'ftp://meet.google.com/xyz-abcd-efg', 'https://meet.google.com/x "onmouseover=1', 'data:text/html,hi']
    check('unknown sites, scripts, look-alike hosts, user@, ports, other schemes and quotes are refused (422 each)', all(parse_ok(OL.live_link, b) == 422 for b in bad),
          [(b, parse_ok(OL.live_link, b)) for b in bad])
    rec = {k: parse_ok(OL.recording, v) for k, v in {'short': f'https://youtu.be/{YT}?t=30', 'watch': f'https://www.youtube.com/watch?v={YT}&list=x',
                                                       'shorts': f'youtube.com/shorts/{YT}', 'vimeo': 'https://vimeo.com/123456789/abcdef1234',
                                                       'drive': 'https://drive.google.com/file/d/1AbCdEfGhIjKlMnOpQrStUvWxYz012345/view?usp=sharing',
                                                       'zoom': 'https://zoom.us/rec/share/abcDEF123'}.items()}
    check('YouTube links (youtu.be, watch, shorts) all become one video and a no-cookie player',
          {rec[k]['url'] for k in ('short', 'watch', 'shorts')} == {f'https://www.youtube.com/watch?v={YT}'} and rec['short']['embed'] == f'https://www.youtube-nocookie.com/embed/{YT}?rel=0', rec)
    check('Vimeo (unlisted hash), Drive (preview) and Zoom (open, no player) are understood',
          rec['vimeo']['embed'] == 'https://player.vimeo.com/video/123456789?h=abcdef1234' and rec['drive']['embed'].endswith('/preview') and rec['zoom']['embed'] is None, rec)
    check('a YouTube channel page, a Drive folder and an unknown site are refused (422)',
          [parse_ok(OL.recording, v) for v in ('https://www.youtube.com/@physicswallah', 'https://drive.google.com/drive/folders/abc', 'https://example.com/v.mp4')] == [422, 422, 422])
    worse = ['https://meet.google.com', 'https://zoom.us/', 'https://www.youtube.com/redirect?q=https://evil.com', 'https://www.youtube.com/@physicswallah',
             'https://www.youtube.com/watch?v=short', 'https://a_b.meet.google.com/abc-defg-hij', 'https://meet.google.com/abc\x00def', 'https://zoom.us/j/../../evil',
             'https://meet.google.com//evil.com']
    check('home pages, YouTube redirects and channel pages, odd hosts, control characters and dot paths are refused (422 each)',
          all(parse_ok(OL.live_link, b) == 422 for b in worse), [(b, parse_ok(OL.live_link, b)) for b in worse])
    check('YouTube Live as a live video, a watch link, youtu.be or a channel\'s live page is accepted',
          all(isinstance(parse_ok(OL.live_link, v), dict) for v in (f'https://www.youtube.com/live/{YT}', f'https://youtube.com/watch?v={YT}', f'https://youtu.be/{YT}',
                                                                   'https://www.youtube.com/@physicswallah/live')))
    check('a Zoom recording with a dot path is refused (422)', parse_ok(OL.recording, 'https://zoom.us/rec/share/../../x') == 422)
    # ---- who may set a link
    r = await t.put(link(c_now), json={'url': 'meet.google.com/abc-defg-hij', 'scope': 'series'})
    check('the teacher sets one Meet link for his whole weekly class', r.status_code == 200 and body(r)['link']['label'] == 'Google Meet', r.text[:200])
    check('another teacher cannot set it (403)', (await t2.put(link(c_now), json={'url': 'https://meet.google.com/xyz-abcd-efg', 'scope': 'one'})).status_code == 403)
    check('a student cannot set it (403)', (await s1.put(link(c_now), json={'url': 'https://meet.google.com/xyz-abcd-efg'})).status_code == 403)
    check('an outsider is told nothing (404)', (await x.put(link(c_now), json={'url': 'https://meet.google.com/xyz-abcd-efg'})).status_code == 404)
    check('a counsellor has no online classes (403)', (await cs.get(ol + '/classes')).status_code == 403)
    check('a weekly link on a one-off class is refused (422)', (await t.put(link(c_later), json={'url': 'https://meet.google.com/xyz-abcd-efg', 'scope': 'series'})).status_code == 422)
    check('a link on a class that is over is refused (409)', (await t.put(link(c_done), json={'url': 'https://meet.google.com/xyz-abcd-efg', 'scope': 'one'})).status_code == 409)
    check('a link on a cancelled class is refused (409)', (await t.put(link(c_off), json={'url': 'https://meet.google.com/xyz-abcd-efg'})).status_code == 409)
    check('an unsafe link is refused through the route too (422)', (await t.put(link(c_later), json={'url': 'javascript:alert(1)'})).status_code == 422)
    check('extra fields are refused (422)', (await t.put(link(c_later), json={'url': 'https://meet.google.com/xyz-abcd-efg', 'by': 'me'})).status_code == 422)
    r = await mg.put(link(c_eve), json={'url': 'https://teams.microsoft.com/l/meetup-join/abc'})
    check('a manager sets a Teams link on any class', r.status_code == 200)
    # ---- what students see
    sv = {c['id']: c for c in body(await s1.get(ol + '/classes'))['items']}
    check('Riya sees Morning classes only (not Evening, not cancelled)', c_now['id'] in sv and c_tom['id'] in sv and c_eve['id'] not in sv and c_off['id'] not in sv, list(sv))
    now_l = sv[c_now['id']]['link']
    check('the class on now shows Join open, and the link itself is NOT in the list', now_l['open'] is True and 'url' not in now_l and now_l['label'] == 'Google Meet', now_l)
    check("tomorrow's class shows the weekly link, not open yet", sv[c_tom['id']]['link']['open'] is False and sv[c_tom['id']]['link']['scope'] == 'series')
    check('the one-off Chemistry class has no link', sv[c_later['id']]['link'] is None)
    r = await s1.post(f"{ol}/classes/{c_now['id']}/join")
    check('Join gives Riya the Meet link now', r.status_code == 200 and body(r)['url'] == 'https://meet.google.com/abc-defg-hij', r.text[:200])
    await s1.post(f"{ol}/classes/{c_now['id']}/join")
    j = await OL.joins.find_one({'class_id': c_now['id'], 'user_id': s1_id})
    check('joining twice keeps one record (times 2)', await OL.joins.count_documents({'class_id': c_now['id']}) == 1 and j['times'] == 2)
    r = await s1.post(f"{ol}/classes/{c_tom['id']}/join")
    check("Join for tomorrow's class is refused until 15 minutes before (409)", r.status_code == 409 and '15 minutes' in r.text, r.text[:200])
    check('Kabir (Evening) cannot join a Morning class (404)', (await s3.post(f"{ol}/classes/{c_now['id']}/join")).status_code == 404)
    r = await s3.post(f"{ol}/classes/{c_eve['id']}/join")
    check('Kabir joins his Evening class on Teams', r.status_code == 200 and 'teams.microsoft.com' in body(r)['url'])
    await OL.joins.insert_one({'class_id': c_now['id'], 'user_id': 'TEST-left-the-batch', 'institute_id': iid, 'batch_id': mb['id'], 'first_at': now(), 'last_at': now(), 'times': 1})
    tv = {c['id']: c for c in body(await t.get(ol + '/classes'))['items']}
    check("the teacher's list carries the link, 1 joined, and only his classes", tv[c_now['id']]['link']['url'].startswith('https://meet.google.com')
          and tv[c_now['id']]['joined'] == 1 and c_eve['id'] not in tv and tv[c_now['id']]['can_link'] is True, tv.get(c_now['id']))
    w = body(await t.get(f"{ol}/classes/{c_now['id']}/joined"))
    check('who joined: Riya joined, Aman not (a student who left the batch is not counted)', w['joined'] == 1 and w['students'] == 2
          and [i['name'] for i in w['items'] if i['joined_at']] == ['TEST Riya Sharma'] and len(w['items']) == 2, w)
    check('another teacher cannot see who joined (403)', (await t2.get(f"{ol}/classes/{c_now['id']}/joined")).status_code == 403)
    # ---- one class without the weekly link, and the weekly link after "this and later"
    r = await t.post(link(c_now) + '/remove', json={'scope': 'one'})
    check('"No link for this class" keeps the weekly link for the others', r.status_code == 200 and 'other classes' in body(r)['message'], r.text[:200])
    sv = {c['id']: c for c in body(await s1.get(ol + '/classes'))['items']}
    check('...today has no link, tomorrow still has it', sv[c_now['id']]['link'] is None and sv[c_tom['id']]['link'] is not None)
    check('...and Join today now says there is no link (404)', (await s1.post(f"{ol}/classes/{c_now['id']}/join")).status_code == 404)
    await t.put(link(c_now), json={'url': 'https://meet.google.com/new-link-xyz', 'scope': 'series'})
    sv = {c['id']: c for c in body(await s1.get(ol + '/classes'))['items']}
    check('setting the weekly link again brings today back to it', sv[c_now['id']]['link'] is not None and sv[c_now['id']]['link']['scope'] == 'series')
    sid2 = str(uuid.uuid4())
    await TT.series.insert_one({'id': sid2, 'institute_id': iid, 'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_id': t_id, 'parent_id': sid, 'status': 'active', 'created_at': now()})
    await TT.classes.update_one({'id': c_tom['id']}, {'$set': {'series_id': sid2}})
    sv = {c['id']: c for c in body(await s1.get(ol + '/classes'))['items']}
    check('a weekly class changed "this and later" keeps its link', sv[c_tom['id']]['link'] is not None, sv[c_tom['id']]['link'])
    r = await t.post(link(c_tom) + '/remove', json={'scope': 'series'})
    sv = {c['id']: c for c in body(await s1.get(ol + '/classes'))['items']}
    check('"Remove for every class" takes it off all of them', r.status_code == 200 and sv[c_tom['id']]['link'] is None and sv[c_now['id']]['link'] is None)
    await t.put(link(c_now), json={'url': 'https://meet.google.com/abc-defg-hij', 'scope': 'series'})
    await t.put(link(c_now), json={'url': 'https://meet.google.com/own-link-abc', 'scope': 'one'})
    r = await t.post(link(c_now) + '/remove', json={'scope': 'one'})
    sv = {c['id']: c for c in body(await s1.get(ol + '/classes'))['items']}
    check("removing a class's own link says it now uses the weekly link (and it does)", r.status_code == 200 and 'weekly link' in body(r)['message']
          and sv[c_now['id']]['link']['scope'] == 'series', (r.text[:200], sv[c_now['id']]['link']))
    await t.post(link(c_now) + '/remove', json={'scope': 'one'})
    tv = {c['id']: c for c in body(await t.get(ol + '/classes'))['items']}
    check('the teacher sees "weekly link off" for that class', tv[c_now['id']]['link'] is None and tv[c_now['id']]['link_off'] is True and tv[c_tom['id']]['link_off'] is False)
    r = await t.post(link(c_now) + '/remove', json={'scope': 'one'})
    check('removing when there is no link says so (404)', r.status_code == 404 and 'no online link' in r.text, r.text[:200])
    await t.put(link(c_now), json={'url': 'https://meet.google.com/abc-defg-hij', 'scope': 'series'})
    # ---- recorded lectures
    lb = ol + '/lectures'
    g = {'title': 'Rotational motion, part 1', 'url': f'https://youtu.be/{YT}', 'batch_ids': [mb['id']], 'subject_id': phy['id'], 'chapter': 'Rotation', 'note': 'Watch before Friday'}
    r = await t.post(lb, json=g)
    l1 = body(r)['item']
    check('the teacher adds a YouTube lecture for Morning', r.status_code == 200 and l1['video']['kind'] == 'youtube' and l1['subject']['name'] == 'Physics'
          and l1['video']['thumb'].endswith(f'{YT}/mqdefault.jpg'), r.text[:300])
    check('...for a batch he does not teach: refused (403)', (await t.post(lb, json={**g, 'batch_ids': [eb['id']], 'url': 'https://vimeo.com/123456789'})).status_code == 403)
    check('...the same video twice for Morning: refused (409)', (await t.post(lb, json={**g, 'url': f'https://www.youtube.com/watch?v={YT}'})).status_code == 409)
    check('a student cannot add a lecture (403)', (await s1.post(lb, json=g)).status_code == 403)
    check('a lecture with no batch is refused (422)', (await t.post(lb, json={**g, 'batch_ids': [], 'url': 'https://vimeo.com/123456789'})).status_code == 422)
    r = await mg.post(lb, json={'title': 'Evening optics', 'url': 'https://drive.google.com/file/d/1AbCdEfGhIjKlMnOpQrStUvWxYz012345/view', 'batch_ids': [eb['id']]})
    l2 = body(r)['item']
    check('a manager adds a Drive lecture for Evening', r.status_code == 200 and l2['video']['embed'].endswith('/preview'))
    r = await t.post(lb, json={'title': 'Today\'s class recording', 'url': 'https://zoom.us/rec/share/abcDEF123', 'class_id': c_now['id'], 'subject_id': chem['id']})
    l3 = body(r)['item']
    check("the recording of the class goes to its batch and the class's subject (another subject sent is ignored)", r.status_code == 200 and l3['batch_ids'] == [mb['id']] and l3['subject']['id'] == phy['id']
          and l3['class']['id'] == c_now['id'], r.text[:300])
    check("a recording of tomorrow's class is refused (409)", (await t.post(lb, json={'title': 'Early', 'url': 'https://vimeo.com/123456780', 'class_id': c_tom['id']})).status_code == 409)
    r = await t2.post(lb, json={'title': 'Not my class', 'url': 'https://vimeo.com/123456781', 'class_id': c_now['id']})
    check("another teacher cannot add a recording of this class (403)", r.status_code == 403, (r.status_code, r.text[:200]))
    r = await t.post(lb, json={'title': 'Cancelled one', 'url': 'https://vimeo.com/123456782', 'class_id': c_off['id']})
    check('a recording of a cancelled class is refused (409)', r.status_code == 409 and 'cancelled' in r.text, r.text[:200])
    r = await t2.post(lb, json={'title': 'Substitute class', 'url': 'https://vimeo.com/123456783', 'class_id': c_sub['id']})
    check("the substitute teacher adds the recording of the class he took (its batch only)", r.status_code == 200 and body(r)['item']['batch_ids'] == [mb['id']], r.text[:200])
    check('...and removes it again', (await t2.post(f"{lb}/{body(r)['item']['id']}/remove")).status_code == 200)
    m1 = body(await s1.get(lb))
    check('Riya sees the two Morning lectures, newest first, both New', [i['id'] for i in m1['items']] == [l3['id'], l1['id']]
          and all(i['mine'] == {'opened_at': None, 'watched_at': None} for i in m1['items']) and 'stats' not in m1['items'][0], m1['items'])
    check('Kabir sees only the Evening one', [i['id'] for i in body(await s3.get(lb))['items']] == [l2['id']])
    check('Kabir cannot open a Morning lecture (404)', (await s3.get(f"{lb}/{l1['id']}")).status_code == 404)
    check('a teacher of another batch cannot open it (404)', (await t2.get(f"{lb}/{l1['id']}")).status_code == 404)
    sv = {c['id']: c for c in body(await s1.get(ol + '/classes'))['items']}
    check("the class shows its recording to Riya", [x['id'] for x in sv[c_now['id']]['recordings']] == [l3['id']])
    # ---- watching
    r = await s1.post(f"{lb}/{l1['id']}/opened"); await s1.post(f"{lb}/{l1['id']}/opened")
    check('opening is kept once per student (opens counted)', r.status_code == 200 and (await OL.views.find_one({'lecture_id': l1['id'], 'user_id': s1_id}))['opens'] == 2)
    r = await s1.post(f"{lb}/{l1['id']}/watched", json={'watched': True})
    check('Riya marks it watched', r.status_code == 200 and body(r)['watched_at'])
    check('staff do not mark lectures (403)', (await t.post(f"{lb}/{l1['id']}/watched", json={'watched': True})).status_code == 403)
    one = [i for i in body(await t.get(lb))['items'] if i['id'] == l1['id']][0]
    check("the teacher's list: 1 of 2 watched, 1 opened", one['stats'] == {'students': 2, 'opened': 1, 'watched': 1} and one['can_edit'] is True, one.get('stats'))
    d = body(await t.get(f"{lb}/{l1['id']}"))
    check('the detail lists Aman first (not opened), then Riya (watched)', [(s['name'], bool(s['watched_at'])) for s in d['students']] == [('TEST Aman Verma', False), ('TEST Riya Sharma', True)], d['students'])
    await s1.post(f"{lb}/{l1['id']}/watched", json={'watched': False})
    check('"undo" makes it not watched again', (await OL.views.find_one({'lecture_id': l1['id'], 'user_id': s1_id}))['watched_at'] is None)
    await s1.post(f"{lb}/{l1['id']}/watched", json={'watched': True})
    # ---- search, subject, paging, edit, remove
    check('search "rotation" finds part 1', [i['id'] for i in body(await t.get(lb + '?q=rotation'))['items']] == [l1['id']])
    check('a search of regex characters is safe (no error, nothing found)', (await t.get(lb + '?q=.*%5B')).status_code == 200 and body(await t.get(lb + '?q=.*%5B'))['total'] == 0)
    check('the Physics filter finds the two Physics lectures', {i['id'] for i in body(await t.get(f"{lb}?subject={phy['id']}"))['items']} == {l1['id'], l3['id']})
    check('another teacher cannot edit it (404, he cannot even see it)', (await t2.patch(f"{lb}/{l1['id']}", json={'title': 'Hacked'})).status_code == 404)
    check('a recording cannot leave its class\'s batch (422)', (await mg.patch(f"{lb}/{l3['id']}", json={'batch_ids': [eb['id']]})).status_code == 422)
    r = await t.patch(f"{lb}/{l1['id']}", json={'title': 'Rotational motion, part 1 (revised)', 'chapter': 'Rotation basics'})
    check('the teacher edits title and chapter (search follows)', r.status_code == 200 and body(await t.get(lb + '?q=basics'))['total'] == 1)
    check('an empty edit is refused (422)', (await t.patch(f"{lb}/{l1['id']}", json={})).status_code == 422)
    r = await t.post(f"{lb}/{l1['id']}/remove")
    check('the teacher removes it; Riya no longer sees it', r.status_code == 200 and l1['id'] not in [i['id'] for i in body(await s1.get(lb))['items']])
    doc = await OL.lectures.find_one({'id': l1['id']})
    check('...it is only marked removed (kept, with who and when)', doc and doc['status'] == 'removed' and doc['removed_by'] == t_id)
    check('...and opening it now says it is not here (404)', (await s1.get(f"{lb}/{l1['id']}")).status_code == 404)
    for i in range(32):
        await OL.lectures.insert_one({'id': str(uuid.uuid4()), 'institute_id': iid, 'title': f'TEST bulk {i:02d}', 'chapter': '', 'note': '', 'video': OL.recording(f'https://vimeo.com/1000000{i:02d}'),
                                      'batch_ids': [mb['id']], 'subject_id': None, 'class_id': None, 'search': f'test bulk {i:02d}', 'status': 'active', 'by': t_id, 'created_at': now() + i})
    p1, p2 = body(await s1.get(lb)), body(await s1.get(lb + '?page=2'))
    check('33 lectures: 30 on page 1, 3 on page 2, none twice', p1['total'] == 33 and len(p1['items']) == 30 and len(p2['items']) == 3
          and not {i['id'] for i in p1['items']} & {i['id'] for i in p2['items']})
    # ---- Today and the parent's page
    td = body(await s1.get(f'/api/institutes/{iid}/today'))
    live = {x['class_id']: x for x in td['online']['live']}
    check("Riya's Today: Join for the class on now (no link inside), Chemistry later has none", c_now['id'] in live and live[c_now['id']]['open'] and 'url' not in live[c_now['id']]
          and c_later['id'] not in live, td['online'])
    check("...and the new lectures of this week she has not opened", td['online']['new_lectures'] == 33, td['online'])
    check("a teacher's Today has no student line", 'online' not in body(await t.get(f'/api/institutes/{iid}/today')))
    ch = await OL._child_hook(iid, s1_id)
    lw = ch['lectures']
    check("the parent's page: watched count over the last 30 days, and this week's lectures not opened (20 named, newest first)",
          {k: lw[k] for k in ('given', 'watched', 'days')} == {'given': 33, 'watched': 0, 'days': 30} and lw['week']['given'] == 33
          and lw['week']['unopened'] == 33 and len(lw['week']['list']) == 20 and td['online']['week_lectures'] == 33, ch)
    # ---- the institute's log, and the switch Off again
    check('the log keeps link and lecture changes', await S.logbook.count_documents({'institute_id': iid, 'what': {'$in': ['class link set', 'lecture added', 'lecture removed']}}) >= 6)
    await part(own, 'video', False)
    check('switched Off: refused again (404) and Today has no line', (await s1.get(lb)).status_code == 404 and 'online' not in body(await s1.get(f'/api/institutes/{iid}/today')))
    check('...nothing is deleted while Off', await OL.lectures.count_documents({'institute_id': iid}) == 36 and await OL.links.count_documents({'institute_id': iid}) >= 3)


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
