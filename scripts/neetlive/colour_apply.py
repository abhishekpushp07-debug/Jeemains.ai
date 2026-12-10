"""TEST-ONLY tooling (NeetLive Phase 15, REQ-159 / JRN-142): put the mapped token in place of each Phase 15 colour literal, one file per run.
  python3 scripts/neetlive/colour_apply.py apply <file>   -> rewrites the file (literal -> var(--token) / color-mix(...)); prints counts
  python3 scripts/neetlive/colour_apply.py check [file]   -> re-scan: Phase 15 literals left that are not "kept" (exit 1 if any); writes memory/neetlive/COLOUR_KEPT_P15.csv
The literal -> token choice follows the COLOUR_MAP class and the property (text / ground / line / glow). Kept (not replaced, reason recorded):
white and greys (06 §5 "keep"), correct green and review violet (kept meanings), third-party marks, data scales without a subject token,
black / dark shadows (depth), BITSAT / COMEDK / Rapid Fire selectors (never rendered), and JeeLive token-layer slots that the NeetLive token
blocks already override in both themes (those declarations are removed instead: dead values)."""
import csv, importlib.util, re, sys
from pathlib import Path

spec = importlib.util.spec_from_file_location('cm', '/app/scripts/neetlive/colour_map.py'); cm = importlib.util.module_from_spec(spec); spec.loader.exec_module(cm)
import os
PHASE = os.environ.get('NL_PHASE', '15')
ROOT = Path('/app'); KEPT = ROOT / f'memory/neetlive/COLOUR_KEPT_P{PHASE}.csv'
SKIP_SEL = re.compile(r'bitsat|comedk|rapid|quiz|xb-', re.I)
SHADOW = re.compile(r'shadow|filter', re.I)
APP = (ROOT / 'frontend/src/app-theme.css').read_text()


def nl_names():
    t = {}; exec(compile((ROOT / 'scripts/neetlive/tokens.py').read_text().replace('sys.exit(main())', ''), 'tokens.py', 'exec'), t)
    a = (ROOT / 'frontend/src/app-theme.css').read_text()
    return set(t['block'](a, ':root.light')) & set(t['block'](a, ':root.dark:not(.exam-light)'))


NL = nl_names()
PREFER = ['--page', '--surface-card', '--card-alt', '--blue', '--brand-text', '--brand-hover', '--brand-active', '--soft-200', '--blue-on-dark', '--danger-on-dark', '--brand-soft', '--brand-line',
          '--danger', '--danger-soft', '--warning', '--ui-amber', '--ink', '--text-muted', '--line', '--hero-dark', '--chip-library', '--chip-scheduled-soft']


def value_maps():  # NeetLive token values per theme: a literal that already is a NeetLive value keeps it through its token
    t = {}; exec(compile((ROOT / 'scripts/neetlive/tokens.py').read_text().replace('sys.exit(main())', ''), 'tokens.py', 'exec'), t)
    a = (ROOT / 'frontend/src/app-theme.css').read_text(); part = a.split('NeetLive meaning tokens (Phase 14')[1]
    light = {**t['block'](a, ':root.light'), **dict(re.findall(r'(--[\w-]+):([^;]+);', re.search(r':root \{([^}]*)\}', part).group(1)))}
    dark = {**t['block'](a, ':root.dark:not(.exam-light)'), **dict(re.findall(r'(--[\w-]+):([^;]+);', re.search(r':root\.dark:not\(\.exam-light\) \{([^}]*)\}', part).group(1)))}
    out = []
    for m in (light, dark):
        d = {}
        for n in PREFER:
            v = (m.get(n) or '').strip().upper()
            if re.fullmatch(r'#[0-9A-F]{6}', v) and v not in d:
                d[v] = n
        out.append(d)
    return out


VLIGHT, VDARK = value_maps()
LAYER = re.compile(r'^(:root(\.dark|\.light|\.exam-light|\.dark:not\(\.exam-light\))?)(\s*,\s*:root(\.dark|\.light|\.exam-light|\.dark:not\(\.exam-light\))?)*$')


