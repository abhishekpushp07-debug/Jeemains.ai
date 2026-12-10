"""TEST-ONLY (T1 adversarial): Run Your Institute Phase 3 pocket 1 online classes, in a disposable tejas_isolated_* DB.
Run: cd /app/backend && timeout 285 python -u tests/institute_ph3_online_adv_t1.py   (needs IST 00:30-21:30)."""
import asyncio, json, sys, uuid
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.db import now  # noqa: E402
from tejas.institute import inst_online as OL, inst_people as PE, inst_store as S, inst_timetable as TT  # noqa: E402


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


def cls(iid, batch, subject, teacher, day, start, end, series=None, status='scheduled'):
    return {'id': str(uuid.uuid4()), 'institute_id': iid, 'batch_id': batch, 'subject_id': subject, 'teacher_id': teacher, 'room_id': None,
            'date': day, 'start': start, 'end': end, 'status': status, 'series_id': series, 'created_at': now()}


def code(fn, raw):
    try:
        fn(raw)
        return 200
    except Exception as e:  # noqa: BLE001
        return getattr(e, 'status_code', repr(e))


def has_key(obj, key):
    if isinstance(obj, dict):
        return key in obj or any(has_key(v, key) for v in obj.values())
    if isinstance(obj, list):
        return any(has_key(v, key) for v in obj)
    return False


