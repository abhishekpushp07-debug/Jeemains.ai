"""TEST-ONLY iteration 291 browser bridge (Phase 3, charan 11): the real app on 127.0.0.1:8801 bound to an isolated test DB with one
published Matched shift (22 Jan 2027 Shift 1, 2 matched questions), a published Matched mock, Home card On, a student with Misfire rows
from a chapter paper and the Matched paper, and a scripted app server for Rank (JEE Advanced, WBJEE, JEE Main Cut off and its PDF).
Storage in memory, AI scripted, no network call, no paid AI. The test DB is kept; its name is written to /root/p2/kept_test_dbs.txt.
Writes /root/p2/uibridge291/bridge.json (owner + student cookies, 0600). Run: cd /app/backend && python tests/c11_bridge291.py 1500 &
"""
import asyncio, json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from matched_students_iso290 import (A, CARDS, H, M, P, PIC, S, SAME, SCRIPT, ST, T, TAGS, aits, auto, decide, paper, q, rid,  # noqa: E402
                                     scripted, settle, staff, structure, student)
from choice_iso229 import seed as chapters  # noqa: E402
from misfire_iso240 import sit  # noqa: E402
import httpx  # noqa: E402
import uvicorn  # noqa: E402
from tejas import app_connect as AC  # noqa: E402

OUT, PORT = '/root/p2/uibridge291', 8801
COLLEGES = [{'id': 1, 'short': 'IIT Bombay', 'name': 'Indian Institute of Technology Bombay', 'kind': 'IIT', 'city': 'Mumbai', 'programs': 3},
            {'id': 2, 'short': 'IIT Delhi', 'name': 'Indian Institute of Technology Delhi', 'kind': 'IIT', 'city': 'New Delhi', 'programs': 3},
            {'id': 3, 'short': 'IIT Madras', 'name': 'Indian Institute of Technology Madras', 'kind': 'IIT', 'city': 'Chennai', 'programs': 2}]
WB = [{'id': 11, 'short': 'Jadavpur University', 'name': 'Jadavpur University', 'kind': 'University', 'city': 'Kolkata', 'programs': 3},
      {'id': 12, 'short': 'IIEST Shibpur', 'name': 'Indian Institute of Engineering Science and Technology', 'kind': 'Institute', 'city': 'Howrah', 'programs': 2}]


def meta(e):
    adv = e == 'adv'
    return {'exam': e, 'name': 'JEE Advanced' if adv else 'WBJEE', 'year': 2026, 'max_marks': 360 if adv else 200,
            'colleges': COLLEGES if adv else WB, 'kinds': ['IIT'] if adv else ['University', 'Institute'],
            'categories': [{'key': 'GEN', 'label': 'General'}, {'key': 'OBC-NCL', 'label': 'OBC-NCL'}, {'key': 'SC', 'label': 'SC'}],
            'fields': {'female': True, 'cat_rank': True, 'pwd_rank': True} if adv else {'home': True, 'tfw': True, 'jee_rank': True, 'pwd_rank': True},
            'score': {'marks': 'Marks (360 mein se)' if adv else 'Marks (200 mein se)', 'rank': 'CRL' if adv else 'GMR', 'marks_min': -60 if adv else 0},
            'groups': ['Computer Science', 'Electrical', 'Civil'],
            'sources': [{'label': 'JoSAA 2026 (TEST script)'}] if adv else [{'label': 'WBJEEB 2026 (TEST script)'}, {'label': '3 public analyses'}]}


def cells(n, close, inside=False):
    return [{'close': close + i * 50, 'in': inside, 'hi': close + i * 50 - 10, 'need': 150 - i * 3} for i in range(n)]


def row(i, branch, close, tag=None):
    return {'prog': f'p{i}', 'branch': branch, 'degree': 'B.Tech', 'group': branch.split()[0], 'tag': tag, 'path': 'AI · GEN', 'rank_type': 'CRL',
            'final': {'close': close + 250, 'label': 'R6'}, 'y25': close + 200, 'cells': cells(6, close, bool(tag)), 'need': 140 - i * 10,
            'college': 'IIT Bombay', 'kind': 'IIT', 'place': 'Mumbai'}