def keep_reason(r):
    sel, prop, cls, fam = r['selector_or_component'], r['property'], r['class'], r['family']
    if 'exam-color-neet-ug' in sel:
        return 'the NEET exam colour is the exact 06 §3 literal (checked by tokens.py)'
    if fam == 'blue':
        h_, l_, s_ = cm.colorsys.rgb_to_hls(*(int(r['hex'][i:i + 2], 16) / 255 for i in (1, 3, 5)))
        if s_ < 0.45 and l_ > 0.55:
            return 'pale grey-blue (silver / navy-family neutral on a dark card), kept as the value'
    if 'bold-exam-card' in sel and r['family'] in ('blue', 'grey', 'white'):
        return 'exam card silver-blue values on its own navy surface (already navy family), kept as the value'
    if prop.startswith('--text-muted'):
        return 'muted-text slot of a dark card: a neutral grey-blue (navy family), kept as the value'
    if r['file'].endswith('index.html'):
        return 'LOCAL literal: the pre-script first paint runs before any stylesheet, so no token exists yet (Phase 15 decision; dark = navy #0B122B)'
    if r['file'].endswith('exam-light.css'):
        return 'exam-light layer: never applied (lib/theme.js removes .exam-light on every theme change)'
    if r['file'].endswith('App.css') and prop == '--warning-soft' and sel == ':root':
        return 'JeeLive base slot: overridden in light (app-theme :root.light) and dark (vibrant-ui dark layer); the value is never shown'
    if re.search(r'(bitsat-look|bitsat-branches|rapidfire)\.css$', r['file']):
        return 'BITSAT / COMEDK / Rapid Fire sheet: never rendered for NEET (Phase 16 decision: skip)'
    if SKIP_SEL.search(sel):
        return 'BITSAT / COMEDK / Rapid Fire selector: never rendered for NEET (Phase 15 decision: skip)'
    if cls == 'third-party':
        return 'third-party mark colour'
    if prop.startswith('--') and LAYER.match(sel) and cls in ('correct', 'review', 'neutral') and fam not in ('white', 'grey'):
        return f'JeeLive token-layer slot {prop} (JeeLive value {r["literal"]}): the NeetLive token blocks set it later in the cascade in both themes, so this value is never shown'
    if prop.startswith('mask') or prop.startswith('-webkit-mask'):
        return 'mask alpha (only the transparency is used), not a colour'
    if fam == 'white':
        return 'white: 06 §5 keep'
    if fam == 'grey' or (cls == 'neutral' and fam not in ('black', 'dark') and not re.search(r'var\(--chip-', r['target'])):
        return 'neutral grey: 06 §5 keep (slate / greys)'
    if cls == 'correct' and not (PHASE != '15' and (prop or '').lower() in ('color', '-webkit-text-fill-color')):
        return 'correct green: kept meaning (06 §2 green = right)' + ('; a fill / edge carrying white words keeps its green (the palette uses --state-answered + ink)' if PHASE != '15' else '')
    if cls == 'review':
        return 'review violet: kept (06 §3)'
    if cls == 'data-chart' and not re.search(r'var\(--subj-[a-z]+\)', r['target']):
        return 'data scale (level / exam / category colour) shown with its label: kept until the chart work (Phase 18)'
    if '.ch-subject.is-on b' in sel and fam in ('black', 'dark'):
        return 'black overlay (22 %): darkens the royal-blue pill under its white count (Phase 17 retest fix), a shade, not a colour meaning'
    if PHASE == '18' and re.fullmatch(r'[a-z]+', r['literal']) and r['file'].endswith('.js'):
        return 'a colour NAME used as a class / data-attribute key (exam-color-*, data-nav-tone, tone-*); its stylesheet rule paints the token (Phases 15–17)'
    if PHASE == '18' and 'FireArt' in sel:
        return 'Wing Fire illustration: warm gold flame art on its own dark scene (decoration with no meaning; not red, not pink)'
    if PHASE == '18' and 'BROWSER_BAR' in sel:
        return 'browser bar colour: set on <meta theme-color> and the page ground before any stylesheet applies; the one source (tokens.py checks it)'
    if fam in ('black', 'dark') and SHADOW.search(prop):
        return 'black shadow: depth, not a colour meaning'
    return None


def mix(tok, a):
    return f'var({tok})' if a >= 0.995 else f'color-mix(in srgb,var({tok}) {round(a * 100)}%,transparent)'


