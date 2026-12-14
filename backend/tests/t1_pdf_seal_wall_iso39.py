"""TEST-ONLY T1 iteration 399: does pdf_seal.call's wall clock (WALL) stop a sealed worker that hangs without using CPU?
A stand-in worker sleeps 20 s with stderr open (as a MuPDF deadlock would); WALL for 'meta' is set to 3 s. No DB, no AI.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/t1_pdf_seal_wall_iso39.py
"""
import os, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv  # noqa: E402
load_dotenv(Path(__file__).resolve().parents[1] / '.env')
from tejas import pdf_seal  # noqa: E402

stub = Path(tempfile.mkdtemp()) / 'pdf_seal_worker.py'
stub.write_text('import time\ntime.sleep(20)\nprint("{}")\n')
real_file = pdf_seal.__file__
pdf_seal.__file__ = str(stub.with_name('pdf_seal.py'))   # call() starts Path(__file__).with_name('pdf_seal_worker.py')
pdf_seal.WALL['meta'] = 3
t0 = time.time()
try:
    pdf_seal.call(b'%PDF-1.4 x', 'meta'); msg = 'returned'
except ValueError as e:
    msg = str(e)
finally:
    pdf_seal.__file__ = real_file
el = round(time.time() - t0, 1)
ok = el < 8
print(('PASS ' if ok else 'FAIL ') + f'W1 a hung sealed worker is stopped by WALL (3 s): elapsed {el} s, said: {msg}')
print(f'TOTAL 1 PASS {int(ok)} FAIL {int(not ok)}')
