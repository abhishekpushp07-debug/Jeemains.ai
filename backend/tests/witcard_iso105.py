"""TEST-ONLY Phase 105 (REQ-611–627, Q-75–79, JRN-540–547): Wit Card, the second partner app on feed v1, on disposable NEET DBs. TEST keys only,
set inside this process (never in .env). 540 Witcircle byte-diff before/after with WITCARD_* unset (+ the Wit Card card off) · 541 key + switch
· 542 cross-app · 543 same data, pseudonyms, privacy, pictures · 544 rate limit + split logs / counters · 545 rotation + retire · 546 equal key · 547 sandbox.
The before tree is /root/p2/wt105A (made here from commit 21a668f, the deployed Phase 103e code, if missing).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/witcard_iso105.py"""
import asyncio, json, os, re, subprocess, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for _e in [k for k in os.environ if k.startswith(('WITCARD_', 'WITCIRCLE_'))]:
    os.environ.pop(_e)
import witcircle_feed_iso83 as F83  # noqa: E402
from book_publishing_iso170 import H, check, RESULTS, mkstaff, client  # noqa: E402
from publish_neet_iso35 import student  # noqa: E402
from witcircle_standin import StandIn  # noqa: E402
from tejas import structure, feed_core as FC, feed_api as FA, feed_sandbox as SB  # noqa: E402

BEFORE, PRE105 = Path('/root/p2/wt105A/backend'), '21a668f'
KW, KW2, KC, KC2 = ('TEST-wc-' + uuid.uuid4().hex, 'TEST-wc2-' + uuid.uuid4().hex, 'TEST-card-' + uuid.uuid4().hex, 'TEST-card2-' + uuid.uuid4().hex)
SC = 'TEST-card-sandbox-' + uuid.uuid4().hex
CARD = FC.APPS['witcard']
PHONE = re.compile(r'(?<!\d)[6-9]\d{9}(?!\d)')
BAD_KEYS = {'phone', 'pin', 'pin_hash', 'email', 'user_id', 'display_name', 'student_name', 'session', 'token', 'contact'}


def J(r):
    return json.loads(r.text)


def leaks(text, names=()):
    hits = [k for k in (KW, KW2, KC, KC2, SC, '4826') if k in text] + [n for n in names if n and n in text]
    blob = json.loads(text) if text.strip().startswith(('{', '[')) else {}
    def walk(o, key=''):
        out = []
        if isinstance(o, dict):
            for k, v in o.items():
                out += ([k] if k.lower() in BAD_KEYS else []) + walk(v, k)
        elif isinstance(o, list):
            for v in o:
                out += walk(v, key)
        elif isinstance(o, str) and PHONE.search(o) and not (key == 'id' or key.endswith('_id') or re.fullmatch(r'[\w:-]*[0-9a-f]{20,}[\w:-]*', o)):
            out.append(key)
        return out
    return hits + walk(blob)


def before_tree():
    if not (BEFORE / 'tejas' / 'feed_core.py').exists():
        BEFORE.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['rsync', '-a', '--exclude', '__pycache__', '/app/backend', str(BEFORE.parent)], check=True)
        for f in ('feed_core.py', 'feed_api.py'):
            (BEFORE / 'tejas' / f).write_text(subprocess.run(['git', '-C', '/app', 'show', f'{PRE105}:backend/tejas/{f}'], capture_output=True, text=True, check=True).stdout)
    (BEFORE / 'tests' / 'witcircle_bytediff105.py').write_text((HERE / 'witcircle_bytediff105.py').read_text())


