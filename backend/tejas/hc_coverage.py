"""High Chance 900: coverage for the student, "48% list dekh li". Of each open subject's list today (the questions the list can show),
how many came in a High Chance mock he started, over all his started mocks (the chapter-wise memory; a mock made but never started does
not count). `all` sums the open subjects (the "out of 900"). Behind the chapter-wise switch, like the rest of chapter-wise. Reads only."""
from fastapi import APIRouter, Depends, Query

from . import high_chance as HC
from .auth import current
from .choice import SUBJECTS
from .hc_chapters import table
from .hc_cw import gate, seen_all
from .hc_gaps import unit_of
from .hc_syllabus import UNITS

router = APIRouter(prefix='/api/high-chance', tags=['High chance coverage'])
CONTRACTS = {'hc_coverage.coverage': ('signed_in_chapterwise_switch_gated_own_memory', 'normal', 'read')}
MODELS = {}


def percent(got, total):
    """Whole percent, rounded down; 1% as soon as one came, 100% only when every one came."""
    return 0 if not total or not got else 100 if got >= total else max(1, got * 100 // total)


def by_unit(subject, items, seen):
    """The same coverage per syllabus unit (NEET: the NMC units), in the syllabus order; units with no list question are left out."""
    rows = {n: {'number': n, 'name': name, 'total': 0, 'seen': 0} for n, name, _ in UNITS.get(subject, ())}
    for i, k, _ in items:
        n = unit_of(subject, k) if k else None
        if n in rows:
            rows[n]['total'] += 1
            rows[n]['seen'] += i in seen
    return [{**r, 'percent': percent(r['seen'], r['total'])} for r in rows.values() if r['total']]


@router.get('/coverage')
async def coverage(exam: str = Query(HC.EXAM, max_length=40), u=Depends(current)):
    await gate(u, exam)
    st, seen, out, units = await HC.state(), await seen_all(u['id']), {}, {}
    for s in SUBJECTS:
        if st['open'][s]:
            items = (await table(s))['items']
            ids = [i for i, _, _ in items]
            got = sum(i in seen for i in ids)
            out[s] = {'total': len(ids), 'seen': got, 'percent': percent(got, len(ids))}
            units[s] = by_unit(s, items, seen)
    total, got = sum(x['total'] for x in out.values()), sum(x['seen'] for x in out.values())
    return {'exam': HC.EXAM, 'subjects': out, 'units': units, 'all': {'total': total, 'seen': got, 'percent': percent(got, total)}}
