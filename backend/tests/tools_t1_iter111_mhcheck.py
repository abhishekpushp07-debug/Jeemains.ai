# T1 iter111: independent MH check (poppler layout, per-page header 'Quota'/'Code' x positions). Prints no candidate data.
import json, re, sys, collections, requests, os
from dotenv import load_dotenv
load_dotenv('/app/frontend/.env')
B = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api/rank/neet/state'
REC = re.compile(r'^\s+(\d+)\s+(\d+)\s+(\d{10})\s+(\d{9})\s')
CODE = re.compile(r'(\d{4}):')
FILES = {'R2': '/tmp/mhR2.txt', 'R3': '/tmp/mhR3.txt', 'S1': '/tmp/mhS1.txt', 'S2': '/tmp/mhS2.txt', 'S3': '/tmp/mhS3.txt'}


def parse(path):
    agg = collections.defaultdict(list); qx = None; nosel = 0; seats = collections.Counter()
    for ln in open(path).read().split('\n'):
        m = re.search(r'Quota\s+Code', ln)
        if m:
            qx = m.start(); continue
        if not REC.match(ln):
            continue
        air = int(REC.match(ln).group(2))
        c = CODE.search(ln)
        if not c:
            nosel += 1; continue
        raw = ln[qx - 3:c.start()]
        if ln[qx - 4] != ' ':  # a Cat. word crossing into the band: drop its tail
            raw = raw.split(' ', 1)[1] if ' ' in raw else ''
        seat = re.sub(r'\s*\((EMR|EMD)\)', '', re.sub(r'\s+', ' ', raw)).strip()
        agg[(c.group(1), seat)].append(air)
    return agg, nosel


def main():
    served = collections.defaultdict(dict)
    for course in ('MBBS', 'BDS'):
        d = requests.get(B, params={'state': 'MH', 'course': course}, timeout=30).json()
        for rk in [r['key'] for r in d['rounds']]:
            for r in requests.get(B, params={'state': 'MH', 'course': course, 'round': rk}, timeout=30).json()['rows']:
                k = (r[0], r[3])
                assert k not in served[rk], ('dup', rk, k)
                served[rk][k] = r
    out = {}
    for rk, f in FILES.items():
        agg, nosel = parse(f)
        s = served[rk]
        mism = [[k, s[k][5:], (max(agg[k]), min(agg[k]), len(agg[k])) if k in agg else None] for k in s
                if k not in agg or (max(agg[k]), min(agg[k]), len(agg[k])) != tuple(s[k][5:])]
        extra = [k for k in agg if k not in s]
        out[rk] = {'served': len(s), 'printed_groups': len(agg), 'printed_records': sum(map(len, agg.values())), 'no_selection_lines': nosel,
                   'mismatch': len(mism), 'mism_ex': mism[:5], 'extra': extra[:8], 'quotas_served': sorted({r[2] for r in s.values()}),
                   'printed_seats_not_served_cats': sorted({k[1] for k in agg} - {k[1] for k in s})[:10]}
    print(json.dumps(out, indent=1, default=str))


main()
