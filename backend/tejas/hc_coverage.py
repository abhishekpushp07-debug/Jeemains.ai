"""High Chance 900: coverage for the student, "48% list dekh li". Of each open subject's list today (the questions the list can show),
how many came in a High Chance mock he started, over all his started mocks (the chapter-wise memory; a mock made but never started does
not count). `all` sums the open subjects (the "out of 900"). Behind the chapter-wise switch, like the rest of chapter-wise. Reads only."""
from fastapi import APIRouter, Depends, Query

from . import high_chance as HC
from .auth import current
from .choice import SUBJECTS
from .hc_chapters import table
from .hc_cw import gate, seen_all

router = APIRouter(prefix='/api/high-chance', tags=['High chance coverage'])
CONTRACTS = {'hc_coverage.coverage': ('signed_in_chapterwise_switch_gated_own_memory', 'normal', 'read')}
MODELS = {}


def percent(got, total):
    """Whole percent, rounded down; 1% as soon as one came, 100% only when every one came."""
    return 0 if not total or not got else 100 if got >= total else max(1, got * 100 // total)


@router.get('/coverage')
async def coverage(exam: str = Query(HC.EXAM, max_length=40), u=Depends(current)):
    await gate(u, exam)
    st, seen, out = await HC.state(), await seen_all(u['id']), {}
    for s in SUBJECTS:
        if st['open'][s]:
            ids = [i for i, _, _ in (await table(s))['items']]
            got = sum(i in seen for i in ids)
            out[s] = {'total': len(ids), 'seen': got, 'percent': percent(got, len(ids))}
    total, got = sum(x['total'] for x in out.values()), sum(x['seen'] for x in out.values())
    return {'exam': HC.EXAM, 'subjects': out, 'all': {'total': total, 'seen': got, 'percent': percent(got, total)}}
