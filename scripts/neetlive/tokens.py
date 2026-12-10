"""TEST-ONLY tooling (NeetLive Phase 12, REQ-137..142 / Q-30 / Q-31 / JRN-122..125): light tokens vs docs/neetlive/06_BRAND.md §3.
  snapshot: python3 scripts/neetlive/tokens.py snapshot   -> memory/neetlive/tokens_before.json (every custom property of both files)
  check:    python3 scripts/neetlive/tokens.py            -> differences vs 06 §3, name diff, unchanged groups, contrast; writes memory/neetlive/TOKENS.md
Exit code 1 when anything is off."""
import colorsys, json, re, sys
from pathlib import Path

APP, IDX = Path('/app/frontend/src/app-theme.css'), Path('/app/frontend/src/index.css')
GUIDE = Path('/app/docs/neetlive/06_BRAND.md')
SNAP = Path('/app/memory/neetlive/tokens_before.json')
DOC = Path('/app/memory/neetlive/TOKENS.md')
KEEP = re.compile(r'^--(success|review|font|radius|app-radius|ui-radius|text-(xs|sm|base|lg|xl|\dxl)|space|z|motion|ease|dur|leading|tracking)')
ROLE = {'--primary': 'action (shadcn)', '--ring': 'focus ring (shadcn)', '--accent': 'warm ground (shadcn)', '--secondary': 'soft ground (shadcn)',
        '--destructive': 'wrong / danger (shadcn)', '--blue': 'brand action colour', '--brand-text': 'brand text / links', '--brand-hover': 'action hover',
        '--brand-active': 'action pressed', '--brand-soft': 'warm grouping ground', '--brand-line': 'warm grouping line', '--focus-ring': 'keyboard focus',
        '--on-brand': 'text on action', '--hero-dark': 'dark stage', '--surface-alt': 'soft page ground', '--line': 'lines', '--ink': 'body text',
        '--text': 'body text', '--text-muted': 'secondary text', '--danger': 'wrong', '--danger-soft': 'wrong ground', '--danger-line': 'wrong line',
        '--warning': 'now / live / streak', '--warning-soft': 'now ground', '--ui-blue': 'ui accent', '--ui-red': 'ui wrong', '--ui-cyan': 'ui accent 2',
        '--ui-green': 'ui correct', '--ui-amber': 'ui now', '--learn-maroon': 'learn accent', '--learn-blue': 'learn accent', '--shadow-tint': 'shadow'}


def block(css, selector):
    m = re.search(re.escape(selector) + r'\s*\{([^}]*)\}', css)
    return dict(re.findall(r'(--[\w-]+)\s*:\s*([^;]+);', m.group(1))) if m else {}


def current():
    a, i = APP.read_text(), IDX.read_text()
    return {'app': {k: v.strip() for k, v in block(a, ':root.light').items()}, 'index': {k: v.strip() for k, v in block(i, ':root').items()}}


OWNER_16_1 = {'app': {'--accent': '171 47% 88%', '--surface-alt': '#F4FBFA', '--brand-soft': '#E9F7F5', '--brand-line': '#A9E0D9', '--line': '#DCEBE8'}, 'index': {'--accent': '171 47% 88%'}}


def guide():
    g = GUIDE.read_text()
    sec = g[g.index('## 3. The tokens'):g.index('### Dark mode')]
    light, base = sec.split('### `frontend/src/index.css`')
    out = {}
    for name, part in (('app', light), ('index', base)):
        rows = {}
        for cells in re.findall(r'^\|(.+)\|\s*$', part, re.M):
            c = [x.strip() for x in cells.split('|')]
            names = re.findall(r'`(--[\w-]+)`', c[0])
            new = re.findall(r'`([^`]+)`', c[2]) if len(c) > 2 else []
            if not names or not new or '*' in c[0]:
                continue
            for n in names:
                rows[n] = new[0]
        if name == 'app':  # one row lists five ui tokens with five values
            for t, v in re.findall(r'`(--ui-[a-z]+) (#[0-9A-Fa-f]{6})`', part):
                rows[t] = v
        out[name] = rows
    for name, vals in OWNER_16_1.items():  # owner change 9 Dec (06 §0 note): baby pink → faded teal
        for t, v in vals.items():
            if t in out[name]:
                out[name][t] = v
    return out


def norm(v):
    return re.sub(r'\s+', ' ', v.strip().lower())


def rgb(v, base='#FFFFFF'):
    v = v.strip()
    if v.startswith('#'):
        return tuple(int(v[i:i + 2], 16) / 255 for i in (1, 3, 5))
    m = re.fullmatch(r'(\d+(?:\.\d+)?) (\d+(?:\.\d+)?)% (\d+(?:\.\d+)?)%', v)
    if m:
        h, s, l = float(m[1]) / 360, float(m[2]) / 100, float(m[3]) / 100
        return colorsys.hls_to_rgb(h, l, s)
    raise ValueError(v)


