"""TEST-ONLY Phase 100 L: object-storage picture throughput, measured on this app's own Emergent object storage (NeetLive root only).
Two TEST objects, 3 KB (the average question picture) and 256 KB (a large one), are written to <STORAGE_ROOT>/test/p100/throughput-<size>.bin
(the same paths each run: overwritten, never a student's file), then read straight from storage (the in-memory source cache bypassed) one at a time and at 8 / 16 / 32
at once. Records latency p50 / p95 and MB/s. No preview fixture is read; nothing else is written.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/storage_iso100.py"""
import json, os, statistics, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dotenv import load_dotenv  # noqa: E402
load_dotenv(Path(__file__).resolve().parent.parent / '.env')
import tejas_storage as S  # noqa: E402

SIZES = {'3k': 3 * 1024, '256k': 256 * 1024}   # 3 KB = the measured average question picture (CAPACITY_10M §1); 256 KB = a large one
OUT = {}
results = []


def check(name, ok, detail=''):
    results.append(ok)
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f' :: {detail}'), flush=True)


def get(path):
    t0 = time.perf_counter()
    r = S.request('GET', path)
    body = r.content if hasattr(r, 'content') else r
    return (time.perf_counter() - t0) * 1000, len(body)


def main():
    if S.configured():
        check('Supabase is set here: this suite measures Emergent storage only and stops', False, 'SUPABASE set'); return
    S.init_storage()
    for tag, size in SIZES.items():
        path = f'test/p100/throughput-{tag}.bin'
        data = os.urandom(size)
        S.request('PUT', path, data, 'application/octet-stream')
        ms, n = get(path)
        check(f'the {tag} TEST object reads back whole', n == len(data), n)
        for width in (1, 8, 16, 32):
            calls = 24 if width == 1 else width * 4
            t0 = time.perf_counter()
            with ThreadPoolExecutor(width) as ex:
                got = list(ex.map(lambda _: get(path), range(calls)))
            wall = time.perf_counter() - t0
            lat = sorted(g[0] for g in got)
            OUT[f'{tag}@{width}'] = {'calls': calls, 'p50_ms': round(statistics.median(lat), 1), 'p95_ms': round(lat[int(len(lat) * .95) - 1], 1),
                                     'mb_s': round(sum(g[1] for g in got) / wall / 1e6, 2), 'pictures_s': round(calls / wall, 1), 'whole': all(g[1] == size for g in got)}
            print('STORAGE', tag, width, json.dumps(OUT[f'{tag}@{width}']), flush=True)
    check('L: every read at every width returned the whole picture', len(OUT) == 8 and all(v['whole'] for v in OUT.values()), OUT)
    Path('/root/p2/p100_storage.json').write_text(json.dumps(OUT, indent=1))


if __name__ == '__main__':
    try:
        main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    print(f'TOTAL {len(results)} PASS {sum(results)} FAIL {len(results) - sum(results)}', flush=True)
