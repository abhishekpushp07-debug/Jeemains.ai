"""TEST-ONLY tooling: for each failing suite of a phase, print each failed check and its first error line (capped)."""
import json, re, sys
from pathlib import Path

PHASE = sys.argv[1]
only = set(sys.argv[2:])
seen = {}
for l in Path(f'/root/p2/{PHASE}_results.jsonl').read_text().splitlines():
    r = json.loads(l); seen[r['suite']] = r
for s, r in seen.items():
    name = Path(s).stem
    if only and name not in only:
        continue
    if r['exit'] == 0 and r['fail'] == 0 and r['pass'] > 0:
        continue
    out = Path(r['full_log']).read_text(errors='replace')
    print(f'### {name} exit={r["exit"]} pass={r["pass"]} fail={r["fail"]}')
    if r['kind'] == 'pytest':
        for blk in re.split(r'\n_{5,} (test_\S+) _{5,}\n', out)[1:][:0]:
            pass
        parts = re.split(r'\n_{3,} (test_[^\s]+) _{3,}\n', out)
        for i in range(1, len(parts), 2):
            body = parts[i + 1]
            e = [x for x in body.splitlines() if x.startswith('E ')][:2]
            loc = re.findall(r'^(tests/[\w./]+:\d+|tejas/[\w./]+:\d+|/app/backend/[\w./]+:\d+)', body, re.M)
            print(f'  - {parts[i][:90]} :: {" / ".join(x[2:].strip()[:170] for x in e)} @ {loc[-1] if loc else "?"}')
    else:
        fails = [x for x in out.splitlines() if re.match(r'\s*(FAIL|FAILED|❌)', x)][:8]
        for x in fails:
            print('  - ' + x.strip()[:260])
        if not fails:
            tb = [x for x in out.splitlines() if x.strip()][-4:]
            print('  tail: ' + ' | '.join(x.strip()[:200] for x in tb))
