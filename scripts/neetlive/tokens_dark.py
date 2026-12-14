"""TEST-ONLY tooling (NeetLive Phase 13, REQ-145 / 147 / 149 / Q-30 / Q-31 / JRN-129 / 134): dark tokens vs docs/neetlive/06_BRAND.md §3 "Dark mode".
  snapshot: python3 scripts/neetlive/tokens_dark.py snapshot -> memory/neetlive/tokens_dark_before.json (effective JeeLive dark values + the light block)
  check:    python3 scripts/neetlive/tokens_dark.py          -> differences, unchanged groups, light block unchanged, contrast; writes the dark section of TOKENS.md
The guide names roles, not tokens: ROLES maps each role to the tokens that carry it; the value is read from the guide table itself. Exit 1 when anything is off."""
import json, re, sys
from pathlib import Path

sys.argv += [] if len(sys.argv) > 1 else ['check']
SRC = Path('/app/scripts/neetlive/tokens.py').read_text().replace('sys.exit(main())', '')
T = {}; exec(compile(SRC, 'tokens.py', 'exec'), T)  # reuse block / rgb / ratio / KEEP without running its main
APP, IDX, VIB, GUIDE = Path('/app/frontend/src/app-theme.css'), Path('/app/frontend/src/index.css'), Path('/app/frontend/src/vibrant-ui.css'), Path('/app/docs/neetlive/06_BRAND.md')
SNAP, DOC = Path('/app/memory/neetlive/tokens_dark_before.json'), Path('/app/memory/neetlive/TOKENS.md')
SEL = ':root.dark:not(.exam-light)'  # same weight as the JeeLive dark layer in vibrant-ui.css; app-theme.css loads after it
ROLES = {'Page ground': ['--page', '--surface-page', '--hero-dark', '@--background'], 'Card': ['--surface-card', '@--card', '@--popover'],
         'Raised card, hover': ['--card-alt', '--surface-alt', '@--muted', '@--secondary', '@--accent'],
         'Body text': ['--ink', '--text', '@--foreground', '@--card-foreground', '@--popover-foreground', '@--secondary-foreground', '@--accent-foreground'],
         'Muted text': ['--text-muted', '@--muted-foreground'], 'Brand text, active tab text': ['--brand-text'],
         'Links': ['--focus-ring', '--ui-blue', '--ui-cyan', '--learn-blue', '--learn-maroon', '@--ring'],
         'Wrong / danger text': ['--danger', '--ui-red', '--learn-red'], 'Correct': ['--ui-green', '--learn-green'], 'Orange (live, streak)': ['--warning', '--ui-amber', '--learn-amber']}
BUTTON = {'--blue': '#2350D9', '@--primary': '225 72% 49%', '--brand-hover': '#1F48C9', '--brand-active': '#1C3FB7', '--on-brand': '#FFFFFF', '@--primary-foreground': '0 0% 100%'}
INDEX_DARK = ['--background', '--foreground', '--card', '--card-foreground', '--popover', '--popover-foreground', '--secondary', '--secondary-foreground',
              '--muted', '--muted-foreground', '--accent', '--accent-foreground', '--ring']


def hsl(hexv):
    import colorsys
    r, g, b = (int(hexv[i:i + 2], 16) / 255 for i in (1, 3, 5)); h, l, s = colorsys.rgb_to_hls(r, g, b)
    return f'{round(h * 360)} {round(s * 100)}% {round(l * 100)}%'


def guide():
    g = GUIDE.read_text(); sec = g[g.index('### Dark mode'):g.index('### Featured dark cards')]
    out = {}
    for cells in re.findall(r'^\|(.+)\|\s*$', sec, re.M):
        c = [x.strip() for x in cells.split('|')]
        if c[0] in ROLES:
            v = re.search(r'#[0-9A-Fa-f]{6}', c[1]).group(0).upper()
            for t in ROLES[c[0]]:
                out[t] = hsl(v) if t.startswith('@') else v
    out.update({t: '#A9E0D9' for t in ROLES['Brand text, active tab text']})  # owner change 9 Dec (Phase 16.1): dark brand text = Teal 200
    return {**out, **BUTTON}


def blk(path, sel):
    return {k: v.strip() for k, v in T['block'](path.read_text(), sel).items()}


def effective():  # JeeLive layers in load order: vibrant-ui.css dark blocks, then app-theme.css
    v = VIB.read_text(); eff = {}
    for sel in (':root.dark:not(.exam-light)', ':root, :root.dark, :root.dark:not(.exam-light), :root.exam-light'):
        eff.update({k: x.strip() for k, x in T['block'](v, sel).items()})
    eff.update(blk(APP, SEL))
    part = APP.read_text().split('NeetLive meaning tokens (Phase 14')[1]
    eff.update({k: v.strip() for k, v in re.findall(r'(--[\w-]+):([^;]+);', re.search(r':root\.dark:not\(\.exam-light\) \{([^}]*)\}', part).group(1))})
    for _ in range(4):  # since Phase 15 the JeeLive layer may point at NeetLive tokens: resolve var(--x)
        eff = {k: (eff.get(re.match(r'var\((--[\w-]+)\)', v).group(1), v) if re.fullmatch(r'var\((--[\w-]+)\)', v) else v) for k, v in eff.items()}
    return eff


