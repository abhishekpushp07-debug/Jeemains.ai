"""NeetLive Phase 101 load tool (TEST-ONLY): one command, a realistic NEET live-day shape, a multi-process generator, real workers.
Everything runs on a disposable `tejas_isolated_*` database with its own uvicorn workers; preview data is never read or written.

Shape (`--shape full`, the paper compressed into `--window` seconds; the factor is in the report):
- arrivals: 60 % in the first 2 % of the window (the start-minute surge), the rest by 10 %; preflight, start (+ pack), paper open
- answers: ~90 % of 180 questions at spread times, ~10 % changed later (revision 2); batched saves every 10 s (X-NL-Batch), 5 % of batches
  re-sent (a network retry, same batch_id)
- polls: /api/live/status and the attempt status every 15 s
- submits: 70 % in the last 8 % of the window (the storm), 25 % earlier, 5 % at the deadline (the device auto-submit)
- after submit: the result polled until ready, then the board read 3 times
- devices: 25 % slow 4G (150–400 ms RTT before each call), 10 % reload mid-paper (paper open again), 10 % offline blips (30–45 s without
  saving, then everything at once)
- side traffic: a crawler on public pages (schedule, live status, guides, sitemap, PYQ index), a signed Witcircle stand-in puller (its copy checked against a fresh full pull at the end)
`--shape storm`: everyone starts, saves fast, and submits inside the last 20 s. `--shape board`: N graded students read boards at
`--board-rate` reads a minute. `--shape session`: session checks (/api/auth/me) as fast as the generators go.
Chaos (`--chaos worker_kill,cache_down,slow_db`): SIGKILL worker 2 at 40 % (back 10 s later, the generator fails over like a load
balancer); the Redis stand-in killed at 50 % (needs `--infra standin`, implied); +25 ms on every MongoDB reply from 60 % to 80 %.
Checks (every run): answers lost (device vs server) and score differences (offline grading of the device's own answers vs the server) must
both be 0; the Live day per-minute counts against the tool's own; the puller copy has 0 mismatches.
Run (holds the suite lock):
  cd /app/backend && bash /root/p2/solo.sh python -u ../scripts/neetlive/load101.py --students 1000 --name r1_1000
Reports: memory/neetlive/LOAD_P101/<name>.json and <name>.md"""
import argparse, asyncio, json, os, random, secrets, signal, subprocess, sys, time, uuid
from collections import Counter, defaultdict
from pathlib import Path

BACKEND = Path('/app/backend')
TESTS = BACKEND / 'tests'
OUTDIR = Path('/app/memory/neetlive/LOAD_P101')
BASE_PORT = 9100
BH = {'X-NL-Batch': '1'}
PIN = '8261'


def args():
    p = argparse.ArgumentParser()
    p.add_argument('--students', type=int, default=1000)
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--gens', type=int, default=0, help='generator processes (default: cores − workers − 4, 2..8)')
    p.add_argument('--window', type=int, default=360, help='the paper, compressed, in seconds')
    p.add_argument('--shape', default='full', choices=['full', 'storm', 'board', 'session', 'poll'])
    p.add_argument('--chaos', default='', help='worker_kill,cache_down,slow_db')
    p.add_argument('--infra', default='none', choices=['none', 'standin'])
    p.add_argument('--board-rate', type=int, default=10000)
    p.add_argument('--board-secs', type=int, default=90)
    p.add_argument('--session-secs', type=int, default=20)
    p.add_argument('--crawler-rps', type=float, default=20.0)
    p.add_argument('--name', default='')
    p.add_argument('--seed', type=int, default=101)
    p.add_argument('--worker', type=int, default=0)
    p.add_argument('--proxy', default='')
    return p.parse_args()


# ---------------------------------------------------------------- worker / proxy processes
def run_worker(port):
    sys.path.insert(0, str(TESTS)); sys.path.insert(0, str(BACKEND))
    import iso_harness_book170 as H
    import uvicorn
    from tejas import shared_cache as SC, queue_adapter as QA, grade_sweeper as GS
    H.use_neet()
    SC._throwaway = lambda: False   # TEST-only: the cache runs on this throw-away DB when a stand-in is configured
    if os.environ.get('L101_SAMPLE'):   # TEST-only: sample the event-loop thread's stack every 5 ms (py-spy has no ptrace here)
        import threading, collections, atexit
        main_id, prof = threading.get_ident(), collections.Counter()

        def sampler():
            while True:
                f = sys._current_frames().get(main_id)
                st = []
                while f is not None and len(st) < 40:
                    st.append(f'{f.f_code.co_name} {os.path.basename(f.f_code.co_filename)}:{f.f_lineno}'); f = f.f_back
                prof[';'.join(reversed(st))] += 1
                time.sleep(0.005)
        threading.Thread(target=sampler, daemon=True).start()

        def dump(*_):
            Path(f"/tmp/load101_prof_{port}.json").write_text(json.dumps(prof.most_common(4000))); os._exit(0)
        signal.signal(signal.SIGTERM, dump); atexit.register(dump)

    async def main():
        await SC.start(); await QA.start()
        asyncio.create_task(GS.sweep_loop())
        await uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=port, log_level='warning', lifespan='off', access_log=False,
                                            timeout_keep_alive=120, backlog=4096)).serve()
    asyncio.run(main())


def run_proxy(spec):
    """A TCP proxy to mongod; while the flag file exists every reply is held 25 ms (slow DB chaos)."""
    lport, uport, flag = spec.split(':')

    async def pipe(r, w, slow):
        try:
            while True:
                b = await r.read(65536)
                if not b:
                    break
                if slow and os.path.exists(flag):
                    await asyncio.sleep(0.025)
                w.write(b); await w.drain()
        except Exception:  # noqa: BLE001
            pass
        finally:
            w.close()

    async def handle(cr, cw):
        ur, uw = await asyncio.open_connection('127.0.0.1', int(uport))
        await asyncio.gather(pipe(cr, uw, False), pipe(ur, cw, True))

    async def main():
        srv = await asyncio.start_server(handle, '127.0.0.1', int(lport), backlog=4096)
        async with srv:
            await srv.serve_forever()
    asyncio.run(main())