def bytediff():
    """Seed once, clone twice, probe the before tree and this tree, diff (every WITCARD_* / WITCIRCLE_* unset in the children)."""
    before_tree()
    envc = {k: v for k, v in os.environ.items() if not k.startswith(('WITCARD_', 'WITCIRCLE_', 'ISO_TEST_DB_NAME', 'BD105_'))}
    tool = 'tests/witcircle_bytediff105.py'
    run = lambda args, cwd, **e: subprocess.run([sys.executable, '-u', tool, *args], cwd=cwd, env={**envc, **e}, capture_output=True, text=True, timeout=600)   # noqa: E731
    seed = run(['seed'], str(HERE.parent))
    src = json.loads(Path('/root/p2/bd105_seed.json').read_text())['db'] if 'SEEDED' in seed.stdout else None
    outs = {}
    try:
        for side, tree in (('A', BEFORE), ('B', HERE.parent)):
            d = f'tejas_isolated_bd105_{side}_{uuid.uuid4().hex[:6]}'
            run(['clone', src], str(HERE.parent), ISO_TEST_DB_NAME=d, BD105_KEEP='1')
            p = run(['probe', f'/root/p2/bd105_{side}.json'], str(tree), ISO_TEST_DB_NAME=d)
            outs[side] = 'PROBED' in p.stdout
    finally:
        if src:
            run(['drop'], str(HERE.parent), ISO_TEST_DB_NAME=src)
    r = subprocess.run([sys.executable, tool, 'diff', '/root/p2/bd105_A.json', '/root/p2/bd105_B.json'], cwd=str(HERE.parent), capture_output=True, text=True)
    return all(outs.values()) and len(outs) == 2 and r.returncode == 0, r.stdout.strip().splitlines()[-1:] + [seed.stdout[-200:] if not src else '']


def handover_examples():
    """The real app on 127.0.0.1:8793 bound to its own disposable DB (tests/neet_bridge22.py), WITCARD_SANDBOX_KEY set only in that child."""
    import signal, time
    sand = json.loads(SB.FILE.read_text())['feeds']
    want = {}
    for f, rows in sand.items():
        store = {}
        for it in rows:
            store.pop(it['id'], None) if it.get('gone') else store.__setitem__(it['id'], it)
        want[f] = len(store)
    out = '/tmp/wc105bridge'
    envc = {k: v for k, v in os.environ.items() if not k.startswith(('WITCARD_', 'WITCIRCLE_', 'ISO_TEST_DB_NAME'))}
    log = open('/tmp/wc105bridge.log', 'w')
    br = subprocess.Popen([sys.executable, '-u', 'tests/neet_bridge22.py', '600'], cwd=str(HERE.parent), stdout=log, stderr=subprocess.STDOUT,
                          env={**envc, 'BRIDGE_OUT': out, 'BRIDGE_PORT': '8793', 'WITCARD_SANDBOX_KEY': SC, 'EMERGENT_LLM_KEY': 'TEST_STUB_NO_SPEND'}, start_new_session=True)
    got = {}
    try:
        for _ in range(300):
            if 'READY' in Path('/tmp/wc105bridge.log').read_text():
                break
            time.sleep(1)
        ex = Path('/app/scripts/neetlive/witcard_examples')
        e2 = {**envc, 'NEETLIVE': 'http://127.0.0.1:8793', 'WITCARD_KEY': SC, 'SANDBOX': '1', 'CURSORS': '/tmp/wc105_cursors.json'}
        Path('/tmp/wc105_cursors.json').unlink(missing_ok=True)
        for name, cmd in (('python', [sys.executable, str(ex / 'pull.py')]), ('js', ['node', str(ex / 'pull.mjs')])):
            r = subprocess.run(cmd, env=e2, capture_output=True, text=True, timeout=120)
            got[name] = json.loads(r.stdout.split('PULLED', 1)[1]) if 'PULLED' in r.stdout else (r.stdout + r.stderr)[-300:]
        r = subprocess.run([sys.executable, str(ex / 'pull.py')], env={**e2, 'SANDBOX': '0', 'CURSORS': '/tmp/wc105_cursors2.json'}, capture_output=True, text=True, timeout=60)
        got['real_door'] = 'HTTP Error 503' in r.stderr
    finally:
        os.killpg(br.pid, signal.SIGINT)
        br.wait(60)
        log.close()
    return got.get('python') == want and got.get('js') == want and got.get('real_door'), got


