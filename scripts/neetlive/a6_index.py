"""TEST-ONLY tooling (NeetLive Phase 2): index backend/tests/*.py + root legacy tests -> kind, isolation, tejas imports, exam-core module.
Writes /app/memory/neetlive/a6_index.csv. Read-only over the test files; runs nothing."""
import csv, glob, os, re
from pathlib import Path

T = Path('/app/backend/tests')
SCOPE = ['staff_credentials', 'phone', 'rate_limits', 'account_delete', 'names', 'me_prefs', 'rank_details', 'route_contracts',
         'request_contracts', 'http_limits', 'runtime', 'safety', 'attempts', 'live_window', 'packs', 'answers', 'timeline', 'scoring',
         'corrections', 'jobs', 'media', 'pictures', 'analysis_build', 'analysis_rules', 'analysis_api', 'analysis_pdf', 'analysis',
         'class_stats', 'cohorts', 'mock_solutions', 'manual_solutions', 'one_solution', 'ai_solutions', 'misfire_mock', 'misfire',
         'question_reports', 'reviews', 'my_tests', 'library', 'auth']
# filename words that name an exam-core module (longest first); anything else is an engine suite (Phase 3)
NAME = [('misfire_mock', 'misfire_mock'), ('mfmock', 'misfire_mock'), ('misfire', 'misfire'), ('analysis_pdf', 'analysis_pdf'),
        ('analysis_api', 'analysis_api'), ('analysis_rules', 'analysis_rules'), ('analysis_build', 'analysis_build'), ('analysis', 'analysis'),
        ('class_stats', 'class_stats'), ('cohort', 'cohorts'), ('mock_solution', 'mock_solutions'), ('manual_solution', 'manual_solutions'),
        ('one_solution', 'one_solution'), ('ai_solution', 'ai_solutions'), ('question_report', 'question_reports'), ('review', 'reviews'),
        ('my_tests', 'my_tests'), ('mytests', 'my_tests'), ('library', 'library'), ('staff_cred', 'staff_credentials'), ('phone', 'phone'),
        ('pin', 'phone'), ('rate_limit', 'rate_limits'), ('account_delete', 'account_delete'), ('account', 'account_delete'),
        ('names', 'names'), ('me_prefs', 'me_prefs'), ('rank_detail', 'rank_details'), ('route_contract', 'route_contracts'),
        ('contract', 'request_contracts'), ('http_limit', 'http_limits'), ('json_limit', 'http_limits'), ('runtime', 'runtime'),
        ('live_window', 'live_window'), ('packs', 'packs'), ('pack', 'packs'), ('answer', 'answers'), ('timeline', 'timeline'),
        ('scor', 'scoring'), ('correction', 'corrections'), ('jobs', 'jobs'), ('cron', 'jobs'), ('maintenance', 'jobs'),
        ('media', 'media'), ('picture', 'pictures'), ('etag', 'pictures'), ('webp', 'pictures'), ('auth', 'auth'), ('login', 'auth')]
PHASE3_FIRST = ['picture_proof', 'picture_hold', 'app_pack', 'sync_pack', 'organic_pdf', 't200', 'hc_', 'high_chance', 'source_']
ENGINE_WORDS = ['book', 'chapter', 'cut', 'publish', 'draft', 'proof', 'hold', 'sandbox', 'worker', 'replace', 'split', 'written', 'master',
                'structure', 'catalog', 'series', 'aits', 'streak', 'insight', 'test_pass', 'test_account', 'qa_clean', 'choice', 'shuffle',
                'high_chance', 'hc_', 't200', 'solution_rule', 'solution_live', 'level', 'tag', 'matched', 'yaad', 'card', 'bank', 'seo',
                'guide', 'ceo', 'app_connect', 'rapid', 'app_first', 'storage', 'integrity', 'machine', 'final_check', 'shared_cache',
                'abhyaas', 'abh_', 'bits', 'comedk', 'attempt_pdf', 'attempt_iso', 'shift', 'import', 'smart', 'pyq', 'rank_', 'dream']


def kind(f, s):
    n = f.name
    if 'bridge' in n: return 'bridge'
    if re.search(r'playwright', s): return 'ui'
    main = re.search(r"__name__ == .__main__.|^asyncio\.run\(|^main\(\)", s, re.M)
    pyt = re.search(r'^(async )?def test_|^class Test', s, re.M)
    if pyt and not main: return 'pytest'
    if main: return 'main'
    return 'helper'


def isolated(f, seen=None):
    """True when the file, or a tests/ module it imports (transitively), names a tejas_isolated_* database."""
    seen = seen or set()
    if f in seen or not f.exists(): return False
    seen.add(f)
    s = f.read_text(errors='ignore')
    if 'tejas_isolated_' in s: return True
    for m in re.findall(r'^\s*(?:from|import)\s+(\w+)', s, re.M):
        if (T / (m + '.py')).exists() and isolated(T / (m + '.py'), seen): return True
    return False


