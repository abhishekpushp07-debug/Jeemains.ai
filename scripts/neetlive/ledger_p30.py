"""TEST-ONLY tool (NeetLive Phase 30, pockets T / U): every "all-india-jee" (and the old series title) left in frontend/src and backend/tejas,
with a status. Pass: 0 on student paths, 0 open. Run: python3 scripts/neetlive/ledger_p30.py -> memory/neetlive/LEDGER_P30.csv"""
import csv, re
from collections import Counter
from pathlib import Path

ROOT = Path('/app')
HIT = re.compile(r'all-india-jee|All India JEE')


def why(rel, line):
    t = line.strip()
    if rel.endswith('series_const.py') or (rel.endswith('lib/exams.js') and 'JEE_SERIES_CFG' in line):
        return 'explained', 'the one constant: MACHINE JEE default (JeeLive); NeetLive reads LOCAL series (all-india-neet)'
    if rel.startswith('frontend/src/seo/'):
        return 'explained', 'JEE SEO copy (JeeLive pages, not routed on NeetLive)'
    if rel.endswith(('live_series.py', 'series_board.py', 'series_insights.py', 'series_streak.py')) and re.search(r"@router\.|APIRouter\(prefix=", line):
        return 'explained', 'old JEE API route kept in code (hide, not delete); NeetLive screens call /api/series/all-india-neet (series_const.alias)'
    if rel.endswith('live_series.py') and '/studio/all-india-jee' in line:
        return 'explained', 'JeeLive studio Schedule & Live route (owner); NeetLive owners use Master › NEET UG › All India Test Series'
    if rel.endswith('series_admin.py') and ("'title': 'All India JEE Mains Test Series'" in line or 'JEE = ' in line):
        return 'explained', 'MACHINE JEE series seed (seeded only when jee-main is a built-in exam: JeeLive)'
    if rel.endswith('StudioImport.js'):
        return 'explained', "studio import shortcut shown only for record.exam==='JEE Main' (JeeLive)"
    if 'alias(router)' in line:
        return 'explained', 'comment naming the kept old routes beside the alias call'
    if t.startswith(('#', '//', '"""', '*', '/*')) or rel.endswith('series_board.py') and t.startswith('"""'):
        return 'explained', 'comment / docstring'
    return 'open', 'check'


def main():
    rows = []
    files = [*ROOT.glob('frontend/src/**/*.js'), *ROOT.glob('frontend/src/**/*.json'), *ROOT.glob('backend/tejas/*.py')]
    for f in files:
        rel = str(f.relative_to(ROOT))
        for i, line in enumerate(f.read_text().splitlines(), 1):
            if HIT.search(line):
                st, w = why(rel, line)
                rows.append({'file': rel, 'line': i, 'kind': 'old-series', 'status': st, 'why': w, 'text': line.strip()[:140]})
    for f, w in (('backend/tejas/series_const.py', 'one per-exam constant (back): slug / id / title / dates / alias()'),
                 ('frontend/src/lib/exams.js', 'one per-exam constant (front): SERIES, SERIES_PATH, OLD_SERIES_SLUG'),
                 ('frontend/src/App.js', 'old /series/all-india-jee… and the id address redirect to SERIES_PATH'),
                 ('backend/tejas/live_series.py', 'home series id / dates / title / paper rule from the profile; hidden = coming soon'),
                 ('backend/tejas/series_admin.py', 'NEET seed: hidden, LOCAL placeholder dates (follow series_const), dates not edited in Master'),
                 ('frontend/src/features/ExamSection.js', 'direct /exams/neet-ug/aits → series hub; empty year paper page: calm coming soon'),
                 ('frontend/src/features/admin/master/MasterType.js', 'series type page shows its path line'),
                 ('frontend/src/components/series/SeriesShare.js', 'share links open SERIES_PATH (keep ?ref)'),
                 ('frontend/src/components/series/DayCards.js + StartSheet.js + home/HomeParts.js', '75 → the profile paper size (180)'),
                 ('backend/tests/master_jee_series_iso181.py', 'fixed clock (1 Dec 2026): no longer date-bound'),
                 ('scripts/neetlive/speed_api.py', 'catalogue probe on the home exam (neet-ug): a real 200')):
        rows.append({'file': f, 'line': 0, 'kind': 'change', 'status': 'fixed', 'why': w, 'text': ''})
    out = ROOT / 'memory/neetlive/LEDGER_P30.csv'
    with out.open('w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=['file', 'line', 'kind', 'status', 'why', 'text'])
        wr.writeheader(); wr.writerows(rows)
    c = Counter((r['kind'], r['status']) for r in rows)
    print('rows', len(rows), dict(c), '| open', sum(r['status'] == 'open' for r in rows))
    for r in rows:
        if r['status'] == 'open':
            print('OPEN', r['file'], r['line'], r['text'])


if __name__ == '__main__':
    main()
