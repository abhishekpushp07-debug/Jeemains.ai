"""Exam pack: every fact about one exam that the matching engine needs, read from a data file (tejas/exam_packs/<id>.json): subjects,
question formats, shifts, database sections, where the chapter list lives, the tag fields and their rules, the score fields, the
difficulty formula and level bands, and the grading rule (field weights, verdict credit, the grade rules in order, the ladder and its
names, the pool limits). The engine never names an exam, a subject or a section: it asks the pack. Pure; no database, no AI."""
import json
import re
import unicodedata
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .exam_profile import profile

DIR = Path(__file__).with_name('exam_packs')
VERDICTS = ('SAME', 'CLOSE', 'SWAPPED', 'DIFFERENT')
WHEN = {'all_same', 'same_data', 'same', 'close', 'one_same_of', 'not_different', 'score_min', 'transfer'}
_SLUG = re.compile(r'[a-z0-9][a-z0-9-]{1,40}')
_DASH = re.compile('[\u2212\u2013\u2014\u2010\u2011]')
_CACHE = {}


class PackError(ValueError):
    pass


def _need(ok, what):
    if not ok:
        raise PackError(f'exam pack: {what}')


def _names(xs, what):
    _need(isinstance(xs, list) and xs and all(isinstance(x, str) and x.strip() for x in xs) and len(set(xs)) == len(xs), f'{what} must be a list of distinct names')
    return tuple(xs)


