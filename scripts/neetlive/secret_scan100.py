"""Phase 100 V (REQ-584): secret scan of code, logs and audit rows. Prints where, never the value.
- Known values: every env value whose NAME says it is secret (KEY, SECRET, TOKEN, PASSWORD, SALT, JWT, PIN, PRIVATE), from backend/.env,
  frontend/.env and this process, 12+ characters, searched for verbatim in every file and log line and in every audit row.
- Shapes: private-key blocks, AWS access keys, sk-/sk_live_/sk_test_/rk_live_ keys, credentials inside a redis:// / mongodb:// / amqp:// URL,
  Bearer tokens, long JWTs. Test-only stand-in values (TEST… / tests/ fixtures) are reported separately and allowed.
The .env files themselves are the secret store and are not scanned. memory/test_credentials.md is the platform's required store of the
preview TEST accounts (read by the testing agents): it is reported as "allowed: test credential store", never as clean.
Run: cd /app/backend && python /app/scripts/neetlive/secret_scan100.py"""
import asyncio, glob, json, os, re, sys
from pathlib import Path

ROOT = Path('/app')
SECRET_NAME = re.compile(r'KEY|SECRET|TOKEN|PASSWORD|SALT|JWT|PIN|PRIVATE', re.I)
SHAPES = {
    'private key block': re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
    'aws access key': re.compile(r'\bAKIA[0-9A-Z]{16}\b'),
    'api key (sk-/sk_live_/rk_live_)': re.compile(r'\b(?:sk-[A-Za-z0-9_-]{20,}|sk_live_[A-Za-z0-9]{16,}|rk_live_[A-Za-z0-9]{16,}|sk_test_[A-Za-z0-9]{16,})'),
    'password inside a URL': re.compile(r'\b(?:redis|rediss|mongodb(?:\+srv)?|amqp|postgres(?:ql)?)://[^\s:/@\'"]*:[^\s@/\'"{}]{6,}@'),
    'bearer token': re.compile(r'Bearer\s+[A-Za-z0-9._~+/-]{30,}'),
    'jwt': re.compile(r'\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}'),
}
TESTISH = re.compile(r'TEST|PASS\}|\{PASS|TESTSECRET|example|dummy|fake|placeholder|<[^>]+>|xxxx', re.I)
CODE = ['backend/**/*.py', 'backend/**/*.json', 'frontend/src/**/*.js', 'frontend/src/**/*.json', 'frontend/public/**/*.html', 'scripts/**/*.py',
        'scripts/**/*.sh', 'memory/**/*.md', 'memory/**/*.csv', 'memory/**/*.json', 'tests/**/*.py', 'test_reports/**/*.json', 'frontend/build/static/js/*.js']
LOGS = ['/var/log/supervisor/*.log', '/tmp/*.log']


def env_values():
    vals = {}
    for f in (ROOT / 'backend/.env', ROOT / 'frontend/.env'):
        if f.exists():
            for line in f.read_text().splitlines():
                if '=' in line and not line.lstrip().startswith('#'):
                    k, v = line.split('=', 1)
                    vals[k.strip()] = v.strip().strip('"\'')
    vals.update(os.environ)
    return {k: v for k, v in vals.items() if SECRET_NAME.search(k) and len(v) >= 12 and not v.lower() in ('true', 'false')}


def scan_text(where, text, known, hits, test_hits):
    for k, v in known.items():
        if v in text:
            hits.append((where, f'value of {k}'))
    for name, rx in SHAPES.items():
        for m in rx.finditer(text):
            line = text[max(0, text.rfind('\n', 0, m.start()) + 1): text.find('\n', m.end()) if text.find('\n', m.end()) > 0 else len(text)]
            (test_hits if TESTISH.search(line) or '/tests/' in where else hits).append((where, name))


async def audits(known, hits, test_hits):
    sys.path.insert(0, str(ROOT / 'backend'))
    from dotenv import load_dotenv
    load_dotenv(ROOT / 'backend/.env')
    from motor.motor_asyncio import AsyncIOMotorClient
    c = AsyncIOMotorClient(os.environ['MONGO_URL'])
    db = c[os.environ['DB_NAME']]
    n = 0
    for coll in ('tejas_audits', 'tejas_live_incidents', 'tejas_feed_log', 'tejas_witcircle_log'):
        if coll not in await db.list_collection_names():
            continue
        async for d in db[coll].find({}, {'_id': 0}):
            n += 1
            scan_text(f'{coll} row', json.dumps(d, default=str), known, hits, test_hits)
    c.close()
    return n


def main():
    known = env_values()
    hits, test_hits, files, lines, allowed = [], [], 0, 0, []
    seen = set()
    for pat in CODE:
        for f in glob.glob(str(ROOT / pat), recursive=True):
            if f in seen or '/node_modules/' in f or f.endswith('.env') or '/.git/' in f:
                continue
            seen.add(f)
            try:
                text = Path(f).read_text(errors='ignore')
            except OSError:
                continue
            files += 1
            if f.endswith('memory/test_credentials.md'):
                allowed.extend((f.replace(str(ROOT) + '/', ''), w) for w in ('test credential store',) if any(v in text for v in known.values()))
                continue
            scan_text(f.replace(str(ROOT) + '/', ''), text, known, hits, test_hits)
    for pat in LOGS:
        for f in glob.glob(pat):
            try:
                text = Path(f).read_text(errors='ignore')
            except OSError:
                continue
            lines += text.count('\n')
            scan_text(f, text, known, hits, test_hits)
    rows = asyncio.run(audits(known, hits, test_hits))
    out = {'known_secret_names_checked': sorted(known), 'files': files, 'log_lines': lines, 'audit_rows': rows,
           'findings': sorted(set(hits)), 'allowed': allowed, 'test_only_stand_ins': len(set(test_hits))}
    print(json.dumps(out, indent=1))
    print('SECRET SCAN', 'PASS' if not hits else 'FAIL', f'· files {files} · log lines {lines} · audit rows {rows} · findings {len(set(hits))} · test-only {len(set(test_hits))}')
    return 0 if not hits else 1


if __name__ == '__main__':
    sys.exit(main())
