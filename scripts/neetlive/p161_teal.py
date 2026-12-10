"""TEST-ONLY tooling (NeetLive Phase 16.1, owner change 9 Dec): baby pink → the lightest faded teal (+ glass). Value changes only; token
names stay. Pink-named tokens stay defined as aliases of the teal values (hidden, not deleted). Re-runnable (idempotent)."""
import colorsys, re
from pathlib import Path

APP = Path('/app/frontend/src/app-theme.css')
TEAL = {'25': '#F4FBFA', '50': '#E9F7F5', '100': '#D3EFEB', '200': '#A9E0D9', '300': '#7FCDC4', 'ink': '#0D6B66'}


def hsl(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)); H, L, S = colorsys.rgb_to_hls(r, g, b)
    return f'{round(H * 360)} {round(S * 100)}% {round(L * 100)}%'


LIGHT = {'--accent': hsl(TEAL['100']), '--surface-alt': TEAL['25'], '--brand-soft': TEAL['50'], '--brand-line': TEAL['200'], '--line': '#DCEBE8'}
DARK = {'--brand-text': TEAL['200'], '--brand-soft': '#133540'}
MEANING_LIGHT = {'--pink-ink': TEAL['ink'], '--chip-library': TEAL['ink'], '--chip-library-soft': TEAL['100']}
MEANING_DARK = {'--pink-ink': TEAL['200'], '--chip-library': TEAL['200'], '--chip-library-soft': '#133540'}
FIXED = {'--soft-200': TEAL['200'], '--soft-100': TEAL['50'], '--soft-50': TEAL['25'], '--pink-200': TEAL['200'], '--pink-100': TEAL['50'], '--pink-50': TEAL['25']}
NEW_LIGHT = {'--teal-25': TEAL['25'], '--teal-50': TEAL['50'], '--teal-100': TEAL['100'], '--teal-200': TEAL['200'], '--teal-300': TEAL['300'], '--teal-ink': TEAL['ink'],
             '--glass-bg': 'rgba(233,247,245,0.62)', '--glass-solid': TEAL['50'], '--glass-border': 'rgba(255,255,255,0.55)', '--glass-edge': 'rgba(169,224,217,0.7)',
             '--glass-blur': 'blur(14px) saturate(140%)', '--glass-shadow': '0 10px 30px -18px rgba(11,18,43,0.35)', '--glass-bg-dark': 'rgba(18,26,56,0.9)', '--glass-solid-dark': '#121A38'}
NEW_DARK = {**NEW_LIGHT, '--teal-ink': TEAL['200'], '--glass-bg': 'rgba(18,26,56,0.58)', '--glass-solid': '#121A38', '--glass-border': 'rgba(169,224,217,0.16)', '--glass-edge': 'rgba(169,224,217,0.16)',
            '--glass-shadow': '0 10px 30px -18px rgba(0,0,0,0.6)'}


def set_in(block_text, values):
    for k, v in values.items():
        if re.search(rf'(?<![\w-]){re.escape(k)}\s*:', block_text):
            block_text = re.sub(rf'((?<![\w-]){re.escape(k)}\s*:)\s*[^;]+;', rf'\g<1>{v};', block_text, count=1)
        else:
            block_text = block_text.rstrip().rstrip('}') + f' {k}:{v};\n}}'
    return block_text


def edit(sel_rx, values, nth=0):
    s = APP.read_text(); ms = list(re.finditer(sel_rx + r'\s*\{[^}]*\}', s)); m = ms[nth]
    APP.write_text(s[:m.start()] + set_in(m.group(0), values) + s[m.end():])


edit(r'(?m)^:root\.light', LIGHT)
edit(r'(?m)^:root\.dark:not\(\.exam-light\)', DARK, 0)
edit(r'(?m)^:root(?=\s*\{\s*\n\s*--pink-ink)', {**MEANING_LIGHT, **FIXED, **NEW_LIGHT})
edit(r'(?m)^:root\.dark:not\(\.exam-light\)', {**MEANING_DARK, **FIXED, **NEW_DARK}, 1)
print('ok', LIGHT['--accent'])
