"""TEST-ONLY (NeetLive Phase 2): run a list of isolated suites one at a time, each through /root/p2/solo.sh.
Per suite: real-DB count guard before/after, new tejas_isolated_* DBs recorded, AI key replaced by a dead stub (no spend),
log tail kept in /app/memory/neetlive/logs/<phase>/. Resumable: suites already in the results file are skipped.
Use: setsid nohup python3 /app/scripts/neetlive/run_suites.py <phase> <list.txt> > /root/p2/<phase>_driver.out 2>&1 &"""
import json, os, re, subprocess, sys, time
from pathlib import Path
from dotenv import dotenv_values
from pymongo import MongoClient

PHASE, LIST = sys.argv[1], sys.argv[2]
TIMEOUT = int(os.environ.get('SUITE_TIMEOUT', '900'))
IDLE = int(os.environ.get('SUITE_IDLE', '180'))
RES = Path(f'/root/p2/{PHASE}_results.jsonl')
LOGS = Path(f'/app/memory/neetlive/logs/{PHASE}'); LOGS.mkdir(parents=True, exist_ok=True)
FULL = Path(f'/root/p2/logs/{PHASE}'); FULL.mkdir(parents=True, exist_ok=True)
LOCKLOG = Path(f'/root/p2/{PHASE}_lock.log')
env_file = dotenv_values('/app/backend/.env')
cli = MongoClient(env_file['MONGO_URL'])
REAL = cli[env_file['DB_NAME']]
JEELIVE = re.compile(r'jeelive\.ai|jeelive-mobile\.emergent\.host|tribeapp\.pro|jeelive-jeelive-ai', re.I)
AI_CALL = re.compile(r'integrations\.emergentagent\.com/llm|litellm\.(completion|acompletion)|LlmChat\(|api\.openai\.com|anthropic\.com/v1', re.I)


def counts():
    return {k: REAL[k].estimated_document_count() for k in REAL.list_collection_names()}


def iso_dbs():
    return {d for d in cli.list_database_names() if d.startswith('tejas_isolated_')}


def parse(out, code, kind):
    if kind == 'runner':
        return len(re.findall(r'^\s*PASS\b', out, re.M)), len(re.findall(r'^\s*FAIL\b', out, re.M))
    m = re.findall(r'TOTAL\s+(\d+)\s+PASS\s+(\d+)\s+FAIL\s+(\d+)', out)
    if m:
        t, p, f = map(int, m[-1]); return p, f
    if 'pytest' in kind:
        p = sum(int(x) for x in re.findall(r'(\d+) passed', out[-3000:]))
        f = sum(int(x) for x in re.findall(r'(\d+) (?:failed|error)', out[-3000:]))
        return p, f
    m = re.findall(r'(\d+)\s*/\s*(\d+)\s+(?:PASS|passed|checks? passed)', out)
    if m:
        p, t = map(int, m[-1]); return p, t - p
    p = len(re.findall(r'^\s*(?:\[?PASS\]?|✓|OK)\b', out, re.M)); f = len(re.findall(r'^\s*(?:\[?FAIL\]?|✗)\b', out, re.M))
    return p, f


