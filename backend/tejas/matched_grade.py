"""Matched (AITS JEE Main): rule version 1. The server's score and grade of one pair from the AI's field verdicts (the AI never gives a
score or a grade), the pool of AITS cards one real question is checked against, and the ladder that counts a mock's matched questions:
the owner's gate first, and when a mock stays under the aim the gate loosens by itself, one rung at a time (Same concept, then the same
subtopic, topic and chapter), until the aim is reached. Every match keeps its own rung, so nothing is shown as more than it is. Pure."""
import math
import re

RULE = 1
WEIGHTS = {'concept': 20, 'given': 20, 'asked': 15, 'method': 20, 'decisive_step': 15, 'relations': 5, 'structure': 5}
CREDIT = {'SAME': 1.0, 'CLOSE': 0.5, 'SWAPPED': 2.0 / 3.0, 'DIFFERENT': 0.0}
GRADES = ('A', 'B', 'C1', 'C2', 'D', 'E')
TRANSFER = ('DIRECT', 'ONE_STEP', 'NO')
LADDER = ('A', 'B', 'C1', 'C2', 'D', 'S', 'T', 'F')
NAMES = {'A': 'Same question', 'B': 'Twin', 'C1': 'Mirror', 'C2': 'Close variant', 'D': 'Same concept',
         'S': 'Same subtopic', 'T': 'Same topic', 'F': 'Same chapter', 'E': 'Not a match'}
DEFAULTS = {'aim': 45, 'floor': 40, 'gate': 'C2', 'last': 'F'}
POOL = {'text_top': 20, 'family_bonus': 0.12, 'keep': 40, 'shortlist_max': 5}
_WORD = re.compile(r'[a-z][a-z]+')
_STOP = frozenset(['the', 'and', 'for', 'with', 'that', 'this', 'from', 'are', 'its', 'into', 'which', 'when', 'then', 'than', 'each', 'one', 'two', 'three', 'four', 'five', 'given', 'find', 'value', 'values', 'question', 'questions', 'answer', 'option', 'options', 'correct', 'following', 'statement', 'statements', 'number', 'numbers', 'equal', 'equals', 'where', 'what', 'their', 'there', 'these', 'those', 'have', 'has', 'had', 'was', 'were', 'will', 'would', 'can', 'could', 'should', 'shall', 'also', 'only', 'both', 'such', 'using', 'used', 'use', 'let', 'any', 'all', 'not', 'but', 'our', 'your', 'them', 'they', 'his', 'her', 'who', 'whom', 'how', 'why', 'per', 'out', 'off', 'over', 'under', 'very', 'more', 'most', 'less', 'least'])


def score(verdicts):
    """0–100, one decimal. SWAPPED is legal only for 'asked'."""
    for f, v in verdicts.items():
        if v == 'SWAPPED' and f != 'asked':
            raise ValueError("SWAPPED is allowed only for 'asked'")
    return round(sum(WEIGHTS[f] * CREDIT[verdicts[f]] for f in WEIGHTS), 1)


def grade(verdicts, same_data, transfer, memory_based=False):
    """(score, grade) by the first rule that fits; a memory-based paper can never give an A."""
    s, v = score(verdicts), verdicts
    same = lambda *fs: all(v[f] == 'SAME' for f in fs)
    close = lambda f: v[f] in ('SAME', 'CLOSE')
    g3 = close('concept')
    g4 = close('method') and close('decisive_step') and (v['method'] == 'SAME' or v['decisive_step'] == 'SAME')
    g5 = v['asked'] != 'DIFFERENT'
    if all(x == 'SAME' for x in v.values()) and same_data and transfer == 'DIRECT':
        g = 'B' if memory_based else 'A'
    elif same('concept', 'given', 'asked', 'method', 'decisive_step') and s >= 90 and transfer == 'DIRECT':
        g = 'B'
    elif same('concept', 'given', 'decisive_step') and g5 and close('method') and s >= 80 and transfer in ('DIRECT', 'ONE_STEP'):
        g = 'C1'
    elif g3 and g4 and g5 and s >= 60 and transfer in ('DIRECT', 'ONE_STEP'):
        g = 'C2'
    elif g3:
        g = 'D'
    else:
        g = 'E'
    return s, g


def combine(g1, g2):
    """Two models: the same grade is CONFIRMED; different grades are DISPUTED at the lower one."""
    if g1 == g2:
        return g1, 'CONFIRMED'
    return max(g1, g2, key=GRADES.index), 'DISPUTED'