# ---------------------------------------------------------------- generator process
def pct(v, p):
    if not v:
        return None
    v = sorted(v)
    return round(v[min(len(v) - 1, int(len(v) * p))], 1)


def gen_main(gi, cfg, ready, go):
    asyncio.run(Gen(gi, cfg).run(ready, go))


class Gen:
    def __init__(self, gi, cfg):
        self.gi, self.cfg = gi, cfg
        self.rng = random.Random(cfg['seed'] * 1000 + gi)
        self.lat, self.codes, self.events = defaultdict(list), Counter(), Counter()
        self.devices = []

    def url(self, w, p):
        return f"http://127.0.0.1:{self.cfg['ports'][w % len(self.cfg['ports'])]}{p}"

    async def call(self, dev, op, method, path, retry=False, **kw):
        """One request as the phone makes it: RTT for slow devices, fail-over on a dead worker, Retry-After on calm 503 / 429 for writes."""
        if dev and dev.get('slow'):
            await asyncio.sleep(self.rng.uniform(0.15, 0.4))
        w0 = dev['w'] if dev else self.rng.randrange(99)
        for attempt in range(8):
            w = w0 + attempt
            t0 = time.perf_counter()
            try:
                r = await self.http.request(method, self.url(w, path), **kw)
            except Exception:  # noqa: BLE001  (connection refused / reset: the load balancer sends it elsewhere)
                self.events['failover'] += 1
                await asyncio.sleep(0.2)
                continue
            ms = (time.perf_counter() - t0) * 1000
            self.lat[op].append(ms)
            if dev:
                dev['w'] = w
            self.codes[f'{op} {r.status_code}'] += 1
            if r.status_code in (429, 503) and retry and attempt < 7:
                self.events[f'calm {r.status_code} {op} retried'] += 1
                await asyncio.sleep(min(5.0, float(r.headers.get('retry-after') or 1)))
                continue
            if r.status_code in (429, 503):
                self.events[f'calm {r.status_code} {op}'] += 1
            elif r.status_code >= 400:
                self.events[f'error {r.status_code} {op}'] += 1
            return r
        self.events[f'gave up {op}'] += 1
        return None

    @staticmethod
    def data(r):
        try:
            j = r.json()
        except Exception:  # noqa: BLE001
            return {}
        return j.get('data', j) if isinstance(j, dict) else j

    async def signup(self, i):
        dev = {'i': i, 'w': i, 'slow': False}
        phone = f"9{self.cfg['run_tag']}{i:06d}"[:10]
        if self.cfg['shape'] in ('board', 'session', 'poll'):   # signed up in the set-up: sign in again
            r = await self.call(dev, 'signin', 'POST', '/api/auth/phone', retry=True, json={'phone': phone, 'pin': PIN})
        else:
            r = await self.call(dev, 'signup', 'POST', '/api/auth/phone/signup', retry=True, json={'phone': phone, 'pin': PIN, 'confirm_pin': PIN})
        if r is None or r.status_code != 200:
            return None
        dev['jar'] = {'Cookie': '; '.join(f'{k}={v}' for k, v in r.cookies.items())}
        x = self.rng.random()
        dev.update(slow=x < 0.25, reload=0.25 <= x < 0.35, blip=0.35 <= x < 0.45, skill=self.rng.uniform(0.3, 0.9))
        return dev

    def plan(self, dev):
        S, shape, rng = self.cfg['window'], self.cfg['shape'], self.rng
        if shape == 'storm':
            dev['t_start'] = rng.uniform(0, 0.05 * S)
            dev['t_submit'] = S - rng.uniform(0, 20)
            span = (dev['t_start'] + 5, 0.3 * S)
        else:
            dev['t_start'] = rng.uniform(0, 0.02 * S) if rng.random() < 0.6 else rng.uniform(0.02 * S, 0.10 * S)
            x = rng.random()
            dev['t_submit'] = S * (rng.uniform(0.92, 0.995) if x < 0.70 else rng.uniform(0.6, 0.92) if x < 0.95 else 1.0)
            dev['auto'] = x >= 0.95
            span = (dev['t_start'] + 5, dev['t_submit'] - 3)
        qs = self.cfg['questions']
        acts = []
        for q in qs:
            if rng.random() < 0.9:
                good = rng.random() < dev['skill']
                v = q['answer'] if good else rng.choice([o for o in 'ABCD' if o != q['answer']])
                t = rng.uniform(*span)
                acts.append((t, q['id'], v, 1))
                if rng.random() < 0.1:
                    v2 = q['answer'] if rng.random() < dev['skill'] else rng.choice([o for o in 'ABCD' if o != q['answer']])
                    acts.append((rng.uniform(t, span[1]), q['id'], v2, 2))
        acts.sort()
        dev['acts'] = acts
        dev['final'] = {}
        for _, qid, v, rev in acts:
            if rev >= dev['final'].get(qid, (0, None))[0]:
                dev['final'][qid] = (rev, v)
        dev['final'] = {k: v for k, (_, v) in dev['final'].items()}
        if dev['blip']:
            b = rng.uniform(span[0], max(span[0] + 1, span[1] - 50))
            dev['blip_at'] = (b, b + rng.uniform(30, 45))

    async def at(self, t):
        d = self.t0 + t - time.time()
        if d > 0:
            await asyncio.sleep(d)

    async def device(self, dev):
        sid = self.cfg['sid']
        await self.at(dev['t_start'])
        await self.call(dev, 'preflight', 'POST', f'/api/sets/{sid}/preflight', retry=True, json={}, headers=dev['jar'])
        r = await self.call(dev, 'start', 'POST', f'/api/sets/{sid}/start', retry=True, headers={**dev['jar'], 'X-NL-Pack': '1'},
                            json={'start_key': 'l101-' + uuid.uuid4().hex[:12], 'device_checked': True})
        if r is None or r.status_code != 200:
            dev['failed'] = 'start'; return
        st = self.data(r); dev['aid'] = st['id']; self.events['started'] += 1
        pack = (st.get('pack') or {})
        if pack.get('url'):
            await self.call(dev, 'pack', 'GET', '/api' + pack['url'], retry=True, headers={**dev['jar'], 'X-NL-Pack': '1'})
        await self.call(dev, 'paper_open', 'GET', f"/api/attempts/{dev['aid']}", retry=True, headers=dev['jar'])
        poller = asyncio.create_task(self.polls(dev))
        pending, sent, i, acts = {}, [], 0, dev['acts']
        next_flush = time.time() + 10
        reload_at = self.t0 + self.rng.uniform(dev['t_start'] + 20, dev['t_submit'] - 10) if dev['reload'] else None
        while True:
            now = time.time()
            while i < len(acts) and self.t0 + acts[i][0] <= now:
                _, qid, v, rev = acts[i]; pending[qid] = (v, rev); i += 1
            off = dev.get('blip_at') and self.t0 + dev['blip_at'][0] <= now < self.t0 + dev['blip_at'][1]
            if reload_at and now >= reload_at:
                reload_at = None; self.events['reloads'] += 1
                await self.call(dev, 'paper_open', 'GET', f"/api/attempts/{dev['aid']}", retry=True, headers=dev['jar'])
            done = now >= self.t0 + dev['t_submit']
            if (now >= next_flush and not off and pending) or (done and pending):
                await self.flush(dev, pending, sent)
                next_flush = time.time() + 10
            if done:
                break
            await asyncio.sleep(min(1.0, max(0.05, self.t0 + dev['t_submit'] - time.time())))
        poller.cancel()
        r = await self.call(dev, 'submit', 'POST', f"/api/attempts/{dev['aid']}/submit", retry=True, json={'manual': not dev.get('auto')}, headers=dev['jar'])
        if r is None or r.status_code >= 400:
            dev['failed'] = f'submit {getattr(r, "status_code", None)}'; return
        self.events['submitted'] += 1; dev['submitted'] = True
        for _ in range(60):
            r = await self.call(dev, 'result', 'GET', f"/api/attempts/{dev['aid']}/results", headers=dev['jar'])
            if r is not None and r.status_code == 200:
                dev['seen_score'] = (self.data(r).get('summary') or {}).get('score'); break
            await asyncio.sleep(3)
        if self.cfg['shape'] == 'full':
            await self.at(self.cfg['window'] + 4 + self.rng.uniform(0, 30))   # the board opens when the window closes: everyone looks
            for k in range(3):
                await self.call(dev, 'board', 'GET', f"/api/attempts/{dev['aid']}/leaderboard", headers=dev['jar'])
                await asyncio.sleep(self.rng.uniform(10, 20))

    async def flush(self, dev, pending, sent):
        items = [{'question_id': q, 'value': v, 'marked': False, 'revision': rev, 'request_id': str(uuid.uuid4())} for q, (v, rev) in pending.items()]
        body = {'batch_id': str(uuid.uuid4()), 'answers': items}
        r = await self.call(dev, 'save', 'POST', f"/api/attempts/{dev['aid']}/answers/batch", retry=True, json=body, headers={**dev['jar'], **BH})
        if r is not None and r.status_code == 200:
            pending.clear(); self.events['save batches'] += 1
            if self.rng.random() < 0.05:   # the phone did not see the receipt and sends the same batch again
                self.events['batches re-sent'] += 1
                await self.call(dev, 'save', 'POST', f"/api/attempts/{dev['aid']}/answers/batch", retry=True, json=body, headers={**dev['jar'], **BH})

    async def polls(self, dev):
        try:
            await asyncio.sleep(self.rng.uniform(0, 15))
            while True:
                await self.call(dev, 'live_status', 'GET', '/api/live/status')
                await self.call(dev, 'status', 'GET', f"/api/attempts/{dev['aid']}/status", headers=dev['jar'])
                await asyncio.sleep(15)
        except asyncio.CancelledError:
            pass

    async def board_only(self, devs):
        rate = self.cfg['board_rate'] / 60 / self.cfg['gens']
        end = self.t0 + self.cfg['board_secs']
        tasks, k = [], 0
        while time.time() < end:
            dev = devs[k % len(devs)]; k += 1
            tasks.append(asyncio.create_task(self.call(dev, 'board', 'GET', f"/api/attempts/{dev['aid']}/leaderboard", headers=dev['jar'])))
            await asyncio.sleep(1 / rate)
        await asyncio.gather(*tasks)

    async def poll_only(self, devs):
        """Every student in an open paper polls as the player does, at the real 15 s cadence: live status + the attempt status."""
        end = self.t0 + self.cfg['session_secs']

        async def loop(dev):
            await asyncio.sleep(self.rng.uniform(0, 15))
            while time.time() < end:
                await self.call(dev, 'live_status', 'GET', '/api/live/status')
                await self.call(dev, 'status', 'GET', f"/api/attempts/{dev['aid']}/status", headers=dev['jar'])
                await asyncio.sleep(15)
        await asyncio.gather(*[loop(d) for d in devs])

    async def session_only(self, devs):
        end = self.t0 + self.cfg['session_secs']
        n = Counter()

        async def loop(dev):
            while time.time() < end:
                r = await self.call(dev, 'session', 'GET', '/api/auth/me', headers=dev['jar'])
                n['ok' if r is not None and r.status_code == 200 else 'bad'] += 1
        await asyncio.gather(*[loop(d) for d in devs for _ in range(2)])
        self.events['session ok'] += n['ok']

    async def run(self, ready, go):
        import httpx
        self.http = httpx.AsyncClient(timeout=30, limits=httpx.Limits(max_connections=400, max_keepalive_connections=400))
        mine = self.cfg['slices'][self.gi]
        sem = asyncio.Semaphore(40)

        async def su(i):
            async with sem:
                return await self.signup(i)
        devs = [d for d in await asyncio.gather(*[su(i) for i in mine]) if d]
        if self.cfg['shape'] in ('board', 'session', 'poll'):
            pre = self.cfg.get('graded') or {}
            for d in devs:   # board / session shapes reuse graded attempts made in the set-up
                d['aid'] = pre.get(str(d['i']))
        for d in devs:
            self.plan(d)
        ready.set()
        while not go.is_set():
            await asyncio.sleep(0.05)
        self.t0 = self.cfg['t0'] if self.cfg.get('t0') else float(Path(self.cfg['t0_file']).read_text())
        cpu0 = time.process_time()
        if self.cfg['shape'] in ('full', 'storm'):
            work = asyncio.gather(*[self.device(d) for d in devs])
        elif self.cfg['shape'] == 'board':
            work = asyncio.ensure_future(self.board_only([d for d in devs if d.get('aid')]))
        elif self.cfg['shape'] == 'poll':
            work = asyncio.ensure_future(self.poll_only([d for d in devs if d.get('aid')]))
        else:
            work = asyncio.ensure_future(self.session_only(devs))
        stop = Path(self.cfg['out'] + '.stop')
        while not work.done():   # the conductor asks to stop (pod memory guard): cancel, keep what was measured
            if stop.exists():
                work.cancel(); self.events['stopped by the memory guard'] += 1
                break
            await asyncio.sleep(0.5)
        try:
            await work
        except asyncio.CancelledError:
            pass
        wall = time.time() - self.t0
        await self.http.aclose()
        out = {'gi': self.gi, 'lat': {k: v for k, v in self.lat.items()}, 'codes': self.codes, 'events': self.events,
               'gen_cpu_share': round((time.process_time() - cpu0) / max(wall, 1e-9), 3), 'wall': wall,
               'devices': [{k: d.get(k) for k in ('i', 'aid', 'final', 'submitted', 'seen_score', 'failed', 'slow', 'reload', 'blip')} for d in devs]}
        Path(self.cfg['out'] + f'.gen{self.gi}.json').write_text(json.dumps(out))


