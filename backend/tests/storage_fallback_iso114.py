"""TEST-ONLY Phase 114 (REQ-775…787, JRN-649 / 651 / 652, Q-128 / 129 / 131): NeetLive's storage rule "Supabase first, Emergent as the
safety net", on a disposable DB (dropped). Supabase here is a stand-in on https://127.0.0.1 (self-signed); Emergent is an in-memory
stand-in behind tejas_storage.request. The real stores are never written by this suite.
Cases, 50 uploads each: Supabase answers / is down / answers 500 / hangs / rejects the key (401) / a setting is missing / a JeeLive bucket.
Run: cd /app/backend && python tests/storage_fallback_iso114.py"""
import asyncio, json, logging, os, secrets, ssl, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote
os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS  # noqa: E402
import httpx  # noqa: E402
import tejas_storage as S  # noqa: E402
from tejas import storage_health as SH, required_config as RC  # noqa: E402

LOGS = []
SB = {'mode': 'ok', 'buckets': {}, 'objects': {}, 'keys': [], 'writes': [], 'hang': 3}
EM = {}


class Grab(logging.Handler):
    def emit(self, rec):
        try:
            LOGS.append(rec.getMessage())
        except Exception:  # noqa: BLE001
            pass


class Stand(BaseHTTPRequestHandler):
    def _go(self, method):
        SB['keys'].append(self.headers.get('apikey'))
        body = self.rfile.read(int(self.headers.get('content-length') or 0))
        mode = SB['mode']
        if mode == 'hang':
            time.sleep(SB['hang'])
        if mode in ('500', 'hang'):
            return self._send(500, {'statusCode': '500', 'message': 'stand-in trouble'})
        if mode == '401':
            return self._send(401, {'statusCode': '401', 'message': 'Invalid Compact JWS'})
        p = unquote(self.path.split('?')[0])
        if method == 'GET' and p.startswith('/storage/v1/bucket/'):
            name = p.rsplit('/', 1)[1]
            return self._send(200, SB['buckets'][name]) if name in SB['buckets'] else self._send(400, {'statusCode': '404', 'message': 'Bucket not found'})
        if method == 'POST' and p == '/storage/v1/bucket':
            b = json.loads(body)
            SB['buckets'][b['id']] = {'id': b['id'], 'name': b['name'], 'public': b['public']}
            return self._send(200, {'name': b['id']})
        if method == 'POST' and p.startswith('/storage/v1/object/list/'):
            bucket, pre = p.split('/')[5], json.loads(body).get('prefix', '').rstrip('/') + '/'
            rows, dirs = [], set()
            for k, v in SB['objects'].items():
                b, rest = k.split('/', 1)
                if b != bucket or not rest.startswith(pre):
                    continue
                tail = rest[len(pre):]
                if '/' in tail:
                    dirs.add(tail.split('/', 1)[0])
                else:
                    rows.append({'name': tail, 'id': k, 'metadata': {'size': len(v)}})
            return self._send(200, rows + [{'name': x, 'id': None} for x in sorted(dirs)])
        if method == 'POST' and p.startswith('/storage/v1/object/'):
            key = p[len('/storage/v1/object/'):]
            SB['objects'][key] = body; SB['writes'].append(key)
            return self._send(200, {'Key': key})
        if method == 'GET' and p.startswith('/storage/v1/object/authenticated/'):
            key = p[len('/storage/v1/object/authenticated/'):]
            if key in SB['objects']:
                self.send_response(200); self.send_header('content-length', str(len(SB['objects'][key]))); self.end_headers(); self.wfile.write(SB['objects'][key]); return
            return self._send(400, {'statusCode': '404', 'message': 'Object not found'})
        if method == 'DELETE' and p.startswith('/storage/v1/object/'):
            bucket = p.rsplit('/', 1)[1]
            for k in json.loads(body).get('prefixes', []):
                SB['objects'].pop(bucket + '/' + k, None)
            return self._send(200, [])
        return self._send(400, {'statusCode': '404', 'message': 'no route'})

    def _send(self, code, obj):
        raw = json.dumps(obj).encode()
        try:
            self.send_response(code); self.send_header('content-type', 'application/json'); self.send_header('content-length', str(len(raw))); self.end_headers(); self.wfile.write(raw)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        self._go('GET')

    def do_POST(self):
        self._go('POST')

    def do_DELETE(self):
        self._go('DELETE')

    def log_message(self, *a):
        pass


