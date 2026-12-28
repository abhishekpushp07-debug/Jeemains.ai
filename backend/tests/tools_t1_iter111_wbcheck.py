# T1 iter111: independent WB check (poppler layout text, my own token/position parser). Prints no candidate data.
import json, re, sys, collections, requests, os
from dotenv import load_dotenv
load_dotenv('/app/frontend/.env')
B = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api/rank/neet/state'
REC = re.compile(r'^\s+(\d+)\s+(\d+)\s+(\d+|-)\s{2,}')


def toks(line):
    return [(m.start(), m.group()) for m in re.finditer(r'\S+(?: \S+)*', line)]


def parse(path):
    lines = open(path).read().split('\n')
    recs, cur, bad = [], None, 0
    for ln in lines:
        if REC.match(ln):
            t = toks(ln)
            ci = next((i for i, (_, s) in enumerate(t) if s in ('MBBS', 'BDS')), None)
            if ci is None or len(t) < ci + 4:
                bad += 1; cur = None; continue
            cur = {'air': int(t[1][1]), 'inst': [t[3][1]] if ci > 3 else [], 'ix': t[3][0] if ci > 3 else None, 'course': t[ci][1],
                   'quota': [t[ci + 1][1]], 'qx': t[ci + 1][0], 'cat': [t[ci + 2][1]], 'cx': t[ci + 2][0], 'ccx': t[ci + 3][0] if len(t) > ci + 3 else 9999}
            recs.append(cur)
        elif cur and ln.strip() and not re.search(r'ROUND|PROVISIONAL|RANK|CATEGORY\s*$|Unreserved|PwD=Persons', ln):
            for x, s in toks(ln):
                if cur['ix'] is not None and abs(x - cur['ix']) <= 12 and x < cur['qx'] - 15:
                    cur['inst'].append(s)
                elif abs(x - cur['qx']) <= 6:
                    cur['quota'].append(s)
                elif abs(x - cur['cx']) <= 6 and x < cur['ccx'] - 3:
                    cur['cat'].append(s)
        elif not ln.strip():
            pass
        else:
            cur = None
    return recs, bad


def norm(s):
    return re.sub(r'[^A-Z0-9]', '', s.upper())


def main():
    files = {'R1': '/tmp/wb1.txt', 'R2': '/tmp/wb2.txt', 'R3': '/tmp/wb3.txt'}
    out = {}
    for course in ('MBBS', 'BDS'):
        d = requests.get(B, params={'state': 'WB', 'course': course}, timeout=30).json()
        rows_all = []
        for rk in files:
            rows_all += requests.get(B, params={'state': 'WB', 'course': course, 'round': rk}, timeout=30).json()['rows']
        cols = {}
        for rk in files:
            cols.update(requests.get(B, params={'state': 'WB', 'course': course, 'round': rk}, timeout=30).json()['colleges'])
        name2key = {norm(v['official']): k for k, v in cols.items()}
        for rk, f in files.items():
            recs, bad = parse(f)
            agg = collections.defaultdict(list); unk = collections.Counter()
            for r in recs:
                if r['course'] != course:
                    continue
                key = name2key.get(norm(' '.join(r['inst'])))
                if not key:
                    unk[' '.join(r['inst'])[:60]] += 1; continue
                agg[(key, ' '.join(r['quota']), ' '.join(r['cat']).replace('- ', '-'))].append(r['air'])
            served = {(r[0], r[2], r[3]): r for r in rows_all if r[4] == rk}
            mism = []
            for k, r in served.items():
                a = agg.get(k)
                if not a or (max(a), min(a), len(a)) != (r[5], r[6], r[7]):
                    mism.append([k, r[5:], (max(a), min(a), len(a)) if a else None])
            extra = [k for k in agg if k not in served]
            out[f'{course}-{rk}'] = {'records': len([r for r in recs if r['course'] == course]), 'bad_lines': bad, 'served': len(served),
                                    'printed_groups': len(agg), 'mismatch': len(mism), 'mism_ex': mism[:5], 'extra_groups': extra[:5],
                                    'unmatched_inst': dict(unk.most_common(5)), 'printed_cats': sorted({k[2] for k in agg})}
    print(json.dumps(out, indent=1, default=str))


main()
