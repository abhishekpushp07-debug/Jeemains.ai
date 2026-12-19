"""TEST-ONLY tool (NeetLive Phase 6): every JeeLive host occurrence -> /app/memory/neetlive/HOST_LEDGER.csv (file, line, host, class,
resolution). Classes: live code / public file / data / comment / brand word / test fixture / tool / docs. Rows that are not
harmless are the work list; at phase end only harmless rows may remain. Prints counts only."""
import csv, re, sys
from pathlib import Path

R = Path('/app')
SCOPE = ['backend', 'frontend/src', 'frontend/public', 'frontend/scripts', 'scripts', 'tests']
HOST = re.compile(r'jeelive\.ai|jeelive-mobile\.emergent\.host|tribeapp\.pro|jeelive-jeelive-ai|jeelivemobile|a32d1aaef965f4a45233cd0c11928cf1', re.I)
TEXT = {'.py', '.js', '.jsx', '.ts', '.tsx', '.json', '.html', '.txt', '.md', '.css', '.svg', '.xml', '.sh', '.csv', '.yml', '.yaml'}
SKIP = ('node_modules', '__pycache__', '/build/', '.pytest_cache')
# Harmless by reason (file-level): the ledger tools themselves name the hosts they look for.
SELF = {'scripts/neetlive/host_ledger.py', 'scripts/neetlive/brand_name.py', 'scripts/neetlive/config_scan.py', 'scripts/neetlive/run_suites.py', 'scripts/neetlive/before_pictures.py',
        'scripts/neetlive/p5_walk.py', 'scripts/neetlive/bundle_scan.py', 'scripts/neetlive/config_map.py', 'scripts/neetlive/p10_walk.py'}


# Lowercase host inside a sentence a student/owner reads, naming the brand, not sending anyone anywhere (G2 brand / G3 words).
BRAND_PROSE = {('backend/tejas/choice.py', 484), ('backend/tejas/choice.py', 485), ('backend/tejas/choice.py', 486),
               ('backend/tejas/library.py', 349), ('backend/tejas/reports.py', 178),
               ('frontend/src/features/score200/Score200Series.js', 47), ('frontend/src/components/highchance/HcParts.js', 27)}


def comment_lines(path, lines):
    """Line numbers that are comments or Python docstrings."""
    out, doc = set(), False
    py = path.suffix == '.py'
    for i, l in enumerate(lines, 1):
        s = l.strip()
        if py:
            n = s.count('"""') + s.count("'''")
            if doc or (n and (s.startswith('"""') or s.startswith("'''") or s.startswith('r"""'))):
                out.add(i)
            if n % 2 == 1:
                doc = not doc
            if s.startswith('#'):
                out.add(i)
        elif s.startswith(('//', '/*', '*', '<!--', '#')) and path.suffix not in ('.json', '.txt'):
            out.add(i)
    return out


def classify(rel, line, is_comment, m, n=0):
    h = m.group(0)
    if rel in SELF:
        return 'tool', 'harmless: NeetLive ledger/walk tool names the hosts it looks for (or blocks)'
    if rel.startswith('frontend/public/downloads/'):
        return 'public file', 'moved: JeeLive app packet → docs/jeelive_archive/downloads/'
    if rel.startswith('backend/assets/app_team/') and rel.endswith('.md'):
        return 'docs', 'harmless: owner-only app-team handover doc (Phase 109) naming the app team\'s own host; downloaded by the owner, never served to students'
    if rel == 'backend/assets/exams/site.json' and re.search(r'"rapid_fire_(return|signout)"', line):
        return 'data', 'harmless: the app team\'s NEET Rapid Fire sign-in contract addresses (Phase 113, REQ-755 / 767)'
    if rel == 'frontend/src/exam-site.json' and '"rapid_fire_arena"' in line:
        return 'data', 'harmless: owner-approved NEET Rapid Fire arena (Phase 112b, REQ-752), the app team\'s published NEET arena'
    if (rel, n) in BRAND_PROSE:
        return 'brand word', 'harmless: brand named in a sentence (not a link or destination); words change in G2 / G3'
    if rel.startswith(('backend/tests/', 'backend/e1_tests/', 'tests/')) or rel.endswith(('.test.js', '_test.py')) or (rel.count('/') == 1 and rel.startswith('backend/') and Path(rel).name.startswith(('test_', 'backend_test'))):
        if re.search(r'evil|attacker|hostile|spoof|\.evil|not_allowed|foreign', line, re.I):
            return 'test fixture', 'harmless: hostile input string in a test'
        return 'test fixture', 'harmless: JeeLive-era test string (not served, not run against JeeLive; tests that cover a module changed in G1 are adapted)'
    if h.lower() == 'a32d1aaef965f4a45233cd0c11928cf1':
        return 'live code' if not rel.startswith('frontend/public') else 'public file', 'harmless since Phase 9: JeeLive\'s old IndexNow key, named only to answer 404 for it (file archived; NeetLive key is INDEXNOW_KEY)'
    if rel.startswith('backend/tools/') and 'refuse_unless_own' in (R / rel).read_text(errors='ignore'):
        return 'tool', 'harmless: live tool guarded (tools/own_host.py refuses any target but this site\'s own host)'
    if is_comment:
        return 'comment', 'harmless: comment / docstring (word pass in G3)'
    if h.isupper() or h[0] == 'J':
        return 'brand word', 'harmless: brand word JEELIVE.AI / Jeelive.ai a student reads (G2 brand, Phase 11+)'
    if rel.startswith('backend/tools/'):
        if 'refuse_unless_own' in (R / rel).read_text(errors='ignore'):
            return 'tool', 'harmless: live tool guarded (tools/own_host.py refuses any target but this site\'s own host)'
        return 'tool', 'tool'
    if rel.startswith('frontend/public/brand/'):
        return 'brand word', 'harmless: brand logo file text (G2 brand, Phase 11)'
    return ('public file' if rel.startswith('frontend/public') else 'data' if rel.endswith('.json') else 'live code'), 'OPEN'


def rows():
    out = []
    for d in SCOPE:
        for p in (R / d).rglob('*'):
            s = str(p)
            if not p.is_file() or any(k in s for k in SKIP) or p.suffix.lower() not in TEXT:
                continue
            try:
                lines = p.read_text(errors='ignore').splitlines()
            except OSError:
                continue
            if not any(HOST.search(l) for l in lines):
                continue
            rel, com = str(p.relative_to(R)), comment_lines(p, lines)
            for i, l in enumerate(lines, 1):
                for m in HOST.finditer(l):
                    cls, res = classify(rel, l, i in com, m, i)
                    out.append([rel, i, m.group(0), cls, res])
    return out


if __name__ == '__main__':
    R_ = rows()
    with open('/app/memory/neetlive/HOST_LEDGER.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['file', 'line', 'host', 'class', 'resolution']); w.writerows(R_)
    from collections import Counter
    print('rows', len(R_), 'files', len({r[0] for r in R_}), dict(Counter(r[3] for r in R_)))
    print('open', sum(1 for r in R_ if r[4] in ('OPEN', 'tool')), sorted({f'{r[0]}:{r[1]}' for r in R_ if r[4] in ('OPEN', 'tool')})[:60] if '-v' in sys.argv else '')