def fake_emergent(method, path, data=None, content_type=None):
    target = S._rooted(path)

    class R:
        content = EM.get(target, b'')

        def json(self):
            return {'path': target}
    if method == 'PUT':
        EM[target] = data
    elif target not in EM:
        raise S.StorageError('Private storage unavailable (404).')
    return R()


def reset(mode='ok'):
    SB['mode'] = mode
    S.STATE.update(down_until=0.0, strikes=0, last_error='', bucket=None, auth=None)


def env(**kw):
    for k in ('SUPABASE_URL', 'SUPABASE_SERVICE_ROLE_KEY', 'SUPABASE_SECRET_KEY', 'SUPABASE_BUCKET'):
        os.environ.pop(k, None)
    for k, v in kw.items():
        if v is not None:
            os.environ[k] = v


async def uploads(label, n=50, big=False):
    lost, refs, t0 = 0, [], time.perf_counter()
    for i in range(n):
        data = os.urandom(S.TUS_CHUNK + 5 if big else 700) if (big and i == 0) else f'TEST {label} {i} {secrets.token_hex(8)}'.encode()
        try:
            ref = await asyncio.to_thread(S.put_object, f'neetlive/books/00000000-0000-4000-8000-{i:012d}/crops/p{i}.png', data, 'image/png')
            S._source_cache.remove(ref)
            back = await asyncio.to_thread(S.get_object, ref)
            lost += back != data
            refs.append(ref)
        except Exception as e:  # noqa: BLE001
            lost += 1
            refs.append('ERR ' + type(e).__name__ + ' ' + str(e)[:80])
    return lost, refs, time.perf_counter() - t0


async def card():
    await SH.flush()
    return await SH.summary()