def tok(cur, t):
    return cur.get(t[1:] if t.startswith('@') else t, '')


def main():
    cur = {'dark': effective(), 'app_dark': blk(APP, SEL), 'index_dark': blk(IDX, ':root.dark'), 'light': blk(APP, ':root.light')}
    if sys.argv[1] == 'snapshot':
        SNAP.write_text(json.dumps(cur, indent=1)); print('snapshot', {k: len(v) for k, v in cur.items()}); return 0
    before, want, d = json.loads(SNAP.read_text()), guide(), cur['dark']
    diffs = [(t, tok(d, t), v) for t, v in want.items() if T['norm'](tok(d, t)) != T['norm'](v)]
    idiffs = [(t, cur['index_dark'].get(t), want['@' + t]) for t in INDEX_DARK if '@' + t in want and T['norm'](cur['index_dark'].get(t, '')) != T['norm'](want['@' + t])]
    kept = [t for t in before['dark'] if T['KEEP'].match(t) and d.get(t) != before['dark'][t]]
    light = [t for t in set(before['light']) | set(cur['light']) if before['light'].get(t) != cur['light'].get(t) and t not in ('--accent', '--line', '--brand-line', '--surface-alt', '--brand-soft')]  # owner change 16.1 allowed
    names = sorted(set(before['dark']) - set(d))
    pairs = [(t, s, 4.5) for t in ('--ink', '--text', '--text-muted', '--brand-text', '--focus-ring', '--ui-blue', '--danger', '--ui-green', '--warning', '--success', '--review')
             for s in ('--page', '--surface-card', '--card-alt')]
    pairs += [('--brand-text', '--brand-soft', 4.5), ('--danger', '--danger-soft', 4.5), ('--warning', '--warning-soft', 4.5), ('--success', '--success-soft', 4.5),
              ('--on-brand', '--blue', 4.5), ('--on-brand', '--brand-hover', 4.5), ('--on-brand', '--brand-active', 4.5), ('--page', '--warning', 4.5),
              ('--text-muted-2', '--page', 3.0), ('--text-muted-2', '--surface-card', 3.0)]
    rows, bad = [], 0
    for t, s, need in pairs:
        r = T['ratio'](d[t], d[s]); ok = r >= need; bad += not ok
        rows.append(f'| `{t}` {d[t]} | `{s}` {d[s]} | {r:.2f} : 1 | {need} | {"ok" if ok else "BELOW"} |')
    bad += len(diffs) + len(idiffs) + len(kept) + len(light) + len(names)
    lines = ['', '<!-- dark -->', '# NeetLive tokens (dark) — Phase 13, 9 Dec 2026', '',
             f'Generated by `scripts/neetlive/tokens_dark.py`: the effective dark layer (vibrant-ui.css JeeLive dark blocks, then `{SEL}` in app-theme.css, which loads after it) and `index.css` `:root.dark`, against 06 §3 "Dark mode" (roles mapped to tokens below; the value is read from the guide table).', '',
             f'Differences from 06 §3: **{len(diffs)}** · index.css dark base differences: {len(idiffs)} · token names lost: {len(names)} · success / review / fonts / radius / spacing / motion changed: {len(kept)} · light block changed since Phase 12: {len(light)}', '',
             '| Guide role | Token | JeeLive dark (before) | NeetLive dark (now) |', '|---|---|---|---|']
    for role, ts in list(ROLES.items()) + [('Primary button (Royal Blue 600, white text)', list(BUTTON))]:
        for t in ts:
            lines.append(f'| {role} | `{t.lstrip("@")}`{" (hsl)" if t.startswith("@") else ""} | {tok(before["dark"], t) or "—"} | {tok(d, t)} |')
    chosen = sorted(t for t in cur['app_dark'] if t not in {x.lstrip('@') for x in want})
    lines += ['', 'Not in the guide table, set to fit the navy ground (checked below): ' + ', '.join(f'`{t}` {cur["app_dark"][t]}' for t in chosen) + '.',
              '`--success*` and `--review*` keep their JeeLive dark values (REQ-149); the "correct #34D399" of the guide is `--ui-green` / `--learn-green` and the analysis `--a-good` (already #34D399).',
              '', '## Contrast of text-token pairs (dark)', '', '| Text | Ground | Contrast | Needs | |', '|---|---|---|---|---|'] + rows
    lines += ['', 'Body pairs need 4.5 : 1; `--text-muted-2` (small hint, large / non-body) 3 : 1. Hard-coded colours in component CSS stay on FIX_LIST (Phases 14–18).']
    doc = DOC.read_text(); doc = doc.split('\n<!-- dark -->')[0].rstrip('\n') + '\n'
    DOC.write_text(doc + '\n'.join(lines) + '\n')
    print('diffs', diffs); print('index diffs', idiffs); print('names lost', names); print('kept changed', kept); print('light changed', light)
    print('contrast below', [r for r in rows if 'BELOW' in r]); print('bad', bad)
    return 1 if bad else 0


sys.exit(main())