def lum(c):
    f = lambda x: x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = map(f, c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = sorted((lum(rgb(a)), lum(rgb(b))), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def main():
    cur = current()
    if sys.argv[1:] == ['snapshot']:
        SNAP.write_text(json.dumps(cur, indent=1)); print('snapshot', {k: len(v) for k, v in cur.items()}); return 0
    before, want, bad, lines = json.loads(SNAP.read_text()), guide(), 0, []
    diffs = [(f, t, cur[f].get(t), v) for f in want for t, v in want[f].items() if norm(cur[f].get(t, '')) != norm(v)]
    names = {f: (sorted(set(before[f]) - set(cur[f])), sorted(set(cur[f]) - set(before[f]))) for f in cur}
    stray = [(f, t) for f in cur for t in cur[f] if t in before[f] and cur[f][t] != before[f][t] and t not in want[f]]
    kept = [(f, t) for f in cur for t in before[f] if KEEP.match(t) and cur[f].get(t) != before[f][t]]
    exam = bool(re.search(r'\.exam-color-neet-ug\s*\{\s*--exam-colour:\s*#2350D9;?\s*\}', APP.read_text()))
    a = cur['app']
    # body text and links on every light ground; status / learn text on page, card and soft page ground (on baby pink only as advice)
    pairs = [(t, s, 4.5) for t in ('--ink', '--text', '--text-muted', '--brand-text', '--blue') for s in ('--page', '--surface-card', '--surface-alt', '--card-alt', '--brand-soft')]
    pairs += [(t, s, 4.5) for t in ('--danger', '--warning', '--success', '--review', '--learn-maroon', '--learn-blue') for s in ('--page', '--surface-card', '--surface-alt', '--card-alt')]
    advice = [(t, '--brand-soft') for t in ('--danger', '--warning', '--success', '--review')]
    pairs += [('--danger', '--danger-soft', 4.5), ('--warning', '--warning-soft', 4.5), ('--success', '--success-soft', 4.5), ('--review', '--review-soft', 4.5),
              ('--on-brand', '--blue', 4.5), ('--on-brand', '--brand-hover', 4.5), ('--on-brand', '--brand-active', 4.5), ('--text-muted-2', '--page', 3.0)]
    rows = []
    for t, s, need in pairs:
        r = ratio(a[t], a[s]); ok = r >= need; bad += not ok
        rows.append(f'| `{t}` {a[t]} | `{s}` {a[s]} | {r:.2f} : 1 | {need} | {"ok" if ok else "BELOW"} |')
    for t, s, need in (('--primary-foreground', '--primary', 4.5),):
        r = ratio(a[t], a[s]); bad += r < need; rows.append(f'| `{t}` {a[t]} (hsl) | `{s}` {a[s]} (hsl) | {r:.2f} : 1 | {need} | {"ok" if r >= need else "BELOW"} |')
    ix = cur['index']
    r = ratio(ix['--primary-foreground'], ix['--primary']); bad += r < 4.5
    rows.append(f'| index `--primary-foreground` | index `--primary` {ix["--primary"]} | {r:.2f} : 1 | 4.5 | {"ok" if r >= 4.5 else "BELOW"} |')
    bad += len(diffs) + sum(len(x) + len(y) for x, y in names.values()) + len(stray) + len(kept) + (not exam)
    lines += ['# NeetLive tokens (light) — Phase 12, 9 Dec 2026', '', 'Generated by `scripts/neetlive/tokens.py` from `frontend/src/app-theme.css` (`:root.light`) and `frontend/src/index.css` (`:root`) against docs/neetlive/06_BRAND.md §3. Dark tokens: the section below (Phase 13, scripts/neetlive/tokens_dark.py).', '',
              f'Differences from 06 §3: **{len(diffs)}** · names removed / added: {sum(len(x) for x, _ in names.values())} / {sum(len(y) for _, y in names.values())} · other tokens changed: {len(stray)} · success / review / fonts / radius / spacing / type / z / motion changed: {len(kept)} · `.exam-color-neet-ug`: {"present" if exam else "MISSING"}', '',
              '| File | Token | JeeLive (before) | NeetLive (now) | Role |', '|---|---|---|---|---|']
    for f in ('app', 'index'):
        for t in want[f]:
            lines.append(f'| {"app-theme.css" if f == "app" else "index.css"} | `{t}` | {before[f].get(t, "—")} | {cur[f].get(t, "—")} | {ROLE.get(t, "")} |')
    lines += ['', '## Contrast of text-token pairs (light)', '', '| Text | Ground | Contrast | Needs | |', '|---|---|---|---|---|'] + rows
    lines += ['', '### Advice only (status text on the baby-pink grouping ground; not a body-text pair)', '', '| Text | Ground | Contrast | |', '|---|---|---|---|']
    lines += [f'| `{t}` {a[t]} | `{g}` {a[g]} | {ratio(a[t], a[g]):.2f} : 1 | {"ok" if ratio(a[t], a[g]) >= 4.5 else "use bold / large or a white chip"} |' for t, g in advice]
    lines += ['', 'Notes: `--text-muted-2` is the small-hint token (not in 06 §3, unchanged); it is checked at 3 : 1 (large / non-body). Hard-coded colours in component CSS / JS are not tokens: they stay JeeLive red until Phases 14–18.']
    old = DOC.read_text() if DOC.exists() else ''
    DOC.write_text('\n'.join(lines) + '\n' + ('\n<!-- dark -->' + old.split('\n<!-- dark -->', 1)[1] if '\n<!-- dark -->' in old else ''))
    print('diffs', diffs[:40]); print('names removed/added', names); print('other changed', stray); print('kept-group changed', kept); print('exam class', exam)
    print('contrast below', [r for r in rows if 'BELOW' in r]); print('bad', bad)
    return 1 if bad else 0


sys.exit(main())
