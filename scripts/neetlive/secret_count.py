"""TEST-ONLY (NeetLive Phase 5, Q-18): counts occurrences of the new secret values; prints only counts, never a value.
test_credentials.md is the one place the preview staff password is meant to be (REQ-59), so it is counted apart."""
import os, sys
from pathlib import Path
from dotenv import dotenv_values

v = dotenv_values('/app/backend/.env')
SECRETS = {k: v[k] for k in ('JWT_SECRET', 'ADMIN_PASSWORD', 'WEBHOOK_CRON_SECRET') if v.get(k)}
ROOTS = ['/var/log/supervisor', '/var/log/webhook-cron.log', '/app/memory', '/app/test_reports', '/app/backend/tests', '/app/scripts', '/root/p2/logs',
         '/app/frontend/src', '/app/backend/tejas', '/tmp'] + sys.argv[1:]
SKIP = {'/app/memory/test_credentials.md'}
hits, cred, files = {k: 0 for k in SECRETS}, {k: 0 for k in SECRETS}, 0


def scan(p):
    global files
    try:
        if p.stat().st_size > 50_000_000:
            return
        b = p.read_bytes()
    except OSError:
        return
    files += 1
    for k, s in SECRETS.items():
        n = b.count(s.encode())
        if str(p) in SKIP:
            cred[k] += n
        else:
            hits[k] += n


for r in ROOTS:
    r = Path(r)
    if r.is_file():
        scan(r)
    elif r.is_dir():
        for p in r.rglob('*'):
            if p.is_file() and 'node_modules' not in p.parts:
                scan(p)
print('files', files, 'hits', hits, 'test_credentials.md (designated)', cred)
