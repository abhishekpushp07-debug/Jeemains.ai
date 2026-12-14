"""Phase 103e J (REQ-604, Q-70, JRN-533): log scan after a full journey. Looks for PINs, keys, signatures and full phone numbers in the
backend and frontend logs: the preview's supervisor logs and the journey worker's own log (P92_WORKER_LOG). Prints where and what kind, never
the value. Keys = every secret-named env value (secret_scan100.env_values) verbatim plus the known key shapes; PIN = a 4-digit value next to a
pin field name; signature = a 32+ hex value next to sig / signature / hmac; full phone = a 10-digit Indian mobile (6–9 first), with or without
+91, standing alone. Run: cd /app/backend && python ../scripts/neetlive/log_scan103.py [extra log files]"""
import glob, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from secret_scan100 import env_values, SHAPES  # noqa: E402

PIN = re.compile(r'''(?i)["']?(?:pin|confirm_pin|new_pin|old_pin|pin_code)["']?\s*[:=]\s*["']?\d{4}(?!\d)''')
SIG = re.compile(r'''(?i)(?:sig|signature|hmac|x-[a-z-]*signature)["']?\s*[:=]\s*["']?[0-9a-f]{32,}''')
PHONE = re.compile(r'(?<![\w.:/-])(?:\+?91[\s-]?)?[6-9]\d{9}(?![\w.])')
FILES = ['/var/log/supervisor/backend*.log', '/var/log/supervisor/frontend*.log']


def scan(paths):
    known = env_values()
    hits, lines = [], 0
    for p in paths:
        for n, line in enumerate(Path(p).read_text(errors='replace').splitlines(), 1):
            lines += 1
            for k, v in known.items():
                if v in line:
                    hits.append((p, n, f'key: value of {k}'))
            for name, rx in SHAPES.items():
                if rx.search(line):
                    hits.append((p, n, f'key shape: {name}'))
            for kind, rx in (('PIN', PIN), ('signature', SIG), ('full phone', PHONE)):
                if rx.search(line):
                    hits.append((p, n, kind))
    return hits, lines


def main(extra):
    paths = sorted({f for g in FILES + extra for f in glob.glob(g)})
    hits, lines = scan(paths)
    print(f'LOG SCAN files {len(paths)} · lines {lines} · matches {len(hits)}')
    for p in paths:
        print('  scanned', p)
    for p, n, kind in hits[:50]:
        print(f'  HIT {p}:{n} {kind}')
    Path('/app/memory/neetlive/LOG_SCAN_P103.json').write_text(json.dumps({'files': paths, 'lines': lines, 'matches': len(hits),
                                                                            'hits': [{'file': p, 'line': n, 'kind': k} for p, n, k in hits]}, indent=1))
    return 1 if hits else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
