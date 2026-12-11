"""A student's own choices on Profile: usage analytics on/off, marketing consent per channel, and his invite link."""
import os, re
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from .auth import current, forget_student
from .db import db
from .request_contracts import AnalyticsChoicePayload, MarketingConsentPayload

router = APIRouter(prefix='/api/me', tags=['Student preferences'])
profiles = db.tejas_phone_profiles
CHANNELS = ('whatsapp', 'sms', 'call', 'email')
CODE, LINK = re.compile(r'^[A-Za-z0-9]{4,16}$'), re.compile(r'^https://(www\.)?jeelive\.ai/\?ref=[A-Za-z0-9]{4,16}$')
NO_LINK = 'Invite link abhi nahi mil paaya. Thodi der baad try karo.'


def iso_now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')


def consent_of(p):
    """Every channel; one never chosen is unknown (never denied)."""
    mc = (p or {}).get('marketing_consent') or {}
    return {c: {'status': (mc.get(c) or {}).get('status') or 'unknown', 'at': (mc.get(c) or {}).get('at'), 'source': (mc.get(c) or {}).get('source')}
            for c in CHANNELS}


def signup_consent(pick):
    """Ticked = granted now; unticked = unknown."""
    at = iso_now()
    return {c: {'status': 'granted', 'at': at, 'source': 'website'} if getattr(pick, c) else {'status': 'unknown', 'at': None, 'source': 'website'}
            for c in CHANNELS}


async def own(u, projection):
    if u.get('access_type') != 'unverified_phone':
        raise HTTPException(403, 'These settings belong to a student account.')
    p = await profiles.find_one({'id': u['id']}, {'_id': 0, **projection})
    if p is None:
        raise HTTPException(404, 'Profile not found.')
    return p


@router.get('/preferences')
async def preferences(u=Depends(current)):
    p = await own(u, {'analytics_opt_out': 1, 'marketing_consent': 1})
    return {'analytics': not p.get('analytics_opt_out'), 'consent': consent_of(p)}


@router.put('/analytics')
async def analytics(data: AnalyticsChoicePayload, u=Depends(current)):
    await own(u, {'id': 1})
    await profiles.update_one({'id': u['id']}, {'$set': {'analytics_opt_out': not data.share, 'analytics_choice_at': iso_now()}})
    forget_student(user_id=u['id'])  # the next session read carries the new choice
    return {'analytics': data.share}


@router.put('/marketing-consent')
async def marketing_consent(data: MarketingConsentPayload, u=Depends(current)):
    await own(u, {'id': 1})
    p = await profiles.find_one_and_update({'id': u['id']}, {'$set': {f'marketing_consent.{data.channel}': {'status': data.status, 'at': iso_now(), 'source': 'website'}}},
                                           projection={'_id': 0, 'marketing_consent': 1}, return_document=True)
    return {'consent': consent_of(p)}


@router.get('/referral')
async def referral(soft: bool = False, u=Depends(current)):
    """His stable invite link from JLive Command, kept on his profile after the first read."""
    p = await own(u, {'referral': 1})
    if (p.get('referral') or {}).get('link'):
        return p['referral']
    secret = os.environ.get('JLIVE_TRACKING_SECRET_KEY')
    if not secret:
        if soft:   # Phase 46c: feature not set up here — the page asks softly (no console error); the plain 503 stays
            return {'off': True, 'message': NO_LINK}
        raise HTTPException(503, NO_LINK)
    from .jl_track import post
    try:
        r = await post('/referral/code', {'uid': u['id']}, secret, timeout=5)
        d = r.json() if r.status_code == 200 else {}
        d = d.get('data', d) if isinstance(d, dict) else {}
    except Exception:  # noqa: BLE001
        d = {}
    code, link = d.get('code'), d.get('link')
    if not (isinstance(code, str) and isinstance(link, str) and CODE.fullmatch(code) and LINK.fullmatch(link)):
        raise HTTPException(503, NO_LINK)
    value = {'code': code, 'link': link}
    await profiles.update_one({'id': u['id']}, {'$set': {'referral': value}})
    return value