def check_pair(p):
    """The AI's judgement of one pair, checked field by field: (verdicts, reasons, same_data, transfer, visual_checked, differences)."""
    raw = p.get('verdicts') or {}
    verdicts, reasons = {}, {}
    for f in WEIGHTS:
        item = raw.get(f)
        v = item.get('v') if isinstance(item, dict) else item
        if v not in CREDIT or (v == 'SWAPPED' and f != 'asked'):
            raise ValueError(f'verdict {f}')
        verdicts[f] = v
        reasons[f] = str(item.get('why') or '')[:300] if isinstance(item, dict) else ''
    t = p.get('transfer')
    t = t.get('answer') if isinstance(t, dict) else t
    if t not in TRANSFER or not isinstance(p.get('same_data'), bool):
        raise ValueError('transfer')
    diffs = [str(x)[:300] for x in (p.get('differences') or [])[:12]]
    return verdicts, reasons, p['same_data'], t, p.get('visual_checked') is not False, diffs


def norm(text):
    return ' '.join(str(text or '').replace('&', 'and').split()).casefold()


def words(*texts):
    """The distinct content words of some text (no numbers, no short or common words), at most 400."""
    out = []
    seen = set()
    for t in texts:
        for w in _WORD.findall(str(t or '').casefold()):
            if len(w) > 2 and w not in _STOP and w not in seen:
                seen.add(w)
                out.append(w)
                if len(out) >= 400:
                    return out
    return out


def similarity(a, b):
    """Cosine of two word sets: 0 (nothing shared) to 1 (the same words)."""
    if not a or not b:
        return 0.0
    return len(a & b) / math.sqrt(len(a) * len(b))


def pool(real_words, real_families, cards, rule=POOL):
    """The AITS cards one real question is checked against: the text's best, and every card of its chapter families helped by a bonus.
    cards: [(key, words set, families set)] of the same subject. Returns [(key, route, score)] best first, at most rule['keep']."""
    scored = []
    for key, w, fams in cards:
        s = similarity(real_words, w)
        fam = bool(real_families & fams)
        scored.append((key, 'FAMILY' if fam else 'TEXT', s + (rule['family_bonus'] if fam else 0.0), s))
    top = {k for k, _, _, _ in sorted(scored, key=lambda x: (-x[3], x[0]))[:rule['text_top']]}
    keep = [x for x in scored if x[1] == 'FAMILY' or x[0] in top]
    keep.sort(key=lambda x: (-x[2], x[0]))
    return [(k, r, round(s, 4)) for k, r, s, _ in keep[:rule['keep']]]


def tag_tier(card_paths, real_keys):
    """The rung two questions reach by their tags alone: 'S' same family, topic and subtopic; 'T' same family and topic; 'F' same
    family; None. card_paths: [(family, topic, subtopic)] normalised; real_keys: {'S': set, 'T': set, 'F': set} of the real papers."""
    best = None
    for fam, top, sub in card_paths:
        if not fam:
            continue
        if top and sub and (fam, top, sub) in real_keys['S']:
            return 'S'
        if top and (fam, top) in real_keys['T']:
            best = 'T'
        elif best is None and fam in real_keys['F']:
            best = 'F'
    return best


def better(a, b):
    """The stronger of two rungs (None = none)."""
    if a is None:
        return b
    if b is None:
        return a
    return a if LADDER.index(a) <= LADDER.index(b) else b


def mock_view(tiers, aim, floor, gate, last='F'):
    """One mock: tiers = {q: rung or None}. The gate stays where the owner put it while the mock reaches the aim there; otherwise it
    loosens rung by rung, never past `last`. Returns counts per rung, the gate used, matched count and a state (ok / low / short)."""
    have = [t for t in tiers.values() if t]
    each = {t: sum(1 for x in have if x == t) for t in LADDER}
    upto, n = {}, 0
    for t in LADDER:
        n += each[t]
        upto[t] = n
    start, stop = LADDER.index(gate), LADDER.index(last)
    used = next((t for t in LADDER[start:stop + 1] if upto[t] >= aim), LADDER[max(start, stop)])
    matched = upto[used]
    return {'each': each, 'upto': upto, 'gate': used, 'loosened': used != gate, 'matched': matched,
            'state': 'ok' if matched >= aim else 'low' if matched >= floor else 'short'}