# ---------------------------------------------------------------- the conductor
def cgroup():
    """The pod's real limits (the host shows 16 cores / 62 GB; the container gets its cgroup quota)."""
    def rd(p):
        try:
            return open(p).read().split()
        except OSError:
            return None
    cpu, mem = rd('/sys/fs/cgroup/cpu.max'), rd('/sys/fs/cgroup/memory.max')
    cores = round(int(cpu[0]) / int(cpu[1]), 2) if cpu and cpu[0] != 'max' else os.cpu_count()
    return {'cpu_quota_cores': cores, 'mem_limit_gb': round(int(mem[0]) / 2 ** 30, 2) if mem and mem[0] != 'max' else None}


def cpu_stat():
    try:
        return {k: int(v) for k, v in (l.split() for l in open('/sys/fs/cgroup/cpu.stat'))}
    except OSError:
        return {}


def mem_now():
    try:
        return int(open('/sys/fs/cgroup/memory.current').read()) / 2 ** 30
    except OSError:
        return 0.0


def proc_cpu(pid):
    try:
        f = open(f'/proc/{pid}/stat').read().rsplit(')', 1)[1].split()
        rss = next(int(x.split()[1]) for x in open(f'/proc/{pid}/status') if x.startswith('VmRSS')) / 1024
        return (int(f[11]) + int(f[12])) / os.sysconf('SC_CLK_TCK'), rss
    except (OSError, StopIteration):
        return None, None


