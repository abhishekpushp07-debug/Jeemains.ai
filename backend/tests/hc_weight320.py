"""TEST-ONLY iteration 320 (High Chance 900, Phase 3, pocket 1): the weightage share, pure. No database, no server."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tejas.hc_weight import share  # noqa: E402

RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f' :: {detail}'), flush=True)


def err(f):
    try:
        f()
    except ValueError as e:
        return str(e)
    return None


def exact_of(chapters, total, more):
    """The share before rounding, with full chapters fixed (the reference, written the slow way)."""
    have = {k: a for k, a in chapters if a > 0}
    w = {k: a * (2 if k in more else 1) for k, a in have.items()}
    fixed, left, open_ = {}, total, set(have)
    while open_:
        weight = sum(w[k] for k in open_)
        part = {k: left * w[k] / weight for k in open_}
        full = [k for k in open_ if part[k] >= have[k]]
        if not full:
            return {**fixed, **part}
        for k in full:
            fixed[k] = have[k]
            left -= have[k]
            open_.discard(k)
    return fixed


def main():
    g = share([('a', 30), ('b', 20), ('c', 10)], 12)
    check('worked: 30/20/10 for 12 -> 6/4/2 (exact parts)', g == {'a': 6, 'b': 4, 'c': 2}, g)
    g = share([('a', 30), ('b', 20), ('c', 10)], 10)
    check('worked: 30/20/10 for 10 -> 5/3/2 (5, 3.33, 1.67: the larger part left over gets the 10th)', g == {'a': 5, 'b': 3, 'c': 2}, g)
    g = share([('a', 30), ('b', 20), ('c', 10)], 12, more={'c'})
    check('worked: "Zyada x2" doubles a part: 30/20/(10x2) for 12 -> 5/3/4 (5.14, 3.43, 3.43)', g == {'a': 5, 'b': 3, 'c': 4}, g)
    g = share([('a', 100), ('b', 2)], 10)
    check('worked: a chapter never gives more than it has (100/2 for 10 -> 10/0, 9.8/0.2)', g == {'a': 10, 'b': 0}, g)
    g = share([('a', 100), ('b', 1)], 5, more={'b'})
    check('worked: a "Zyada" chapter gives at least 1 even when its part rounds to 0', g == {'a': 4, 'b': 1}, g)
    g = share([('a', 3), ('b', 50), ('c', 50)], 60)
    check('worked: without "Zyada" a part never passes what a chapter has (3/50/50 for 60 -> 2/29/29: 1.75, 29.13, 29.13)', g == {'a': 2, 'b': 29, 'c': 29}, g)
    g = share([('a', 3), ('b', 50), ('c', 50)], 60, more={'a'})
    check('worked: a "Zyada" chapter that is full gives all it has; the rest share the remainder (3x2/50/50 for 60 -> 3/29/28)', g == {'a': 3, 'b': 29, 'c': 28}, g)
    g = share([('a', 10), ('b', 10)], 5)
    check('worked: an exact tie goes to the chapter ticked first (10/10 for 5 -> 3/2)', g == {'a': 3, 'b': 2}, g)
    g = share([('a', 5), ('b', 7)], 12)
    check('worked: asking for everything gives everything', g == {'a': 5, 'b': 7}, g)
    g = share([('a', 0), ('b', 7)], 3)
    check('worked: a chapter with no questions gives 0', g == {'a': 0, 'b': 3}, g)
    check('refused: 0 asked', err(lambda: share([('a', 5)], 0)) == 'Kam se kam ek sawaal maango.')
    check('refused: more than the chapters have (says how many there are)', '(12)' in (err(lambda: share([('a', 5), ('b', 7)], 13)) or ''))
    check('refused: fewer asked than "Zyada" chapters', 'kam se kam 3 sawaal' in (err(lambda: share([('a', 5), ('b', 7), ('c', 2)], 2, more={'a', 'b', 'c'})) or ''))
    rng, bad = random.Random(320), []
    for n in range(20000):
        chapters = [(f'k{i}', rng.choice([0, 1, 1, 2, 3, 5, 8, 13, 21, 40, 60, 150])) for i in range(rng.randint(1, 14))]
        have = sum(a for _, a in chapters)
        if not have:
            continue
        more = {k for k, a in chapters if a and rng.random() < 0.25}
        total = rng.randint(max(1, len(more)), min(75, have)) if max(1, len(more)) <= min(75, have) else None
        if total is None:
            continue
        g = share(chapters, total, more)
        cap = dict(chapters)
        ex = exact_of(chapters, total, more)
        why = []
        if sum(g.values()) != total:
            why.append('sum')
        if any(g[k] > cap[k] or g[k] < 0 for k in g):
            why.append('cap')
        if any(g[k] < 1 for k in more):
            why.append('zyada min 1')
        lifted = [k for k in more if g[k] == 1 and ex.get(k, 0) < 1]
        if not lifted and any(abs(g[k] - ex.get(k, 0)) >= 1 for k in g):
            why.append('off by 1 or more')
        if not lifted:
            up = [k for k in g if g[k] > math.floor(ex.get(k, 0)) and g[k] < cap[k]]
            down = [k for k in g if g[k] == math.floor(ex.get(k, 0)) and g[k] < cap[k] and ex.get(k, 0) > g[k]]
            if up and down and min(ex[k] - math.floor(ex[k]) for k in up) < max(ex[k] - math.floor(ex[k]) for k in down) - 1e-9:
                why.append('largest remainder')
        if share(chapters, total, more) != g:
            why.append('not the same twice')
        if why:
            bad.append((chapters, total, sorted(more), g, why))
    check('20,000 random asks: always exactly the count, never over a chapter, "Zyada" at least 1, within 1 of the exact part, '
          'the next question to the largest part left over, the same answer every time', not bad, bad[:2])
    f = [n for n, ok in RESULTS if not ok]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    main()
