"""High Chance 900, Phase 3: the weightage of a chapter-wise mock, alone and pure (no database). Each chapter's part follows its number of
questions in the list (twice for a "Zyada x2" chapter); rounding gives the next question to the chapter with the largest part left over;
a "Zyada" chapter gives at least 1; no chapter gives more than it has; the parts always add up to exactly the count asked."""
import math

NONE = 'Kam se kam ek sawaal maango.'
FEW = 'Chune hue chapters mein itne sawaal nahi hain ({have}). Ginti kam karo ya aur chapters chuno.'
MORE = '"Zyada \u00d72" wale {n} chapters hain; is hisse mein kam se kam {n} sawaal chahiye.'


def share(chapters, total, more=()):
    """{key: n} for [(key, questions it has)] in the student's order. Raises ValueError with the sentence to show."""
    have = {k: a for k, a in chapters if a > 0}
    order = {k: i for i, (k, _) in enumerate(chapters)}
    more = {k for k in more if k in have}
    if total < 1:
        raise ValueError(NONE)
    if total > sum(have.values()):
        raise ValueError(FEW.format(have=sum(have.values())))
    if len(more) > total:
        raise ValueError(MORE.format(n=len(more)))
    w = {k: have[k] * (2 if k in more else 1) for k in have}
    give, exact, left, open_ = {k: 0 for k in have}, {}, total, set(have)
    while open_:   # a chapter whose part reaches what it has gives all of it; the rest is shared again among the others
        weight = sum(w[k] for k in open_)
        part = {k: left * w[k] / weight for k in open_}
        full = [k for k in open_ if part[k] >= have[k]]
        if not full:
            exact.update(part)
            break
        for k in full:
            give[k] = exact[k] = have[k]
            left -= have[k]
            open_.discard(k)
    for k in open_:
        give[k] = math.floor(exact[k])
    rest = left - sum(give[k] for k in open_)
    for k in sorted(open_, key=lambda k: (-(exact[k] - give[k]), k not in more, -w[k], order[k]))[:rest]:   # a tie: "Zyada" first, then the larger chapter, then the one ticked first
        give[k] += 1
    for k in sorted((k for k in more if not give[k]), key=order.get):   # a "Zyada" chapter gives at least 1
        donor = max((d for d in have if give[d] > (1 if d in more else 0)), key=lambda d: (give[d] - exact[d], -w[d], -order[d]))
        give[donor] -= 1
        give[k] = 1
    return {k: give.get(k, 0) for k, _ in chapters}