def answer(path, body):
    e = path.split('/')[3] if path.startswith('/rank/x/') else None
    if path.startswith('/rank/x/') and path.endswith('/meta'):
        return meta(e)
    if path.endswith('/estimate'):
        return {'main': {'label': 'CRL', 'range': [4500, 5200]}, 'from_marks': True, 'summary': f"{body.get('marks')} marks par (TEST script)",
                'lines': [{'label': 'CRL', 'range': [4500, 5200]}, {'label': 'OBC-NCL rank', 'range': [900, 1100]}], 'spread': 'TEST spread line',
                'check': None, 'notes': ['TEST note'], **({'sources': [{'label': 'Analysis A', 'rank': 4100}, {'label': 'Analysis B', 'rank': 4600}, {'label': 'Analysis C', 'rank': 5000}]} if e == 'wb' else {})}
    if path.endswith('/predict'):
        items = [{'id': f'seat{i}', 'inst': 1 + i % 2, 'tag': ('safe', 'likely', 'borderline')[i % 3], 'kind': 'IIT', 'place': 'Mumbai', 'college': COLLEGES[i % 2]['short'],
                  'branch': ('Civil', 'Electrical', 'Computer Science')[i % 3], 'degree': 'B.Tech', 'path': 'AI · GEN', 'close': 5000 + i * 100,
                  'rank_type': 'CRL', 'round': 'R6', 'y25': 4900 + i * 100} for i in range(4)]
        return {'result': {'summary': 'Rank 4,500 – 5,200 (TEST script)', 'lines': [{'label': 'CRL', 'range': [4500, 5200]}], 'spread': None, 'check': None},
                'items': items, 'pages': 1, 'near': [], 'notes': ['TEST seats'], 'trend_label': '2025'}
    if path.endswith('/college'):
        c = next((x for x in COLLEGES + WB if x['id'] == body.get('id')), COLLEGES[0])
        return {'college': {**c, 'state': 'TEST'}, 'rounds': ['R1', 'R2', 'R3', 'R4', 'R5', 'R6'], 'trend_label': '2025', 'you': None, 'notes': ['TEST rounds'],
                'rows': [row(0, 'Computer Science', 60, 'borderline'), row(1, 'Electrical', 900, 'likely'), row(2, 'Civil', 4200, 'safe')]}
    if path.endswith('/branch'):
        return {'group': body.get('group'), 'rounds': ['R1', 'R2', 'R3', 'R4', 'R5', 'R6'], 'trend_label': '2025', 'you': None, 'notes': [],
                'rows': [row(0, body.get('group') or 'Computer Science', 60), row(1, body.get('group') or 'Computer Science', 120)]}
    if path.endswith('/compare'):
        side = lambda b, c: {'branch': b, 'close': c, 'label': 'R6', 'rank_type': 'CRL', 'need': 120}  # noqa: E731
        return {'items': [{'short': next(x['short'] for x in COLLEGES + WB if x['id'] == i), 'kind': 'IIT', 'city': 'TEST', 'branches': 3, 'cs_count': 1,
                           'toughest': side('Computer Science', 60), 'cs': side('Computer Science', 60), 'easiest': side('Civil', 4200)} for i in body.get('ids', [])],
                'notes': ['TEST compare']}
    if path == '/rank/meta':
        return {'states': ['Delhi', 'Tamil Nadu']}
    if path == '/rank/cutoff/options':
        one = {'colleges': [{'key': 'nit-t', 'title': 'NIT Trichy', 'sub': 'Tiruchirappalli · NIT'}], 'branches': [{'key': 'cse', 'title': 'Computer Science', 'sub': 'Top 100'}],
               'score': ['marks', 'rank']}
        return {'jee': one, 'bitsat': {**one, 'score': ['marks']}, 'comedk': {**one, 'score': ['marks', 'rank']}}
    if path == '/rank/cutoff':
        rows = [{'id': f'r{i}', 'branch': ('Computer Science and Engineering', 'Electronics', 'Mechanical')[i], 'college': 'NIT Trichy', 'place': 'Tiruchirappalli', 'path': 'OS · GEN',
                 'tag': None, 'rank_type': 'CRL', 'cells': [{'label': f'R{k}', 'close': 1000 + i * 3000 + k * 40} for k in range(1, 6)],
                 'prev': {'label': '2025 R6', 'close': 1449 + i * 3000}, 'final': {'label': 'R5', 'close': 1373 + i * 3000}, 'seats': 119, 'fee': 150000,
                 'trend': [{'dir': 'tough', 'label': 'is saal aur mushkil'}, {'dir': 'easy', 'label': 'is saal thoda aasaan'}, None][i],
                 'save': {'id': f'jee:nit-t:r{i}', 'exam': 'jee', 'tag': None}} for i in range(3)]
        return {'exam': body['exam'], 'by': body['by'], 'key': body['key'], 'title': 'NIT Trichy', 'sub': 'TEST script · 2026 JoSAA', 'kind': 'NIT', 'metric': 'rank',
                'total': 3, 'rows': rows, 'near': [], 'notes': ['TEST cutoff note'], 'you': None}
    return None


