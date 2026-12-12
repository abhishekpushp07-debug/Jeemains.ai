"""Matched from the whole database (Phase 3, pocket 2): "sabse paas" (closest), the 38–51 choice of a shift and its five checks. Pure.
Closest, first difference decides: 1 rung (Same question > Twin > Mirror > Close variant > Same concept > Same subtopic > Same topic >
Same chapter); 2 rule v1 score (a rung from tags only: the code's likeness); 3 DIRECT before ONE_STEP; 4 both AI agreed before one AI before
disputed; 5 same data form and structure (F3, F10); 6 same answer format; 7 on the website earlier; 8 the fixed id.
A shift: its questions in the order of their closest match over the whole paper, no subject quota. Firm = at the gate (Close variant) or
above: all of them when 38–51; the closest 51 when more; when fewer, filled in order Same concept, Same subtopic, Same topic, and only then
Same chapter (with a red note to the owner). 38 is never missed while the paper has matches. On a tie a card not used yet goes first."""
import hashlib
import json

from .exam_profile import nl   # noqa: E402  Matched owner words on NeetLive
from . import matched_grade as G

LADDER = G.LADDER
LOW, HIGH, GATE = 38, 51, 'C2'
NEAREST = 4
TRANSFER = {'DIRECT': 0, 'ONE_STEP': 1}
AGREE = {'CONFIRMED': 0, '': 1, None: 1, 'DISPUTED': 2}
FILL = ('D', 'S', 'T')


def rank(m):
    """The order of rule 1–7 (the fixed id comes last, where it is needed)."""
    return (LADDER.index(m['rung']), -float(m.get('score') or 0), TRANSFER.get(m.get('transfer'), 2), AGREE.get(m.get('agree'), 1),
            0 if m.get('same_form') else 1, 0 if m.get('same_format') else 1, float(m.get('visible_from') or 9e18))


def nearest(matches, n=NEAREST):
    """The nearest n matches of one real question, closest first (never "Not a match")."""
    return sorted((m for m in matches if m.get('rung') in LADDER), key=lambda m: (rank(m), m['card']))[:n]


def ordered(best):
    """[(real, closest match)] in shift order: by closest; on a tie a real whose card is still unused goes first, then the fixed id."""
    rows = sorted(best, key=lambda x: (rank(x[1]), x[1]['card'], x[0]))
    out, used = [], set()
    i = 0
    while i < len(rows):
        j = i
        while j < len(rows) and rank(rows[j][1]) == rank(rows[i][1]):
            j += 1
        group = rows[i:j]
        while group:
            x = next((y for y in group if y[1]['card'] not in used), group[0])
            group.remove(x)
            out.append(x)
            used.add(x[1]['card'])
        i = j
    return out


def choose(best, low=LOW, high=HIGH, gate=GATE):
    """{chosen: [(real, match)], more_firm: [...], filled: {rung: n}, red: bool} for one shift."""
    rows = ordered(best)
    g = LADDER.index(gate)
    firm = [x for x in rows if LADDER.index(x[1]['rung']) <= g]
    if len(firm) > high:
        return {'chosen': firm[:high], 'more_firm': firm[high:], 'filled': {}, 'red': False}
    chosen, filled = list(firm), {}
    for rung in FILL + ('F',):
        for x in rows:
            if len(chosen) >= low:
                break
            if x[1]['rung'] == rung:
                chosen.append(x)
                filled[rung] = filled.get(rung, 0) + 1
    return {'chosen': chosen, 'more_firm': [], 'filled': filled, 'red': bool(filled.get('F'))}


def signature(chosen):
    return hashlib.sha256(json.dumps([(r, m['card'], m['rung']) for r, m in chosen]).encode()).hexdigest()[:16]


def checks(asked, read, checked, pick, shift_start, low=LOW, high=HIGH, again=None):
    """The shift's "Pakki jaanch": five green or red marks. Students see the shift only when all five are green."""
    n = len(pick['chosen'])
    late = [m for _, m in pick['chosen'] if not m.get('visible_from') or m['visible_from'] >= shift_start]
    marks = [('read', read >= asked > 0, f'{read}/{asked} padhe, {checked}/{asked} jaanche'),
             ('rung', not pick['red'], 'Koi match Same topic se neeche nahi' if not pick['red'] else f"{pick['filled'].get('F', 0)} match sirf Same chapter ke (laal)"),
             ('before', not late, nl('Har source shift se pehle website par tha') if not late else nl(f'{len(late)} source shift ke baad ke')),
             ('count', low <= n <= high, f'{n} match (seema {low}–{high})'),
             ('same', again is None or again == signature(pick['chosen']), 'Dobara chalane par wahi list')]
    marks[0] = ('read', read >= asked > 0 and checked >= asked, marks[0][2])
    return [{'key': k, 'ok': bool(ok), 'text': t} for k, ok, t in marks]
