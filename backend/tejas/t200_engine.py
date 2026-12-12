"""Score 200 weightage paper ("Make my paper"): a fresh 75-question paper on one published mock's recipe, drawn only from the same
series' eligible released items. Hard rules (never relaxed): per subject the recipe's allocation chapter x five-point bin counts,
20 MCQ then 5 numerical, exactly 8 credited figures, at most one question per route, no near-identical stems, a combination that is
neither the unmodified reference nor one issued before. Preferences: unseen IDs first, then the recipe's own format / figure
placement, then items outside the reference form. A request that cannot be met returns the blocked cells and the missing supply."""
import hashlib
import random
import re
from collections import Counter, defaultdict

from .t200_check import FAMILIES, norm, phase_of
from .t200_read import PAPER, PER, SUBJECTS

TYPES = ((False, False), (False, True), (True, False), (True, True))   # (numerical, credited figure)
from .t200_read import NUMQ, FIGS
from .exam_profile import SHORT
FIG_RULE = FIGS is not None   # JEE: exactly 8 credited figures a subject; NEET: no figure-count rule (profile)
NUM, FIG, BUDGET, TRIES, KEEP = NUMQ, FIGS or 0, 190, 40, 3   # NUM: numerical a subject from the profile (NEET 0)


def shingles(text):
    w = norm(text).split()
    return frozenset(' '.join(w[i:i + 4]) for i in range(max(1, len(w) - 3)))


def near(a, b):
    if not a or not b:
        return False
    return len(a & b) / max(1, len(a | b)) >= 0.5


def combo(ids):
    return hashlib.sha256('|'.join(sorted(ids)).encode()).hexdigest()[:24]


def _type(x):
    return TYPES.index((x['format'] == 'integer', bool(x['credited']) and FIG_RULE))


def _splits(n, avail):
    for a in range(min(n, avail[0]) + 1):
        for b in range(min(n - a, avail[1]) + 1):
            for c in range(min(n - a - b, avail[2]) + 1):
                d = n - a - b - c
                if d <= avail[3]:
                    yield (a, b, c, d)


def _route_ok(split, by_type):
    """True when the split's questions can all sit on different routes (a slot of type t needs a route holding a type-t question)."""
    slots, owner = [t for t, k in enumerate(split) for _ in range(k)], {}

    def place(i, tried):
        for r in by_type[slots[i]]:
            if r not in tried:
                tried.add(r)
                if r not in owner or place(owner[r], tried):
                    owner[r] = i
                    return True
        return False
    return all(place(i, set()) for i in range(len(slots)))


def _dp(cells, rng=None, want=(NUM, FIG)):
    """Per-cell type counts reaching exactly `want` (numerical, credited figures) at the least distance from the recipe's own
    placement; rng adds small noise so different feasible placements come up. None when no placement exists."""
    states = {(0, 0): (0.0, None)}
    trail = []
    for cell in cells:
        nxt = {}
        for (num, fig), (cost, _) in states.items():
            for split in cell['splits']:
                nn, ff = num + split[2] + split[3], fig + split[1] + split[3]
                if nn > want[0] or ff > want[1]:
                    continue
                c = cost + abs(split[2] + split[3] - cell['ref_num']) + abs(split[1] + split[3] - cell['ref_fig']) + (rng.random() * 0.9 if rng else 0)
                if (nn, ff) not in nxt or c < nxt[(nn, ff)][0]:
                    nxt[(nn, ff)] = (c, ((num, fig), split))
        trail.append(nxt)
        states = nxt
        if not states:
            return None
    if want not in states:
        return None
    out, key = [], want
    for layer in reversed(trail):
        prev, split = layer[key][1]
        out.append(split)
        key = prev
    return list(reversed(out))


def _range(cells, index):
    """(least, most) numericals (index 0) or credited figures (index 1) the cells can hold."""
    lo = hi = 0
    for c in cells:
        av = c['avail']
        if index == 0:
            hi += min(c['n'], av[2] + av[3])
            lo += max(0, c['n'] - av[0] - av[1])
        else:
            hi += min(c['n'], av[1] + av[3])
            lo += max(0, c['n'] - av[0] - av[2])
    return lo, hi