async def conductor(a):
    import multiprocessing as mp
    import httpx
    sys.path.insert(0, str(TESTS)); sys.path.insert(0, str(BACKEND))
    from book_publishing_iso170 import H, mkstaff
    from live_day_iso98 import day_paper, qs, ist_day
    from witcircle_standin import StandIn
    from tejas import structure
    cg = cgroup()
    cores = cg['cpu_quota_cores']
    gens = a.gens or max(2, min(8, int(cores) - a.workers + 2))
    name = a.name or f'{a.shape}_{a.students}_{int(time.time())}'
    OUTDIR.mkdir(parents=True, exist_ok=True)
    out_base = f'/tmp/load101_{name}'
    chaos = [c for c in a.chaos.split(',') if c]
    infra = 'standin' if 'cache_down' in chaos else a.infra
    rep = {'name': name, 'shape': a.shape, 'students': a.students, 'workers': a.workers, 'generators': gens, 'window_s': a.window,
           'compression': round(180 * 60 / a.window, 1), 'chaos': chaos, 'infra': infra, 'pod': {'cores': cores, 'mem_gb': cg['mem_limit_gb'], 'host_cores': os.cpu_count(), 'host_mem_gb': round(os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 2 ** 30, 1)},
           'db': H.TEST_DB, 'timeline': []}
    procs, extra = [], []
    feed_key = 'TEST-load101-' + uuid.uuid4().hex
    env = {**os.environ, 'WITCIRCLE_FEED_KEY': feed_key}
    redis_pass = 'TESTSECRET' + secrets.token_hex(6)
    redis = None
    try:
        H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
        t = time.time()
        sid = await day_paper(ist_day(t), {'opens_at': t - 600, 'last_start_at': t + 6 * 3600, 'closes_at': t + 7 * 3600, 'archive_at': t + 8 * 3600}, 'L101')
        own, _ = await mkstaff('owner', 'own101')
        ojar = {'Cookie': '; '.join(f'{k}={v}' for k, v in own.cookies.items())}
        if infra == 'standin':
            rport = random.randint(20000, 40000)
            redis = subprocess.Popen(['redis-server', '--port', str(rport), '--requirepass', redis_pass, '--save', '', '--appendonly', 'no'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(0.6)
            env.update(REDIS_URL=f'redis://:{redis_pass}@127.0.0.1:{rport}/0', QUEUE_URL=f'redis://:{redis_pass}@127.0.0.1:{rport}/1')
        flag = f'/tmp/load101_slow_{name}'
        if os.path.exists(flag):
            os.remove(flag)
        if 'slow_db' in chaos:
            pport = random.randint(41000, 49000)
            extra.append(subprocess.Popen([sys.executable, '-u', __file__, '--proxy', f'{pport}:27017:{flag}'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
            time.sleep(0.5)
            env['MONGO_URL'] = f'mongodb://127.0.0.1:{pport}'
        ports = [BASE_PORT + i for i in range(a.workers)]

        def start_worker(i):
            return subprocess.Popen([sys.executable, '-u', __file__, '--worker', str(ports[i])], env=env, cwd=str(BACKEND),
                                    stdout=subprocess.DEVNULL, stderr=open(f'/tmp/load101_w{ports[i]}.log', 'w'))
        procs = [start_worker(i) for i in range(a.workers)]
        for p in ports:
            for _ in range(200):
                try:
                    if httpx.get(f'http://127.0.0.1:{p}/api/health', timeout=2).status_code == 200:
                        break
                except Exception:  # noqa: BLE001
                    time.sleep(0.25)
        async with httpx.AsyncClient(timeout=30) as c:
            await c.put(f'http://127.0.0.1:{ports[0]}/api/admin/witcircle-feed', json={'on': True}, headers=ojar)
        graded = {}
        if a.shape in ('board', 'session', 'poll'):
            graded = await pre_grade(H, a, ports, sid, qs('L101'))
        slices = [list(range(g, a.students, gens)) for g in range(gens)]
        cfg = {'ports': ports, 'sid': sid, 'window': a.window, 'shape': a.shape, 'questions': qs('L101'), 'slices': slices, 'seed': a.seed,
               'gens': gens, 'board_rate': a.board_rate, 'board_secs': a.board_secs, 'session_secs': a.session_secs, 'out': out_base,
               'run_tag': f'{random.randint(100, 999)}', 't0_file': out_base + '.t0', 'graded': graded}
        if a.shape in ('board', 'session', 'poll'):
            cfg['run_tag'] = graded.pop('_tag')
            rep['board_states_before_t0'] = graded.pop('_states', None)
        ctx = mp.get_context('spawn')
        readies, go = [ctx.Event() for _ in range(gens)], ctx.Event()
        gp = [ctx.Process(target=gen_main, args=(g, cfg, readies[g], go)) for g in range(gens)]
        for p in gp:
            p.start()
        t_signup = time.time()
        while not all(e.is_set() for e in readies):
            await asyncio.sleep(0.2)
            if any(not p.is_alive() and not readies[i].is_set() for i, p in enumerate(gp)):
                raise RuntimeError('a generator died during sign-up')
        rep['signup_s'] = round(time.time() - t_signup, 1)
        top0 = await db_top(H)
        cpu0 = {p.pid: proc_cpu(p.pid)[0] for p in procs}
        cg0 = cpu_stat()
        mpid = int((subprocess.run(['pgrep', '-x', 'mongod'], capture_output=True, text=True).stdout.split() or ['0'])[0])
        m0 = proc_cpu(mpid)[0] if mpid else None
        t0 = time.time() + 1.0
        Path(cfg['t0_file']).write_text(str(t0)); go.set()
        rep['t0'] = t0
        side = [asyncio.create_task(crawler(a, ports, t0, rep)), asyncio.create_task(puller(StandIn, ports, feed_key, t0, rep))] if a.shape in ('full', 'storm') else []

        async def closer():
            await asyncio.sleep(max(0, t0 + a.window + 2 - time.time()))
            await close_paper(H, sid); rep['timeline'].append([round(time.time() - t0, 1), 'window closed: boards open'])
        if a.shape in ('full', 'storm'):
            asyncio.create_task(closer())
        rss_peak = defaultdict(float)
        killed = None
        dur = a.window if a.shape in ('full', 'storm') else (a.board_secs if a.shape == 'board' else a.session_secs)
        mem_peak, guard = 0.0, 0.88 * (cg['mem_limit_gb'] or 1e9)
        while any(p.is_alive() for p in gp):
            el = time.time() - t0
            m = mem_now(); mem_peak = max(mem_peak, m)
            if m > guard:   # the pod would be restarted at its limit (seen once at 5,000): stop the load, keep the evidence
                Path(out_base + '.stop').write_text('1')
                for p in gp:
                    p.join(30)
                rep['timeline'].append([round(el, 1), f'STOPPED: pod memory {m:.2f} GB > {guard:.2f} GB (88 % of the limit)']); rep['memory_ceiling_hit'] = True
                break
            if 'worker_kill' in chaos and killed is None and el >= 0.4 * dur:
                procs[2 % a.workers].send_signal(signal.SIGKILL); killed = time.time(); rep['timeline'].append([round(el, 1), 'worker 2 SIGKILL'])
            if killed and killed > 0 and time.time() - killed >= 10:
                procs[2 % a.workers] = start_worker(2 % a.workers); killed = -1; rep['timeline'].append([round(time.time() - t0, 1), 'worker 2 back'])
            if 'cache_down' in chaos and redis and el >= 0.5 * dur:
                redis.terminate(); redis.wait(5); redis = None; rep['timeline'].append([round(el, 1), 'Redis stand-in killed'])
            if 'slow_db' in chaos:
                if 0.6 * dur <= el < 0.8 * dur and not os.path.exists(flag):
                    Path(flag).write_text('1'); rep['timeline'].append([round(el, 1), 'slow DB on (+25 ms a reply)'])
                elif el >= 0.8 * dur and os.path.exists(flag):
                    os.remove(flag); rep['timeline'].append([round(el, 1), 'slow DB off'])
            for p in procs:
                _, rss = proc_cpu(p.pid)
                if rss:
                    rss_peak[p.pid] = max(rss_peak[p.pid], rss)
            await asyncio.sleep(1.0)
        wall = time.time() - t0
        rep['pod_mem_peak_gb'] = round(mem_peak, 2)
        cg1 = cpu_stat()
        if cg0 and cg1:   # the whole pod (generators + workers + mongod + the preview services) against its CPU quota
            used = (cg1['usage_usec'] - cg0['usage_usec']) / 1e6
            rep['pod_cpu'] = {'used_core_s': round(used, 1), 'avg_cores_busy': round(used / max(wall, 1), 2), 'quota_cores': cores,
                              'throttled_periods_pct': round(100 * (cg1['nr_throttled'] - cg0['nr_throttled']) / max(1, cg1['nr_periods'] - cg0['nr_periods']), 1),
                              'throttled_s': round((cg1['throttled_usec'] - cg0['throttled_usec']) / 1e6, 1),
                              'mongod_core_s': round(proc_cpu(mpid)[0] - m0, 1) if m0 is not None else None,
                              'generators_core_s': None}
        cpu = {p.pid: proc_cpu(p.pid)[0] for p in procs}
        cpu_s = sum((cpu[p] or 0) - (cpu0.get(p) or 0) for p in cpu if cpu0.get(p) is not None)
        if rep.get('pod_cpu'):
            rep['pod_cpu']['workers_core_s'] = round(cpu_s, 1)
        for s in side:
            s.cancel()
        await asyncio.gather(*side, return_exceptions=True)
        rep['wall_s'] = round(wall, 1)
        gres = [json.loads(Path(out_base + f'.gen{g}.json').read_text()) for g in range(gens) if Path(out_base + f'.gen{g}.json').exists()]
        if rep.get('pod_cpu'):
            rep['pod_cpu']['generators_core_s'] = round(sum(g['gen_cpu_share'] * g['wall'] for g in gres), 1)
        await settle(H, gres)
        top1 = await db_top(H)
        await finish(H, a, rep, gres, top0, top1, cpu_s, rss_peak, ports, ojar, qs('L101'), StandIn, feed_key)
    finally:
        for p in procs + extra:
            p.terminate()
        for p in procs + extra:
            try:
                p.wait(10)
            except Exception:  # noqa: BLE001
                p.kill()
        if redis:
            redis.terminate()
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        rep['db_dropped'] = True
    (OUTDIR / f'{name}.json').write_text(json.dumps(rep, indent=1, default=str))
    (OUTDIR / f'{name}.md').write_text(markdown(rep))
    print(markdown(rep))
    return rep


async def pre_grade(H, a, ports, sid, questions):
    """Board / session shapes: the students sign up the same way, then start, answer and submit in the set-up (not measured)."""
    import httpx
    tag = f'{random.randint(100, 999)}'
    out, sem = {'_tag': tag}, asyncio.Semaphore(60)
    async with httpx.AsyncClient(timeout=60, limits=httpx.Limits(max_connections=200)) as c:
        async def one(i):
            async with sem:
                base = f'http://127.0.0.1:{ports[i % len(ports)]}'
                r = await c.post(base + '/api/auth/phone/signup', json={'phone': f'9{tag}{i:06d}'[:10], 'pin': PIN, 'confirm_pin': PIN})
                jar = {'Cookie': '; '.join(f'{k}={v}' for k, v in r.cookies.items())}
                if a.shape == 'session':
                    return
                if a.shape == 'poll':   # an open paper: started, nothing submitted
                    await c.post(f'{base}/api/sets/{sid}/preflight', json={}, headers=jar)
                    r = await c.post(f'{base}/api/sets/{sid}/start', json={'start_key': 'pp-' + uuid.uuid4().hex[:10], 'device_checked': True}, headers=jar)
                    j = r.json(); out[str(i)] = j.get('data', j)['id']
                    return
                await c.post(f'{base}/api/sets/{sid}/preflight', json={}, headers=jar)
                r = await c.post(f'{base}/api/sets/{sid}/start', json={'start_key': 'pg-' + uuid.uuid4().hex[:10], 'device_checked': True}, headers=jar)
                j = r.json(); aid = j.get('data', j)['id']
                items = [{'question_id': q['id'], 'value': random.choice('ABCD'), 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())} for q in questions[:150]]
                await c.post(f'{base}/api/attempts/{aid}/answers/batch', json={'batch_id': str(uuid.uuid4()), 'answers': items}, headers={**jar, **BH})
                await c.post(f'{base}/api/attempts/{aid}/submit', json={'manual': True}, headers=jar)
                out[str(i)] = aid
        await asyncio.gather(*[one(i) for i in range(a.students)])
    for _ in range(0 if a.shape in ('session', 'poll') else 240):
        if await H.TDB.tejas_attempts.count_documents({'set_id': sid, 'grading_status': 'ready'}) >= a.students:
            break
        await asyncio.sleep(0.5)
    if a.shape == 'board':   # the window closes, then one unmeasured look per student so the class is built and counted
        await close_paper(H, sid)
        states = Counter()
        async with httpx.AsyncClient(timeout=60, limits=httpx.Limits(max_connections=100)) as c:
            for rnd in range(30):
                states = Counter()
                for i in list(range(a.students))[:: max(1, a.students // 50)] if rnd else range(a.students):
                    r = await c.post(f'http://127.0.0.1:{ports[i % len(ports)]}/api/auth/phone', json={'phone': f'9{tag}{i:06d}'[:10], 'pin': PIN}) if rnd == 0 else None
                    jar = out.setdefault('_jar', {}).setdefault(i, {'Cookie': '; '.join(f'{k}={v}' for k, v in r.cookies.items())} if r is not None else {})
                    b = await c.get(f'http://127.0.0.1:{ports[i % len(ports)]}/api/attempts/{out[str(i)]}/leaderboard', headers=jar)
                    states[(b.json().get('data') or b.json()).get('state') if b.status_code == 200 else b.status_code] += 1
                if set(states) == {'ready'}:
                    break
                await asyncio.sleep(2)
        out.pop('_jar', None)
        out['_states'] = dict(states)
    # the board phone signs in again in the run: same phone numbers → the generator logs in instead of signing up
    return out


async def close_paper(H, sid):
    """The live window ends (as at closes_at): boards and the class open. Only this disposable DB's paper and attempts."""
    t = time.time() - 1
    await H.TDB.tejas_sets.update_one({'id': sid}, {'$set': {'series_window.closes_at': t, 'series_window.last_start_at': t, 'end_at': t}})
    await H.TDB.tejas_attempts.update_many({'set_id': sid}, {'$set': {'competition_end': t}})


async def db_top(H):
    t = (await H.tdbmod.client.admin.command('top'))['totals']
    out = Counter()
    for ns, v in t.items():
        if ns.startswith(H.TEST_DB + '.'):
            for k in ('queries', 'getmore', 'insert', 'update', 'remove', 'commands'):
                out[k] += v[k]['count']
                out['@' + ns.split('.', 1)[1]] += v[k]['count']
            out['read_ms'] += v['readLock']['time'] / 1000; out['write_ms'] += v['writeLock']['time'] / 1000
    return out


async def settle(H, gres):
    aids = [d['aid'] for g in gres for d in g['devices'] if d.get('submitted')]
    for _ in range(240):
        if await H.TDB.tejas_attempts.count_documents({'id': {'$in': aids}, 'grading_status': 'ready'}) >= len(aids):
            return
        await asyncio.sleep(0.5)


def offline_score(final, key):
    s = 0
    for qid, v in final.items():
        s += 4 if v == key[qid] else -1
    return s


async def finish(H, a, rep, gres, top0, top1, cpu_s, rss_peak, ports, ojar, questions, StandIn, feed_key):
    import httpx
    lat, codes, events = defaultdict(list), Counter(), Counter()
    for g in gres:
        for k, v in g['lat'].items():
            lat[k] += v
        codes.update(g['codes']); events.update(g['events'])
    rep['paths'] = {k: {'n': len(v), 'p50': pct(v, .5), 'p95': pct(v, .95), 'p99': pct(v, .99), 'max': round(max(v), 1)} for k, v in sorted(lat.items())}
    rep['codes'] = dict(sorted(codes.items())); rep['events'] = dict(sorted(events.items()))
    rep['generator_cpu_share'] = [g['gen_cpu_share'] for g in gres]
    devs = [d for g in gres for d in g['devices']]
    rep['devices'] = {'total': len(devs), 'slow_4g': sum(1 for d in devs if d.get('slow')), 'reload': sum(1 for d in devs if d.get('reload')),
                      'offline_blip': sum(1 for d in devs if d.get('blip')), 'failed': Counter(d['failed'] for d in devs if d.get('failed'))}
    key = {q['id']: q['answer'] for q in questions}
    lost = diffs = seen_diffs = checked = 0
    if a.shape in ('full', 'storm'):
        ids = [d['aid'] for d in devs if d.get('aid')]
        server = {x['id']: x async for x in H.TDB.tejas_attempts.find({'id': {'$in': ids}}, {'_id': 0, 'id': 1, 'answers': 1, 'summary': 1, 'grading_status': 1})}
        for d in devs:
            if not d.get('aid'):
                continue
            s = server.get(d['aid']) or {}
            got = {q: (v or {}).get('value') for q, v in (s.get('answers') or {}).items() if (v or {}).get('value') not in (None, '')}
            want = d['final'] if d.get('submitted') else {}
            lost += sum(1 for q, v in want.items() if got.get(q) != v)
            if d.get('submitted'):
                checked += 1
                sc = (s.get('summary') or {}).get('score')
                diffs += sc is None or float(sc) != offline_score(want, key)
                seen_diffs += d.get('seen_score') is not None and float(d['seen_score']) != offline_score(want, key)
        rep['answers'] = {'answers_sent': sum(len(d['final']) for d in devs if d.get('submitted')), 'answers_lost': lost,
                          'attempts_scored': checked, 'score_differences': diffs, 'score_differences_seen_on_phone': seen_diffs}
    ops = {k: top1[k] - top0[k] for k in top1}
    n = max(1, a.students)
    rep['db_ops'] = {**{k: round(v) for k, v in ops.items() if not k.startswith('@')}, 'per_student': round(sum(ops[k] for k in ('queries', 'getmore', 'insert', 'update', 'remove', 'commands')) / n, 1)}
    rep['db_ops_per_student_by_collection'] = {k[1:]: round(v / n, 2) for k, v in sorted(ops.items(), key=lambda kv: -kv[1]) if k.startswith('@') and v}
    rep['cpu'] = {'worker_cpu_s': round(cpu_s, 1), 'ms_per_student': round(cpu_s * 1000 / n, 1), 'worker_util': round(cpu_s / max(rep['wall_s'], 1) / a.workers, 3),
                  'rss_peak_mb': [round(v) for v in rss_peak.values()]}
    from tejas import live_counters as LC
    await asyncio.sleep(11)   # every worker flushes its minute counters at most every 10 s
    if True:
        d = {'numbers': await LC.read(minutes=int((time.time() - rep['t0']) // 60) + 3)}   # what Live day reads, over the whole run
        first = int(rep['t0'] // 60) * 60
        if True:
            rows = [m for m in d['numbers']['minutes'] if m['minute'] >= first]
            dash = {k: sum(m[k] for m in rows) for k in ('starts', 'saves', 'submits')}
            tool = {'starts': codes.get('start 200', 0), 'saves': sum(v for k, v in codes.items() if k.startswith('save ') and k.endswith('200')),
                    'submits': sum(v for k, v in codes.items() if k.startswith('submit 2'))}
            rep['live_day_vs_tool'] = {'dashboard': dash, 'tool': tool, 'off_pct': {k: round(abs(dash[k] - tool[k]) * 100 / tool[k], 1) if tool[k] else None for k in tool},
                                       'minutes_covered': len(rows)}
    if a.shape in ('full', 'storm') and rep.get('puller'):
        try:
            async with httpx.AsyncClient(base_url=f'http://127.0.0.1:{ports[0]}', timeout=30) as c:
                fresh = StandIn(c, feed_key); await fresh.pull_all()
                inc = rep['puller'].pop('_copy', {})
                mism = 0
                for f, items in fresh.copy.items():
                    mine = inc.get(f, {})
                    mism += sum(1 for k, v in items.items() if json.dumps(mine.get(k), sort_keys=True) != json.dumps(v, sort_keys=True))
                    mism += sum(1 for k in mine if k not in items)
                rep['puller'].update(mismatches=mism, items=sum(len(v) for v in fresh.copy.values()))
        except Exception as e:  # noqa: BLE001
            rep['puller']['final_error'] = repr(e)[:160]
    if a.shape == 'session':
        rep['session_checks_per_s'] = round(codes.get('session 200', 0) / a.session_secs, 1)
    if a.shape == 'poll':
        polls = len(lat.get('status', [])) + len(lat.get('live_status', []))
        rep['poll'] = {'requests': polls, 'per_s': round(polls / max(rep['wall_s'], 1), 1), 'worker_cpu_ms_per_request': round(cpu_s * 1000 / max(polls, 1), 2),
                       'db_ops_per_request': round(sum(v for k, v in ops.items() if not k.startswith('@') and not k.endswith('_ms')) / max(polls, 1), 2),
                       'db_ops_by_collection_per_request': {k[1:]: round(v / max(polls, 1), 3) for k, v in ops.items() if k.startswith('@') and v}}
    if a.shape == 'board':
        rep['board_reads_per_min'] = round(len(lat.get('board', [])) * 60 / max(rep['wall_s'], 1))
    rep['verdict'] = {
        'answers_lost_0': (rep.get('answers') or {}).get('answers_lost', 0) == 0,
        'score_differences_0': (rep.get('answers') or {}).get('score_differences', 0) == 0,
        'student_visible_errors': sum(v for k, v in events.items() if k.startswith(('error', 'gave up'))),
        'calm_states': sum(v for k, v in events.items() if k.startswith('calm')),
    }


async def crawler(a, ports, t0, rep):
    """Crawler-style traffic on public pages (no cookie): the series schedule, live status, guides + their sitemap, the PYQ index."""
    import httpx
    paths = ['/api/series/all-india-jee', '/api/live/status', '/api/guides', '/api/guides/sitemap.xml', '/api/public/pyq', f'/api/series/all-india-jee?utm={random.randint(1, 9)}']
    st = Counter(); lat = []
    async with httpx.AsyncClient(timeout=20, headers={'User-Agent': 'TEST-crawler/1.0'}) as c:
        try:
            while True:
                p = random.choice(paths)
                t = time.perf_counter()
                try:
                    r = await c.get(f'http://127.0.0.1:{random.choice(ports)}{p}')
                    st[r.status_code] += 1; lat.append((time.perf_counter() - t) * 1000)
                except Exception:  # noqa: BLE001
                    st['conn'] += 1
                await asyncio.sleep(1 / a.crawler_rps)
        except asyncio.CancelledError:
            rep['crawler'] = {'requests': sum(st.values()), 'codes': dict(st), 'p50': pct(lat, .5), 'p95': pct(lat, .95)}


async def puller(StandIn, ports, key, t0, rep):
    """The Witcircle stand-in pulls every feed every 5 s during the run; its incremental copy is checked at the end."""
    import httpx
    errs, rounds = Counter(), 0
    async with httpx.AsyncClient(base_url=f'http://127.0.0.1:{ports[1 % len(ports)]}', timeout=30) as c:
        si = StandIn(c, key)
        try:
            while True:
                try:
                    await si.pull_all(); rounds += 1
                except Exception as e:  # noqa: BLE001
                    errs[repr(e)[:80]] += 1
                await asyncio.sleep(5)
        except asyncio.CancelledError:
            try:
                await si.pull_all(); rounds += 1
            except Exception as e:  # noqa: BLE001
                errs[repr(e)[:80]] += 1
            rep['puller'] = {'rounds': rounds, 'calls': si.calls, 'errors': dict(errs), '_copy': si.copy}


def markdown(r):
    L = [f"# Load run `{r['name']}` ({r['shape']})", '',
         f"Disposable DB `{r['db']}` (dropped: {r.get('db_dropped')}). Pod shared with the preview services "
         f"(pod cgroup: {r['pod']['cores']} CPU, {r['pod']['mem_gb']} GB; host {r['pod'].get('host_cores')} cores) · pod memory peak {r.get('pod_mem_peak_gb')} GB · "
         f"{r['workers']} uvicorn workers, {r['generators']} generator processes, window {r['window_s']} s (a 180-minute paper compressed ×{r['compression']}). "
         f"Infra: {r['infra']}. Chaos: {', '.join(r['chaos']) or 'none'}. Students: {r['students']} (sign-up {r.get('signup_s')} s before t0). Run: {r.get('wall_s')} s.", '']
    v = r.get('verdict') or {}
    if r.get('answers'):
        an = r['answers']
        L += [f"**Answers lost: {an['answers_lost']}** of {an['answers_sent']} · **score differences: {an['score_differences']}** of {an['attempts_scored']} attempts "
              f"(on the phone's result: {an['score_differences_seen_on_phone']}) · student-visible errors {v.get('student_visible_errors')} · calm states {v.get('calm_states')}", '']
    L += ['| path | n | p50 ms | p95 ms | p99 ms | max ms |', '|---|---|---|---|---|---|']
    L += [f"| {k} | {p['n']} | {p['p50']} | {p['p95']} | {p['p99']} | {p['max']} |" for k, p in r.get('paths', {}).items()]
    L += ['', f"DB ops (mongod `top`, this DB only): {r.get('db_ops')}", f"DB ops per student by collection: {r.get('db_ops_per_student_by_collection')}", f"Worker CPU: {r.get('cpu')}", f"Pod CPU (cgroup): {r.get('pod_cpu')}", f"Generator CPU share (1.0 = one core busy): {r.get('generator_cpu_share')}",
          f"Events: {r.get('events')}", f"Codes: {r.get('codes')}", f"Devices: {r.get('devices')}", f"Timeline: {r.get('timeline')}",
          f"Live day vs tool: {r.get('live_day_vs_tool')}", f"Puller: {r.get('puller')}", f"Crawler: {r.get('crawler')}"]
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    A = args()
    if A.worker:
        run_worker(A.worker); sys.exit(0)
    if A.proxy:
        run_proxy(A.proxy); sys.exit(0)
    os.environ['TEJAS_SUITE_SITE'] = 'neet'
    os.environ.setdefault('ISO_TEST_DB_NAME', 'tejas_isolated_book170_l101' + secrets.token_hex(3))
    asyncio.run(conductor(A))
