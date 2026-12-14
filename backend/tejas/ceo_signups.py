"""CEO dashboard's signups export (docs/14_CEO_DASHBOARD.md §4 and §6): read-only, server-to-server only.
Bearer WEBSITE_CEO_TOKEN (24+ characters), compared in constant time; closed (503) while unset. Never a PIN, never written to."""
import hmac, os, time
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from .ceo import DATE, cached, day_key, day_of, left_out, start_of, profiles, _wrong
from .db import now
from .me_prefs import consent_of
from .phone import client_ip

router = APIRouter(prefix='/api/ceo', tags=['CEO signups export (read-only)'])
EXAM = {'jee': 'JEE Main', 'bitsat': 'BITSAT', 'comedk': 'COMEDK'}
CONTRACTS = {f'ceo_signups.{name}': ('website_ceo_token_signup_export', 'normal', 'read') for name in ('signups', 'signups_daily')}


async def token(request: Request):
    """No-store and no-referrer come from the server's own headers on every /api/ceo/ answer."""
    want = os.environ.get('WEBSITE_CEO_TOKEN', '')
    if len(want) < 24:
        raise HTTPException(503, 'Signups export band hai: WEBSITE_CEO_TOKEN (kam se kam 24 akshar) set nahi hai.')
    ip, slot = client_ip(request), int(time.time() // 600)
    tries = _wrong.get(ip) if ip else None
    if tries and tries[0] == slot and tries[1] >= 20:
        raise HTTPException(429, 'Bahut baar galat token aaya. 10 minute baad dobara try karo.')
    head = request.headers.get('authorization', '')
    if not head.lower().startswith('bearer ') or not hmac.compare_digest(head[7:].strip().encode(), want.encode()):
        if ip:
            _wrong[ip] = (slot, (tries[1] if tries and tries[0] == slot else 0) + 1)
        if len(_wrong) > 10000:
            _wrong.clear()
        raise HTTPException(401, 'Token galat hai.')


def utc(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if ts else None


def row(p):
    return {'uid': p['id'], 'name': p.get('display_name') or p.get('name') or '', 'phone': p.get('phone'), 'email': p.get('email'),
            'exam': EXAM.get(p.get('exam'), p.get('exam')), 'state': p.get('state'), 'created_at': utc(p.get('created_at')),
            'last_login': utc(p.get('last_seen_at')), 'marketing_opt_in': any(c['status'] == 'granted' for c in consent_of(p).values())}


@router.get('/signups')
async def signups(page: int = Query(1, ge=1, le=100000), limit: int = Query(100, ge=1, le=500),
                  since: str | None = Query(None, pattern=DATE), _=Depends(token)):
    """One row per student account, newest first; the same uid the app uses."""
    match = {'id': {'$nin': (await left_out())['students']}}
    if since:
        try:
            match['created_at'] = {'$gte': start_of(datetime.strptime(since, '%Y-%m-%d').date())}
        except ValueError:
            raise HTTPException(422, 'since YYYY-MM-DD mein bhejo.')
    total = await profiles.count_documents(match)
    rows = await profiles.find(match, {'_id': 0, 'pin_hash': 0, 'pin_version': 0}).sort([('created_at', -1), ('id', 1)]) \
        .skip((page - 1) * limit).limit(limit).to_list(limit)
    return {'total': total, 'page': page, 'pages': max(1, -(-total // limit)), 'items': [row(p) for p in rows]}


@router.get('/signups/daily')
async def signups_daily(days: int = Query(90, ge=1, le=400), _=Depends(token)):
    """Signups per India-time day, oldest first, with the split by exam."""
    return await cached(f'signups_daily:{days}', lambda: _daily(days), 120)


async def _daily(days):
    end = day_of(now())
    dates = [(end - timedelta(days=days - 1 - i)).isoformat() for i in range(days)]
    out = {d: {'date': d, 'signups': 0, 'by_exam': {}} for d in dates}
    match = {'id': {'$nin': (await left_out())['students']}, 'created_at': {'$gte': start_of(end - timedelta(days=days - 1))}}
    async for r in profiles.aggregate([{'$match': match}, {'$group': {'_id': {'d': day_key('created_at'), 'e': '$exam'}, 'n': {'$sum': 1}}}]):
        d = out.get(r['_id']['d'])
        if d:
            d['signups'] += r['n']
            name = EXAM.get(r['_id'].get('e'), r['_id'].get('e') or 'Unknown')
            d['by_exam'][name] = d['by_exam'].get(name, 0) + r['n']
    return [out[d] for d in dates]