def _cells(subject, recipe, pool):
    r = recipe[subject]
    ref_num = {(a, b): n for a, b, n in r['cell_num']}
    ref_fig = {(a, b): n for a, b, n in r['cell_fig']}
    by = defaultdict(list)
    for x in pool:
        if x['subject'] == subject:
            by[(x['alloc'], x['bin'])].append(x)
    cells = []
    for a, b, n in r['cells']:
        cands = by.get((a, b), [])
        avail, by_type = [0, 0, 0, 0], [set(), set(), set(), set()]
        for x in cands:
            avail[_type(x)] += 1
            by_type[_type(x)].add(x['route'] or x['qid'])
        cells.append({'alloc': a, 'bin': b, 'n': n, 'cands': cands, 'avail': avail, 'ref_num': ref_num.get((a, b), 0), 'ref_fig': ref_fig.get((a, b), 0) if FIG_RULE else 0,
                      'splits': [s for s in _splits(n, avail) if _route_ok(s, by_type)]})
    return cells


def shortage(subject, cells):
    """The exact constrained cells and the available inventory, when the subject block cannot be built at all."""
    out = []
    for c in cells:
        have = sum(c['avail'])
        if have < c['n']:
            out.append({'subject': subject, 'chapter': c['alloc'], 'bin': c['bin'], 'need': c['n'], 'have': have, 'kind': 'cell',
                        'text': f"{SHORT[subject]} · {c['alloc']} · {c['bin']}: {c['n']} chahiye, {have} hi eligible."})
    if out:
        return out
    for index, want, word in ((0, NUM, 'numerical'), (1, FIG, 'credited figure wale'))[:2 if FIG_RULE else 1]:
        lo, hi = _range(cells, index)
        if not lo <= want <= hi:
            tight = sorted(cells, key=lambda c: (c['avail'][2] + c['avail'][3]) if index == 0 else (c['avail'][1] + c['avail'][3]))[:3]
            out.append({'subject': subject, 'kind': 'num' if index == 0 else 'fig', 'need': want, 'have': hi if hi < want else lo,
                        'text': f"{SHORT[subject]}: {want} {word} sawaal chahiye; recipe ke chapter x level khaanon mein {lo}-{hi} hi ban sakte hain "
                                f"(sabse tang: {', '.join(c['alloc'] + ' ' + c['bin'] for c in tight)})."})
    if not out:
        out.append({'subject': subject, 'kind': 'joint', 'text': f'{SHORT[subject]}: numerical aur figure ki ginti chapter x level ke saath ek saath nahi baith rahi.'})
    return out


def _route_room(c):
    """How many questions a cell could still give under one-question-per-route (a question without a route counts alone)."""
    return len({x['route'] for x in c['cands'] if x['route']}) + sum(1 for x in c['cands'] if not x['route'])


def _pick_subject(subject, cells, rng, seen, reference, used_routes, chosen_shingles, sh):
    plan = _dp(cells, rng)
    if plan is None:
        return None, 'plan'
    picked = []
    # scarcest first: spare routes, then spare questions (a cell of 21 questions on 1 route must not lose that route to a roomier cell)
    order = sorted(range(len(cells)), key=lambda i: (_route_room(cells[i]) - cells[i]['n'], sum(cells[i]['avail']) - cells[i]['n'] + rng.random()))
    # how many cells still to be filled could use each route: take the least wanted route, keep the contested one for the cell that needs it
    demand = Counter(r for c in cells for r in {x['route'] for x in c['cands'] if x['route']})
    for i in order:
        c, split = cells[i], plan[i]
        for r in {x['route'] for x in c['cands'] if x['route']}:
            demand[r] -= 1
        types = [t for t in range(4) if split[t]]
        types.sort(key=lambda t: len({x['route'] or x['qid'] for x in c['cands'] if _type(x) == t} - used_routes))
        for j, t in enumerate(types):
            k = split[t]
            # routes the cell's later types could still use: leave them for those types when another route will do
            inner = Counter(r for u in types[j + 1:] for r in {x['route'] for x in c['cands'] if _type(x) == u and x['route']})
            cands = [x for x in c['cands'] if _type(x) == t]
            rng.shuffle(cands)
            cands.sort(key=lambda x: (x['qid'] in seen, inner[x['route']] if x['route'] else 0, demand[x['route']] if x['route'] else 0,
                                      seen.get(x['qid'], 0), x['qid'] in reference))
            got = 0
            for x in cands:
                if got == k:
                    break
                if x['route'] and x['route'] in used_routes:
                    continue
                s = sh.get(x['qid'])
                if any(near(s, o) for o in chosen_shingles):
                    continue
                picked.append(x)
                got += 1
                if x['route']:
                    used_routes.add(x['route'])
                chosen_shingles.append(s)
            if got < k:
                return None, f"{SHORT[subject]} · {c['alloc']} · {c['bin']}: route / ek jaise sawaal ke niyam ke baad {k - got} kam"
    return picked, ''


