"""TEST-ONLY guard (8 Dec 2026, owner: no "AI" word on student or public screens): fails when the word comes back.
Scans every student / public file of the website (Super Admin, Content Studio and code comments left out; the brand JEELIVE.AI / jeelive.ai
is allowed until the new name) and the server texts students see (solution list, worked solution, PDF reports, rank note).
Prints each hit as file:line and the text. Run before every publish: cd /app/backend && python3 tests/no_ai_word_check.py"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path('/app')
WORD = re.compile(r"(?<![A-Za-z0-9_.])(AI|A\.I\.|एआई|Artificial Intelligence|ChatGPT|GPT|Claude|Gemini|OpenAI|gpt-[0-9][\w.-]*)(?![A-Za-z0-9_])|\bAI-")
BRAND = re.compile(r'JEELIVE\.AI|jeelive\.ai', re.I)
OWNER_ONLY = re.compile(r'frontend/src/(features/admin/|components/admin/|components/studio/|components/master/|components/books/|'
                        r'components/highchance/Hc(Machine|Switch)\.js|features/BookPublishing\.js)')
RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append((name, ok))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:1500]), flush=True)


def hits(text):
    return [m.group(0) for m in WORD.finditer(BRAND.sub('', text))]


def code_lines(path):
    """Lines that can reach a screen: not a comment and not a docstring line."""
    for i, line in enumerate(path.read_text(encoding='utf-8').split('\n'), 1):
        t = line.strip()
        if not t.startswith(('//', '#', '*', '/*', '"""')):
            yield i, line


files = subprocess.run(['git', 'ls-files', 'frontend/src', 'frontend/scripts', 'frontend/public/index.html'], cwd=ROOT, capture_output=True, text=True).stdout.split()
screen = [f for f in files if re.search(r'\.(js|jsx|json|html)$', f) and not OWNER_ONLY.search(f)]
found = [f'{f}:{i} {line.strip()[:160]}' for f in screen for i, line in code_lines(ROOT / f) if hits(line)]
check(f'website: {len(screen)} student / public files, no "AI" word outside the brand', not found, '\n'.join(found))
check('website: the scan sees the owner-only screens it leaves out (the list is real)', sum(1 for f in files if OWNER_ONLY.search(f)) > 50)

sys.path.insert(0, str(ROOT / 'backend'))
os.environ.setdefault('MONGO_URL', 'mongodb://127.0.0.1:1')   # import only: nothing is read or written
os.environ.setdefault('DB_NAME', 'tejas_isolated_word_check')
from tejas import ai_solutions, mock_solutions  # noqa: E402

texts = {'solution list label': mock_solutions.AiSolution.model_fields['label'].default,
         'solution list note': mock_solutions.AiSolutionList.model_fields['disclosure'].default,
         'worked solution kind': ai_solutions.SolutionResponse.model_fields['source_kind'].default,
         'worked solution note': ai_solutions.SolutionResponse.model_fields['disclosure'].default}
check('server: what the solution doors tell students has no "AI" word', not any(hits(v) for v in texts.values()), texts)
backend = ROOT / 'backend/tejas'
lines = {'reports.py': 'report.', 'analysis_pdf.py': 's.para(', 'historical_rank.py': "'limitation'", 'ai_solutions.py': 'HTTPException('}
bad = [f'{f}:{i} {line.strip()[:160]}' for f, mark in lines.items() for i, line in code_lines(backend / f) if mark in line and hits(line)]
check('server: student PDF reports, rank note and the worked-solution door say no "AI"', not bad, '\n'.join(bad))
check('server: the brand stays (JEELIVE.AI is not a hit)', not hits('JEELIVE.AI · jeelive.ai') and hits('AI generated') == ['AI'])

f = [n for n, ok in RESULTS if not ok]
print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')
sys.exit(1 if f else 0)