done = {json.loads(l)['suite'] + json.loads(l).get('args', '') for l in RES.read_text().splitlines()} if RES.exists() and not os.environ.get('RERUN') else set()
items = [(l.split('\t') + [''])[:3] for l in Path(LIST).read_text().splitlines() if l.strip()]
env = dict(os.environ, EMERGENT_LLM_KEY='TEST_STUB_NO_SPEND', PYTHONUNBUFFERED='1')
for suite, kind, args in items:
    if suite + args in done:
        continue
    name = Path(suite).stem + ('_' + args.replace(' ', '_') if args else '')
    rel = suite[len('backend/'):] if suite.startswith('backend/') else '../' + suite
    cmd = ['bash', rel, *args.split()] if kind == 'runner' else ['env', 'MONGO_URL=mongodb://127.0.0.1:1', 'DB_NAME=dev_dummy', 'python', '-u', rel] if kind == 'deadenv' else ['env', 'MONGO_URL=mongodb://127.0.0.1:1', 'DB_NAME=dev_dummy', 'python', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-n0', rel] if kind == 'deadpytest' else ['python', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', *os.environ.get('PYTEST_ARGS', '').split(), rel] if kind == 'pytest' else ['python', '-u', rel]
    before, isob = counts(), iso_dbs()
    t0 = time.time()
    with open(LOCKLOG, 'a') as lk:
        lk.write(f'BEGIN {time.strftime("%H:%M:%S", time.gmtime(t0))} {suite}\n')
    try:
        tmp = FULL / f'{name}.running'
        with open(tmp, 'w') as fo:
            pr = subprocess.Popen(['timeout', '-k', '20', str(TIMEOUT), 'bash', '/root/p2/solo.sh', *cmd], cwd='/app/backend', env=env,
                                  stdout=fo, stderr=subprocess.STDOUT, start_new_session=True)
            last, size, idle_kill = time.time(), 0, False
            while pr.poll() is None:
                time.sleep(2)
                sz = tmp.stat().st_size + (sum(int(f.stat().st_mtime) for f in Path('/root/p2').glob('*.log')) if kind == 'runner' else 0)
                if sz != size:
                    size, last = sz, time.time()
                elif time.time() - last > IDLE:   # no output for IDLE s: an iter136-style hang
                    idle_kill = True
                    os.killpg(pr.pid, 15); time.sleep(5)
                    if pr.poll() is None: os.killpg(pr.pid, 9)
                    pr.wait(); break
        out, code = tmp.read_text(errors='replace'), (125 if idle_kill else pr.returncode)
        if idle_kill:
            out += f'\n--- driver: killed after {IDLE}s without output (idle cap) ---\n'
        tmp.unlink()
        if kind == 'runner':   # runners write their walk logs to /root/p2/*.log: fold the fresh ones into this record
            for f in sorted(Path('/root/p2').glob('*.log')):
                if f.stat().st_mtime >= t0 - 1 and not f.name.startswith(PHASE):
                    out += f'\n===== {f.name} =====\n' + f.read_text(errors='replace')[-200000:]
    except Exception as e:  # noqa: BLE001
        out, code = repr(e), -1
    t1 = time.time()
    with open(LOCKLOG, 'a') as lk:
        lk.write(f'END   {time.strftime("%H:%M:%S", time.gmtime(t1))} {suite} exit={code} {t1 - t0:.0f}s\n')
    after, isoa = counts(), iso_dbs()
    changed = {k: (before.get(k, 0), v) for k, v in after.items() if before.get(k, 0) != v}
    name = name + os.environ.get('LOG_SUFFIX', '')
    (FULL / f'{name}.log').write_text(out)
    lines = out.splitlines()
    (LOGS / f'{name}.log').write_text('\n'.join(lines[:40] + (['… (' + str(len(lines) - 160) + ' lines cut) …'] if len(lines) > 160 else []) + lines[max(40, len(lines) - 120):]))
    p, f = parse(out, code, kind)
    rec = {'suite': suite, 'kind': kind, 'args': args, 'run': os.environ.get('LOG_SUFFIX', '') or 'first', 'exit': code, 'pass': p, 'fail': f, 'secs': round(t1 - t0), 'timeout': code == 124, 'idle_killed': code == 125,
           'real_db_changed': changed, 'iso_left': sorted(isoa - isob), 'jeelive_hits': len(JEELIVE.findall(out)),
           'ai_calls': len(AI_CALL.findall(out)), 'log': str(LOGS / f'{name}.log'), 'full_log': str(FULL / f'{name}.log'),
           'tail': ' | '.join(l.strip()[:160] for l in lines[-6:] if l.strip())[-600:]}
    with open(RES, 'a') as fh:
        fh.write(json.dumps(rec) + '\n')
print('DRIVER DONE', time.strftime('%H:%M:%S'))
