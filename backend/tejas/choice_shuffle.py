"""Student Choice "Random sawaal" (door C, mode "shuffle"): the student ticks chapters and only says how many questions of
each subject; the website draws them at random from those chapters, new questions first. "more" = the chapters he marked
"zyada" (Chapter Weightage). Called by choice.make_paper, which makes the paper exactly as for "pick"."""
import random
from fastapi import HTTPException
from .choice import SHORT, SUBJECTS, TOO_MANY, papers

NO_COUNT = 'Kam se kam ek sawaal maango.'
SUBJECT_TOP = '{s} ke zyada se zyada {n} sawaal ho sakte hain. Ginti kam karo.'
NO_CHAPTER = '{s} ka koi chapter nahi chuna hai.'
FEW = 'Chune hue chapters mein {s} ke sirf {n} sawaal hain. Ginti kam karo.'
PAPERS = 400


def asked(data, live, top, cap):
    """(counts, chapters, more) after every check: the app is never trusted. An id that is not a live chapter of its subject is left out."""
    counts = {s: getattr(data.counts, s) if data.counts else 0 for s in SUBJECTS}
    if any(n < 0 for n in counts.values()) or not sum(counts.values()):
        raise HTTPException(422, NO_COUNT)
    if sum(counts.values()) > top:
        raise HTTPException(422, TOO_MANY.format(n=top))
    chapters, more = {}, {}
    for s in SUBJECTS:
        if not counts[s]:
            continue
        if cap and counts[s] > cap:
            raise HTTPException(422, SUBJECT_TOP.format(s=SHORT[s], n=cap))
        ids = list(dict.fromkeys(i for i in (getattr(data.chapters, s, None) if data.chapters else None) or []
                                 if (live['chapters'].get(i) or {}).get('subject') == s))
        if not ids:
            raise HTTPException(422, NO_CHAPTER.format(s=SHORT[s]))
        have = sum(live['chapters'][i]['count'] for i in ids)
        if counts[s] > have:
            raise HTTPException(422, FEW.format(s=SHORT[s], n=have))
        marked = set((getattr(data.more, s, None) if data.more else None) or [])
        chapters[s], more[s] = ids, [i for i in ids if i in marked]
    return counts, chapters, more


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


def share(a, b, want_a, n):
    """How many to take of a and of b: want_a of a, the rest of b; what one lacks, the other gives."""
    x = min(a, want_a)
    y = min(b, n - x)
    return min(a, n - y), y


def lined(tokens, seen, rng):
    """New questions first, at random; then the old ones, the one he saw longest ago first."""
    fresh, old = [t for t in tokens if t not in seen], [t for t in tokens if t in seen]
    rng.shuffle(fresh)
    rng.shuffle(old)
    return fresh + sorted(old, key=seen.get)


def draw(live, counts, chapters, more, seen):
    """Every question of a subject's ticked chapters has the same chance. With "zyada" chapters (some, not all): they give at
    least half of the subject's questions and each of their questions has at least twice the chance of another one."""
    rng, out, by_chapter = random.SystemRandom(), [], {}
    wanted = {i for ids in chapters.values() for i in ids}
    for q in live['questions'].values():
        if q['set_id'] in wanted:
            by_chapter.setdefault(q['set_id'], []).append(q['token'])
    for s, ids in chapters.items():
        n, marked = counts[s], set(more.get(s) or [])
        if len(marked) == len(ids):
            marked = set()
        m = lined([t for i in ids if i in marked for t in by_chapter.get(i, [])], seen, rng)
        o = lined([t for i in ids if i not in marked for t in by_chapter.get(i, [])], seen, rng)
        want = max(-(-n // 2), int(n * 2 * len(m) / (2 * len(m) + len(o)) + 0.5)) if m and o else 0
        x, y = share(len(m), len(o), want, n)
        out += [live['questions'][t] for t in m[:x] + o[:y]]
    return out


async def shuffled(data, live, user_id, top, cap, weigh):
    """(the paper's questions, a small note of what was asked) for door C."""
    counts, chapters, more = asked(data, live, top, cap)
    more = {s: v for s, v in more.items() if v} if weigh else {}
    seen = await seen_by(user_id, [i for ids in chapters.values() for i in ids])
    items = draw(live, counts, chapters, more, seen)
    return items, {'chapters': chapters, 'more': more, 'fresh': sum(i['token'] not in seen for i in items)}
