"""Phase 39 S1: the API side of the sealed worker for the PDF-opening paths outside the reader (FIX_LIST L1–L5).
The PDF is opened only in tejas/pdf_seal_worker.py; this process never parses it. Environment: the reader worker's (no secret,
database or storage name) plus the site's name, so the worker reads the same exam profile."""
import json, os, subprocess, sys, tempfile, threading
from pathlib import Path

from .book_pdf import WORKER_ENV

LIMIT = 150 * 1024 * 1024   # the largest owner PDF here: the Matched Question Atlas (150 MB)
WALL = {'read_release': 300, 'render_many': 150, 'verdicts': 150}
SEALED = 'chroot_low_uid_seccomp_resource_limits'
MACHINE_FAULTS = ('Parser isolation unavailable.', 'PDF processing exceeded its safe time. Original upload is retained.')   # ours, not the PDF's


def env():
    out = dict(WORKER_ENV)
    for k in ('TEJAS_SUITE_SITE', 'TEJAS_SEAL_PROBE'):   # the site's name (LOCAL profile) and the TEST-only probe switch
        if os.environ.get(k):
            out[k] = os.environ[k]
    return out


def call(raw, verb, progress=None, **args):
    """The worker's result for one verb; ValueError with a plain reason when the PDF cannot be opened safely."""
    if not 0 < len(raw) <= LIMIT:
        raise ValueError('Use a PDF within 150 MB.')
    with tempfile.TemporaryDirectory(prefix='pdf-seal-') as tmp:
        (Path(tmp) / 'input.pdf').write_bytes(raw)
        (Path(tmp) / 'request.json').write_text(json.dumps({'verb': verb, 'args': args}))
        p = subprocess.Popen([sys.executable, str(Path(__file__).with_name('pdf_seal_worker.py')), tmp], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             env=env(), close_fds=True, start_new_session=True)
        late = threading.Event()
        dog = threading.Timer(WALL.get(verb, 60), lambda: (late.set(), p.kill())); dog.daemon = True; dog.start()   # the wall clock also stops a worker that hangs without CPU
        out = []
        reader = threading.Thread(target=lambda: out.append(p.stdout.read(200 * 1024 * 1024 + 1)), daemon=True); reader.start()
        for line in p.stderr:
            if progress and line.startswith(b'P '):
                try:
                    progress(*json.loads(line[2:]))
                except (ValueError, TypeError):
                    pass
        p.wait(); dog.cancel()
        if late.is_set():
            raise ValueError('PDF processing exceeded its safe time. Original upload is retained.')
        reader.join(10)
        raw_out = out[0] if out else b''
        if len(raw_out) > 200 * 1024 * 1024:
            raise ValueError('PDF output exceeded its safe budget.')
        try:
            data = json.loads(raw_out)
        except ValueError:
            raise ValueError('PDF processing stopped safely. Original upload is retained.') from None
        if 'probe' in data:
            call.last_probe = data['probe']
        if p.returncode or data.get('error'):
            raise ValueError(data.get('error') or 'PDF processing stopped safely.')
        if data.get('sandbox') != SEALED:
            raise ValueError('Parser isolation unavailable.')
        return data['result']
