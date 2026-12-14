"""Phase 35 K4: switch the studio publish / re-grade hold for this site (LOCAL site.json). `on` = held (the safe state), `off` = lifted.
Run: python scripts/neetlive/content_hold.py on|off|show   (the backend reloads on the file change; no secret involved)"""
import json, sys
from pathlib import Path

SITE = Path('/app/backend/assets/exams/site.json')
d = json.loads(SITE.read_text())
arg = (sys.argv[1:] or ['show'])[0]
if arg in ('on', 'off'):
    d['released_holds'] = [] if arg == 'on' else ['publication', 'regrade']
    SITE.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
print('hold', 'ON (held)' if not d.get('released_holds') else 'OFF (lifted: ' + ', '.join(d['released_holds']) + ')')