def trim(rows, cells_by_subject, seen, sh, budget=BUDGET):
    """Workload preference: while the author estimate is over budget, swap a chosen item for a lighter one of the SAME cell and type
    (never an already-seen one for an unseen one), keeping routes and stems unique. The educational mix does not change."""
    if any(x.get('seconds') is None for x in rows):
        return rows
    rows, total = list(rows), sum(x['seconds'] for x in rows)
    ids, routes = {x['qid'] for x in rows}, {x['route'] for x in rows if x['route']}
    for _ in range(40):
        if total <= budget * 60:
            break
        best = None
        for k, x in enumerate(rows):
            cell = next(c for c in cells_by_subject[x['subject']] if c['alloc'] == x['alloc'] and c['bin'] == x['bin'])
            for y in cell['cands']:
                if y['qid'] in ids or _type(y) != _type(x) or y['seconds'] is None or y['seconds'] >= x['seconds']:
                    continue
                if y['qid'] in seen and x['qid'] not in seen:
                    continue
                if y['route'] and y['route'] != x['route'] and y['route'] in routes:
                    continue
                others = [sh.get(z['qid']) for z in rows if z['qid'] != x['qid']]
                if any(near(sh.get(y['qid']), o) for o in others):
                    continue
                gain = x['seconds'] - y['seconds']
                if best is None or gain > best[0]:
                    best = (gain, k, y)
        if not best:
            break
        gain, k, y = best
        old = rows[k]
        ids.discard(old['qid']); ids.add(y['qid'])
        if old['route']:
            routes.discard(old['route'])
        if y['route']:
            routes.add(y['route'])
        rows[k], total = y, total - gain
    return rows


def _order(rows, rng):
    mcq = [x for x in rows if x['format'] == 'mcq']
    num = [x for x in rows if x['format'] == 'integer']
    rng.shuffle(mcq)
    rng.shuffle(num)
    return mcq + num


def account(series, mock, recipe, rows, seen, reference, attempts=0, seed=''):
    """The paper's full explanation (staff and the app see the same)."""
    subjects = {}
    for s in SUBJECTS:
        sub = [x for x in rows if x['subject'] == s]
        got = Counter((x['alloc'], x['bin']) for x in sub)
        subjects[s] = {'count': len(sub), 'mcq': sum(x['format'] == 'mcq' for x in sub), 'num': sum(x['format'] == 'integer' for x in sub),
                       'fig': sum(bool(x['credited']) for x in sub), 'supplied': sum(bool(x.get('supplied')) for x in sub),
                       'families': len({x['alloc'] for x in sub}), 'families_floor': FAMILIES.get(s, 0),
                       'routes': len({x['route'] for x in sub if x['route']}), 'route_missing': sum(not x['route'] for x in sub),
                       'cells': [[a, b, n, got.get((a, b), 0)] for a, b, n in recipe[s]['cells']], 'bands': dict(Counter(x.get('band') for x in sub))}
    secs = [x.get('seconds') for x in rows]
    minutes = round(sum(secs) / 60, 1) if all(v is not None for v in secs) else None
    ref_phase = phase_of(mock)
    return {'series': series, 'reference_mock': mock, 'reference_phase': ref_phase, 'policy': 'whole_bank_borrow_recorded',
            'ids': [x['qid'] for x in rows], 'subjects': subjects, 'new': sum(x['qid'] not in seen for x in rows), 'seen': sum(x['qid'] in seen for x in rows),
            'from_reference': sum(x['qid'] in reference for x in rows), 'borrowed': dict(Counter(x['phase'] for x in rows if x['phase'] != ref_phase)),
            'minutes_estimate': minutes, 'budget': BUDGET, 'gap': round(minutes - BUDGET, 1) if minutes is not None else None,
            'over_budget': bool(minutes is not None and minutes > BUDGET), 'attempts': attempts, 'seed': seed, 'combo': combo([x['qid'] for x in rows])}


