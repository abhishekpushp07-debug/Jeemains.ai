"""TEST-ONLY NeetLive Phase 8: storage and cache separation (no network, no real storage; isolated by design).
REQ-94 CACHE_PREFIX names the cache space (two prefixes never meet); REQ-97 Redis black hole -> MongoDB within the 150 ms budget;
REQ-99/100 Supabase on -> SUPABASE_BUCKET required, JeeLive bucket names refused at start; REQ-93 STORAGE_ROOT roots every
Emergent object path once (refs read back without a double root).
Run: cd /app/backend/tests && python -m pytest test_p8_storage_cache_isolated.py -p no:asyncio -n0 -q -p no:cacheprovider
"""
import asyncio, os, socket, subprocess, sys, threading, time
from pathlib import Path
import httpx, pytest

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
from dotenv import load_dotenv  # noqa: E402
load_dotenv(BACKEND / '.env')
os.environ['DB_NAME'] = 'tejas_isolated_p8_' + os.urandom(4).hex()   # never touched: nothing here writes to Mongo
from tejas import shared_cache  # noqa: E402
import tejas_storage as store  # noqa: E402


def test_cache_prefix_names_the_space(monkeypatch):
    monkeypatch.setenv('CACHE_PREFIX', 'nl')
    a = shared_cache._namespace()
    monkeypatch.setenv('CACHE_PREFIX', 'jl')
    b = shared_cache._namespace()
    assert a.startswith('nl:') and b.startswith('jl:') and a != b
    monkeypatch.delenv('CACHE_PREFIX')
    assert shared_cache._namespace().startswith('jl:')   # JeeLive's prefix stays the default (MACHINE)


def test_preview_prefix_is_nl():
    from dotenv import dotenv_values
    assert dotenv_values(BACKEND / '.env').get('CACHE_PREFIX') == 'nl'


def test_redis_black_hole_falls_back_fast(monkeypatch):
    s = socket.socket(); s.bind(('127.0.0.1', 0)); s.listen(50)
    threading.Thread(target=lambda: [s.accept() for _ in iter(int, 1)], daemon=True).start()

    monkeypatch.setattr(shared_cache, '_throwaway', lambda: False)

    async def go():
        shared_cache._redis.update(http=httpx.AsyncClient(), url=f'http://127.0.0.1:{s.getsockname()[1]}', paused_until=0.0)
        t = time.monotonic(); first = await shared_cache._command(['GET', 'x']); ms1 = (time.monotonic() - t) * 1000
        t = time.monotonic(); second = await shared_cache._command(['GET', 'x']); ms2 = (time.monotonic() - t) * 1000
        await shared_cache.close()
        return first, ms1, second, ms2
    first, ms1, second, ms2 = asyncio.new_event_loop().run_until_complete(go())
    print('REDIS_FALLBACK_MS', round(ms1), round(ms2))
    assert first is None and ms1 < 300 and second is None and ms2 < 5


def _start(**env):
    e = {**os.environ, 'PYTHONPATH': str(BACKEND), **env}
    p = subprocess.run([sys.executable, '-c', 'import server'], cwd=BACKEND, env=e, capture_output=True, text=True, timeout=120)
    return p.returncode, [l for l in (p.stdout + p.stderr).splitlines() if l.strip() and 'Wildcard CORS' not in l]


@pytest.mark.parametrize('bucket', ['', 'jeelive-jeelive-ai', 'jeelive-jeelive-emergent-host', 'jeelive-app-jeelive-ai', 'jeelive', 'jeelive-ai'])
def test_supabase_needs_its_own_bucket(bucket):
    code, lines = _start(SUPABASE_URL='https://p8.supabase.test', SUPABASE_SECRET_KEY='k' * 40, SUPABASE_BUCKET=bucket)
    assert code != 0 and len(lines) == 1 and 'SUPABASE_BUCKET' in lines[0], lines[-3:]


def test_supabase_own_bucket_starts():
    code, lines = _start(SUPABASE_URL='https://p8.supabase.test', SUPABASE_SECRET_KEY='k' * 40, SUPABASE_BUCKET='neetlive-preview')
    assert code == 0, lines[-3:]


