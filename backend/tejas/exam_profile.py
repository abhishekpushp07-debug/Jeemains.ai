"""MACHINE: the home exam's subject profile — subjects in order, short names, chapter-test minutes a question, paper size, the
Score-N name and its maximum. JeeLive's JEE Main profile is the default; a site sets its own under "profile" in assets/exams/site.json (LOCAL).
SUBJECTS / SHORT / MINUTES are live views: they read the profile at use, so a module keeps `for s in SUBJECTS` unchanged."""
import re
from collections.abc import Mapping, Sequence

from .exam_site import SITE

JEE = {'slug': 'jee-main', 'key': 'JEE Main', 'subjects': ['Physics', 'Chemistry', 'Mathematics'],
       'short': {'Physics': 'Physics', 'Chemistry': 'Chemistry', 'Mathematics': 'Maths'}, 'code': {'Physics': 'phy', 'Chemistry': 'chem', 'Mathematics': 'maths'},
       'minutes': {'Physics': 2.4, 'Chemistry': 1.6, 'Mathematics': 3.2}, 'paper': 75, 'per_subject': 25, 'numerical': True, 'score_figures': 8,
       'score_name': 'Score 200', 'score_target': 200, 'score_max': 300, 'hc_per_subject': None,
       'other_packs': True, 'series_section': 'AITS', 'matched_auto_ai': True,
       'matched_students': 'auto', 'witcircle': False}   # Students tak: JeeLive's card starts 'auto'; NeetLive 'off' = nothing of Matched reaches students   # Matched: other exams' packs carried as side databases; the series' section name


def profile():
    return {**JEE, **(SITE.get('profile') or {})}


class _Seq(Sequence):
    def __init__(self, key):
        self.key = key

    def _v(self):
        return tuple(profile()[self.key])

    def __getitem__(self, i):
        return self._v()[i]

    def __len__(self):
        return len(self._v())

    def __eq__(self, other):
        return tuple(self) == tuple(other)

    def __hash__(self):
        return hash(self._v())

    def __repr__(self):
        return repr(self._v())


class Live(Mapping):
    """A mapping recomputed from the profile at every read."""
    def __init__(self, make):
        self.make = make

    def __getitem__(self, k):
        return self.make()[k]

    def __iter__(self):
        return iter(self.make())

    def __len__(self):
        return len(self.make())

    def __repr__(self):
        return repr(self.make())


def _Map(key):
    return Live(lambda: profile()[key])


SUBJECTS, SHORT, CODE, MINUTES = _Seq('subjects'), _Map('short'), _Map('code'), _Map('minutes')
EXAMS = Live(lambda: {profile()['slug']: profile()['key']})   # the home exam: slug -> key


def paper_size():
    return profile()['paper']


def per_subject():
    return profile()['per_subject']


def key():
    return profile()['key']


def slug():
    return profile()['slug']


def mcq_only(exam=None):
    """True when the home exam is single-correct MCQ only (NEET UG) and `exam` is it (or not given)."""
    return not profile()['numerical'] and (exam is None or exam in (key(), slug()))


MCQ_ONLY_REASON = 'NEET UG is MCQ only: four options (A)–(D), one correct. This row reads as a numerical answer, so it is held.'


def one_paper_a_year(exam):
    """True when `exam` is the home exam and it sits one paper a year (NEET UG): a second PYQ of a year is warned, not refused."""
    return profile().get('papers_a_year') == 1 and exam in (key(), slug())


def key_reason(answer):
    return f"Key '{answer}' is not A–D. NEET UG answer keys are A, B, C or D."


def short(subject):
    return profile()['short'].get(subject, subject)


_NL = [(r'January din', 'NEET paper din'), (r'\b2027 Jan Attempt\b', None), (r'\bJan Attempt\b', None), (r'\bJanuary\b', 'NEET paper'), (r'\bJEE Main\b', None), (r'\bJEE\b', 'NEET'),
       (r'MCQ\s*/\s*numerical', 'MCQ'), (r'\bShifts\b', 'Papers'), (r'\bShift\b', 'Paper'), (r'\bshifts\b', 'papers'), (r'\bshift\b', 'paper'), (r'\bAITS\b', 'Series')]


def nl(text):
    """Matched's owner words: on a site without shifts (NeetLive) JeeLive's exam facts read as the home exam's (one paper, the All India
    series); on JeeLive the text as written."""
    if SITE['shifts'] is not False or not isinstance(text, str):   # JeeLive (shifts): as written
        return text
    key = profile()['key']
    for a, b in _NL:
        text = re.sub(a, b if b is not None else (f'{key} 2027' if '2027' in a else f'{key} paper' if 'Attempt' in a else key), text)
    return text


def id_cols(head='AITS ID'):
    """Export headers for a card id: the stored id stays its own column; where the site renames it, a display column beside it."""
    return [head] if nl(head) == head else ['ID', nl(head)]


def id_cells(v):
    return [v] if nl('AITS') == 'AITS' else [v, nl(v)]
