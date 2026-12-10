"""TEST-ONLY tooling (NeetLive Phase 15): the hand edits made after colour_apply.py, so a re-run from the originals is reproducible."""
import re
from pathlib import Path
S = Path("/app/frontend/src")





def sub(name, old, new, regex=False):
    p = S / name; s = p.read_text(); n = len(re.findall(old, s)) if regex else s.count(old)
    if not n:
        print('MISSING', name, old[:60]); return
    s = re.sub(old, new, s, count=1) if regex else s.replace(old, new, 1); p.write_text(s); print('ok', name, old[:50])


add = ' --pink-200:#F8C8DC; --pink-100:#FCE4EE; --pink-50:#FFF4F8; --soft-200:#F8C8DC; --soft-100:#FCE4EE; --soft-50:#FFF4F8; --danger-solid:#B0121B; --danger-on-dark:#FF7A85; --blue-on-dark:#9DB4FF; --on-light:#111827; --blue-50:#EEF3FF; --blue-100:#DCE6FF;'
sub('app-theme.css', ' --pink-ink:#A3164F; --medal-gold:#FBBF24;', ' --pink-ink:#A3164F;' + add + ' --medal-gold:#FBBF24;')
sub('app-theme.css', ' --pink-ink:#F8C8DC; --medal-gold:#FBBF24;', ' --pink-ink:#F8C8DC;' + add + ' --medal-gold:#FBBF24;')
sub('app-theme.css', '.header-nav a.is-active { background:var(--ink); color:var(--page); box-shadow:0 8px 18px -10px rgb(0 0 0 / .55); }',
    '.header-nav a.is-active { background:var(--blue); color:var(--on-brand); box-shadow:0 8px 18px -10px color-mix(in srgb,var(--blue) 55%,transparent); }')
if 'nth-child(4)' not in (S / 'mission.css').read_text(): sub('mission.css', '.ms-chips { display: grid; grid-template-columns: 1fr 1fr; gap: 1.9cqw; }', 
    '.ms-chips { display: grid; grid-template-columns: 1fr 1fr; gap: 1.9cqw; }\n.ms-chips:not(:has(> div:nth-child(4))) { grid-template-columns: repeat(3, minmax(0, 1fr)); }  /* Phase 15: three tiles (Rapid Fire hidden) sit evenly in one row, no orphan */')
sub('mission.css', 'color: var(--text-muted-2, #7C7C87); }', 'color: var(--text-muted); }')



def sub(name, old, new):
    p = S / name; s = p.read_text(); m = re.search(old, s)
    if not m: print('MISSING', name, old[:60]); return
    p.write_text(s[:m.start()] + m.expand(new) + s[m.end():]); print('ok', name, old[:40])
sub('series-app.css', r'(\.sh-ai \{[^}]*?)color:var\(--brand-text\)', r'\1color:var(--brand-active)')
sub('vibrant-ui.css', r'--warning-soft:\s*var\(--ui-amber\)', '--warning-soft:var(--result-skipped-soft)')
sub('vibrant-ui.css', r'--warning-line:\s*var\(--ui-amber\)', '--warning-line:color-mix(in srgb,var(--ui-amber) 35%,transparent)')
tot = 0
for p in S.glob('*.css'):
    s = p.read_text()
    def fix(m):
        global tot
        body = m.group(2)
        if re.search(r'background(-color)?\s*:\s*(#fff\b|#ffffff\b|white\b|#F8FAFC|#fafafa)', body, re.I) and re.search(r'(?<![-\w])color\s*:\s*var\(--ink\)', body):
            tot += 1; return m.group(1) + re.sub(r'(?<![-\w])color\s*:\s*var\(--ink\)', 'color:var(--on-light)', body) + '}'
        return m.group(0)
    s2 = re.sub(r'([^{}]+\{)([^{}]*)\}', fix, s)
    if s2 != s: p.write_text(s2)
print('on-light rules', tot)
sub('series-app.css', r'(\.sh-today-body p \{[^}]*?)color:var\(--brand-text\)', r'\1color:var(--brand-active)')
sub('app-theme.css', r"(\.light \.segmented button\.active \{ )background:var\(--ink\); color:#FFF; border-color:var\(--ink\); box-shadow:0 8px 18px -10px rgb\(0 0 0 / \.5\);", r"\1background:var(--blue); color:var(--on-brand); border-color:var(--blue); box-shadow:0 8px 18px -10px color-mix(in srgb,var(--blue) 50%,transparent);")
sub('app-theme.css', r"(\[data-state='active'\] \{ )background:var\(--ink\); color:var\(--page\); box-shadow:0 10px 22px -12px rgb\(0 0 0 / \.55\);", r"\1background:var(--blue); color:var(--on-brand); box-shadow:0 10px 22px -12px color-mix(in srgb,var(--blue) 55%,transparent);")
sub('app-theme.css', r"\.chip\.is-on \{ background:var\(--ink\); color:var\(--page\); border-color:var\(--ink\); \}", ".chip.is-on { background:var(--blue); color:var(--on-brand); border-color:var(--blue); }")
sub('mission.css', r'--m-blue-to: var\(--blue\);', '--m-blue-to: var(--brand-active);')
sub('mission.css', r'--m-gold-l: var\(--medal-gold\); --m-gold-d: var\(--medal-gold\); --m-ink: var\(--brand-text\);', '--m-gold-l: color-mix(in srgb,var(--medal-gold) 45%,var(--on-brand)); --m-gold-d: color-mix(in srgb,var(--medal-gold) 65%,var(--hero-dark)); --m-ink: var(--blue-50);')
sub('series-app.css', r'(\.sh-caps,\s*\.sh-day-top \{[^}]*?)color:var\(--brand-text\)', r'\1color:var(--brand-active)')
sub('guides.css', r'(\.gd-draft \{ border:1\.5px dashed )var\(--chip-draft-soft\)', r'\1var(--chip-draft)')
p = S / 'mission.css'; s = p.read_text()
if 'div > span { min-width: 0; }' not in s:
    s = s.replace('no orphan */', 'no orphan */\n.ms-chips:not(:has(> div:nth-child(4))) div > span { min-width: 0; }\n.ms-chips:not(:has(> div:nth-child(4))) b { white-space: normal; overflow-wrap: anywhere; }', 1); p.write_text(s); print('ok mission wrap')
sub('analysis2.css', r'(:root\.dark:not\(\.exam-light\) \{[^}]*?)--a-info:var\(--blue\); --a-mute:#94A5C3; --a-brand:var\(--blue\);', r'\1--a-info:var(--blue-on-dark); --a-mute:#94A5C3; --a-brand:var(--brand-text);')
