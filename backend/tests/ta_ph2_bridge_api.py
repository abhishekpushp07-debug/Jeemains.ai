"""TEST-ONLY (testing agent, iteration 348): Run Your Institute Phase 2 - homework uploads, offline (OMR) results, makeup tests - over HTTP
against the disposable bridge (tests/institute_bridge.py with BRIDGE_EXTRA=offline_bridge_seed BRIDGE_PHONES=8). Never points at the preview.
Run: BRIDGE_OUT=/root/ta_bridge BRIDGE_PORT=8793 python -u tests/ta_ph2_bridge_api.py"""
import asyncio, hashlib, io, json, os, time, uuid
from datetime import datetime, timedelta, timezone

import httpx
from openpyxl import Workbook, load_workbook

B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = 'http://127.0.0.1:' + os.environ['BRIDGE_PORT']
IID, SID, MB, RID = B['iid'], B['sid'], B['batch'], B['rid']
I = f'/api/institutes/{IID}'
OF = I + '/offline'
HW = I + '/homework'
RES = []
PNG = b'\x89PNG\r\n\x1a\n' + b'\x00' * 200


def check(name, ok, detail=''):
    RES.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f'  -> {str(detail)[:300]}'), flush=True)


def day(n):
    return (datetime.now(timezone(timedelta(hours=5, minutes=30))).date() + timedelta(days=n)).isoformat()


class C:
    def __init__(self):
        self.jar = {}
        self.h = httpx.AsyncClient(base_url=API, timeout=60, headers={'Origin': BASE})

    async def req(self, m, path, **kw):
        hd = {**({'cookie': '; '.join(f'{k}={v}' for k, v in self.jar.items())} if self.jar else {}), **kw.pop('headers', {})}
        r = await self.h.request(m, path, headers=hd, **kw)
        for v in r.headers.get_list('set-cookie'):
            n, _, rest = v.partition('='); val = rest.split(';', 1)[0]
            if not val or 'max-age=0' in v.lower():
                self.jar.pop(n.strip(), None)
            else:
                self.jar[n.strip()] = val
        return r

    def get(self, p, **k): return self.req('GET', p, **k)
    def post(self, p, **k): return self.req('POST', p, **k)
    def put(self, p, **k): return self.req('PUT', p, **k)


def D(r):
    try:
        d = r.json()
    except Exception:
        return {}
    return d['data'] if isinstance(d, dict) and 'meta' in d and 'data' in d else d


async def phone(p):
    c = C(); r = await c.post('/api/auth/phone', json={'phone': p, 'pin': B['pin']})
    assert r.status_code == 200, r.text
    return c


async def me(c):
    d = D(await c.get('/api/auth/me'))
    return d.get('id') or (d.get('user') or {}).get('id')


def csv_bytes(rows):
    return ('\n'.join(','.join(str(c) for c in r) for r in rows) + '\n').encode()