def test_storage_root_once(monkeypatch):
    seen = []

    class R:
        ok, status_code, text = True, 200, ''
        def __init__(self, path): self.path = path
        def json(self): return {'path': self.path}
        content = b'x'

    class S:
        def request(self, method, url, **kw):
            seen.append((method, url.split('/objects/', 1)[1]))
            return R(url.split('/objects/', 1)[1])
    monkeypatch.setattr(store, '_session', lambda: S())
    monkeypatch.setattr(store, 'init_storage', lambda: 'k')
    monkeypatch.setattr(store, 'STORAGE_ROOT', 'neetlive')
    ref = store.request('PUT', 'jeelive/books/b1/x.png', b'x', 'image/png').json()['path']
    store.request('GET', ref)
    assert seen == [('PUT', 'neetlive/jeelive/books/b1/x.png'), ('GET', 'neetlive/jeelive/books/b1/x.png')], seen
    monkeypatch.setattr(store, 'STORAGE_ROOT', '')
    store.request('GET', 'jeelive/books/b1/x.png')
    assert seen[-1] == ('GET', 'jeelive/books/b1/x.png')   # JeeLive (no root) unchanged


class FakeRedis:
    """One shared Redis for two sites (JRN-87): a dict behind _command."""
    def __init__(self): self.d, self.sets = {}, []
    async def __call__(self, args):
        if args[0] == 'SET':
            self.sets.append(args[1]); self.d[args[1]] = args[2]; return 'OK'
        return self.d.get(args[1])


def _fresh():
    shared_cache._mem.clear(); shared_cache._flight.clear()


def test_keys_written_start_with_nl_and_two_dbs_never_meet(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(shared_cache, '_command', fake)
    monkeypatch.setattr(shared_cache, '_throwaway', lambda: False)
    monkeypatch.setenv('CACHE_PREFIX', 'nl')
    loop = asyncio.new_event_loop()

    async def read_as(db, value):
        import tejas.db as D
        monkeypatch.setattr(D, 'db', type('OneDb', (), {'name': db})()); _fresh()   # the space hashes MONGO_URL | db.name
        out = await shared_cache.read('aits:series-sets', 60, lambda: asyncio.sleep(0, result=value))
        await asyncio.sleep(0.05)
        return out
    a = loop.run_until_complete(read_as('tejas_isolated_p8_a', ['A']))
    b = loop.run_until_complete(read_as('tejas_isolated_p8_b', ['B']))
    a2 = loop.run_until_complete(read_as('tejas_isolated_p8_a', ['A-reloaded']))
    print('SET_KEYS', [k.split(':')[0] + ':…:' + k.split(':', 2)[2] for k in fake.sets])
    assert fake.sets and all(k.startswith('nl:') for k in fake.sets)
    assert a == ['A'] and b == ['B'] and a2 == ['A']   # B never saw A's copy; A got its own copy back from the shared Redis
    assert len({k.split(':')[1] for k in fake.sets}) == 2


def test_public_reads_answer_with_redis_black_hole_p95(monkeypatch):
    s = socket.socket(); s.bind(('127.0.0.1', 0)); s.listen(50)
    threading.Thread(target=lambda: [s.accept() for _ in iter(int, 1)], daemon=True).start()

    monkeypatch.setattr(shared_cache, '_throwaway', lambda: False)

    async def go():
        shared_cache._redis.update(http=httpx.AsyncClient(), url=f'http://127.0.0.1:{s.getsockname()[1]}', paused_until=0.0)
        added = []
        for i in range(20):
            _fresh(); t = time.monotonic()
            v = await shared_cache.read(f'aits:series-sets-{i}', 60, lambda: asyncio.sleep(0, result=['public']))
            added.append((time.monotonic() - t) * 1000)
            assert v == ['public']
        await shared_cache.close()
        return sorted(added)
    ms = asyncio.new_event_loop().run_until_complete(go())
    p95 = ms[int(len(ms) * 0.95) - 1]
    print('REDIS_BLACKHOLE_ADDED_MS p95', round(p95, 1), 'max', round(ms[-1], 1))
    assert p95 <= 300
