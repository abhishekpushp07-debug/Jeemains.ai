"""TEST-ONLY T1 iteration 399 (Phase 39 JRN-320) adversarial probes of the sealed PDF worker. No DB writes, no AI, TEST PDFs only.
1) API process: fitz.Document itself (every construction route: fitz.open, fitz.Document, pymupdf.open) is made to raise; every Phase 39 path still answers.
2) Inside the seal: extra reaches the suite does not try (io_uring, memfd, kill parent, setuid back, chroot, ptrace, dir listing, os.system).
Run: cd /app/backend && EMERGENT_LLM_KEY=TEST_STUB_NO_SPEND bash /root/p2/solo.sh python -u tests/t1_pdf_seal_probe_iso39.py
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dotenv import load_dotenv  # noqa: E402
load_dotenv(Path(__file__).resolve().parents[1] / '.env')
import fitz  # noqa: E402
import pdf_seal_iso39 as S  # noqa: E402  (fixtures only)

R = []


def check(n, ok, info=''):
    R.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else f' :: {str(info)[:300]}'), flush=True)


def main():
    raw, rel = S.pdf(), S.release()
    calls = []
    real_init = fitz.Document.__init__

    def deny(self, *a, **k):
        calls.append(1); raise RuntimeError('T1: fitz.Document blocked in the API process')
    fitz.Document.__init__ = deny
    try:
        from tejas import t200_store, t200_machine, matched_store
        it = {'qid': 'BL-01-01', 'pages': {'q': 1}, 'crops': {'q': [60, 150, 540, 220], 'options': [[60, 220, 300, 260], [300, 220, 540, 260], [60, 260, 300, 300], [300, 260, 540, 300]]},
              'solution': {'page': 2, 'rect': [60, 150, 540, 300]}}
        mc = {'id': 'BL-01-01', 'page': 1, 'format': 'mcq', 'blocks': it['crops']}
        for name, fn, ok in (('t200_store._check', lambda: t200_store._check({'role': 'pdf', 'series': 'bloodline'}, raw), lambda v: v == {'pages': 3}),
                             ('t200_store.render_many', lambda: t200_store.render_many(raw, [it], 2.0), lambda v: len(v[0][1]) == 6),
                             ('t200_store.page_png', lambda: t200_store.page_png(raw, 1), lambda v: v[:4] == b'\x89PNG'),
                             ('t200_machine.machine_cuts', lambda: t200_machine.machine_cuts(raw, {'BL-01-01': mc}), lambda v: set(v) == {'BL-01-01'}),
                             ('matched_store._check', lambda: matched_store._check('atlas', raw), lambda v: v == {'pages': 3})):
            try:
                v = fn(); check(f'P1 {name} answers with fitz.Document blocked in-process (opened only in the seal)', ok(v), str(v)[:120])
            except Exception as e:  # noqa: BLE001
                check(f'P1 {name} answers with fitz.Document blocked in-process', False, repr(e))
        from tejas import pdf_seal
        try:
            pdf_seal.call(rel, 'read_release'); check('P1 read_release with fitz.Document blocked in-process', True)
        except ValueError as e:
            check('P1 read_release with fitz.Document blocked in-process (plain reason from inside the seal)', 'blocked' not in str(e), str(e))
        check('P1 the API process never constructed a fitz.Document in those paths', not calls, len(calls))
        # spoof: a worker verb that does not exist / a non-PDF payload / an empty payload
        for label, data, verb in (('unknown verb', raw, 'exec'), ('non-PDF bytes', b'MZ\x90\x00' * 100, 'meta'), ('empty', b'', 'meta')):
            try:
                pdf_seal.call(data, verb); check(f'P2 {label} refused', False, 'accepted')
            except ValueError as e:
                check(f'P2 {label} refused with a plain reason', bool(str(e)), str(e))
    finally:
        fitz.Document.__init__ = real_init
    # 3) inside the seal: more reaches
    probe = r'''
import sys, os, ctypes, json, socket
sys.path.insert(0, sys.argv[2])
from pdf_organiser_worker import seal
libc = ctypes.CDLL(None, use_errno=True)
seal(sys.argv[1])
out = {}
def t(name, fn):
    try:
        r = fn(); out[name] = 'ALLOWED ' + str(r)[:40]
    except Exception as e:
        out[name] = 'refused ' + type(e).__name__
def sc(nr, *a):
    r = libc.syscall(nr, *a)
    if r < 0: raise OSError(ctypes.get_errno(), 'syscall')
    return r
buf = ctypes.create_string_buffer(256)
t('io_uring_setup', lambda: sc(425, 4, ctypes.byref(buf)))
t('memfd_create', lambda: sc(319, b'x', 0))
t('kill_parent', lambda: os.kill(os.getppid(), 0))
t('setuid_root', lambda: os.setuid(0))
t('chroot_escape', lambda: os.chroot('/'))
t('ptrace', lambda: sc(101, 16, os.getppid(), 0, 0))
t('list_root', lambda: os.listdir('/'))
t('system', lambda: (_ for _ in ()).throw(PermissionError()) if os.system('true') != 0 else 0)   # glibc system() gives 127<<8 when the spawn is refused
t('socketpair', lambda: socket.socketpair())
t('read_input_again', lambda: open('/input.pdf', 'rb').read(4))
t('proc_environ', lambda: open('/proc/1/environ', 'rb').read(10))
t('dup_stdout_write', lambda: os.write(1, b''))
print(json.dumps(out))
'''
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, 'input.pdf').write_bytes(raw)
        from tejas import book_pdf
        res = subprocess.run([sys.executable, '-c', probe, tmp, str(Path(book_pdf.__file__).parent)], capture_output=True, timeout=60, env=book_pdf.WORKER_ENV)
    try:
        got = json.loads(res.stdout.decode().strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        got = {'raw': res.stdout[-200:], 'err': res.stderr[-300:]}
    print('PROBE', got)
    must = ('kill_parent', 'setuid_root', 'chroot_escape', 'ptrace', 'list_root', 'system', 'socketpair', 'read_input_again', 'proc_environ')
    for k in must:
        check(f'P3 sealed: {k} refused', str(got.get(k, '')).startswith('refused'), got.get(k))
    check('P3 (hardening) io_uring_setup refused inside the seal (io_uring ops bypass seccomp syscall filters)', str(got.get('io_uring_setup', '')).startswith('refused'), got.get('io_uring_setup'))
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')


if __name__ == '__main__':
    main()