async def main():
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    # ---- pure link parsing, adversarial
    must_refuse = {
        'suffix look-alike': 'https://evilzoom.us/j/1', 'subdomain look-alike': 'https://zoom.us.evil.com/j/1',
        'backslash userinfo': 'https://evil.com\\@zoom.us/j/1', 'encoded @': 'https://evil.com%40zoom.us/j/1',
        'ipv6': 'https://[::1]/j/1', 'scheme-relative': '//meet.google.com/abc', 'vbscript': 'vbscript:msgbox(1)',
        'javascript with //': 'javascript://zoom.us/%0aalert(1)', 'tab inside': 'https://evil.com\t.zoom.us/', 'newline': 'https://zoom.us/j/1\nx',
        'fullwidth slash (NFKC)': 'https://evil.com\uff0fzoom.us/', 'fullwidth at (NFKC)': 'https://evil.com\uff20meet.google.com/x',
        'port 443': 'https://zoom.us:443/j/1', 'empty userinfo': 'https://@zoom.us/j/1', 'file': 'file://zoom.us/etc/passwd',
    }
    got = {k: code(OL.live_link, v) for k, v in must_refuse.items()}
    check('T1 live_link refuses 15 adversarial links (422 each)', all(v == 422 for v in got.values()), {k: v for k, v in got.items() if v != 422})
    acc = {'upper host': 'https://US02WEB.ZOOM.US/j/1', 'trailing dot': 'https://zoom.us./j/1', 'webex sub': 'https://acme.webex.com/meet/x',
           'teams live': 'https://teams.live.com/meet/9', 'jitsi': 'meet.jit.si/Room1'}
    got = {k: (code(OL.live_link, v), OL.live_link(v)['url'] if code(OL.live_link, v) == 200 else None) for k, v in acc.items()}
    check('T1 live_link accepts real variants and normalises host', all(v[0] == 200 for v in got.values()) and got['upper host'][1] == 'https://us02web.zoom.us/j/1'
          and got['trailing dot'][1] == 'https://zoom.us/j/1', got)
    # Report-only probes (printed, not failed): percent-encoded forbidden host chars, bare homepages, youtube redirect
    for k, v in {'pct-slash host': 'https://evil.com%2f.zoom.us/x', 'bare homepage': 'https://meet.google.com', 'yt redirect': 'https://www.youtube.com/redirect?q=https://evil.com',
                 'NUL in path': 'https://zoom.us/j/1\x00x', 'DEL in path': 'https://zoom.us/j/\x7f'}.items():
        c = code(OL.live_link, v)
        print(f'PROBE live_link {k}: {c} {OL.live_link(v)["url"]!r}' if c == 200 else f'PROBE live_link {k}: {c}')
    for k, v in {'zoom rec dotdot': 'https://zoom.us/rec/../j/123', 'yt watch dup v': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ&v=AAAAAAAAAAA',
                 'vimeo channel': 'https://vimeo.com/channels/staffpicks/123456789', 'yt live id': 'https://www.youtube.com/live/dQw4w9WgXcQ?si=1',
                 'drive open': 'https://drive.google.com/open?id=1AbCdEfGhIjKlMnOpQrStUvWxYz012345', 'yt id 12 chars': 'https://youtu.be/dQw4w9WgXcQx',
                 'yt nocookie embed': 'https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ', 'drive id with dots': 'https://drive.google.com/file/d/../../evil/view'}.items():
        c = code(OL.recording, v)
        print(f'PROBE recording {k}: {c} {OL.recording(v)}' if c == 200 else f'PROBE recording {k}: {c}')
    r1 = OL.recording('https://youtu.be/dQw4w9WgXcQx')if code(OL.recording, 'https://youtu.be/dQw4w9WgXcQx') == 200 else None
    check('T1 a 12-char YouTube id is not truncated into another video', r1 is None, r1)
    check('T1 Drive path traversal id refused', code(OL.recording, 'https://drive.google.com/file/d/../../evil/view') == 422)
    check('T1 embed for every kind is rebuilt from id only (no pasted query leaks)', OL.recording('https://youtu.be/dQw4w9WgXcQ?autoplay=1&onload=x')['embed']
          == 'https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ?rel=0' and OL.recording('https://vimeo.com/123456789?h=zz&x=1')['embed'] == 'https://player.vimeo.com/video/123456789')

    # ---- an institute
    a, _, _ = await user()
    (mg, mg_id, mg_ph), (t, t_id, t_ph), (t2, t2_id, t2_ph), (ac, _, ac_ph), (fd, _, fd_ph), (s1, s1_id, _), (s2, s2_id, _), (s3, s3_id, _), (b, _, _) = [await user() for _ in range(9)]
    iid = body(await a.post('/api/institutes', json={'name': 'TEST_T1 Online Adv', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, ol = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'online'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    chem = body(await a.post(su + '/subjects', json={'name': 'Chemistry'}))['item']
    await part(own, 'roles', True)
    for c, ph, role in ((mg, mg_ph, 'manager'), (t, t_ph, 'teacher'), (t2, t2_ph, 'teacher'), (ac, ac_ph, 'accounts'), (fd, fd_ph, 'front_desk')):
        await a.post(pe + '/staff', json={'phone': ph, 'role': role}); await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    await a.put(su + '/assignments', json={'batch_id': eb['id'], 'subject_id': phy['id'], 'teacher_ids': [t2_id]})
    for c in (s1, s2):
        await c.post('/api/institutes/join', json={'code': mb['code']})
    await s3.post('/api/institutes/join', json={'code': eb['code']})
    await part(own, 'video', True)
    ist = TT.ist_now()
    m, today = ist.hour * 60 + ist.minute, ist.date().isoformat()
    assert 30 <= m <= 1440 - 150, f'run between 00:30 and 21:30 IST (now {m})'
    day = lambda n: (ist.date() + timedelta(days=n)).isoformat()  # noqa: E731
    sA, sB, sC = (str(uuid.uuid4()) for _ in range(3))
    await TT.series.insert_many([{'id': sA, 'institute_id': iid, 'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_id': t_id, 'status': 'ended', 'created_at': now()},
                                 {'id': sB, 'institute_id': iid, 'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_id': t_id, 'parent_id': sA, 'status': 'ended', 'created_at': now()},
                                 {'id': sC, 'institute_id': iid, 'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_id': t_id, 'parent_id': sB, 'status': 'active', 'created_at': now()}])
    c_a = cls(iid, mb['id'], phy['id'], t_id, day(-1), 600, 660, sA)        # grand-parent series' class (yesterday)
    c_b = cls(iid, mb['id'], phy['id'], t_id, today, m + 14, m + 70, sB)    # parent series: Join just opened (starts in 14)
    c_c = cls(iid, mb['id'], phy['id'], t_id, day(1), 600, 660, sC)         # child series tomorrow
    c_c2 = cls(iid, mb['id'], phy['id'], t_id, day(2), 600, 660, sC)
    c_16 = cls(iid, mb['id'], phy['id'], t_id, today, m + 16, m + 60)       # Join not open yet
    c_end = cls(iid, mb['id'], phy['id'], t_id, today, m - 60, m - 1)       # just ended
    c_sub = cls(iid, mb['id'], phy['id'], t2_id, today, m - 10, m + 40, sC)  # t2 substitutes one class of t's weekly class
    c_can = cls(iid, mb['id'], phy['id'], t_id, today, m - 30, m - 5, status='cancelled')
    await TT.classes.insert_many([dict(c) for c in (c_a, c_b, c_c, c_c2, c_16, c_end, c_sub, c_can)])
    L = lambda c: f"{ol}/classes/{c['id']}/link"  # noqa: E731
    J = lambda c: f"{ol}/classes/{c['id']}/join"  # noqa: E731
    sv = lambda: s1.get(ol + '/classes?day=' + day(-1))  # noqa: E731

    # ---- office roles have nothing
    codes = []
    for cl in (ac, fd):
        codes += [(await cl.get(ol + '/classes')).status_code, (await cl.get(ol + '/lectures')).status_code, (await cl.post(J(c_b))).status_code,
                  (await cl.put(L(c_b), json={'url': 'https://meet.google.com/x'})).status_code]
    check('T1 accounts/front desk: 403 on list, lectures, join, set link', all(c == 403 for c in codes), codes)
    # ---- chain inheritance
    r = await t.put(L(c_a), json={'url': 'https://meet.google.com/grand-pa', 'scope': 'series'})
    check('T1 weekly link on the grand-parent series (class is over, series scope allowed)', r.status_code == 200, r.text[:200])
    items = {i['id']: i for i in body(await sv())['items']}
    check('T1 grand-child series classes inherit through 2 parent hops', all(items[c['id']]['link'] and items[c['id']]['link']['scope'] == 'series' for c in (c_b, c_c, c_c2)),
          {k: v['link'] for k, v in items.items()})
    check('T1 student class list carries no url anywhere (deep check)', not has_key(body(await sv()), 'url'))
    r = await t.put(L(c_c), json={'url': 'https://zoom.us/j/555', 'scope': 'series'})
    r = await s1.post(J(c_b)); jb = body(r)
    check('T1 nearest series wins: child zoom link for C, parent B keeps grand-parent Meet', jb.get('url') == 'https://meet.google.com/grand-pa', jb)
    tl = {i['id']: i for i in body(await t.get(ol + '/classes?day=' + day(-1)))['items']}
    check('T1 teacher sees child classes on Zoom', tl[c_c['id']]['link']['url'] == 'https://zoom.us/j/555' and tl[c_c2['id']]['link']['url'] == 'https://zoom.us/j/555')
    # class "off" override, then weekly again clears it
    await t.post(L(c_c) + '/remove', json={'scope': 'one'})
    tl = {i['id']: i for i in body(await t.get(ol + '/classes?day=' + day(-1)))['items']}
    check('T1 "no link for this class" on C only; C2 keeps weekly', tl[c_c['id']]['link'] is None and tl[c_c2['id']]['link'] is not None)
    await t.put(L(c_c2), json={'url': 'https://zoom.us/j/556', 'scope': 'series'})
    tl = {i['id']: i for i in body(await t.get(ol + '/classes?day=' + day(-1)))['items']}
    print('PROBE after weekly set from C2: C link =', tl[c_c['id']]['link'], '(override on C kept, only the clicked class is cleared)')
    # own link + weekly: remove 'one' falls back to weekly
    await t.put(L(c_c2), json={'url': 'https://zoom.us/j/own', 'scope': 'one'})
    r = await t.post(L(c_c2) + '/remove', json={'scope': 'one'})
    tl = {i['id']: i for i in body(await t.get(ol + '/classes?day=' + day(-1)))['items']}
    print('PROBE remove one with own+weekly: msg=', body(r).get('message'), 'link after=', tl[c_c2['id']]['link'])
    check('T1 removing a class\'s own link (weekly exists) leaves the class on the weekly link', tl[c_c2['id']]['link'] and tl[c_c2['id']]['link']['scope'] == 'series')
    # substitute teacher: own class link ok, weekly refused
    check('T1 substitute sets link for his one class (200)', (await t2.put(L(c_sub), json={'url': 'https://meet.google.com/sub'})).status_code == 200)
    check('T1 substitute cannot set the weekly link (403)', (await t2.put(L(c_sub), json={'url': 'https://meet.google.com/sub', 'scope': 'series'})).status_code == 403)
    check('T1 series teacher cannot set link on the substituted class (403)', (await t.put(L(c_sub), json={'url': 'https://meet.google.com/x'})).status_code == 403)
    # remove weekly from the grand-child removes the whole chain
    r = await t.post(L(c_c) + '/remove', json={'scope': 'series'})
    tl = {i['id']: i for i in body(await t.get(ol + '/classes?day=' + day(-1)))['items']}
    check('T1 remove weekly (from C) clears A, B and C series links', r.status_code == 200 and all(tl[c['id']]['link'] is None for c in (c_a, c_b, c_c2)),
          {c['id'][:6]: tl[c['id']]['link'] for c in (c_a, c_b, c_c2)})
    check('T1 ...removal is soft (rows kept as removed)', await OL.links.count_documents({'institute_id': iid, 'status': 'removed'}) >= 3)
    # cycle in parent ids is harmless
    await TT.series.update_one({'id': sA}, {'$set': {'parent_id': sC}})
    r = await t.get(ol + '/classes?day=' + day(-1))
    check('T1 a parent_id cycle does not hang or 500', r.status_code == 200)
    await TT.series.update_one({'id': sA}, {'$unset': {'parent_id': 1}})
    # ---- join window edges
    await t.put(L(c_b), json={'url': 'https://meet.google.com/bbb-cccc-ddd'}); await t.put(L(c_16), json={'url': 'https://meet.google.com/sixteen-min'})
    r14, r16 = await s1.post(J(c_b)), await s1.post(J(c_16))
    check('T1 Join open at 14 min before start (200), closed at 16 min (409)', r14.status_code == 200 and r16.status_code == 409, (r14.status_code, r16.status_code))
    await TT.classes.update_one({'id': c_end['id']}, {'$set': {'end': m + 30}})
    await t.put(L(c_end), json={'url': 'https://meet.google.com/end'})
    await TT.classes.update_one({'id': c_end['id']}, {'$set': {'end': m - 1}})
    r = await s1.post(J(c_end))
    check('T1 Join after the end refused (409 over)', r.status_code == 409 and 'over' in r.text, r.text[:120])
    check('T1 Join on a cancelled class 409', (await s1.post(J(c_can))).status_code == 409)
    r = await t.post(J(c_16))
    check('T1 the teacher gets his url any time and is not recorded as joined', r.status_code == 200 and not await OL.joins.find_one({'class_id': c_16['id']}))
    check('T1 another teacher cannot join (403)', (await t2.post(J(c_16))).status_code == 403)
    check('T1 bad class id shape 422, unknown 404', (await s1.post(f'{ol}/classes/abc/join')).status_code == 422 and (await s1.post(f'{ol}/classes/{uuid.uuid4()}/join')).status_code == 404)
    td = body(await s1.get(f'/api/institutes/{iid}/today'))
    check('T1 Today: no url, ended class not shown', not has_key(td.get('online'), 'url') and c_end['id'] not in [x['class_id'] for x in td['online']['live']], td.get('online'))
    # ---- tenant isolation
    iid2 = body(await b.post('/api/institutes', json={'name': 'TEST_T1 Other', 'city': 'Pune', 'exams': ['JEE Main']}))['id']
    ol2 = f'/api/institutes/{iid2}/online'
    codes = [(await b.get(ol + '/classes')).status_code, (await b.post(J(c_b))).status_code, (await b.put(f"{ol2}/classes/{c_b['id']}/link", json={'url': 'https://meet.google.com/x'})).status_code,
             (await b.post(f"{ol2}/classes/{c_b['id']}/join")).status_code, (await b.get(f"{ol2}/classes/{c_b['id']}/joined")).status_code]
    check('T1 another institute\'s owner: 404 via both iids', all(c == 404 for c in codes), codes)
    # ---- lectures
    lb = ol + '/lectures'
    r = await t.post(lb, json={'title': 'Cancelled class rec', 'url': 'https://vimeo.com/111111111', 'class_id': c_can['id']})
    check('T1 a recording of a CANCELLED class is refused', r.status_code in (409, 422), (r.status_code, r.text[:150]))
    r = await t.post(lb, json={'title': 'Override subj', 'url': 'https://vimeo.com/111111112', 'class_id': c_end['id'], 'subject_id': chem['id']})
    print('PROBE class recording with another subject_id:', r.status_code, (body(r).get('item') or {}).get('subject'))
    r = await t2.post(lb, json={'title': 'Sub rec', 'url': 'https://vimeo.com/111111113', 'class_id': c_sub['id']})
    print('PROBE substitute teacher adds recording of the class he took:', r.status_code, r.text[:150])
    l1 = body(await t.post(lb, json={'title': 'TEST lec one', 'url': 'https://youtu.be/dQw4w9WgXcQ', 'batch_ids': [mb['id']], 'subject_id': phy['id']}))['item']
    l2 = body(await mg.post(lb, json={'title': 'TEST lec two', 'url': 'https://vimeo.com/222222222', 'batch_ids': [eb['id']]}))['item']
    check('T1 same video for [eb, mb] refused 409 (mb already has it)', (await mg.post(lb, json={'title': 'dup', 'url': 'https://www.youtube.com/shorts/dQw4w9WgXcQ', 'batch_ids': [eb['id'], mb['id']]})).status_code == 409)
    r = await mg.post(lb, json={'title': 'dup ok', 'url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'batch_ids': [eb['id']]})
    check('T1 same video for another batch only is fine', r.status_code == 200, r.text[:150])
    l3 = body(r)['item']
    check('T1 edit url into a duplicate (409)', (await mg.patch(f"{lb}/{l2['id']}", json={'url': 'https://youtu.be/dQw4w9WgXcQ'})).status_code == 409)
    check('T1 strict models: unknown field, int url, 21 batches, "yes" watched, 61-char q, page 501 -> 422',
          [(await t.post(lb, json={'title': 'x1', 'url': 'https://vimeo.com/333333333', 'batch_ids': [mb['id']], 'id': 'z'})).status_code,
           (await t.post(lb, json={'title': 'x1', 'url': 12345678, 'batch_ids': [mb['id']]})).status_code,
           (await t.post(lb, json={'title': 'x1', 'url': 'https://vimeo.com/333333333', 'batch_ids': [str(uuid.uuid4()) for _ in range(21)]})).status_code,
           (await s1.post(f"{lb}/{l1['id']}/watched", json={'watched': 'yes'})).status_code,
           (await t.get(lb + '?q=' + 'a' * 61)).status_code, (await t.get(lb + '?page=501')).status_code] == [422] * 6)
    check('T1 batch from another institute refused (404)', (await mg.post(lb, json={'title': 'xx', 'url': 'https://vimeo.com/444444444', 'batch_ids': [str(uuid.uuid4())]})).status_code == 404)
    check('T1 teacher cannot edit a manager\'s lecture even in his batch... (sees l3? no: eb)', (await t.patch(f"{lb}/{l3['id']}", json={'title': 'hack'})).status_code == 404)
    l4 = body(await mg.post(lb, json={'title': 'TEST mgr in mb', 'url': 'https://vimeo.com/555555555', 'batch_ids': [mb['id']]}))['item']
    r = await t.patch(f"{lb}/{l4['id']}", json={'title': 'hack'})
    check('T1 teacher sees but cannot edit/remove a manager lecture in his batch (403)', r.status_code == 403 and (await t.post(f"{lb}/{l4['id']}/remove")).status_code == 403)
    # stats exclude students who left; Today/parent counters
    await s1.post(f"{lb}/{l1['id']}/opened"); await s2.post(f"{lb}/{l1['id']}/watched", json={'watched': True})
    st = body(await t.get(f"{lb}/{l1['id']}"))['item']['stats']
    check('T1 stats: 2 students, opened 2 (watch without open counts as opened), watched 1', st == {'students': 2, 'opened': 2, 'watched': 1}, st)
    await PE.enrol.update_one({'institute_id': iid, 'user_id': s2_id, 'batch_id': mb['id']}, {'$set': {'status': 'left'}})
    st = body(await t.get(f"{lb}/{l1['id']}"))['item']['stats']
    check('T1 a student who left is not counted', st == {'students': 1, 'opened': 1, 'watched': 0}, st)
    check('T1 the student who left cannot open/mark it (404)', (await s2.get(f"{lb}/{l1['id']}")).status_code == 404 and (await s2.post(f"{lb}/{l1['id']}/opened")).status_code == 404)
    await PE.enrol.update_one({'institute_id': iid, 'user_id': s2_id, 'batch_id': mb['id']}, {'$set': {'status': 'active'}})
    old = str(uuid.uuid4())
    await OL.lectures.insert_one({'id': old, 'institute_id': iid, 'title': 'TEST old', 'chapter': '', 'note': '', 'video': OL.recording('https://vimeo.com/666666666'), 'batch_ids': [mb['id']],
                                  'subject_id': None, 'class_id': None, 'search': 'test old', 'status': 'active', 'by': t_id, 'created_at': now() - 10 * 86400})
    await s1.post(f'{lb}/{old}/watched', json={'watched': True})
    td = body(await s1.get(f'/api/institutes/{iid}/today'))['online']
    # s1 unopened this week: l4, cancelled-class rec, override rec (old 10-day one excluded, l1 opened) -> 3
    check('T1 Today new lectures: last 7 days, not opened (=3)', td['new_lectures'] == 3, td)
    ch = await OL._child_hook(iid, s1_id)
    check('T1 parent line: 10-day-old watched counts inside 30 days (5 given, 1 watched)', ch == {'lectures': {'given': 5, 'watched': 1, 'days': 30}}, ch)
    await s1.post(f'{lb}/{old}/watched', json={'watched': False})
    check('T1 undo watched drops the parent count', (await OL._child_hook(iid, s1_id))['lectures']['watched'] == 0)
    # remove twice / mark removed
    check('T1 remove then remove again 404, mark on removed 404', (await mg.post(f"{lb}/{l4['id']}/remove")).status_code == 200
          and (await mg.post(f"{lb}/{l4['id']}/remove")).status_code == 404 and (await s1.post(f"{lb}/{l4['id']}/opened")).status_code == 404)
    # lecture limit
    OL.LECTURES_MAX, keep = 3, OL.LECTURES_MAX
    r = await mg.post(lb, json={'title': 'over limit', 'url': 'https://vimeo.com/777777777', 'batch_ids': [mb['id']]})
    OL.LECTURES_MAX = keep
    check('T1 lecture limit enforced (409)', r.status_code == 409 and 'up to' in r.text, r.text[:150])
    # joined list with a student who later left
    await PE.enrol.update_one({'institute_id': iid, 'user_id': s1_id, 'batch_id': mb['id']}, {'$set': {'status': 'left'}})
    w = body(await t.get(f"{ol}/classes/{c_b['id']}/joined"))
    print('PROBE joined after the joiner left the batch:', {k: w[k] for k in ('joined', 'students')})
    await PE.enrol.update_one({'institute_id': iid, 'user_id': s1_id, 'batch_id': mb['id']}, {'$set': {'status': 'active'}})
    check('T1 no stray _id in any lecture response', '"_id"' not in json.dumps(body(await t.get(lb))) and '"_id"' not in json.dumps(body(await s1.get(f"{lb}/{l1['id']}"))))


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB:
            await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in P.RESULTS if not r[1]]
        print(f'TOTAL {len(P.RESULTS)} PASS {len(P.RESULTS) - len(f)} FAIL {len(f)}')


asyncio.run(run())
