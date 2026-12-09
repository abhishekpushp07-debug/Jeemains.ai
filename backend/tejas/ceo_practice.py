"""JLive Command feed, practice answers: the shared examples worked out by the website's own code (the real scorer, the real rank
rule, the real paper order), so the dashboard can build and test without touching a real student. Nothing is read or written."""
import random
from collections import Counter
from fastapi import APIRouter, Depends
from .scoring import score
from . import ceo_feed as F

router = APIRouter(prefix='/api/ceo/v1/practice', tags=['JLive Command feed (read-only)'])
SUBJECTS = ('Physics', 'Chemistry', 'Mathematics')


def marks_example():
    """75 questions (+4 / -1 / 0), 50 attempted: 36 right, 14 wrong, 25 left."""
    qs = [{'id': f'q{s}{i:02d}', 'subject': sub, 'type': 'integer' if i >= 20 else 'mcq', 'answer': '5' if i >= 20 else 'A'}
          for s, sub in enumerate(SUBJECTS) for i in range(25)]
    answers = {q['id']: {'value': q['answer'] if n < 36 else ('7' if q['type'] == 'integer' else 'B')} for n, q in enumerate(qs) if n < 50}
    a = {'id': 'practice-attempt-130', 'user_id': 'practice-student', 'set_id': 'practice-paper', 'title': 'Practice paper', 'exam': 'JEE Main',
         'mode': 'practice', 'test_kind': 'mock', 'status': 'completed', 'grading_status': 'ready', 'started_at': 1767225600, 'submitted_at': 1767236400,
         'rules': {'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0}, 'questions': qs, 'answers': answers}
    a['summary'] = score(a)['summary']
    r = F.row(a, {'id': 'practice-student', 'display_name': 'Practice Student', 'phone': '+910000000000'}, report='not_prepared')
    want = {'score': 130, 'maximum': 300, 'attempted': 50, 'correct': 36, 'wrong': 14, 'left': 25}
    return {'example': 'marks', 'expected': want, 'website_row': r, 'matches': all(r[k] == v for k, v in want.items())}


def ties_example():
    scores = {'Student A': 130, 'Student B': 130, 'Student C': 125}
    table, total = F.ranks_from(Counter(scores.values()).items())
    ranks = {n: table[s] for n, s in scores.items()}
    rank2 = [n for n, s in scores.items() if table[s] == 2]
    return {'example': 'ties', 'scores': scores, 'ranks': ranks, 'ranked_total': total, 'search_rank_2_finds': rank2,
            'matches': list(ranks.values()) == [1, 1, 3] and rank2 == [] and total == 3}


def newest_example():
    """1,001 papers, seven finishing in each second: the newest 1,000 by (finish time, id), paged 100 at a time, frozen at as_of."""
    rnd = random.Random(1001)
    papers = [{'id': f'attempt-{i:04d}', 'submitted_at': 1767225600 + i // 7} for i in range(1001)]
    rnd.shuffle(papers)
    as_of = max(p['submitted_at'] for p in papers)
    late = {'id': 'attempt-late', 'submitted_at': as_of + 1}
    order = lambda rows: sorted((p for p in rows if p['submitted_at'] <= as_of), key=lambda p: (-p['submitted_at'], [-ord(c) for c in p['id']]))  # noqa: E731
    first = order(papers)[:1000]
    pages = [order(papers + [late])[i:i + 100] for i in range(0, 1000, 100)]
    joined = [p['id'] for page in pages for p in page]
    left = [p['id'] for p in papers if p['id'] not in set(joined)]
    return {'example': 'newest_1000', 'papers': 1001, 'list_size': len(joined), 'pages': len(pages), 'repeats': len(joined) - len(set(joined)),
            'left_out': left, 'first_ids': joined[:3], 'last_ids': joined[-3:], 'late_paper_shown': 'attempt-late' in joined,
            'matches': len(joined) == 1000 and len(set(joined)) == 1000 and joined == [p['id'] for p in first] and left == ['attempt-0000']}


@router.get('')
async def practice(_=Depends(F.feed)):
    examples = [marks_example(), ties_example(), newest_example()]
    return F.envelope({'examples': examples, 'all_match': all(e['matches'] for e in examples)}, state='live')


CONTRACTS = {'ceo_practice.practice': F._R}
