"""JLive Command feed, finished papers: the total of every finished paper of the chosen kinds (multi-select, or all), and the newest
1,000 (up to 10,000) of them, 100 a page. The list is frozen at `as_of` (returned on page 1, sent back for later pages): papers sealed
after it never shift a page, and equal finish times are ordered by attempt id, so no row repeats or goes missing. Rows are papers, not
people. Coaching (Run Your Institute) tests, owner previews and TEST copies stay out; Rapid Fire comes from the app's own feed."""
from fastapi import APIRouter, Depends, HTTPException, Query
from .ceo import DATE, DAY, cached, span, start_of
from .db import attempts, now
from . import ceo_feed as F

router = APIRouter(prefix='/api/ceo/v1/mocks', tags=['JLive Command feed (read-only)'])
ORDER = [('submitted_at', -1), ('id', -1)]


def kind_match(k):
    if k == 'aits':
        return {'series_id': {'$ne': None}}
    if k == 'other':
        return {'series_id': None, 'test_kind': {'$nin': [x for x in F.KINDS if x not in ('aits', 'other')]}}
    return {'series_id': None, 'test_kind': k}


def chosen(kinds):
    picked = sorted({k.strip() for k in kinds.split(',') if k.strip()})
    if not picked or 'all' in picked:
        return ['all']
    wrong = [k for k in picked if k not in F.KINDS]
    if wrong:
        raise HTTPException(422, 'Unknown paper kind: ' + ', '.join(wrong) + '. Use GET /api/ceo/v1/mocks/kinds.')
    return picked


@router.get('/kinds')
async def kinds(_=Depends(F.feed)):
    return F.envelope({'kinds': [{'kind': k, 'label': v} for k, v in F.KINDS.items()], 'all': 'all',
                       'left_out': ['Run Your Institute (coaching) tests', 'owner previews', 'TEST copies', 'Rapid Fire games (the app\'s own feed)']})


@router.get('/recent')
async def recent(kinds: str = Query('all', max_length=200, pattern=r'^[a-z_]+(,[a-z_]+)*$'), limit: int = Query(1000, ge=1000, le=10000),
                 page: int = Query(1, ge=1, le=100), as_of: float | None = Query(None, ge=0), frm: str | None = Query(None, alias='from', pattern=DATE),
                 to: str | None = Query(None, pattern=DATE), _=Depends(F.feed)):
    picked, t = chosen(kinds), as_of or now()
    if t > now() + 5:
        raise HTTPException(422, 'as_of is in the future.')
    match = {'status': 'completed', **F.SCOPE, 'user_id': {'$nin': await F.outside()},
             '$and': [{'$or': [{'sealed_at': {'$lte': t}}, {'sealed_at': None, 'submitted_at': {'$lte': t}}]}]}
    if picked != ['all']:
        match['$and'].append({'$or': [kind_match(k) for k in picked]})
    if frm or to:
        a, b = span(frm, to, days=30, cap=4000)
        match['submitted_at'] = {'$gte': start_of(a), '$lt': start_of(b) + DAY}
    count = lambda: attempts.count_documents(match)  # noqa: E731
    total = await (cached(f"feed_papers:{','.join(picked)}:{t}:{frm}:{to}", count, 60) if as_of else count())   # only a frozen as_of is cached
    size = min(total, limit)
    pages, skip = max(1, -(-size // F.PAGE)), (page - 1) * F.PAGE
    found = await attempts.find(match, F.ROW).sort(ORDER).skip(skip).limit(min(F.PAGE, size - skip)).to_list(F.PAGE) if skip < size else []
    return F.envelope({'kinds': picked, 'total': total, 'limit': limit, 'list_size': size, 'page': page, 'pages': pages, 'page_size': F.PAGE,
                       'as_of': t, 'as_of_utc': F.utc(t), 'order': 'newest finish first; equal finish times by attempt id (descending)',
                       'from': frm, 'to': to, 'items': await F.rows_for(found)}, as_of=t)


CONTRACTS = {'ceo_papers.kinds': F._R, 'ceo_papers.recent': F._R}