def token(r):
    sel, prop, cls, fam, a = r['selector_or_component'], (r['property'] or '').lower(), r['class'], r['family'], float(r['alpha'])
    text = prop in ('color', 'fill', 'stroke', '-webkit-text-fill-color', 'caret-color') or prop.endswith(('-ink', 'ink')) or re.search(r'(^|-)(text|ink|fg)$', prop)
    line = 'border' in prop or 'outline' in prop or prop.endswith(('-line', 'line'))
    glow = bool(SHADOW.search(prop))
    hover = bool(re.search(r':hover|:active|pressed', sel))
    dark = bool(re.search(r'(^|\s|,)\.dark\b|:root\.dark|rk-night|feature-dark', sel))
    light_val = cm.colorsys.rgb_to_hls(*(int(r['hex'][i:i + 2], 16) / 255 for i in (1, 3, 5)))[1]
    hue = cm.colorsys.rgb_to_hls(*(int(r['hex'][i:i + 2], 16) / 255 for i in (1, 3, 5)))[0] * 360
    if re.search(r'jewel-(blood|maroon)', sel) and fam in ('red', 'maroon', 'pink-soft'):  # Phase 15 review: the red jewel tiles carry white words, so they go royal blue (not pink)
        cls = 'brand-action'
    vm = (VDARK if dark else VLIGHT).get(r['hex'].upper())
    if vm and cls not in ('neutral',):
        return vm, mix(vm, a)
    if cls == 'brand-action':
        if not text and not line and light_val > 0.75:  # a soft ground: blue-soft for blues, the baby-pink soft for the rest
            t = ('--chip-scheduled-soft' if dark else '--blue-50' if light_val > 0.93 else '--blue-100') if 180 <= hue < 260 else '--brand-soft' if dark else '--soft-100'
        else:
            t = '--brand-text' if text else '--brand-line' if line and a < 0.6 else '--brand-hover' if hover else '--blue'
    elif cls == 'danger-wrong':
        t = '--danger' if text else ('--danger-line' if line else '--danger-soft') if fam == 'pink-soft' else '--danger' if dark else '--danger-solid'
    elif cls == 'live-now':
        t = '--warning' if text else '--warning-soft' if fam == 'cream' else '--ui-amber'
    elif cls == 'warmth-grouping':
        t = ('--soft-200' if light_val > 0.6 or dark else '--chip-library') if text else '--brand-line' if line else (('--brand-soft' if dark else '--soft-50' if light_val > 0.95 else '--soft-100') if light_val > 0.86 else '--soft-200')
    elif cls == 'dark-stage':
        if fam == 'maroon' and text:
            t = '--brand-active'
        elif fam == 'maroon' and glow:
            t = '--hero-dark'
        elif line:
            t = '--line' if dark else '--hero-dark'
        elif dark and '.dark' in sel:
            t = '--page' if light_val < 0.06 else '--surface-card' if light_val < 0.1 else '--card-alt'
        else:
            t = '--hero-dark'
    elif cls == 'neutral' and re.search(r'var\((--chip-[a-z-]+)\)', r['target']):  # a state chip (e.g. the Guides "Draft" banner)
        t = re.search(r'var\((--chip-[a-z-]+)\)', r['target']).group(1) + ('' if text else '-soft')
    elif cls == 'neutral':  # black / dark text: theme-aware ink only in theme-scoped rules; elsewhere the fixed dark ink (the literal was the same in both themes)
        t = '--ink' if re.search(r'(^|\s|,)\.(dark|light)\b|:root', sel) else '--on-light'
    elif cls == 'correct':
        t = '--result-correct'
    elif cls == 'medal':
        t = '--medal-gold-ink' if text else '--medal-gold'
    elif cls == 'data-chart':
        t = re.search(r'var\((--subj-[a-z]+)\)', r['target']).group(1)
    else:
        return None
    return t, mix(t, a)


def rows_of(rel):
    return [r for r in cm.scan() if r['file'] == rel and r['phase'] == PHASE]


def apply(rel):
    p = ROOT / rel; text = p.read_text(); rows = rows_of(rel); out, last, n, kept, dead = [], 0, 0, 0, 0
    for r in sorted(rows, key=lambda r: r['pos']):
        pos, lit = r['pos'], r['literal']
        if text[pos:pos + len(lit)] != lit:
            continue
        if keep_reason(r):
            kept += 1; continue
        prop = r['property'] or ''
        if prop.startswith('--') and LAYER.match(r['selector_or_component']) and prop in NL:  # dead JeeLive token-layer value
            s = text.rfind(';', 0, pos); s2 = text.rfind('{', 0, pos); start = max(s, s2) + 1
            end = text.find(';', pos); end = end + 1 if end != -1 and text.find('}', pos) > end else text.find('}', pos)
            if start >= last:
                out.append(text[last:start]); last = end; dead += 1
            continue
        tk = token(r)
        if tk and tk[0] == prop:  # a scoped slot of the same name (e.g. .rk-night --brand-text): use the theme-independent twin
            twin = {'--brand-text': '--soft-200', '--danger': '--danger-on-dark', '--blue': '--blue-on-dark', '--brand-soft': '--chip-library-soft'}.get(prop)
            tk = (twin, mix(twin, float(r['alpha']))) if twin else None
        if not tk:
            kept += 1; continue
        out.append(text[last:pos])
        before = ''.join(out)
        m = re.search(r'var\((--[\w-]+)\s*,\s*$', before)  # a literal used as a var() fallback: drop the fallback, keep the var
        if m and text[pos + len(lit):pos + len(lit) + 1] == ')':
            out = [before[:m.end(1)]]; last = pos + len(lit); n += 1; continue
        out.append(tk[1]); last = pos + len(lit); n += 1
    out.append(text[last:]); new = ''.join(out)
    new = re.sub(r'[ \t]*;\s*;', ';', new)
    p.write_text(new)
    print(rel, 'replaced', n, 'dead layer values removed', dead, 'kept', kept)


def check(only=None):
    rows = [r for r in cm.scan() if r['phase'] == PHASE and (not only or r['file'] == only)]
    left = [r for r in rows if not keep_reason(r)]
    kept = [dict(r, keep_reason=keep_reason(r)) for r in rows if keep_reason(r)]
    if not only:
        with open(KEPT, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=['file', 'line', 'selector_or_component', 'property', 'literal', 'class', 'keep_reason'], extrasaction='ignore'); w.writeheader(); w.writerows(kept)
    print(f'phase-{PHASE} literals', len(rows), 'kept with reason', len(kept), 'left', len(left))
    for r in left[:25]:
        print('  LEFT', r['file'], r['line'], r['selector_or_component'][-50:], r['property'], r['literal'], r['class'])
    return 1 if left else 0


if __name__ == '__main__':
    if sys.argv[1] == 'apply':
        apply(sys.argv[2])
    else:
        sys.exit(check(sys.argv[2] if len(sys.argv) > 2 else None))
