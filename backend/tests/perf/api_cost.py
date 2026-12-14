"""TEST-ONLY (speed plan, Phase 1): per-request server cost on ONE app process: an isolated test bridge
(tests/analysis_bridge196.py, disposable DB, no AI). Sequential: median/p95 ms of attempt resume, answer save, result, AITS
catalogue and auth/me. Concurrent: 20 clients saving answers for 10 s -> answer saves per second that one process sustains.
Planning evidence for one process on this container, not a certified capacity. Prints the active attempt id it creates.
Run: python tests/perf/api_cost.py --api http://127.0.0.1:8773 --bridge /tmp/uibridge196/bridge.json --origin <preview origin> --out x.json
"""
import argparse
import asyncio
import json
import statistics
import time
import uuid
import httpx


def pct(xs, p):
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(len(xs) * p))], 1)


def summary(xs):
    return {'n': len(xs), 'median_ms': round(statistics.median(xs), 1), 'p95_ms': pct(xs, 0.95)}


async def timed(c, method, url, **kw):
    t = time.perf_counter()
    r = await c.request(method, url, **kw)
    return (time.perf_counter() - t) * 1000, r


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--api', required=True)
    ap.add_argument('--bridge', required=True)
    ap.add_argument('--origin', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    b = json.load(open(a.bridge))
    hdr = {'Origin': a.origin.rstrip('/'), 'Referer': a.origin.rstrip('/') + '/'}
    out = {}
    async with httpx.AsyncClient(base_url=a.api, cookies=b['hero'], headers=hdr, timeout=30) as c:
        await c.post(f"/api/sets/{b['set']}/preflight", json={})
        r = await c.post(f"/api/sets/{b['set']}/start", json={'start_key': 'perf-' + uuid.uuid4().hex[:16], 'device_checked': True})
        assert r.status_code == 200, r.text[:300]
        att = r.json()
        att = att.get('data', att)
        aid = att['id']
        print('ATTEMPT', aid, flush=True)
        wait = (att.get('ready_until') or 0) - time.time()
        if 0 < wait < 90:
            await asyncio.sleep(wait + 1)
        view = (await c.get(f'/api/attempts/{aid}')).json()
        view = view.get('data', view)
        qs = view.get('questions') or att.get('questions') or []
        assert qs, 'no questions in the attempt view'
        value = {q['id']: ('7' if q.get('type') == 'integer' else 'A') for q in qs}
        rev = {q['id']: 0 for q in qs}

        async def save(qid):
            rev[qid] += 1
            ms, r = await timed(c, 'PUT', f'/api/attempts/{aid}/answers/{qid}',
                                json={'value': value[qid], 'marked': False, 'revision': rev[qid], 'request_id': str(uuid.uuid4())})
            assert r.status_code == 200, (r.status_code, r.text[:200])
            return ms

        reads = {'attempt_resume': f'/api/attempts/{aid}', 'result': f"/api/attempts/{b['hero_attempt']}/results",
                 'aits_catalogue': '/api/series/all-india-jee', 'auth_me': '/api/auth/me'}
        for name, url in reads.items():
            xs = []
            for _ in range(30):
                ms, r = await timed(c, 'GET', url)
                assert r.status_code == 200, (name, r.status_code, r.text[:200])
                xs.append(ms)
            out[name] = {**summary(xs), 'bytes': len(r.content)}
        xs = [await save(q['id']) for q in qs for _ in range(3)]
        out['answer_save'] = summary(xs)

        done, lat, stop = [0], [], time.perf_counter() + 10
        ids = [q['id'] for q in qs]

        async def worker(i):
            while time.perf_counter() < stop:   # each client owns one question, as one student owns one paper
                lat.append(await save(ids[i]))
                done[0] += 1
        busy = [i for i in range(min(20, len(ids)))]
        t0 = time.perf_counter()
        await asyncio.gather(*[worker(i) for i in busy])
        took = time.perf_counter() - t0
        out['answer_save_20_clients'] = {'clients': len(busy), 'seconds': round(took, 1), 'saves': done[0],
                                         'saves_per_second': round(done[0] / took, 1), **summary(lat)}
    out['note'] = 'One app process + local MongoDB on the preview container; planning evidence only.'
    json.dump(out, open(a.out, 'w'), indent=1)
    print(json.dumps(out), flush=True)


asyncio.run(main())
