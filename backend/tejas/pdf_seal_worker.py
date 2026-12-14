"""Phase 39 S1: the one sealed worker for the PDF-opening paths outside the reader (Score 200 / 650 and Matched uploads).
Everything it needs is imported first; then it is sealed exactly like the reader's worker (chroot, uid 65534, seccomp, CPU / memory /
file limits: no network, files, secrets or new processes) and only then opens the owner's PDF. JSON on stdout, progress on stderr."""
import base64, codecs, json, os, socket, sys, unicodedata  # noqa: F401  (codecs, unicodedata, socket: loaded before the seal; socket also for the TEST probe)
from pathlib import Path
sys.path.insert(1, str(Path(__file__).resolve().parent.parent))
import fitz  # noqa: E402
from pdf_organiser_worker import seal  # noqa: E402
from tejas import t200_read, t200_pdf, t200_machine  # noqa: E402

LIMIT = 150 * 1024 * 1024   # the largest owner PDF here: the Matched Question Atlas (150 MB)
CPU = {'read_release': 270, 'render_many': 120, 'verdicts': 120}


def probe():
    """TEST-only (TEJAS_SEAL_PROBE=1, set by the isolated suite): after the seal, every forbidden reach must fail."""
    out = {'env': sorted(os.environ), 'uid': os.getuid()}
    tries = {'network': lambda: socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(('1.1.1.1', 443)), 'socket': lambda: socket.socket(),
             'read_env_file': lambda: open('/app/backend/.env').read(), 'read_etc': lambda: open('/etc/hostname').read(),
             'list_app': lambda: os.listdir('/app'), 'write_file': lambda: open('/x.txt', 'w').write('x'), 'new_process': lambda: os.fork()}
    for name, fn in tries.items():
        try:
            fn(); out[name] = 'ALLOWED'
        except Exception as e:  # noqa: BLE001
            out[name] = 'refused ' + type(e).__name__
    return out


def handle(raw, verb, args):
    if verb == 'meta':
        with fitz.open(stream=raw, filetype='pdf') as d:
            return {'title': (d.metadata or {}).get('title', ''), 'pages': d.page_count}
    if verb == 'read_release':
        return t200_read.read_pdf(raw, lambda *p: print('P ' + json.dumps(p), file=sys.stderr, flush=True))
    if verb == 'render_many':
        return [[qid, [[role, part, page, list(rect), base64.b64encode(png).decode()] for role, part, page, rect, png in crops]]
                for qid, crops in t200_pdf.render_many(raw, args['items'], args['scale'])]
    if verb == 'page_png':
        return base64.b64encode(t200_pdf.page_png(raw, args['page'], args['scale'])).decode()
    if verb == 'page_sizes':
        with fitz.open(stream=raw, filetype='pdf') as d:
            return {str(n): [d[n - 1].rect.width, d[n - 1].rect.height] for n in args['pages'] if 1 <= n <= d.page_count}
    if verb == 'verdicts':
        with fitz.open(stream=raw, filetype='pdf') as d:
            return [t200_machine.verdict(it, cut, d[it['page'] - 1]) for it, cut in args['rows']]
    raise ValueError('Unsupported PDF action.')


def warm():
    """Everything loaded lazily is loaded before the seal (codecs, text, a page picture), since nothing can be opened after it."""
    codecs.lookup('raw_unicode_escape'); codecs.lookup('unicode_escape'); unicodedata.normalize('NFC', 'test'); json.dumps({'t': 'हिन्दी'}).encode()
    d = fitz.open(); p = d.new_page(); p.insert_text((20, 20), 'warm'); p.get_text('words'); p.get_text('dict'); p.get_text('blocks'); p.get_image_info()
    p.get_pixmap(alpha=False).tobytes('png'); p.get_pixmap(colorspace=fitz.csGRAY, alpha=False); d.get_toc(); d.metadata; d.close()


def main():
    root = Path(sys.argv[1]); raw = (root / 'input.pdf').read_bytes(); req = json.loads((root / 'request.json').read_text())
    testing = os.environ.get('TEJAS_SEAL_PROBE') == '1'
    warm()
    seal(str(root), CPU.get(req['verb'], 35))
    if not raw.startswith(b'%PDF-') or len(raw) > LIMIT:
        raise ValueError('Use an unlocked PDF within 150 MB.')
    try:
        out = {'sandbox': 'chroot_low_uid_seccomp_resource_limits', 'result': handle(raw, req['verb'], req.get('args') or {})}
    except Exception as exc:  # noqa: BLE001  the reason in plain words, from inside the seal
        out = {'error': str(exc)[:350]}
    if testing:
        out['probe'] = probe()
    print(json.dumps(out, separators=(',', ':')))


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({'error': str(exc)[:350]})); sys.exit(1)
