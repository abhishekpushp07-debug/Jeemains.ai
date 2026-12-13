"""Speed A/B summary for the interleaved runs of /root/p2/ab93.sh (A = the baseline worktree, B = this tree), any number of groups.
Per path: the median of the per-round p50s for A and for B, and the median of the paired per-round change (B − A) / A.
Non-path fields in speed_api.json (e.g. questions_in_paper, an int) are skipped: that is what crashed the earlier one-liners.
Run: python /app/scripts/neetlive/ab_summary.py /root/p2/ab100_g*      (writes /root/p2/ab_summary.json)"""
import glob, json, statistics, sys

dirs = sys.argv[1:] or sorted(glob.glob('/root/p2/ab100_g*'))
pairs = {}
for d in dirs:
    for a in sorted(glob.glob(f'{d}/ab93_A_*.json')):
        b = a.replace('_A_', '_B_')
        try:
            A, B = json.load(open(a)), json.load(open(b))
        except (OSError, ValueError):
            continue
        for k, v in A.items():
            if isinstance(v, dict) and isinstance(B.get(k), dict) and 'p50_ms' in v:
                pairs.setdefault(k, []).append((v['p50_ms'], B[k]['p50_ms']))
out = {}
for k, xs in pairs.items():
    a, b = statistics.median(x for x, _ in xs), statistics.median(y for _, y in xs)
    paired = statistics.median((y - x) / x * 100 for x, y in xs if x)
    out[k] = {'rounds': len(xs), 'A_p50': round(a, 2), 'B_p50': round(b, 2), 'paired_pct': round(paired, 1)}
    print(f'{k:10} rounds {len(xs):3}  A {a:7.2f}  B {b:7.2f}  paired {paired:+.1f}%')
worst = max((v['paired_pct'] for v in out.values()), default=0)
print('AB', 'PASS' if worst <= 5 else 'OVER', f'worst paired {worst:+.1f}% (limit +5%)')
json.dump(out, open('/root/p2/ab_summary.json', 'w'), indent=1)
