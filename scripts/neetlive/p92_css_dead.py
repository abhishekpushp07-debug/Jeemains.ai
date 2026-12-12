"""TEST-ONLY Phase 92 pocket "CSS purge": rules in OUR OWN src/**/*.css that can never match, because no source can ever produce their class.
A class counts as USED if:
  - its exact token appears anywhere in frontend/src (JS / JSON / HTML), public/index.html, frontend/scripts, backend/tejas/*.py
    (server-made HTML), or the BUILT JS bundle (P92_BUILD, default /tmp/p92_build: every library that runs in the browser, e.g. katex, recharts);
  - or any dash-prefix of it appears as a string fragment ending in '-' (dynamic names like `tone-${x}`, 'tone-' + x);
  - or it starts with '-' or contains an escape (Tailwind utilities: Tailwind only emits what the content uses).
A rule is DEAD only if EVERY selector in its list has at least one unused class outside :not() / :is() / :where() / :has(); rules without classes are always kept. Library CSS is never touched. --apply cuts each dead rule's exact bytes (nothing else is re-written).
Run:  python scripts/neetlive/p92_css_dead.py            (report)
      python scripts/neetlive/p92_css_dead.py --apply    (rewrite the src CSS files without the dead rules; byte-exact otherwise)
      python scripts/neetlive/p92_css_dead.py --check    (exit 1 if any dead rule is back: the guard)"""
import glob, json, os, re, sys
import tinycss2

SRC = '/app/frontend/src'
texts = []
for root, _, fs in os.walk(SRC):
    for f in fs:
        if f.endswith(('.js', '.jsx', '.ts', '.tsx', '.json', '.html')):
            texts.append(open(os.path.join(root, f), errors='replace').read())
texts.append(open('/app/frontend/public/index.html').read())
texts += [open(f, errors='replace').read() for f in glob.glob('/app/frontend/scripts/*.js') + glob.glob('/app/backend/tejas/**/*.py', recursive=True)]
# every library that can run in the browser is in the built bundle (katex, recharts, radix, sonner ... make their own class names)
BUILT = os.environ.get('P92_BUILD', '/tmp/p92_build')
texts += [open(f, errors='replace').read() for f in glob.glob(BUILT + '/static/js/*.js')]
assert len(glob.glob(BUILT + '/static/js/*.js')) > 20, 'needs a production build in ' + BUILT
BLOB = '\n'.join(texts)
TOK = set(re.findall(r'[A-Za-z_][\w-]*', BLOB))
FRAG = set(re.findall(r'([A-Za-z_][\w-]*-)(?:\$\{|[\'"`]\s*\+|[\'"`]\s*\))', BLOB)) | set(re.findall(r'[\'"`]([A-Za-z_][\w-]*-)[\'"`]', BLOB))


def used(c):
    if c.startswith('-') or '\\' in c or c in TOK:
        return True
    parts = c.split('-')
    return any('-'.join(parts[:i]) + '-' in FRAG for i in range(1, len(parts)))


def strip_functional(sel):
    out, i, n = [], 0, len(sel)
    while i < n:
        m = re.match(r':(?:not|is|where|has|matches|-webkit-any|-moz-any)\(', sel[i:])
        if m:
            depth, j = 1, i + m.end()
            while j < n and depth:
                depth += {'(': 1, ')': -1}.get(sel[j], 0); j += 1
            i = j; continue
        if sel[i] == '[':   # attribute selectors ([href$=".pdf"]) hold no class
            j = sel.find(']', i)
            i = n if j < 0 else j + 1; continue
        out.append(sel[i]); i += 1
    return ''.join(out)


def dead_rule(r):
    sel = tinycss2.serialize(r.prelude).strip()
    parts = [s.strip() for s in sel.split(',') if s.strip()]
    if not parts:
        return False
    for p in parts:
        p = strip_functional(p)   # a class inside :not() / :is() / :where() / :has() never makes a selector impossible: only the compound's own classes count
        cs = re.findall(r'\.((?:\\.|[\w-])+)', p)
        if not cs or all(used(c) for c in cs):
            return False
    return True


def rule_end(raw, start):
    """Offset just past the rule's closing brace (strings and comments skipped)."""
    i, depth, n = start, 0, len(raw)
    while i < n:
        ch = raw[i]
        if raw.startswith('/*', i):
            i = raw.index('*/', i + 2) + 2; continue
        if ch in '"\'':
            j = i + 1
            while raw[j] != ch:
                j += 2 if raw[j] == '\\' else 1
            i = j + 1; continue
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError('unbalanced rule at %d' % start)


def spans(raw, nodes, out, where, offs):
    for r in nodes:
        if r.type == 'qualified-rule' and dead_rule(r):
            st = offs[r.source_line - 1] + r.source_column - 1
            out.append({'file': where, 'selector': tinycss2.serialize(r.prelude).strip()[:160], 'start': st, 'end': rule_end(raw, st)})
        elif r.type == 'at-rule' and r.content and r.lower_at_keyword in ('media', 'supports', 'layer', 'container'):
            spans(raw, tinycss2.parse_rule_list(r.content, skip_comments=True, skip_whitespace=True), out, where, offs)


def cut(raw, found):
    """Remove each dead rule's exact bytes plus the line break after it when the rule sat alone on its line(s)."""
    for d in sorted(found, key=lambda d: -d['start']):
        st, en = d['start'], d['end']
        ls = raw.rfind('\n', 0, st) + 1
        le = raw.find('\n', en)
        le = len(raw) if le < 0 else le
        if raw[ls:st].strip() == '' and raw[en:le].strip() == '':
            st, en = ls, min(len(raw), le + 1)
        raw = raw[:st] + raw[en:]
    return raw


def files():
    return sorted(f for f in glob.glob(SRC + '/**/*.css', recursive=True) if '/components/ui/' not in f)


if __name__ == '__main__':
    found, changed = [], 0
    for f in files():
        raw = open(f).read()
        offs, o = [], 0
        for line in raw.split('\n'):
            offs.append(o); o += len(line) + 1
        out = []
        spans(raw, tinycss2.parse_stylesheet(raw, skip_comments=True, skip_whitespace=True), out, os.path.relpath(f, SRC), offs)
        for d in out:
            d['bytes'] = d['end'] - d['start']
        if out:
            found += out
            if '--apply' in sys.argv:
                open(f, 'w').write(cut(raw, out)); changed += 1
    by = {}
    for d in found:
        by.setdefault(d['file'], [0, 0]); by[d['file']][0] += 1; by[d['file']][1] += d['bytes']
    print(f"dead rules {len(found)} · {sum(d['bytes'] for d in found) / 1024:.1f} kB in {len(by)} files" + (f' · rewritten {changed}' if changed else ''))
    for f, (n, b) in sorted(by.items(), key=lambda x: -x[1][1])[:40]:
        print(f'  {f:45} {n:4} rules {b / 1024:6.1f} kB')
    json.dump(found, open('/tmp/p92_css_dead.json', 'w'), indent=0)
    if '--check' in sys.argv:
        print('CSS DEAD CHECK', 'PASS' if not found else 'FAIL')
        sys.exit(1 if found else 0)