async def main():
    H.use_neet(); await H.tdbmod.indexes()
    logging.getLogger().addHandler(Grab()); logging.getLogger().setLevel(logging.DEBUG)
    d = tempfile.mkdtemp()
    subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-keyout', f'{d}/k.pem', '-out', f'{d}/c.pem', '-days', '1', '-subj', '/CN=127.0.0.1'],
                   capture_output=True, check=True)
    srv = ThreadingHTTPServer(('127.0.0.1', 0), Stand)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(f'{d}/c.pem', f'{d}/k.pem')
    srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    URL = f'https://127.0.0.1:{srv.server_port}'
    real = httpx.Client
    S.httpx.Client = lambda **kw: real(**{**kw, 'verify': False, 'timeout': httpx.Timeout(connect=2.0, read=1.0, write=2.0, pool=2.0)})   # this process only
    S.request = fake_emergent
    S.STORAGE_ROOT = 'neetlive'
    SRK, SEC = 'TEST-srk-' + secrets.token_urlsafe(30), 'TEST-sec-' + secrets.token_urlsafe(30)
    await SH.col().delete_many({})
    check('NeetLive profile in this run; the Emergent stand-in roots files under STORAGE_ROOT', S._neet() and S._rooted('x/y') == 'neetlive/x/y')

    # JRN-651 the key order and the private bucket made on first use
    env(SUPABASE_URL=URL, SUPABASE_SECRET_KEY=SEC, SUPABASE_BUCKET='neetlive-iso-a'); reset(); SB['keys'].clear()
    lost, refs, _ = await uploads('secret only', 3)
    check('JRN-651 only SUPABASE_SECRET_KEY: Supabase is used (sb://neetlive-iso-a/…) and every request carries that key',
          lost == 0 and all(r.startswith('sb://neetlive-iso-a/') for r in refs) and set(SB['keys']) == {SEC}, (refs[:1], set(map(len, SB['keys']))))
    check('JRN-651 the missing bucket was made private', SB['buckets'].get('neetlive-iso-a', {}).get('public') is False, SB['buckets'])
    env(SUPABASE_URL=URL, SUPABASE_SERVICE_ROLE_KEY=SRK, SUPABASE_BUCKET='neetlive-iso-b'); reset(); SB['keys'].clear()
    lost, refs, _ = await uploads('srk only', 3)
    check('JRN-651 only SUPABASE_SERVICE_ROLE_KEY: Supabase is used (sb://neetlive-iso-b/…), the bucket made private',
          lost == 0 and all(r.startswith('sb://neetlive-iso-b/') for r in refs) and set(SB['keys']) == {SRK} and SB['buckets']['neetlive-iso-b']['public'] is False)
    env(SUPABASE_URL=URL, SUPABASE_SERVICE_ROLE_KEY=SRK, SUPABASE_SECRET_KEY=SEC, SUPABASE_BUCKET='neetlive-iso-b'); reset(); SB['keys'].clear()
    await uploads('both', 2)
    check('REQ-775 both set: SUPABASE_SERVICE_ROLE_KEY is read first', set(SB['keys']) == {SRK}, set(map(len, SB['keys'])))

    # Q-128 / JRN-649 fifty uploads per case; every one lands somewhere and opens
    await SH.col().delete_many({}); S.PENDING.clear()
    reset()
    lost, refs, _ = await uploads('up', 50)
    check('Q-128 Supabase answering: 50 / 50 saved to Supabase (sb://<bucket>/…) and read back', lost == 0 and all(r.startswith('sb://neetlive-iso-b/') for r in refs), refs[:1])
    s = await card()
    check('REQ-786 the card: "Storage: Supabase" mode, the bucket, 50 Supabase saves', s['mode'] in ('supabase', 'unknown') and s['bucket'] == 'neetlive-iso-b'
          and s['counts']['supabase'] >= 50 and s['counts']['fallback'] == 0, (s['mode'], s.get('counts'), s.get('bucket')))
    total_fb = 0
    for mode, label in (('down', 'Supabase down'), ('500', 'Supabase answers 500'), ('hang', 'Supabase hangs'), ('401', 'Supabase rejects the key (401)')):
        reset(mode)
        if mode == 'down':
            os.environ['SUPABASE_URL'] = 'https://127.0.0.1:9'   # nothing listens there
        lost, refs, took = await uploads(label, 50)
        os.environ['SUPABASE_URL'] = URL
        total_fb += 50
        plain = all(r.startswith('neetlive/') for r in refs)
        check(f'Q-128 {label}: 50 / 50 saved (Emergent under STORAGE_ROOT) and read back, no error, {took:.1f} s', lost == 0 and plain, [r for r in refs if not r.startswith('neetlive/')][:2])
        s = await card()
        check(f'REQ-780 {label}: the card counts {total_fb} fallbacks and says files go to Emergent', s['counts']['fallback'] == total_fb
              and s['mode'] == 'fallback' and any('Emergent mein save ho rahi' in r for r in s['reasons']), (s['mode'], s['counts'], s['reasons'][:1]))
    check('REQ-780 the 401 case is red (the owner must fix the key), the others yellow', s['level'] == 'red', s['level'])
    reset()
    lost, refs, _ = await uploads('back', 5)
    check('Supabase back: new files go to Supabase again', lost == 0 and all(r.startswith('sb://') for r in refs))

    # one big file (the piece route) while Supabase answers 500: Emergent takes it whole
    reset('500')
    lost, refs, _ = await uploads('big', 1, big=True)
    check('Q-128 a 6 MB+ file while Supabase fails: saved to Emergent and read back whole', lost == 0 and refs[0].startswith('neetlive/'), refs)

    # REQ-781 / 782 missing settings and a JeeLive bucket: Emergent, the card names it, no Supabase request
    for label, kw, word in (('SUPABASE_URL missing', dict(SUPABASE_SERVICE_ROLE_KEY=SRK, SUPABASE_BUCKET='neetlive-iso-b'), 'SUPABASE_URL'),
                            ('no key', dict(SUPABASE_URL=URL, SUPABASE_BUCKET='neetlive-iso-b'), 'SUPABASE_SERVICE_ROLE_KEY / SUPABASE_SECRET_KEY'),
                            ('empty bucket', dict(SUPABASE_URL=URL, SUPABASE_SERVICE_ROLE_KEY=SRK, SUPABASE_BUCKET=' '), 'SUPABASE_BUCKET'),
                            ('a JeeLive bucket', dict(SUPABASE_URL=URL, SUPABASE_SERVICE_ROLE_KEY=SRK, SUPABASE_BUCKET='jeelive-live'), 'JeeLive ka bucket')):
        env(**kw); reset(); n0 = len(SB['keys']); w0 = len(SB['writes'])
        lost, refs, _ = await uploads(label, 50)
        await asyncio.to_thread(S.probe)   # the routine check (Emergent's check file goes to the stand-in Emergent)
        s = await card()
        check(f'REQ-781/782 {label}: 50 / 50 to Emergent and read back, 0 Supabase requests, the start check passes, the card names it',
              lost == 0 and all(r.startswith('neetlive/') for r in refs) and len(SB['keys']) == n0 and len(SB['writes']) == w0
              and RC.bucket_problem() is None and s['mode'] == 'emergent' and word in ' '.join(s['reasons']) and word in s['supabase']['error'],
              (lost, len(SB['keys']) - n0, RC.bucket_problem(), s['mode'], s['reasons'][:1]))
    check('REQ-782 nothing was ever written to a JeeLive bucket', not any(k.startswith('jeelive') for k in SB['writes']) and 'jeelive-live' not in SB['buckets'])
    check('REQ-787 no derived jeelive-<host> name on NeetLive: an unset bucket is "" (Emergent)', (env(SUPABASE_URL=URL, SUPABASE_SERVICE_ROLE_KEY=SRK) or True) and S.bucket_name() == '' and not S.configured())

    # Q-131 old files: an Emergent reference saved before still opens with Supabase on; an sb:// one opens from its own bucket
    env(SUPABASE_URL=URL, SUPABASE_SERVICE_ROLE_KEY=SRK, SUPABASE_BUCKET='neetlive-iso-b'); reset()
    EM['neetlive/books/old/original.pdf'] = b'%PDF old TEST'
    old = await asyncio.to_thread(S.get_object, 'neetlive/books/old/original.pdf')
    check('Q-131 a file saved to Emergent before this phase opens while Supabase is on', old == b'%PDF old TEST')
    first = [r for r in SB['writes'] if r.startswith('neetlive-iso-a/')][0]
    S._source_cache.remove('sb://' + first)
    got = await asyncio.to_thread(S.get_object, 'sb://' + first)
    check('REQ-783 an sb:// file of another bucket opens from that bucket (reads go by the reference)', got == SB['objects'][first])

    # REQ-784 delete: one upload's Supabase folder is emptied; its Emergent files are returned to be recorded
    bid = '00000000-0000-4000-8000-000000000007'
    await asyncio.to_thread(S.put_object, f'neetlive/books/{bid}/original.pdf', b'TEST pdf', 'application/pdf')
    await asyncio.to_thread(S.put_object, f'neetlive/books/{bid}/crops/a.png', b'TEST png', 'image/png')
    reset('500')
    em_ref = await asyncio.to_thread(S.put_object, f'neetlive/books/{bid}/crops/b.png', b'TEST png 2', 'image/png')
    reset()
    out = await asyncio.to_thread(S.delete_folder, f'neetlive/books/{bid}/', [em_ref])
    left_sb = [k for k in SB['objects'] if bid in k]
    check('REQ-784 delete: the Supabase files are gone (listed again: empty); the Emergent fallback file is returned to be recorded',
          out['removed'] >= 2 and not left_sb and out['left'] == [em_ref], (out, left_sb))

    # Q-129 / JRN-652 the key values nowhere
    s = await card(); errs = await SH.errors()
    blob = json.dumps(s, default=str) + json.dumps(errs, default=str) + '\n'.join(LOGS)
    check('Q-129 neither key value in the Storage card, its error list or any log line', SRK not in blob and SEC not in blob, len(LOGS))
    doc = await SH.col().find_one({'_id': SH.ID})
    check('Q-129 neither key value in the shared storage record', SRK not in json.dumps(doc, default=str) and SEC not in json.dumps(doc, default=str))
    check('no real DB handle touched', not H.leftover_real_handles())
    srv.shutdown()


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e)[:200])
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