async def ops(fn):
    await H.TDB.command('profile', 0); await H.TDB.system.profile.drop(); await H.TDB.command('profile', 2)
    r = await fn()
    await H.TDB.command('profile', 0)
    seen = [d.get('ns', '').split('.', 1)[-1] async for d in H.TDB.system.profile.find({'op': {'$in': ['query', 'command', 'getmore']}})]
    return r, [n for n in seen if n.startswith(('tejas_feed_items', 'tejas_attempts', 'tejas_sets', 'tejas_ledgers', 'tejas_phone_profiles'))]


async def switch(own, app, on):
    r = await own.put('/api/admin/witcircle-feed' if app == 'witcircle' else '/api/admin/witcard-feed', json={'on': on})
    FC.forget()
    return r


async def main():
    ok, info = await asyncio.to_thread(bytediff)
    check('540 / Q-75: Witcircle byte-diff before (21a668f) vs after with every WITCARD_* unset: 0 differences (feed, paging, 304, picture, 401s, 404, sandbox, 429, owner card, retire, pings, relays, student doors)', ok, info)

    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    FC.REFRESH_SECONDS = 0
    own, _ = await mkstaff('owner', 'own105')
    await H.TDB.files.insert_one({'id': 'F1', 'path': 'TEST/original-private.pdf', 'kind': 'pdf'})
    p1 = await F83.paper('WC105_P1', 'NEET Wit Card Mock 1', pic=[0, 0, 100, 100])
    kid = await student('WC105')
    _, aid, _ = await F83.sit(kid, 'WC105_P1', p1, lambda q: q['answer'] if q['number'] <= 120 else None)
    await F83.drain(200)
    prof = await H.TDB.tejas_phone_profiles.find_one({'name': 'TEST WC105'}, {'phone': 1, 'name': 1})
    http = client()
    wc, cd, cd2 = StandIn(http, KW), StandIn(http, KC), StandIn(http, KC2)
    stu = await kid.get('/api/admin/witcard-feed')
    anon = await client().get('/api/admin/witcard-feed')
    c0 = J(await own.get('/api/admin/witcard-feed'))['data']
    check('540: the Wit Card card shows off (key not set), no fingerprints; students 403, signed-out 401',
          c0['health'] == 'off' and not c0['key_set'] and not c0['keys']['current']['set'] and c0['keys']['current']['fingerprint'] is None and not c0['on'] and c0['pull_only']
          and stu.status_code == 403 and anon.status_code == 401, (c0['health'], c0['key_set'], stu.status_code, anon.status_code))
    no_on = await switch(own, 'witcard', True)
    check('540: the Wit Card switch cannot go On without its key (409, Hinglish)', no_on.status_code == 409 and 'WITCARD_FEED_KEY' in no_on.text, no_on.text[:160])

    # 541: key set, switch Off → 503 off; On → the v1 index
    os.environ[FC.KEY_ENV], os.environ[CARD['key']] = KW, KC
    r_off = await cd.get('/api/feed/v1')
    await switch(own, 'witcard', True)
    r_on, r_wc_closed = await cd.get('/api/feed/v1'), None
    check('541 / REQ-612: Wit Card key set, switch Off → 503 {off: true}; switch On → 200 v1 index',
          r_off.status_code == 503 and J(r_off) == {'off': True} and r_on.status_code == 200 and J(r_on)['version'] == 'v1' and 'results' in J(r_on)['feeds'],
          (r_off.status_code, r_on.status_code))

    # 542: cross-app (REQ-613 / 614)
    r_wc_closed = await wc.get('/api/feed/v1')   # only Wit Card On: the Witcircle key
    await switch(own, 'witcard', False); await switch(own, 'witcircle', True)
    r_cd_closed = await cd.get('/api/feed/v1')   # only Witcircle On: the Wit Card key
    r_wc_open = await wc.get('/api/feed/v1')
    day = __import__('datetime').datetime.now(__import__('datetime').timezone.utc).date().isoformat()
    card_ref = await FC.refusals(day, 'witcard')
    check('542 / Q-76: only Wit Card On + Witcircle key → 503 off; only Witcircle On + Wit Card key → 503 off; each switch opens only its own app',
          r_wc_closed.status_code == 503 and J(r_wc_closed) == {'off': True} and r_cd_closed.status_code == 503 and J(r_cd_closed) == {'off': True}
          and r_wc_open.status_code == 200 and card_ref.get('off', 0) >= 1, (r_wc_closed.status_code, r_cd_closed.status_code, r_wc_open.status_code, card_ref))

    # 543: both On, every feed from cursor 0 with each key: the same bytes, pseudonyms, no personal data; pictures for both
    await switch(own, 'witcard', True)
    log_before = await FC.LOG.count_documents({})
    used_before = await FC.META.find_one({'_id': 'last_slot'}, {'_id': 0, 'slot': 1})
    await wc.pull_all()
    feeds = J(await wc.get('/api/feed/v1'))['feeds']
    diffs, texts = [], []
    for f in feeds:
        a, b = await wc.get(f'/api/feed/v1/{f}', {'cursor': 0, 'limit': 500}), await cd.get(f'/api/feed/v1/{f}', {'cursor': 0, 'limit': 500})
        if (a.status_code, a.content, a.headers.get('etag')) != (b.status_code, b.content, b.headers.get('etag')):
            diffs.append(f)
        texts.append(b.text)
    wc_log_mid = await FC.LOG.count_documents({})
    await cd.pull_all()
    wc_log_after = await FC.LOG.count_documents({})
    same_copy = cd.copy == wc.copy and set(cd.cursors) == set(wc.cursors) and all(cd.cursors[f] == wc.cursors[f] for f in cd.cursors)
    pseud = set(cd.copy.get('students', {}))
    check('543 / Q-77 / REQ-615: every feed page from cursor 0 is byte-identical (records, cursors, ETag) for both keys; rebuilt copies equal',
          not diffs and same_copy and len(feeds) >= 10 and aid in cd.copy.get('results', {}), (diffs, len(feeds), same_copy))
    check('543 / REQ-616: one shared pseudonym (p_…, not a phone / PIN / name / session)', len(pseud) == 1 and all(p.startswith('p_') and len(p) == 34 for p in pseud), pseud)
    bad = [x for t in texts for x in leaks(t, (prof['phone'], prof['name']))]
    check('543 / Q-79: no phone, PIN, name, session or key in any Wit Card page', not bad, bad[:5])
    pic = next(iter(re.findall(r'/api/media/feed/v1/[0-9a-f]{64}\.png', ''.join(texts))), None)
    both = await http.get(pic) if pic else None
    await switch(own, 'witcircle', False)
    only_card = await http.get(pic) if pic else None
    await switch(own, 'witcard', False)
    none_on = await http.get(pic) if pic else None
    check('543 / REQ-619: the picture door serves while any app is On with a key (both / only Wit Card), 503 while both are Off',
          pic and both.status_code == 200 and only_card.status_code == 200 and none_on.status_code == 503 and both.content == only_card.content,
          (pic, both and both.status_code, only_card and only_card.status_code, none_on and none_on.status_code))
    await switch(own, 'witcircle', True); await switch(own, 'witcard', True)

    # 544: rate limit per app per key; split logs, counters, last key used
    keep, FA.CARD_RATE = FA.CARD_RATE, 3
    burst = [await cd.get('/api/feed/v1') for _ in range(6)]
    FA.CARD_RATE = keep
    w = await wc.get('/api/feed/v1')
    lim = [r for r in burst if r.status_code == 429]
    card_ref, wc_ref = await FC.refusals(day, 'witcard'), await FC.refusals(day)
    check('544 / REQ-618: a Wit Card burst over its limit gets a calm 429 + Retry-After, Witcircle is served normally',
          lim and all(r.headers.get('retry-after') and J(r)['error'] == 'slow_down' for r in lim) and w.status_code == 200
          and any(k.startswith('429') for k in card_ref) and not any(k.startswith('429') for k in wc_ref), ([r.status_code for r in burst], w.status_code, card_ref, wc_ref))
    card_lines = await FC.CARD_LOG.find({}, {'_id': 0}).to_list(None)
    wc_card = J(await own.get('/api/admin/witcircle-feed'))['data']
    used_now = await FC.META.find_one({'_id': 'last_slot'}, {'_id': 0, 'slot': 1})
    card_used = await FC.META.find_one({'_id': 'witcard:last_slot'}, {'_id': 0, 'slot': 1})
    rate_ids = [d['_id'] async for d in FC.RATES.find({}, {'_id': 1})]
    check('544 / REQ-617: Wit Card log lines carry app=witcard in their own log; Witcircle\'s log, last key used and owner card count only Witcircle traffic',
          card_lines and all(x.get('app') == 'witcard' for x in card_lines) and wc_log_after == wc_log_mid > log_before
          and all('app' not in x for x in wc_card['log']) and card_used == {'slot': 'current'} and used_now == {'slot': 'current'}
          and any(i.startswith('witcard:current:') for i in rate_ids) and any(re.fullmatch(r'current:\d+', i) for i in rate_ids),
          (len(card_lines), log_before, wc_log_mid, wc_log_after, used_before, used_now, card_used, rate_ids[:4]))
    bad = [x for ln in card_lines for x in leaks(json.dumps(ln, default=str), (prof['phone'], prof['name']))]
    check('544 / Q-79: no key, phone, PIN, name or session in any Wit Card log line', not bad, bad[:5])
    c1 = J(await own.get('/api/admin/witcard-feed'))['data']
    blob = json.dumps(c1)
    check('544 / REQ-620: the Wit Card card shows health, lag, cursors per feed, key fingerprints (never a key), last key used',
          c1['health'] in ('ok', 'check') and c1['lag_seconds'] is not None and c1['cursors']['results']['last_cursor'] is not None and c1['keys']['current']['set']
          and c1['keys']['current']['fingerprint'] and KC not in blob and KW not in blob and c1['last_key_used'] == 'current' and not c1['clash'], {k: c1[k] for k in ('health', 'last_key_used', 'errors_24h')})

    # 545: rotation + retire (REQ-611 / 621 / 622)
    os.environ[CARD['next']] = KC2; FC.forget()
    a1, b1 = await cd.get('/api/feed/v1'), await cd2.get('/api/feed/v1')
    rt = await own.put('/api/admin/witcard-feed/keys', json={'retire': 'current'}); FC.forget()
    a2, b2, w2 = await cd.get('/api/feed/v1'), await cd2.get('/api/feed/v1'), await wc.get('/api/feed/v1')
    last = await own.put('/api/admin/witcard-feed/keys', json={'retire': 'next'})
    from tejas.db import audits
    aud = await audits.find_one({'action': 'Wit Card feed key retired'}, {'_id': 0, 'detail': 1})
    wc_ret = await FC.FLAGS.find_one({'_id': FC.RETIRED})
    cd2.cursors = {}; await cd2.pull_all()
    check('545: both Wit Card keys work during the switch-over; after retiring, only the next works; the last key cannot be retired (409); audited by fingerprint; Witcircle untouched',
          a1.status_code == b1.status_code == 200 and rt.status_code == 200 and a2.status_code == 401 and b2.status_code == 200 and w2.status_code == 200
          and last.status_code == 409 and 'WITCARD_FEED_KEY_NEXT' in last.text and KC not in json.dumps(aud) and 'fingerprint' in aud['detail'] and wc_ret is None,
          (a1.status_code, b1.status_code, rt.status_code, a2.status_code, b2.status_code, w2.status_code, last.status_code))
    check('545: pseudonyms stay the same across the Wit Card rotation', set(cd2.copy.get('students', {})) == pseud, set(cd2.copy.get('students', {})))

    # 546: a Wit Card key equal to a Witcircle key (REQ-627)
    os.environ[CARD['key']], os.environ[CARD['next']] = KW, KW
    await FC.FLAGS.delete_one({'_id': CARD['retired']}); FC.forget()
    c2 = J(await own.get('/api/admin/witcard-feed'))['data']
    slots = await FC.slots('witcard')
    w3 = await wc.get('/api/feed/v1')
    used3 = await FC.META.find_one({'_id': 'last_slot'}, {'_id': 0, 'slot': 1})
    await switch(own, 'witcircle', False)
    shut = await wc.get('/api/feed/v1')
    check('546: an equal Wit Card key is never accepted; the card shows "Wit Card ki key Witcircle se alag honi chahiye"; Witcircle keeps working; with Witcircle Off the same key is 503 off',
          not slots and c2['clash'] and c2['clash_message'] == 'Wit Card ki key Witcircle se alag honi chahiye' and c2['health'] == 'off' and w3.status_code == 200
          and used3 == {'slot': 'current'} and shut.status_code == 503 and KW not in json.dumps(c2), (slots, c2['clash'], c2['health'], w3.status_code, shut.status_code))
    os.environ[CARD['key']] = KC; os.environ.pop(CARD['next']); FC.forget()

    # 547: the Wit Card sandbox (REQ-623)
    os.environ[CARD['sandbox']] = SC
    await switch(own, 'witcard', False)
    sh = lambda p, q, k=SC: {**cd.headers(p, q, key=k), 'X-Feed-Sandbox': '1'}   # noqa: E731
    (ix, pg), touched = await ops(lambda: asyncio.gather(http.get('/api/feed/v1', headers=sh('/api/feed/v1', {})),
                                                         http.get('/api/feed/v1/papers', params={'cursor': 0, 'limit': 500}, headers=sh('/api/feed/v1/papers', {'cursor': 0, 'limit': 500}))))
    no_hdr = await cd.get('/api/feed/v1', key=SC)
    real_on_box = await http.get('/api/feed/v1', headers=sh('/api/feed/v1', {}, KC))
    exp_ix = {**SB.index(), 'limit': FA.LIMIT}
    sand = json.loads(SB.FILE.read_text())
    check('547: Wit Card sandbox key + X-Feed-Sandbox: 1 → only the frozen TEST set (same as Witcircle\'s), no content collection read, even with Wit Card Off',
          ix.status_code == 200 and J(ix) == exp_ix and pg.status_code == 200 and J(pg)['items'] == sand['feeds']['papers'][:500] and J(pg)['sandbox'] is True and not touched,
          (ix.status_code, pg.status_code, touched))
    check('547: the sandbox key without the header is refused; a real Wit Card key on the sandbox door is 401',
          no_hdr.status_code in (401, 503) and real_on_box.status_code == 401, (no_hdr.status_code, real_on_box.status_code))
    os.environ[CARD['sandbox']] = KW; FC.forget()
    clash_box = await http.get('/api/feed/v1', headers=sh('/api/feed/v1', {}, KW))
    c3 = J(await own.get('/api/admin/witcard-feed'))['data']
    check('547 / REQ-627: a Wit Card sandbox key equal to a Witcircle key is not accepted as Wit Card\'s (card shows the clash)',
          c3['clash'] and not c3['sandbox_set'] and clash_box.status_code in (401, 503), (c3['clash'], c3['sandbox_set'], clash_box.status_code))

    for e in [k for k in os.environ if k.startswith(('WITCARD_', 'WITCIRCLE_'))]:
        os.environ.pop(e)
    FC.forget()
    ok, info = await asyncio.to_thread(handover_examples)
    check('549 / REQ-625: the handover doc\'s Python + JS examples pull the whole Wit Card sandbox over real HTTP (a disposable-DB bridge with only WITCARD_SANDBOX_KEY set)', ok, info)
    print(f'TOTAL {len(RESULTS)} PASS {sum(1 for r in RESULTS if r[1])} FAIL {sum(1 for r in RESULTS if not r[1])}', flush=True)


async def run():
    try:
        await main()
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)


if __name__ == '__main__':
    asyncio.run(run())
