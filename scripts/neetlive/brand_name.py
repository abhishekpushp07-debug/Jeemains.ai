"""NeetLive Phase 20 (REQ-191, JRN-171): the brand-NAME pass. Rendered JeeLive brand names in strings / JSX text -> NeetLive; identifiers,
env names, headers, comments and the MACHINE JeeLive defaults are left. JEE exam words are not touched (Phase 31).
python3 scripts/neetlive/brand_name.py scan     -> rendered brand-name hits left (exit 1 if any)
python3 scripts/neetlive/brand_name.py apply    -> rewrite them, update memory/neetlive/COPY_LEDGER.csv"""
import csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP_FILES = ('brand_palette.py', 'required_config.py', 'phone.py', 'rapid_fire_link.py', 'lib/theme.js')  # JeeLive meant literally / identifiers only
NAME = re.compile(r'JEELIVE\.AI|JeeLive\.ai|Jeelive\.ai|jeelive\.ai|JEELIVE(?![_A-Z]*[_][A-Z])|JeeLive(?!-[A-Z][a-z]+-)')
IDENT = re.compile(r'JEELIVE_[A-Z]|X-JeeLive|JEELIVE\s*=|JEELIVE\[|JEELIVE\b(?=\))|in JEELIVE\b|jeelive-[a-z](?![\w${}.-]*\.(?:pdf|zip|xlsx|csv|png|json)\b)')
STR = re.compile(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`|>[^<>{}\n]+<")
REPL = [('JEELIVE.AI', 'NeetLive.ai'), ('JeeLive.ai', 'NeetLive.ai'), ('Jeelive.ai', 'NeetLive.ai'), ('jeelive.ai', 'neetlive.ai'), ('JEELIVE', 'NeetLive'), ('JeeLive', 'NeetLive')]
JEE = re.compile(r'\bJEE\b|JEE Main|BITSAT|COMEDK')


def files():
    for base, pats in (('frontend/src', ('*.js', '*.json')), ('frontend/public', ('*.html', '*.json')), ('backend/tejas', ('*.py',)), ('backend', ('server.py',))):
        for pat in pats:
            for p in sorted((ROOT / base).rglob(pat) if base != 'backend' else (ROOT / base).glob(pat)):
                rel = str(p.relative_to(ROOT))
                if '.test.' in rel or '/tests/' in rel or 'node_modules' in rel or any(rel.endswith(s) for s in SKIP_FILES):
                    continue
                yield p, rel


def fix(s):
    def one(m):
        t = m.group(0)
        if IDENT.search(t) and not re.search(r'JEELIVE\.AI|JeeLive\.ai', t):
            return t
        for a, b in REPL:
            t = re.sub(re.escape(a) + (r'(?![_A-Z]*_[A-Z])' if a == 'JEELIVE' else ''), b, t)
        return t
    return STR.sub(one, s)


def run(apply):
    hits = []
    for p, rel in files():
        lines = p.read_text().split('\n'); changed = False
        for i, line in enumerate(lines):
            st = line.strip()
            if st.startswith(('//', '#', '*', '/*', '"""')) or not NAME.search(line):
                continue
            new = fix(line)
            if new != line:
                hits.append((rel, i + 1, line.strip()[:120], new.strip()[:120]))
                if apply:
                    lines[i] = new; changed = True
        if changed:
            p.write_text('\n'.join(lines))
    return hits


def ledger():
    p = ROOT / 'memory/neetlive/COPY_LEDGER.csv'
    rows = list(csv.DictReader(p.open())); n = 0
    for r in rows:
        if re.search(r'JEELIVE|JeeLive|jeelive\.ai', r['text']):
            r['text'] = fix(r['text']) if r['text'][:1] not in '<"\'' else r['text']
            for a, b in REPL:
                r['text'] = r['text'].replace(a, b)
            if not JEE.search(r['text']):
                r['phase'] = '20 done'
            n += 1
    with p.open('w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    return n


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'scan'
    h = run(mode == 'apply')
    for r in h[:200]:
        print(f'{r[0]}:{r[1]}  {r[2]}' + (f'\n      -> {r[3]}' if mode == 'apply' else ''))
    print(('changed' if mode == 'apply' else 'left'), len(h))
    if mode == 'apply':
        print('ledger rows updated', ledger())
    sys.exit(1 if (mode == 'scan' and h) else 0)
