"""TEST-ONLY plan Phase 3 (4 Dec): peak memory of the Score 200 dry run's reading steps (in the server process) on one PDF. No DB, no AI.
Run: /usr/bin/time -v python tests/t200_mem_p3.py <pdf> [meta]  (prints the steps' seconds; /usr/bin/time prints the peak memory)
"""
import os
import resource
import sys
import time

os.environ.setdefault('MONGO_URL', 'mongodb://127.0.0.1:1')
os.environ.setdefault('DB_NAME', 'tejas_isolated_mem_probe')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tejas.t200_check import reconcile  # noqa: E402
from tejas.t200_machine import machine_cuts  # noqa: E402
from tejas.t200_meta import read_meta  # noqa: E402
from tejas.t200_read import read_pdf  # noqa: E402


def peak():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024


raw = open(sys.argv[1], 'rb').read()
meta = read_meta(open(sys.argv[2], 'rb').read(), sys.argv[2]) if len(sys.argv) > 2 else None
print(f'file {len(raw) / 2**20:.1f} MB, peak after load {peak()} MB', flush=True)
t = time.time()
pdf = read_pdf(raw, lambda *a: None)
print(f'read_pdf {time.time() - t:.0f} s, items {len(pdf["items"])}, peak {peak()} MB', flush=True)
t = time.time()
try:
    machine = machine_cuts(raw, pdf['items'], lambda *a: None)
except Exception as e:  # noqa: BLE001
    machine = None
    print('machine_cuts failed', repr(e)[:200])
print(f'machine_cuts {time.time() - t:.0f} s, peak {peak()} MB', flush=True)
t = time.time()
items, mocks, report = reconcile(pdf['series'], pdf, meta, machine)
print(f'reconcile {time.time() - t:.0f} s, items {len(items)}, peak {peak()} MB', flush=True)