ROUTES = []
for line in open('/app/docs/neetlive/appendix/A3_ENDPOINTS.md'):
    m = re.match(r'\| \w+ \| `([^`]+)` \| `(\w+)` \|', line)
    if m:
        ROUTES.append((re.compile('^' + re.sub(r'\\\{[^}]+\\\}', '[^/]+', re.escape(m.group(1))) + '$'), m.group(2)))
INFRA = {'db', 'contracts', 'canonical', 'common', 'models', 'auth', 'phone', 'route_contracts', 'request_contracts', 'safety',
         'http_limits', 'runtime', 'content'}   # boilerplate every suite touches; primary only when nothing else is named
ALIAS = {'activity': '', 'students': ''}


def refs(s):
    """tejas modules a file names: direct imports + API paths it calls (matched to A3)."""
    c = {}
    imps = set(re.findall(r'from tejas\.(\w+) import', s)) | set(re.findall(r'\btejas\.(\w+)', s))
    for grp in re.findall(r'from tejas import ([^\n#]+(?:\([^)]*\))?)', s):
        imps |= {x.split(' as ')[0].strip() for x in re.sub(r'[()\n]', ' ', grp).split(',') if x.strip()}
    for i in imps:
        c[i] = c.get(i, 0) + 2
    for p in re.findall(r"""['"](/api/[^'"?\s]*)""", s):
        p = re.sub(r'\{[^}]*\}', 'X', p).rstrip('/')
        for rx, mod in ROUTES:
            if rx.match(p):
                c[mod] = c.get(mod, 0) + 1
                break
    return c


def module_of(f, s):
    n = f.stem.lower()
    toks = [t for t in re.split(r'[_\d]+', n) if t]
    hit = lambda w: (w in n) if ('_' in w or any(ch.isdigit() for ch in w)) else any(t.startswith(w) for t in toks)
    for e in PHASE3_FIRST:
        if e in n:
            return '', 'engine:filename:' + e
    for w, m in NAME:
        if hit(w):
            return m, 'filename'
    for e in ENGINE_WORDS:
        if hit(e.strip('_')):
            return '', 'engine:filename:' + e
    c = refs(s)
    main = {k: v for k, v in c.items() if k not in INFRA}
    pool = main or {k: v for k, v in c.items() if k in SCOPE}
    if pool:
        top = max(pool.items(), key=lambda kv: (kv[1], kv[0] in SCOPE))[0]
        if top in SCOPE:
            return top, 'refs'
        return '', 'engine:' + top
    return '', 'unknown'


# exam-core modules whose only isolated suites have an engine as primary module: those suites join Phase 2 for coverage
COVERAGE_ADD = {'test_iter113_bitsat_branches_isolated': 'scoring', 'db_audit_iso194': 'corrections', 'chapter_time_edge_245': 'live_window',
                'pockets_iso305': 'analysis_rules', 'test_integrity176_isolated': 'answers', 'test_iter139_pyq_isolated': 'answers'}
rows = []
files = sorted(T.glob('*.py')) + sorted(Path('/app/backend').glob('test_*.py')) + sorted(Path('/app/backend').glob('backend_test*.py')) + \
    sorted(Path('/app').glob('backend_test.py')) + sorted(Path('/app').glob('test_*.py'))
for f in files:
    s = f.read_text(errors='ignore')
    legacy = f.parent != T
    k = kind(f, s)
    mod, why = module_of(f, s)
    if f.stem in COVERAGE_ADD and not legacy:
        mod, why = COVERAGE_ADD[f.stem], 'coverage (' + why + ')'
    rows.append({'suite': str(f.relative_to('/app')), 'kind': k, 'isolated': int(isolated(f)) if not legacy else int('tejas_isolated_' in s),
                 'module': 'legacy' if legacy else mod, 'by': 'root legacy' if legacy else why,
                 'in_scope': int(legacy or bool(mod)), 'phase': 'phase2' if (legacy or mod) else 'phase3',
                 'engine': '' if (legacy or mod) else (why.split(':')[-1].strip('_') if why.startswith('engine') else 'other'), 'lines': s.count('\n'),
                 'first': ((re.search(r'"""(.*?)(\n|""")', s, re.S) or [None, ''])[1] or '').strip()[:120]})
out = '/app/memory/neetlive/a6_index.csv'
with open(out, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
import collections
sc = [r for r in rows if r['in_scope']]
print('phase3 rows', sum(r['phase'] == 'phase3' for r in rows), dict(collections.Counter(r['kind'] for r in rows if r['phase'] == 'phase3')), 'isolated', sum(r['isolated'] for r in rows if r['phase'] == 'phase3'))
print('files', len(rows), 'in_scope', len(sc), 'by kind', dict(collections.Counter(r['kind'] for r in sc)),
      'isolated', sum(r['isolated'] for r in sc), 'modules', dict(collections.Counter(r['module'] for r in sc)))