class Pack:
    def __init__(self, data):
        _need(isinstance(data, dict), 'not an object')
        self.data = data
        self.id = data.get('id')
        _need(isinstance(self.id, str) and _SLUG.fullmatch(self.id), 'id must be a short slug')
        _need(isinstance(data.get('version'), int) and not isinstance(data['version'], bool) and data['version'] >= 1, 'version must be 1 or more')
        self.version, self.name = data['version'], data.get('name')
        _need(isinstance(self.name, str) and self.name.strip(), 'name missing')
        self.subjects = _names(data.get('subjects'), 'subjects')
        self.shifts = _names(data.get('shifts'), 'shifts')
        self._formats(data.get('formats'))
        self._sections(data.get('sections'))
        ch = data.get('chapters')
        _need(isinstance(ch, dict) and (isinstance(ch.get('source'), str) or isinstance(ch.get('families'), list)), 'chapters needs a source or a families list')
        self.chapters = ch
        self._tags(data.get('tags'))
        self._scores(data.get('scores'))
        self._levels(data.get('levels'))
        self._grading(data.get('grading'))

    # ---------- reading the pack (each part checked once, here) ----------

    def _formats(self, f):
        _need(isinstance(f, dict) and f, 'formats missing')
        self.formats = {}
        for k, v in f.items():
            _need(isinstance(k, str) and k and isinstance(v, dict), f'format {k!r}')
            opts = v.get('options')
            _need(opts is None or (isinstance(opts, str) and len(opts) >= 2 and opts.isupper() and len(set(opts)) == len(opts)), f'format {k} options')
            self.formats[k] = opts

    def _sections(self, s):
        _need(isinstance(s, list) and s and all(isinstance(x, dict) and isinstance(x.get('id'), str) and isinstance(x.get('name'), str) for x in s), 'sections')
        self.sections = {x['id']: x['name'] for x in s}
        _need(len(self.sections) == len(s), 'section ids repeat')

    def _tags(self, t):
        _need(isinstance(t, dict) and isinstance(t.get('fields'), list) and t['fields'], 'tags.fields missing')
        self.tag_fields, self.tag_choices, self.tag_required = [], {}, []
        for f in t['fields']:
            _need(isinstance(f, dict) and isinstance(f.get('id'), str) and isinstance(f.get('name'), str) and f.get('kind') in ('text', 'choice'), f'tag field {f!r}')
            if f['kind'] == 'choice':
                self.tag_choices[f['id']] = _names(f.get('choices'), f'tag {f["id"]} choices')
            else:
                _need(isinstance(f.get('words'), int) and f['words'] > 0, f'tag {f["id"]} words')
            if f.get('required'):
                self.tag_required.append(f['id'])
            self.tag_fields.append(f['id'])
        _need(len(set(self.tag_fields)) == len(self.tag_fields), 'tag ids repeat')
        _need(self.tag_required, 'at least one tag must be required')
        self.tag_chars = t.get('max_chars')
        _need(isinstance(self.tag_chars, int) and self.tag_chars > 0, 'tags.max_chars')
        self.tag_words = _names(t.get('match_words'), 'tags.match_words')
        _need(set(self.tag_words) <= set(self.tag_fields) - set(self.tag_choices), 'tags.match_words must be text tags')
        self.tag_rules = t.get('writing_rules') or ''

    def _scores(self, s):
        _need(isinstance(s, dict), 'scores missing')
        sc = s.get('scale')
        _need(isinstance(sc, list) and len(sc) == 2 and all(isinstance(x, int) and not isinstance(x, bool) for x in sc) and sc[0] < sc[1], 'scores.scale')
        self.lo, self.hi = sc
        self.inputs = _names(s.get('inputs'), 'scores.inputs')
        w = s.get('weights')
        _need(isinstance(w, list) and len(w) == len(self.inputs) and all(isinstance(x, int) and not isinstance(x, bool) and x > 0 for x in w), 'scores.weights')
        self.weights, self.weight_total = tuple(w), sum(w)
        self.difficulty_field = s.get('difficulty')
        _need(isinstance(self.difficulty_field, str) and self.difficulty_field, 'scores.difficulty')
        self.others = tuple(s.get('others') or ())
        _need(len(set(self.others)) == len(self.others) and not set(self.others) & (set(self.inputs) | {self.difficulty_field}), 'scores.others repeat a field')
        self.score_fields = (self.difficulty_field,) + self.inputs + self.others
        self.rubric = s.get('rubric') or f'{self.id}-difficulty'

    def _levels(self, lv):
        _need(isinstance(lv, dict) and isinstance(lv.get('bands'), list) and lv['bands'], 'levels.bands missing')
        tops = [b[0] for b in lv['bands']]
        _need(all(isinstance(b, list) and len(b) == 3 and isinstance(b[0], int) and isinstance(b[1], str) and isinstance(b[2], str) for b in lv['bands']), 'levels.bands rows')
        _need(tops == sorted(set(tops)) and tops[0] >= self.lo and tops[-1] == self.hi, 'levels.bands must rise and end at the top of the scale')
        self.bands = tuple(tuple(b) for b in lv['bands'])
        self.level_keys = tuple(b[1] for b in self.bands)
        _need(len(set(self.level_keys)) == len(self.level_keys), 'level keys repeat')
        self.level_names = {b[1]: b[2] for b in self.bands}
        self.levels_rule = lv.get('rule') or f'{self.id}-levels'

    def _grading(self, g):
        _need(isinstance(g, dict), 'grading missing')
        self.rule = g.get('rule')
        _need(isinstance(self.rule, int) and self.rule >= 1, 'grading.rule')
        f, c = g.get('fields'), g.get('credit')
        _need(isinstance(f, dict) and f and all(isinstance(v, int) and v > 0 for v in f.values()), 'grading.fields')
        _need(isinstance(c, dict) and {'SAME', 'DIFFERENT'} <= set(c) <= set(VERDICTS) and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in c.values()), 'grading.credit')
        self.fields, self.credit = dict(f), dict(c)
        self.swappable = tuple(g.get('swappable') or ())
        _need(set(self.swappable) <= set(f) and (not self.swappable or 'SWAPPED' in c), 'grading.swappable')
        self.transfer = _names(g.get('transfer'), 'grading.transfer')
        self.fallback = g.get('fallback')
        self.grades = []
        for r in g.get('grades') or []:
            w = r.get('when') if isinstance(r, dict) else None
            _need(isinstance(r, dict) and isinstance(r.get('id'), str) and isinstance(w, dict) and set(w) <= WHEN, f'grade rule {r!r}')
            for k in ('same', 'close', 'one_same_of', 'not_different'):
                _need(set(w.get(k) or ()) <= set(f), f'grade {r["id"]}.{k} names an unknown field')
            _need(set(w.get('transfer') or ()) <= set(self.transfer), f'grade {r["id"]}.transfer')
            self.grades.append(r)
        ids = [r['id'] for r in self.grades]
        _need(ids and len(set(ids)) == len(ids) and isinstance(self.fallback, str) and self.fallback not in ids, 'grades / fallback')
        _need(all(r.get('memory') in (None, *ids) for r in self.grades), 'a memory grade must be one of the grades')
        self.grade_order = tuple(ids) + (self.fallback,)
        self.ladder = _names(g.get('ladder'), 'grading.ladder')
        _need(set(ids) <= set(self.ladder) and self.fallback not in self.ladder, 'the ladder holds every grade but the fallback')
        self.rung_names = g.get('names') or {}
        _need(set(self.ladder) | {self.fallback} <= set(self.rung_names), 'grading.names misses a rung')
        self.defaults, self.pool = g.get('defaults') or {}, g.get('pool') or {}
        _need({self.defaults.get('gate'), self.defaults.get('last')} <= set(self.ladder), 'grading.defaults gate / last')
        _need(all(isinstance(self.pool.get(k), (int, float)) for k in ('text_top', 'family_bonus', 'keep', 'shortlist_max')), 'grading.pool')

    # ---------- scores, difficulty, level ----------

    def score(self, v):
        """An integer on the pack's scale, or None (blank, text, a fraction, outside the scale)."""
        if isinstance(v, bool) or v is None:
            return None
        if isinstance(v, float):
            if not v.is_integer():
                return None
            v = int(v)
        if isinstance(v, str):
            v = v.strip()
            if not re.fullmatch(r'\d{1,%d}' % len(str(self.hi)), v):
                return None
            v = int(v)
        return v if isinstance(v, int) and self.lo <= v <= self.hi else None

    def difficulty(self, values):
        """(Difficulty, weighted numerator, missing inputs): the weighted mean of the inputs, rounded half up."""
        got = [self.score(values.get(k)) for k in self.inputs]
        missing = [k for k, v in zip(self.inputs, got) if v is None]
        if missing:
            return None, None, missing
        top = sum(w * v for w, v in zip(self.weights, got))
        return (top + self.weight_total // 2) // self.weight_total, top, []

    def level(self, value):
        """The level key of a Difficulty on the scale, else None. A band someone typed is never read for this."""
        if isinstance(value, bool) or not isinstance(value, int) or not self.lo <= value <= self.hi:
            return None
        return next(key for top, key, _ in self.bands if value <= top)

    def level_name(self, value):
        return self.level_names.get(self.level(value))

    # ---------- tags ----------

    def tags(self, raw):
        """The tag fields cleaned: text cut to max_chars, a choice kept only when it is one of its choices; a required field left
        empty raises ValueError('fingerprint')."""
        raw = raw if isinstance(raw, dict) else {}
        out = {f: str(raw.get(f) or '').strip()[:self.tag_chars] for f in self.tag_fields}
        for f, allowed in self.tag_choices.items():
            v = out[f].upper().replace(' ', '_')
            out[f] = v if v in allowed else ''
        if any(not out[f] for f in self.tag_required):
            raise ValueError('fingerprint')
        return out

    def tag_text(self, tags):
        """The text tags that feed word matching, in pack order."""
        return [(tags or {}).get(f) for f in self.tag_words]

    # ---------- answers ----------

    def answer(self, fmt, v):
        """The printed key in one form: a choice letter of that format, or a number as plain decimal text. None when not valid."""
        if fmt not in self.formats or v is None or isinstance(v, bool):
            return None
        text = _DASH.sub('-', unicodedata.normalize('NFKC', str(v))).strip()
        opts = self.formats[fmt]
        if opts:
            t = text.upper()
            return t if len(t) == 1 and t in opts and len(text) == 1 else None
        try:
            n = Decimal(text)
        except InvalidOperation:
            return None
        if not n.is_finite():
            return None
        n = n.normalize()
        return format(n.quantize(Decimal(1)) if n == n.to_integral() else n, 'f')

    # ---------- grading one pair ----------

    def pair_score(self, verdicts):
        """0-100, one decimal, from the field verdicts. SWAPPED is legal only for a swappable field."""
        for f, v in verdicts.items():
            if v == 'SWAPPED' and f not in self.swappable:
                raise ValueError(f'SWAPPED is not allowed for {f!r}')
        return round(sum(self.fields[f] * self.credit[verdicts[f]] for f in self.fields), 1)

    def grade(self, verdicts, same_data, transfer, memory_based=False):
        """(score, grade): the first rule that fits; a memory-based paper takes the rule's memory grade when it has one."""
        s = self.pair_score(verdicts)
        for r in self.grades:
            if _fits(r['when'], verdicts, s, same_data, transfer):
                return s, (r.get('memory') or r['id']) if memory_based else r['id']
        return s, self.fallback

    def combine(self, g1, g2):
        """Two models: the same grade is CONFIRMED; different grades are DISPUTED at the lower one."""
        if g1 == g2:
            return g1, 'CONFIRMED'
        return max(g1, g2, key=self.grade_order.index), 'DISPUTED'

    def check_pair(self, p):
        """One model's judgement of one pair, checked field by field: (verdicts, reasons, same_data, transfer, visual_checked, differences)."""
        raw = p.get('verdicts') or {}
        verdicts, reasons = {}, {}
        for f in self.fields:
            item = raw.get(f)
            v = item.get('v') if isinstance(item, dict) else item
            if v not in self.credit or (v == 'SWAPPED' and f not in self.swappable):
                raise ValueError(f'verdict {f}')
            verdicts[f] = v
            reasons[f] = str(item.get('why') or '')[:300] if isinstance(item, dict) else ''
        t = p.get('transfer')
        t = t.get('answer') if isinstance(t, dict) else t
        if t not in self.transfer or not isinstance(p.get('same_data'), bool):
            raise ValueError('transfer')
        diffs = [str(x)[:300] for x in (p.get('differences') or [])[:12]]
        return verdicts, reasons, p['same_data'], t, p.get('visual_checked') is not False, diffs

    def rung_name(self, g):
        return self.rung_names.get(g)

    # ---------- the wall between exams ----------

    def owns(self, item):
        """True only for a card or paper of this exam: nothing of another exam is ever compared with it."""
        return isinstance(item, dict) and item.get('exam') == self.id


def _fits(w, v, s, same_data, transfer):
    if w.get('all_same') and not all(x == 'SAME' for x in v.values()):
        return False
    if 'same_data' in w and bool(same_data) != bool(w['same_data']):
        return False
    if any(v[f] != 'SAME' for f in w.get('same', ())):
        return False
    if any(v[f] not in ('SAME', 'CLOSE') for f in w.get('close', ())):
        return False
    if w.get('one_same_of') and not any(v[f] == 'SAME' for f in w['one_same_of']):
        return False
    if any(v[f] == 'DIFFERENT' for f in w.get('not_different', ())):
        return False
    if 'score_min' in w and s < w['score_min']:
        return False
    return 'transfer' not in w or transfer in w['transfer']


def from_data(data):
    return Pack(data)


def home():
    """The home exam's pack id, from the site's profile."""
    return profile()['slug']


def load(exam_id):
    """The pack of one exam from tejas/exam_packs/<id>.json, read and checked once per process. A site whose profile carries no
    other exam's pack loads only its home pack."""
    if exam_id not in _CACHE:
        _need(isinstance(exam_id, str) and _SLUG.fullmatch(exam_id) and (DIR / f'{exam_id}.json').is_file() and exam_id in ids(), f'no pack {exam_id!r}')
        pack = Pack(json.loads((DIR / f'{exam_id}.json').read_text(encoding='utf-8')))
        _need(pack.id == exam_id, f'{exam_id}.json carries id {pack.id!r}')
        _CACHE[exam_id] = pack
    return _CACHE[exam_id]


def ids():
    every = sorted(p.stem for p in DIR.glob('*.json'))
    return every if profile()['other_packs'] else [x for x in every if x == home()]
