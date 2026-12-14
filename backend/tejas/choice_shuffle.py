"""Student Choice "Random sawaal" (door C, mode "shuffle"): the student ticks chapters and only says how many questions of
each subject; the website draws them at random from those chapters, new questions first. Two optional fields (the app's
Part 10, decided by the owner on 29 Nov 2026):
- "more" ("Zyada ×2", switch shuffle_more): every question of these chapters has twice the chance of one of the subject's
  other random chapters, drawn one at a time without putting back. The count is not promised. New questions first wins.
- "exact" ("pakki ginti", switch shuffle_exact): chapter -> exactly so many of its questions; it gives none of the random ones.
Called by choice.make_paper, which makes the paper exactly as for "pick"."""
import random
from fastapi import HTTPException
from .choice import SHORT, SUBJECTS, TOO_MANY, papers

NO_COUNT = 'Kam se kam ek sawaal maango.'
SUBJECT_TOP = '{s} ke zyada se zyada {n} sawaal ho sakte hain. Ginti kam karo.'
NO_CHAPTER = '{s} ka koi chapter nahi chuna hai.'
FEW = 'Chune hue chapters mein {s} ke sirf {n} sawaal hain. Ginti kam karo.'
EXACT_CLOSED = 'Chapter ki pakki ginti abhi band hai.'
EXACT_FEW = '{c} mein itne sawaal nahi hain. Ginti kam karo.'
EXACT_NOT_TICKED = 'Jis chapter ki ginti di hai woh chuna hua nahi hai.'
EXACT_OVER = 'Chapters ki ginti subject ki ginti se zyada hai.'
PAPERS = 400


def _of(field, s):
    return (getattr(field, s, None) if field else None) or None


def asked(data, live, top, cap, fixed_on=False):
    """(counts, chapters, more, exact) after every check: the app is never trusted. A ticked id that is not a live chapter of
    its subject is left out; a "more" id that is not ticked, or that has its own count, is left out; a wrong "exact" is refused."""
    counts = {s: getattr(data.counts, s) if data.counts else 0 for s in SUBJECTS}
    if any(n < 0 for n in counts.values()) or not sum(counts.values()):
        raise HTTPException(422, NO_COUNT)
    if sum(counts.values()) > top:
        raise HTTPException(422, TOO_MANY.format(n=top))
    if not fixed_on and any(_of(data.exact, s) for s in SUBJECTS if counts[s]):
        raise HTTPException(422, EXACT_CLOSED)
    chapters, more, exact = {}, {}, {}
    for s in SUBJECTS:
        if not counts[s]:
            continue
        if cap and counts[s] > cap:
            raise HTTPException(422, SUBJECT_TOP.format(s=SHORT[s], n=cap))
        ids = list(dict.fromkeys(i for i in _of(data.chapters, s) or [] if (live['chapters'].get(i) or {}).get('subject') == s))
        if not ids:
            raise HTTPException(422, NO_CHAPTER.format(s=SHORT[s]))
        fixed = dict(_of(data.exact, s) or {})
        for cid, k in fixed.items():
            if cid not in ids:
                raise HTTPException(422, EXACT_NOT_TICKED)
            if isinstance(k, bool) or not isinstance(k, int) or not 1 <= k <= live['chapters'][cid]['count']:
                raise HTTPException(422, EXACT_FEW.format(c=live['chapters'][cid].get('title') or 'Is chapter'))
        if sum(fixed.values()) > counts[s]:
            raise HTTPException(422, EXACT_OVER)
        rest = [i for i in ids if i not in fixed]
        have = sum(live['chapters'][i]['count'] for i in rest)
        if counts[s] - sum(fixed.values()) > have:
            raise HTTPException(422, FEW.format(s=SHORT[s], n=have))
        marked = set(_of(data.more, s) or [])
        chapters[s], more[s], exact[s] = ids, [i for i in rest if i in marked], fixed
    return counts, chapters, more, exact


async def seen_by(user_id, chapter_ids):
    """{question: when he last had it} over the Student Choice papers he started, for these chapters only."""
    out = {}
    async for p in papers.aggregate([
            {'$match': {'user_id': user_id, 'test_kind': 'choice', 'frozen_at': {'$exists': True}}},
            {'$sort': {'created_at': -1}}, {'$limit': PAPERS},
            {'$project': {'_id': 0, 'at': '$frozen_at', 'tokens': {'$map': {'in': '$$this.token', 'input': {
                '$filter': {'input': '$items', 'cond': {'$in': ['$$this.set_id', chapter_ids]}}}}}}}]):
        for t in p.get('tokens') or []:
            out[t] = max(out.get(t, 0), p.get('at') or 0)
    return out


def weighted(pool, weight, n, rng):
    """n of the pool, one at a time without putting back, each with the chance weight / the weights still left
    (Efraimidis and Spirakis' keys u ** (1 / w) give exactly that law)."""
    return sorted(pool, key=lambda t: rng.random() ** (1.0 / weight(t)), reverse=True)[:n]


def take(tokens, n, seen, rng, weight=None):
    """New questions first (by weight, if any); only when they are too few, the old ones, the one he had longest ago first."""
    fresh = [t for t in tokens if t not in seen]
    if len(fresh) >= n:
        return weighted(fresh, weight or (lambda t: 1), n, rng)
    old = [t for t in tokens if t in seen]
    rng.shuffle(old)
    return fresh + sorted(old, key=seen.get)[:n - len(fresh)]


def draw(live, counts, chapters, more, seen, exact=None):
    """Each fixed chapter gives exactly its count; the rest of the subject comes from its other ticked chapters, a "Zyada"
    chapter's question at twice the weight (all of them "Zyada" = none). No question twice."""
    rng, out, by_chapter = random.SystemRandom(), [], {}
    wanted = {i for ids in chapters.values() for i in ids}
    for q in live['questions'].values():
        if q['set_id'] in wanted:
            by_chapter.setdefault(q['set_id'], []).append(q['token'])
    for s, ids in chapters.items():
        fixed = (exact or {}).get(s) or {}
        picked = [t for cid, k in fixed.items() for t in take(by_chapter.get(cid, []), k, seen, rng)]
        rest = [i for i in ids if i not in fixed]
        marked = set(more.get(s) or []) & set(rest)
        if len(marked) == len(rest):
            marked = set()
        home = {t: i for i in rest for t in by_chapter.get(i, [])}
        weight = (lambda t: 2 if home[t] in marked else 1) if marked else None
        picked += take(list(home), counts[s] - sum(fixed.values()), seen, rng, weight)
        out += [live['questions'][t] for t in picked]
    return out


async def shuffled(data, live, user_id, top, cap, weigh, fixed_on=False):
    """(the paper's questions, a small note of what was asked) for door C."""
    counts, chapters, more, exact = asked(data, live, top, cap, fixed_on)
    more = {s: v for s, v in more.items() if v} if weigh else {}
    exact = {s: v for s, v in exact.items() if v}
    seen = await seen_by(user_id, [i for ids in chapters.values() for i in ids])
    items = draw(live, counts, chapters, more, seen, exact)
    return items, {'chapters': chapters, 'more': more, **({'exact': exact} if exact else {}), 'fresh': sum(i['token'] not in seen for i in items)}