async def fake_call(method, path, *, content=None, json=None, token=None, timeout=None, busy=AC.BUSY):
    body = {}
    if content:
        try:
            body = __import__('json').loads(content)
        except ValueError:
            body = {}
    if path == '/rank/pdf/cutoff':
        return httpx.Response(200, content=b'%PDF-1.4\n% TEST cutoff\n', headers={'content-type': 'application/pdf', 'content-disposition': 'attachment; filename="JEELIVE-cutoff-jee-college-TEST.pdf"'})
    got = answer(path, body)
    return httpx.Response(200, json=got) if got is not None else httpx.Response(404, json={'detail': 'Not Found'})


async def build():
    A.call_model = scripted
    async def fake_picture(ref):
        return PIC if ref.get('file_id') == 'TEST_F1' else None
    P.picture_bytes = fake_picture
    AC._call = fake_call
    await structure.seed()
    await chapters()
    await T.tejas_sets.update_many({'id': {'$regex': '^TEST_[PCM][0-9O]$'}}, {'$unset': {'questions.$[].scoring': ''}})
    m1 = [c for c in CARDS if c['mock'] == 1]
    m2 = [c for c in CARDS if c['mock'] == 2]
    await T.tejas_sets.insert_many([aits('TEST_AITS1', '2026-11-01', m1), aits('TEST_AITS2', '2027-12-20', m2)])
    for c in CARDS:
        sid = 'TEST_AITS1' if c['mock'] == 1 else 'TEST_AITS2'
        c['link'] = {'state': 'attached', 'set_id': sid, 'qid': f'{sid}-q{c["q"]}', 'record': 'TEST_REC_' + c['_id'], 'read_key': 'TEST_RK_' + c['_id']}
    await S.col('cards').insert_many(CARDS)
    import fitz, hashlib, tejas_storage
    doc = fitz.open(); pg = doc.new_page(width=400, height=200); pg.insert_text((10, 25), 'TEST AITS picture', fontsize=12); raw = doc.tobytes(); doc.close()
    await T.tejas_files.insert_one({'id': 'TEST_F1', 'path': tejas_storage.put_object('TEST/c11bridge/source.pdf', raw), 'sha256': hashlib.sha256(raw).hexdigest(),
                                    'filename': 'TEST.pdf', 'size': len(raw)})
    own, kid = await staff('owner'), await student('9812300391')
    st = await S.settings()
    r = await own.put(M + '/settings', json={**{k: st[k] for k in ('aim', 'floor', 'gate', 'ai_on', 'ai_daily', 'bar', 'extra_on', 'second_on')},
                                             'aim': 3, 'floor': 2, 'expected_revision': st['revision']})
    assert r.status_code == 200, r.text
    TAGS.update({q('TEST_N1', 3): ('Ray Optics', 'Lenses', 'Thin lens formula', 'alpha beta gamma delta'),
                 q('TEST_N1', 6): ('Ray Optics', 'Lenses', 'Lens maker formula', 'kappa lambda sigma theta'),
                 q('TEST_N1', 2): ('Matrices', 'Determinants', 'Expansion', 'determinant expansion cofactor minor')})
    SCRIPT['pick'].update({q('TEST_N1', 3): 'AITS-M01-Q01'})
    SCRIPT['verdict'].update({'AITS-M01-Q01': (SAME, True, 'DIRECT')})
    await T.tejas_sets.insert_one(paper('TEST_N1', '2027-01-22', 1, 'nta', n=12))
    await auto(own)
    await settle()
    r2, r3 = await rid(2), await rid(3)
    for card_, real in (('M01-Q01', r3), ('M01-Q51', r2)):
        r = await decide(own, card_, real, 'CONFIRMED')
        assert r.status_code == 200, (card_, r.text)
    r = await own.post(ST + '/shifts/TEST_N1/publish')
    assert r.status_code == 200, r.text
    sid = r.json()['id'] if 'id' in r.json() else '2027-01-22-s1'
    r = await own.post(ST + '/mocks', json={'shifts': ['2027-01-22-s1']})
    assert r.status_code == 200, r.text
    assert (await own.post(ST + '/mocks/matched-mock-01/publish')).status_code == 200
    assert (await own.put(ST + '/card', json={'value': 'on'})).status_code == 200
    await sit(kid, 'TEST_P2')
    await sit(kid, 'matched-2027-01-22-s1')
    return own, kid, sid


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        own, kid, _ = await build()
        with open(path, 'w') as f:
            json.dump({'owner': dict(own.cookies), 'student': dict(kid.cookies)}, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except (asyncio.TimeoutError, asyncio.CancelledError):
            pass
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} c11_bridge291 {int(time.time())}\n')
        print('TEST DB KEPT:', H.TEST_DB, flush=True)

asyncio.run(main())