def generate(series, mock, recipe, pool, seen=None, avoid=(), seed='', reference=(), keep=KEEP, tries=TRIES):
    """{'ok': True, 'rows': [...], 'account': {...}} or {'ok': False, 'shortage': [...], 'account': None}."""
    seen, reference, avoid = seen or {}, set(reference), set(avoid)
    sh = {x['qid']: x.get('shingles') or shingles(x.get('stem', '')) for x in pool}
    cells = {s: _cells(s, recipe, pool) for s in SUBJECTS}
    short = [z for s in SUBJECTS if _dp(cells[s]) is None for z in shortage(s, cells[s])]
    if short:
        return {'ok': False, 'shortage': short, 'account': None}
    rng = random.Random(hashlib.sha256(f'{series}:{mock}:{seed}'.encode()).hexdigest())
    best, why, n = [], Counter(), 0
    for n in range(1, tries + 1):
        used, chosen, rows, failed = set(), [], [], ''
        for s in SUBJECTS:
            got, reason = _pick_subject(s, cells[s], rng, seen, reference, used, chosen, sh)
            if got is None:
                failed = reason
                break
            rows += _order(got, rng)
        if failed:
            why[failed] += 1
            continue
        rows = trim(rows, cells, seen, sh)
        c = combo([x['qid'] for x in rows])
        if c in avoid or {x['qid'] for x in rows} == reference:
            why['yahi combination pehle ban chuka'] += 1
            continue
        best.append(rows)
        if len(best) >= keep:
            break
    if not best:
        return {'ok': False, 'shortage': [{'kind': 'rules', 'text': t, 'times': k} for t, k in why.most_common(3)] or
                [{'kind': 'rules', 'text': 'Naya alag paper nahi ban paaya.'}], 'account': None}

    def rank(rows):
        acc = account(series, mock, recipe, rows, seen, reference)
        return (acc['over_budget'], acc['seen'], acc['from_reference'], abs(acc['gap'] or 0))
    rows = min(best, key=rank)
    return {'ok': True, 'rows': rows, 'account': account(series, mock, recipe, rows, seen, reference, n, seed)}


def check_paper(recipe, rows):
    """Independent re-check of an issued paper against the hard rules; [] when it complies."""
    out = []
    if len(rows) != PAPER or len({x['qid'] for x in rows}) != PAPER:
        out.append(f'{PAPER} alag sawaal nahi.')
    for k, s in enumerate(SUBJECTS):
        sub = rows[k * PER:(k + 1) * PER]
        if any(x['subject'] != s for x in sub):
            out.append(f'{s}: block mein doosre subject ka sawaal.')
        if [x['format'] for x in sub] != ['mcq'] * (PER - NUM) + ['integer'] * NUM:
            out.append(f'{s}: {PER - NUM} MCQ + {NUM} numerical ka order nahi.')
        if FIG_RULE and sum(bool(x['credited']) for x in sub) != FIG:
            out.append(f'{s}: credited figure {FIG} nahi.')
        if NUM == 0 and any(x['format'] != 'mcq' or str(x.get('key', 'A')) not in ('A', 'B', 'C', 'D') for x in sub):
            out.append(f'{s}: NEET UG MCQ only (key A–D) nahi.')
        got = Counter((x['alloc'], x['bin']) for x in sub)
        if got != Counter({(a, b): n for a, b, n in recipe[s]['cells']}):
            out.append(f'{s}: chapter x level ginti recipe se nahi milti.')
        routes = [x['route'] for x in sub if x['route']]
        if len(routes) != len(set(routes)):
            out.append(f'{s}: ek route se do sawaal.')
    return out


def rotation(mocks_used, available):
    """Which reference recipe a student's next paper uses: the least-used of the available recipes, then the next after the last."""
    if not available:
        return None
    count = Counter(mocks_used)
    last = mocks_used[-1] if mocks_used else 0
    return min(available, key=lambda m: (count.get(m, 0), (m - last - 1) % 24))


ROUTE = re.compile(r'^[A-Z]{3,4}-R\d{3}$')
