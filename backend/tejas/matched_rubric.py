"""Matched (AITS JEE Main): the card's fixed rules. Field ids, Difficulty, its bands, the AITS id. Pure; no database, no AI."""
import re
import unicodedata
from decimal import Decimal, InvalidOperation

RUBRIC = 'difficulty-v1'
from .series_const import ID as SERIES, TOTAL as _DAYS   # noqa: E402  the home exam's AITS id and its days (series_const)
from .exam_profile import profile as _profile   # noqa: E402  the home exam (JeeLive: jee-main, 50 x 75, P/C/M, MCQ + numerical)
EXAM, EXAM_KEY = _profile()['slug'], _profile()['key']
MOCKS, PER_MOCK = _DAYS, _profile()['paper']
SUBJECTS = tuple(_profile()['subjects'])
FORMATS = ('mcq', 'numerical') if _profile()['numerical'] else ('mcq',)   # NeetLive: single-correct MCQ only
from .exam_site import SITE as _SITE   # noqa: E402
SHIFTS = _SITE['shifts'] is not False   # JeeLive: a real paper is one of many shifts; NeetLive: one paper
QW = len(str(PER_MOCK))   # digits of Q in an id: JeeLive 2 (Q01..Q75), NeetLive 3 (Q001..Q180)
INPUTS = ('concept_depth', 'reasoning_load', 'execution_load', 'recall_demand', 'interpretation', 'trap_risk')
WEIGHTS = (25, 24, 21, 10, 10, 10)
RATINGS = ('difficulty',) + INPUTS + (
    'numerical_emphasis', 'graph_presence', 'visual_presence', 'graph_reasoning', 'directness', 'time_demand', 'shortcut_value',
    'chapter_integration', 'historical_chapter_significance', 'internal_repeat_strength', 'precision_and_constraints', 'numerical_entry',
    'taxonomy_evidence', 'printed_key_alignment', 'search_evidence_completeness')
LEVELS_RULE = 'levels-4-v1'
LEVELS = ((37, 'easy', 'Easy'), (50, 'medium', 'Medium'), (59, 'hard', 'Hard'), (100, 'extremely_hard', 'Extremely hard'))   # 60 is Extremely hard
LEVEL_KEYS = tuple(k for _, k, _ in LEVELS)
LEVEL_NAME = {k: n for _, k, n in LEVELS}
_ID = re.compile(rf'AITS-M(\d{{2}})-Q(\d{{{QW}}})')
_DASH = re.compile('[\u2212\u2013\u2014\u2010\u2011]')


def score(v):
    """An integer 0..100, or None (blank, text, a fraction, outside the scale)."""
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, float):
        if not v.is_integer():
            return None
        v = int(v)
    if isinstance(v, str):
        v = v.strip()
        if not re.fullmatch(r'\d{1,3}', v):
            return None
        v = int(v)
    return v if isinstance(v, int) and 0 <= v <= 100 else None


def difficulty(values):
    """(Difficulty, weighted numerator, missing inputs). Integer half-up: floor((25C + 24R + 21E + 10F + 10I + 10T + 50) / 100)."""
    got = [score(values.get(k)) for k in INPUTS]
    missing = [k for k, v in zip(INPUTS, got) if v is None]
    if missing:
        return None, None, missing
    top = sum(w * v for w, v in zip(WEIGHTS, got))
    return (top + 50) // 100, top, []


def level(value):
    """'easy' | 'medium' | 'hard' | 'extremely_hard' for a Difficulty 0..100, else None. The band a workbook wrote is never read for this."""
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 100:
        return None
    return next(key for top, key, _ in LEVELS if value <= top)


def band(value):
    """The level's name as the owner reads it ('Medium'), or None."""
    return LEVEL_NAME.get(level(value))


def level_gap(a, b):
    """How many levels apart two Difficulty scores are, or None when one of them is missing."""
    x, y = level(a), level(b)
    return abs(LEVEL_KEYS.index(x) - LEVEL_KEYS.index(y)) if x and y else None


def aits_id(mock, q):
    return f'AITS-M{mock:02d}-Q{q:0{QW}d}'


def card_key(mock, q):
    return f'M{mock:02d}-Q{q:0{QW}d}'


def parse_id(text):
    """(mock, q) from 'AITS-M01-Q01', or None."""
    m = _ID.fullmatch(str(text or '').strip())
    return (int(m[1]), int(m[2])) if m else None


def in_scope(mock, q):
    return isinstance(mock, int) and isinstance(q, int) and 1 <= mock <= MOCKS and 1 <= q <= PER_MOCK


def answer(fmt, v):
    """The printed key in one form: an MCQ letter A–D; a number as plain decimal text (every minus sign one sign). None when not valid."""
    if v is None or isinstance(v, bool):
        return None
    text = _DASH.sub('-', unicodedata.normalize('NFKC', str(v))).strip()
    if fmt == 'mcq':
        return text.upper() if re.fullmatch(r'[A-Da-d]', text) else None
    try:
        n = Decimal(text)
    except InvalidOperation:
        return None
    if not n.is_finite():
        return None
    n = n.normalize()
    return format(n.quantize(Decimal(1)) if n == n.to_integral() else n, 'f')
