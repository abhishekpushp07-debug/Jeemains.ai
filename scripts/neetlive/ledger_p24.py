"""TEST-ONLY tool (NeetLive Phase 24, pockets B / W): every frontend hit of a 3-subject / 75 / Mathematics / Maths / PCM / "teeno"
assumption with its status: fixed (the line differs from git HEAD in a file this phase changed), deferred (a later NEET phase), or explained
(JEE-only code for the hidden exams, or not a subject assumption). Writes memory/neetlive/LEDGER_P24.csv; prints counts and open rows."""
import csv, re, subprocess
from pathlib import Path

SRC = Path('/app/frontend/src')
PAT = r'Mathematics|Maths\b|\bPCM\b|\b75\b|three subjects|3 subjects|\bteeno\b'
FIXED = {'lib/examProfile.js', 'lib/choice.js', 'lib/highChance.js', 'lib/hcChapterwise.js', 'features/HighChance.js', 'components/highchance/PickList.js',
         'components/highchance/cw/CwPick.js', 'components/highchance/cw/CwCount.js', 'components/highchance/cw/CwDoors.js', 'components/highchance/HcParts.js',
         'components/highchance/HcChapters.js', 'components/choice/ShuffleCounts.js', 'components/choice/ChooseQuestions.js', 'components/choice/RandomDialog.js',
         'components/choice/ChoiceStart.js', 'components/choice/ChooseChapters.js', 'components/highchance/cw/CwChapters.js', 'components/misfire/MockSetup.js',
         'components/results/SolutionNavigator.js', 'features/admin/AdminHighChance.js', 'features/admin/AdminChoice.js', 'components/master/QuestionLinks.js',
         'components/admin/AdminShared.js', 'features/ExamSection.js'}
DEFER = {   # path prefix: (phase, why)
    'features/score200/': ('Phase 26', 'Score 650 student pages: behind the calm coming-soon on NEET (App.js) until the NEET releases / MCQ-only rules'),
    'features/admin/score200/': ('Phase 26', 'Score 650 owner pages: behind coming-soon on NEET (AdminWorkspace)'),
    'components/series/': ('Phase 30', 'All India series day cards / start sheet (JEE series; the NEET series address is Phase 30)'),
    'components/SeriesExplainer.js': ('Phase 30', 'All India series explainer (JEE series)'), 'features/LiveSeries.js': ('Phase 30', 'All India JEE series page'),
    'components/home/HomeParts.js': ('Phase 30', 'Home series banner (JEE series)'),
    'components/rank/': ('Phase 40s', 'Rank / college predictor (JEE ranks)'), 'features/Rank.js': ('Phase 40s', 'Rank page (JEE)'),
    'seo/': ('Phase 31', 'public SEO pages (words)'), 'features/Info.js': ('Phase 31', "public Info page ('Mathematics and diagrams' = equation rendering words)"),
    'features/admin/matched/': ('Phase 33+', 'Matched (JEE AITS ↔ PYQ) owner pages'), 'lib/matched.js': ('Phase 33+', 'Matched (JEE) helper'),
}
JEE_ONLY = {'features/JeeMainHub.js': 'JEE Main hub (hidden, unrouted)', 'features/PyqCatalogue.js': 'JEE Main PYQ catalogue (unrouted on NeetLive)',
            'lib/exams.js': 'KNOWN exams keep the hidden JEE / BITSAT / COMEDK entries', 'features/StudioImport.js': 'JEE Excel import template (owner, hidden exam)',
            'features/ChapterBookStudio.js': 'JEE chapter book studio (Maths books)', 'components/books/HeldFixer.js': 'JEE book reader subject words'}
NOT_SUBJECT = re.compile(r'>= 75|0\.75|75%|\* 0\.75|teeno step|teeno poore|3 se kam|75 sawaal\) Matched|accuracy >= 75')   # 'teeno poore' = the three Potential steps


def changed(f, text, cache={}):
    if f not in cache:
        cache[f] = subprocess.run(['git', 'show', f'HEAD:frontend/src/{f}'], cwd='/app', capture_output=True, text=True).stdout
    return text.strip() not in cache[f]


def status(f, text):
    if f in FIXED and changed(f, text):
        return 'fixed', 'reads the home exam profile (lib/examProfile.js; NEET: P C B Z, 180, 45) or neutral words'
    if NOT_SUBJECT.search(text):
        return 'explained', 'not a subject assumption (percent / thresholds / step count)'
    if f == 'lib/examProfile.js':
        return 'explained', 'the MACHINE profile itself: JeeLive JEE Main default (P C M, 75, 25)'
    if 'TINY' in text or "Mathematics: Calculator" in text:
        return 'explained', 'the JEE subject kept in a lookup beside Botany / Zoology'
    for k, (ph, why) in DEFER.items():
        if f.startswith(k):
            return 'deferred', f'{ph}: {why}'
    if f in JEE_ONLY:
        return 'explained', 'JEE-only: ' + JEE_ONLY[f]
    return 'open', 'review'


def main():
    out = subprocess.run(['rg', '-n', '--no-heading', '-e', PAT, '--glob', '*.js', '--glob', '!*.test.js', '.'], cwd=SRC, capture_output=True, text=True).stdout
    rows = []
    for line in out.splitlines():
        f, n, text = line.split(':', 2)
        f = f[2:] if f.startswith('./') else f
        rows.append((f, int(n), text.strip()[:160], *status(f, text)))
    rx = re.compile(PAT)
    for f in sorted(FIXED):   # hits that were in the last saved version and are gone now: fixed by removal
        old = subprocess.run(['git', 'show', f'HEAD:frontend/src/{f}'], cwd='/app', capture_output=True, text=True).stdout.splitlines()
        now = set(l.strip() for l in (SRC / f).read_text().splitlines()) if (SRC / f).exists() else set()
        for n, l in enumerate(old, 1):
            if rx.search(l) and l.strip() not in now:
                rows.append((f, n, l.strip()[:160], 'fixed', 'HEAD line replaced: now reads the home exam profile (removed hit, line no. as in HEAD)'))
    with open('/app/memory/neetlive/LEDGER_P24.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['file', 'line', 'text', 'status', 'why']); w.writerows(rows)
    c = {}
    for r in rows:
        c[r[3]] = c.get(r[3], 0) + 1
    print('rows', len(rows), c)
    for r in rows:
        if r[3] == 'open':
            print('OPEN', r[0], r[1], r[2][:110])


main()
