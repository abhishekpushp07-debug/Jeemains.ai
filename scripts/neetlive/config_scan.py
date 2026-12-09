"""TEST-ONLY (NeetLive Phase 5): every env name read by app code + defaults (values never printed)."""
import re, json, pathlib, collections
R = pathlib.Path('/app')
APP_PY = [R/'backend/server.py', R/'backend/tejas_storage.py'] + list((R/'backend/tejas').rglob('*.py'))
PY = APP_PY  # app code only; root test scripts / tools are listed apart in CONFIG_MAP
JS = [p for p in (R/'frontend/src').rglob('*') if p.suffix in ('.js', '.jsx', '.ts', '.tsx')]
JS += [R/'frontend/craco.config.js'] if (R/'frontend/craco.config.js').exists() else []
pat_py = re.compile(r"""os\.environ\.get\(\s*['"]([A-Z0-9_]+)['"]\s*(?:,\s*([^)]*))?\)|os\.getenv\(\s*['"]([A-Z0-9_]+)['"]\s*(?:,\s*([^)]*))?\)|os\.environ\[\s*['"]([A-Z0-9_]+)['"]\s*\]|environ\.setdefault\(\s*['"]([A-Z0-9_]+)['"]\s*,\s*([^)]*)\)|_env\(\s*['"]([A-Z0-9_]+)['"]\s*(?:,\s*([^)]*))?\)""")
pat_js = re.compile(r"process\.env\.([A-Z0-9_]+)(\s*\|\|\s*['\"`][^'\"`]*['\"`])?")
HOSTS = re.compile(r'jeelive|tribeapp|jeelive-jeelive-ai', re.I)
names = collections.defaultdict(lambda: {'files': set(), 'defaults': set(), 'kind': set()})
for p in PY:
    for i, l in enumerate(p.read_text(errors='ignore').splitlines(), 1):
        for m in pat_py.finditer(l):
            g = m.groups()
            n = g[0] or g[2] or g[4] or g[5] or g[7]; d = g[1] or g[3] or g[6] or g[8]
            e = names[n]; e['files'].add(f'{p.relative_to(R)}:{i}'); e['kind'].add('py')
            if d: e['defaults'].add(d.strip()[:80])
for p in JS:
    for i, l in enumerate(p.read_text(errors='ignore').splitlines(), 1):
        for m in pat_js.finditer(l):
            e = names[m.group(1)]; e['files'].add(f'{p.relative_to(R)}:{i}'); e['kind'].add('js')
            if m.group(2): e['defaults'].add(m.group(2).split('||')[1].strip()[:80])
BUD = re.compile(r"budget\(\s*['\"]([A-Z0-9_]+)['\"]\s*,\s*([^,]+),")
for p in PY:
    for i, l in enumerate(p.read_text(errors='ignore').splitlines(), 1):
        for m in BUD.finditer(l):
            if m.group(1).endswith('_'):
                for k in ('LIVE', 'READ', 'MEDIA', 'ASSET', 'AUTH', 'CONTROL', 'PROBE'):
                    e = names[m.group(1) + k]; e['files'].add(f'{p.relative_to(R)}:{i}'); e['kind'].add('py-budget')
            else:
                e = names[m.group(1)]; e['files'].add(f'{p.relative_to(R)}:{i}'); e['kind'].add('py-budget'); e['defaults'].add(m.group(2).strip()[:40])
out = {n: {'files': sorted(v['files']), 'defaults': sorted(v['defaults']), 'kind': sorted(v['kind']), 'jeelive_default': any(HOSTS.search(d) for d in v['defaults'])} for n, v in sorted(names.items())}
json.dump(out, open('/root/p2/p5_config_scan.json', 'w'), indent=1)
print('names', len(out), 'jeelive_defaults', [n for n, v in out.items() if v['jeelive_default']])
print('with_url_defaults', [n for n, v in out.items() if any('http' in d for d in v['defaults'])])