async def upload(kid, hid, name, raw):
    r = await kid.post(f'{HW}/mine/{hid}/files', json={'name': name, 'size': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
    if r.status_code != 200:
        return r, None
    fid = D(r)['id']
    r = await kid.put(f'{HW}/mine/{hid}/files/{fid}/parts/0', params={'sha256': hashlib.sha256(raw).hexdigest()}, content=raw)
    if r.status_code != 200:
        return r, fid
    return await kid.post(f'{HW}/mine/{hid}/files/{fid}/complete'), fid


async def main():
    ph = B['phones']
    own, teach, kid, kid2, teach2, mum, outsider, kid3 = [await phone(p) for p in ph[:8]]
    sa = C(); r = await sa.post('/api/auth/login', json={'email': B['owner']['email'], 'password': B['owner']['password']})
    check('super admin signs in', r.status_code == 200, r.text[:200])
    for p in ('homework', 'parents'):
        r = await sa.put('/api/admin/institutes/parts', json={'part': p, 'on': True}); check(f'switch {p} On', r.status_code == 200, r.text[:200])
    su = I + '/setup'
    setup = D(await own.get(su))
    course = (setup.get('courses') or [{}])[0].get('id')
    eb = D(await own.post(su + '/batches', json={'name': 'Evening', 'course_id': course}))['item']
    mcode = next(b['code'] for b in setup.get('batches', []) if b['id'] == MB)
    phy = next(s['id'] for s in setup.get('subjects', []))
    r = await kid2.post('/api/institutes/join', json={'code': eb['code']}); check('kid2 joins Evening', r.status_code == 200, r.text[:200])
    await kid2.put('/api/profile/display-name', json={'name': 'TEST Aman Verma'})
    r = await kid3.post('/api/institutes/join', json={'code': mcode}); check('kid3 joins Morning', r.status_code == 200, r.text[:200])
    await kid3.put('/api/profile/display-name', json={'name': 'TEST Neha Gupta'})
    sid2, sid3 = await me(kid2), await me(kid3)
    r = await own.post(I + '/people/staff', json={'phone': ph[4], 'role': 'teacher'}); check('teach2 invited', r.status_code == 200, r.text[:200])
    await teach2.get('/api/institutes/mine')
    t2id = await me(teach2)
    r = await own.put(su + '/assignments', json={'batch_id': eb['id'], 'subject_id': phy, 'teacher_ids': [t2id]}); check('teach2 teaches Evening', r.status_code == 200, r.text[:200])
    code = D(await own.post(f'{I}/parents/students/{SID}/code')).get('code')
    r = await mum.post('/api/institutes/parents/claim', json={'code': code}); check('mum links to Riya', r.status_code == 200, r.text[:200])

    # ================= OFFLINE TESTS
    subj = [{'name': 'Physics', 'max': 100}, {'name': 'Chemistry', 'max': 100}]
    new = lambda **k: {'title': 'TEST_Unit 1 OMR', 'held_on': day(0), 'batch_ids': [MB], 'subjects': subj, **k}  # noqa: E731
    r = await teach.post(OF, json=new(batch_ids=[eb['id']])); check('teacher adds for untaught batch -> 403', r.status_code == 403, (r.status_code, r.text[:150]))
    r = await teach.post(OF, json=new(held_on=day(1))); check('future date -> 422', r.status_code == 422, r.status_code)
    r = await teach.post(OF, json=new(subjects=[{'name': 'Physics', 'max': 10}, {'name': 'physics ', 'max': 10}])); check('duplicate subject names -> 422', r.status_code == 422, r.status_code)
    r = await teach.post(OF, json=new(subjects=[{'name': f'S{i}', 'max': 10} for i in range(9)])); check('9 subjects -> 422', r.status_code == 422, r.status_code)
    r = await teach.post(OF, json=new(subjects=[])); check('0 subjects -> 422', r.status_code == 422, r.status_code)
    r = await teach.post(OF, json=new(held_on='2026-02-30')); check('impossible date -> 422', r.status_code == 422, r.status_code)
    r = await teach.post(OF, json=new()); check('teacher adds test for his batch', r.status_code == 200, r.text[:200])
    tid = D(r)['item']['id']
    for who, c, want in [('student', kid, 403), ('outsider', outsider, 404), ('parent', mum, (403, 404))]:
        r = await c.get(OF); check(f'{who} list offline -> {want}', r.status_code in (want if isinstance(want, tuple) else (want,)), r.status_code)
        r = await c.get(f'{OF}/{tid}'); check(f'{who} staff view -> {want}', r.status_code in (want if isinstance(want, tuple) else (want,)), r.status_code)
    r = await teach2.get(f'{OF}/{tid}'); check('teacher of other batch cannot open -> 404', r.status_code == 404, r.status_code)
    r = await teach2.put(f'{OF}/{tid}/marks', json={'rows': [{'user_id': SID, 'marks': [1, 1]}]}); check('teacher of other batch cannot save -> 404', r.status_code == 404, r.status_code)
    # template: teacher has no Phone column, owner has
    r = await teach.get(f'{OF}/{tid}/template'); hd = [c.value for c in load_workbook(io.BytesIO(r.content)).active[1]]
    check('teacher template has no Phone', r.status_code == 200 and 'Phone' not in hd and hd[0] == 'Student ID', hd)
    r = await own.get(f'{OF}/{tid}/template'); wb = load_workbook(io.BytesIO(r.content)).active
    hd = [c.value for c in wb[1]]; check('owner template has Phone', 'Phone' in hd, hd)
    codes = {row[1]: row[0] for row in wb.iter_rows(min_row=2, values_only=True)}
    check('template lists 2 Morning students only', len(codes) == 2 and 'TEST Aman Verma' not in codes, codes)
    rcode, ncode = codes.get('TEST Riya Sharma'), codes.get('TEST Neha Gupta')
    # sheet preview
    sheet = csv_bytes([['Student ID', 'Name', 'Physics', 'Chemistry', 'Absent'], [rcode, 'x', 80, 70, ''], [rcode, 'x', 1, 1, ''],
                       ['zzzzzzzz', 'nobody', 5, 5, ''], [ncode, '', 101, 5, ''], ['', 'TEST Neha Gupta', 'AB', 'AB', '']])
    r = await teach.post(f'{OF}/{tid}/sheet', files={'file': ('m.csv', sheet, 'text/csv')}); d = D(r)
    st = {x['row']: x['status'] for x in d.get('rows', [])}
    check('sheet preview statuses by Excel row', st == {2: 'ok', 3: 'repeat', 4: 'not_found', 5: 'bad_marks', 6: 'repeat'}, (r.status_code, st))
    check('row 6 (Neha again, by name) is a repeat of row 5, not read twice', not any(x['row'] == 6 and x.get('absent') for x in d.get('rows', [])), d.get('rows'))
    r = await teach.get(f'{OF}/{tid}'); check('sheet preview saved nothing', D(r)['stats']['entered'] == 0, D(r).get('stats'))
    r = await teach.post(f'{OF}/{tid}/sheet', files={'file': ('m.txt', sheet, 'text/plain')}); check('.txt sheet -> 422', r.status_code == 422, r.status_code)
    r = await teach.post(f'{OF}/{tid}/sheet', files={'file': ('m.xlsx', b'not a zip', 'application/octet-stream')}); check('garbage .xlsx -> 422', r.status_code == 422, r.status_code)
    r = await teach.post(f'{OF}/{tid}/sheet', files={'file': ('m.csv', csv_bytes([['Roll', 'Physics', 'Chemistry']]), 'text/csv')}); check('no ID/phone heading -> 422', r.status_code == 422, r.status_code)
    # saving
    r = await teach.put(f'{OF}/{tid}/marks', json={'rows': [{'user_id': SID, 'marks': [101, 1]}]}); check('marks over max -> 422', r.status_code == 422, r.status_code)
    r = await teach.put(f'{OF}/{tid}/marks', json={'rows': [{'user_id': SID, 'marks': [1]}]}); check('wrong count of marks -> 422', r.status_code == 422, r.status_code)
    r = await teach.put(f'{OF}/{tid}/marks', json={'rows': [{'user_id': sid2, 'marks': [1, 1]}]}); check('student not in batch -> 404', r.status_code == 404, r.status_code)
    r = await teach.put(f'{OF}/{tid}/marks', json={'rows': [{'user_id': SID, 'marks': [80, -4]}, {'user_id': sid3, 'absent': True}]})
    check('teacher saves marks', r.status_code == 200, r.text[:200])
    d = D(await teach.get(f'{OF}/{tid}')); rr = {x['id']: x for x in d['students']}
    check('total/rank computed', rr[SID]['total'] == 76 and rr[SID]['rank'] == 1 and rr[SID]['batch_rank'] == 1 and rr[sid3]['absent'], rr)
    check('stats', d['stats']['entered'] == 2 and d['stats']['absent'] == 1 and d['stats']['average'] == 76 and d['stats']['top'] == 76, d['stats'])
    r = await kid.get(OF + '/mine'); check('unpublished: student sees nothing', r.status_code == 200 and D(r)['items'] == [], D(r))
    r = await mum.get(f'{I}/parents/children/{SID}'); check('unpublished: parent sees nothing', r.status_code == 200 and not D(r).get('offline_results'), D(r).get('offline_results'))
    r = await teach.post(f'{OF}/{tid}/publish', json={'on': True}); check('publish', r.status_code == 200, r.text[:200])
    m = D(await kid.get(OF + '/mine'))['items']
    check('student sees own result after publish', len(m) == 1 and m[0]['total'] == 76 and m[0]['rank'] == 1 and m[0]['of'] == 1 and m[0]['out_of'] == 200, m)
    m3 = D(await kid3.get(OF + '/mine'))['items']; check('absent kid3 sees absent', len(m3) == 1 and m3[0]['absent'] and m3[0]['rank'] is None, m3)
    check('student result has no other students', 'students' not in (m[0] if m else {}), m)
    r = await mum.get(f'{I}/parents/children/{SID}'); po = D(r).get('offline_results') or []
    check('parent sees child result', len(po) == 1 and po[0]['total'] == 76, po)
    r = await kid2.get(OF + '/mine'); check('Evening kid2 sees nothing', D(r)['items'] == [], D(r))
    r = await teach.put(f'{OF}/{tid}/marks', json={'rows': [{'user_id': sid3, 'marks': [90, 0]}]}); check('later marks for absent', r.status_code == 200, r.text[:200])
    d = D(await teach.get(f'{OF}/{tid}')); rr = {x['id']: x for x in d['students']}
    check('makeup flag + reranked', rr[sid3]['makeup'] and rr[sid3]['rank'] == 1 and rr[SID]['rank'] == 2, rr)
    m = D(await kid.get(OF + '/mine'))['items']; check('Riya now rank 2 of 2', m and m[0]['rank'] == 2 and m[0]['of'] == 2, m)
    r = await teach2.post(f'{OF}/{tid}/publish', json={'on': False}); check('other teacher cannot hide -> 404', r.status_code == 404, r.status_code)
    r = await kid.post(f'{OF}/{tid}/publish', json={'on': False}); check('student cannot hide -> 403', r.status_code == 403, r.status_code)
    # owner test across both batches, phone matching + batch rank
    r = await own.post(OF, json=new(title='TEST_Grand OMR', batch_ids=[MB, eb['id']], subjects=[{'name': 'Total', 'max': 300}])); tid2 = D(r)['item']['id']
    check('owner adds 2-batch Total test', r.status_code == 200, r.text[:200])
    omr = csv_bytes([['Mobile', 'Candidate', 'Score'], [ph[2], 'R', 250], [ph[3], 'A', 260], ['9' + ph[7][1:], 'N', 10]])
    d = D(await own.post(f'{OF}/{tid2}/sheet', files={'file': ('omr.csv', omr, 'text/csv')}))
    st = {x['row']: (x['status'], x.get('user_id')) for x in d.get('rows', [])}
    check('OMR Score column + phone matching', st.get(2) == ('ok', SID) and st.get(3) == ('ok', sid2), st)
    rows = [{'user_id': x['user_id'], 'marks': x['marks'], 'absent': x['absent']} for x in d['rows'] if x['status'] == 'ok']
    r = await own.put(f'{OF}/{tid2}/marks', json={'rows': rows}); check('owner saves OMR rows', r.status_code == 200, r.text[:200])
    d = D(await own.get(f'{OF}/{tid2}')); rr = {x['id']: x for x in d['students']}
    check('institute rank vs batch rank', rr[SID]['rank'] == 2 and rr[SID]['batch_rank'] == 1 and rr[sid2]['rank'] == 1, rr)
    r = await teach.put(f'{OF}/{tid2}/marks', json={'rows': [{'user_id': SID, 'marks': [1]}]}); check('teacher cannot change owner test -> 403', r.status_code == 403, r.status_code)
    # take back
    r = await teach.post(f'{OF}/{tid}/take-back'); check('teacher removes his test', r.status_code == 200, r.text[:200])
    r = await kid.get(OF + '/mine'); check('removed test gone for student', all(x['id'] != tid for x in D(r)['items']), D(r))
    r = await teach.get(f'{OF}/{tid}'); check('removed test 404 for staff', r.status_code == 404, r.status_code)

    # ================= MAKEUP (seed: timed test, start window closed)
    rel = D(await teach.get(f'{I}/releases/{RID}'))
    item = rel.get('item') or rel
    last = item.get('last_start_at'); now = int(time.time())
    MK = f'{I}/releases/{RID}/makeup'
    r = await kid.post(f'/api/sets/{RID}/start', json={'start_key': uuid.uuid4().hex}); check('Riya cannot start after window -> 409', r.status_code == 409, (r.status_code, r.text[:150]))
    r = await teach.post(MK, json={'student_ids': [SID], 'start_at': last - 30, 'start_window': 15}); check('makeup start before batch window closed -> 422', r.status_code == 422, (r.status_code, r.text[:150]))
    r = await teach.post(MK, json={'student_ids': [sid2], 'start_at': now + 120}); check('makeup for other batch student -> 404', r.status_code == 404, r.status_code)
    r = await teach2.post(MK, json={'student_ids': [SID], 'start_at': now + 120}); check('teacher of other batch -> 404', r.status_code == 404, r.status_code)
    r = await kid.post(MK, json={'student_ids': [SID], 'start_at': now + 120}); check('student cannot give makeup', r.status_code in (403, 404), r.status_code)
    r = await teach.post(MK, json={'student_ids': [SID, sid3], 'start_at': now + 120, 'start_window': 15}); check('makeup given to Riya + Neha (later)', r.status_code == 200, r.text[:200])
    w = {x['id']: x for x in D(await kid.get(f'{I}/work'))['items']}
    check('Riya sees test upcoming', w.get(RID, {}).get('state') == 'upcoming' and w[RID]['start_at'] == now + 120, w.get(RID))
    check('student view does not leak makeup map', 'makeup' not in w.get(RID, {}), list(w.get(RID, {})))
    r = await teach.post(MK + '/cancel', json={'student_ids': [sid3]}); check('cancel makeup for Neha', r.status_code == 200, r.text[:200])
    w3 = {x['id']: x for x in D(await kid3.get(f'{I}/work'))['items']}; check('Neha back to missed', w3.get(RID, {}).get('state') == 'missed', w3.get(RID))
    r = await kid3.post(f'/api/sets/{RID}/start', json={'start_key': uuid.uuid4().hex}); check('Neha cannot start (no makeup) -> 409', r.status_code == 409, r.status_code)
    now = int(time.time())
    r = await teach.post(MK, json={'student_ids': [SID], 'start_at': now, 'start_window': 15}); check('makeup moved to now', r.status_code == 200, r.text[:200])
    r = await kid.post(f'/api/sets/{RID}/start', json={'start_key': uuid.uuid4().hex}); check('Riya starts makeup', r.status_code == 200, (r.status_code, r.text[:200]))
    a = D(r)
    if r.status_code == 200:
        q = a['questions'][0]
        await kid.put(f"/api/attempts/{a['id']}/answers/{q['id']}", json={'value': 'B', 'revision': 1, 'request_id': uuid.uuid4().hex})
        r = await kid.post(f"/api/attempts/{a['id']}/submit", json={'manual': True}); check('submit 202/200', r.status_code in (200, 202), r.status_code)
        await asyncio.sleep(2)
        await kid.get(f"/api/attempts/{a['id']}/results")
    r = await teach.post(MK, json={'student_ids': [SID], 'start_at': now + 600}); check('makeup for started student -> 409', r.status_code == 409, r.status_code)
    r = await teach.post(MK + '/cancel', json={'student_ids': [SID]}); check('cancel for started student -> 409', r.status_code == 409, r.status_code)
    rel = D(await teach.get(f'{I}/releases/{RID}')); sr = {x['id']: x for x in rel.get('students', [])}
    check('Riya score joins results with rank', sr.get(SID, {}).get('rank') == 1 and sr[SID].get('makeup'), sr.get(SID))
    # DPP makeup
    pid = D(await teach.get(f'{I}/papers')).get('items', [{}])[0].get('id')
    due = int(time.time()) + 900
    r = await teach.post(f'{I}/releases', json={'kind': 'dpp', 'title': 'TEST_DPP mk', 'batch_ids': [MB], 'paper_id': pid, 'due_at': due}); dpp = D(r).get('item', {}).get('id')
    check('DPP given', r.status_code == 200, r.text[:200])
    r = await teach.post(f'{I}/releases/{dpp}/makeup', json={'student_ids': [sid3], 'due_at': due + 30}); check('DPP makeup due not later -> 422', r.status_code == 422, r.status_code)
    r = await teach.post(f'{I}/releases/{dpp}/makeup', json={'student_ids': [sid3], 'due_at': due + 86400}); check('DPP makeup later due', r.status_code == 200, r.text[:200])
    w3 = {x['id']: x for x in D(await kid3.get(f'{I}/work'))['items']}; check('Neha sees her own due', w3.get(dpp, {}).get('due_at') == due + 86400, w3.get(dpp))

    # ================= HOMEWORK
    due = int(time.time()) + 3600
    r = await teach.post(HW, json={'title': 'TEST_HW 1', 'note': 'Ex 2.1', 'batch_ids': [eb['id']], 'due_at': due, 'out_of': 10}); check('homework to untaught batch -> 403', r.status_code == 403, r.status_code)
    r = await teach.post(HW, json={'title': 'TEST_HW 1', 'batch_ids': [MB], 'due_at': int(time.time()) + 60, 'out_of': 10}); check('due too soon -> 422', r.status_code == 422, r.status_code)
    r = await teach.post(HW, json={'title': 'TEST_HW 1', 'note': 'Ex 2.1', 'batch_ids': [MB], 'due_at': due, 'out_of': 10}); check('homework given', r.status_code == 200, r.text[:200])
    hid = D(r)['item']['id']
    td = D(await kid.get(f'{I}/today')); check('Today shows homework due', (td.get('homework') or {}).get('due') == 1, td.get('homework'))
    r = await kid2.get(f'{HW}/mine/{hid}'); check('other batch student -> 404', r.status_code == 404, r.status_code)
    sp0 = D(await own.get(HW))['space']['used']
    r, fid = await upload(kid, hid, 'fake.png', b'NOTPNG' + b'\x00' * 100); check('renamed non-image refused 415', r.status_code == 415, (r.status_code, r.text[:150]))
    check('refused upload frees space at once', D(await own.get(HW))['space']['used'] == sp0, (sp0, D(await own.get(HW))['space']))
    r, fid_webp = await upload(kid, hid, 'sound.webp', b'RIFF\x10\x00\x00\x00WAVEfmt ' + b'\x00' * 50)
    check('[content check] RIFF/WAVE renamed .webp refused', r.status_code == 415, (r.status_code, r.text[:120]))
    if r.status_code == 200:
        await kid.post(f'{HW}/mine/{hid}/files/{fid_webp}/remove')
    r, fid = await upload(kid, hid, 'page1.png', PNG); check('png uploaded', r.status_code == 200, (r.status_code, r.text[:150]))
    r, fid2 = await upload(kid, hid, 'page2.png', PNG + b'\x01'); check('second png uploaded', r.status_code == 200, r.status_code)
    r = await kid.post(f'{HW}/mine/{hid}/files/{fid2}/remove'); check('remove draft file', r.status_code == 200, r.status_code)
    for who, c in [('kid3 (same batch)', kid3), ('kid2', kid2), ('teach2', teach2), ('outsider', outsider), ('parent', mum)]:
        r = await c.get(f'{HW}/files/{fid}'); check(f'{who} cannot open Riya file', r.status_code in (403, 404), r.status_code)
    r = await kid.post(f'{HW}/mine/{hid}/hand-in', json={'file_ids': [fid], 'note': 'done'}); check('hand in', r.status_code == 200, r.text[:200])
    r = await teach.get(f'{HW}/files/{fid}'); check('teacher opens file', r.status_code == 200 and r.content == PNG, r.status_code)
    s = D(await teach.get(f'{HW}/{hid}/students/{SID}')); rev = s['hand_in']['revision']
    r = await teach.post(f'{HW}/{hid}/students/{SID}/check', json={'marks': 11, 'comment': 'x', 'revision': rev}); check('marks over out_of -> 422', r.status_code == 422, r.status_code)
    r = await teach2.post(f'{HW}/{hid}/students/{SID}/check', json={'marks': 8, 'comment': 'x', 'revision': rev}); check('other teacher cannot check -> 404', r.status_code == 404, r.status_code)
    r = await teach.post(f'{HW}/{hid}/students/{SID}/check', json={'marks': 8, 'comment': 'Good', 'revision': rev}); check('teacher checks 8/10', r.status_code == 200, r.text[:200])
    m = next(x for x in D(await kid.get(HW + '/mine'))['items'] if x['id'] == hid); check('student sees marks', m['state'] == 'checked' and m['marks'] == 8 and m['comment'] == 'Good', m)
    r = await kid3.get(f'{HW}/mine/{hid}'); hk = D(r); check('kid3 sees no other hand-in', r.status_code == 200 and hk.get('hand_in') is None, hk.get('hand_in'))

    # ================= switches Off
    for p in ('homework', 'omr'):
        r = await sa.put('/api/admin/institutes/parts', json={'part': p, 'on': False}); check(f'switch {p} Off', r.status_code == 200, r.status_code)
    await asyncio.sleep(16)
    for name, c, path in [('hw list', teach, HW), ('hw mine', kid, HW + '/mine'), ('hw file', teach, f'{HW}/files/{fid}'), ('offline list', own, OF),
                          ('offline mine', kid, OF + '/mine')]:
        r = await c.get(path); check(f'Off: {name} 404', r.status_code == 404, r.status_code)
    r = await teach.post(MK, json={'student_ids': [sid3], 'start_at': int(time.time()) + 100}); check('Off: makeup 404', r.status_code == 404, r.status_code)
    r = await mum.get(f'{I}/parents/children/{SID}'); check('Off: parent page has no offline results', r.status_code == 200 and 'offline_results' not in D(r), list(D(r)))
    td = D(await kid.get(f'{I}/today')); check('Off: Today has no homework card', 'homework' not in td, list(td))
    r = await kid.get(f'{I}/work'); check('Off: Work still works', r.status_code == 200, r.status_code)
    p = sum(ok for _, ok in RES); print(f'TOTAL {len(RES)} PASS {p} FAIL {len(RES) - p}')


if __name__ == '__main__':
    asyncio.run(main())
