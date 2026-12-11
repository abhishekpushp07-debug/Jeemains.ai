"""Account delete (the Play Store's and the App Store's rule; the owner's decision of 30 Nov 2026).
The student asks for it himself: signed in, with his PIN again; never while a timed test of his is running.
At once: signed out on every device, no new sign-in, his name leaves every leaderboard ("Learner XXXXXXXX").
Within 30 days: his phone number, name, PIN, "Meri details" and the friends' numbers he chose in Mission are removed from the account
(the server's own maintenance does it; the owner may do it sooner). What stays: the marks of his tests, without a name, in class figures
and ranks. Within the 30 days the owner can bring the account back (Super Admin › Students › "Wapas lao"); after that the same number
can make a new account and nothing old joins it. The request's record keeps only the dates and the account id, never the number."""
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from typing import Literal, Optional
from pydantic import Field
from starlette.concurrency import run_in_threadpool
from .auth import current, forget_student, owner, verify, sessions
from .db import audit, db, now
from .request_contracts import Payload

router = APIRouter(prefix='/api', tags=['Account delete'])
profiles, asks = db.tejas_phone_profiles, db.tejas_account_deletions
DAYS = 30
KEEP = timedelta(days=DAYS).total_seconds()
_OWN = 'owner_only_deleted_account_within_30_days'
CONTRACTS = {'account_delete.delete_me': ('own_student_account_pin_checked', 'control', 'once_per_account_audited'),
             'account_delete.restore': (_OWN, 'control', 'idempotent_audited'), 'account_delete.purge_now': (_OWN, 'control', 'idempotent_audited')}


REASONS = ('exam_done', 'not_useful', 'privacy', 'other')   # Phase 43: an optional reason from a fixed list (never free text, so nothing personal is kept)


class DeletePayload(Payload):
    pin: str = Field(pattern=r'^[0-9]{4}$')
    reason: Optional[Literal[REASONS]] = None


MODELS = {'account_delete.delete_me': DeletePayload}


@router.post('/me/account/delete')
async def delete_me(data: DeletePayload, request: Request, response: Response, u=Depends(current)):
    from .phone import _wrong_pin_keys, count_wrong_pin, wrong_pin_gate, WRONG_PIN_WAIT
    response.headers['Cache-Control'] = 'private, no-store'
    if u.get('access_type') != 'unverified_phone':
        raise HTTPException(403, 'Account delete sirf student account ke liye hai.')
    keys = _wrong_pin_keys(u['phone'], request)
    await wrong_pin_gate(keys)
    p = await profiles.find_one({'id': u['id']}, {'_id': 0, 'pin_hash': 1, 'display_name': 1, 'deleted_at': 1, 'review_account': 1})
    if not p or not p.get('pin_hash') or not await run_in_threadpool(verify, data.pin, p['pin_hash']):
        left = await count_wrong_pin(keys)
        if not left:
            raise HTTPException(429, f'Bahut baar galat PIN. {WRONG_PIN_WAIT // 60} minute baad dobara try karo.', headers={'Retry-After': str(WRONG_PIN_WAIT)})
        raise HTTPException(403, f'PIN galat hai. {left} try bache hain.')   # not 401: the session is fine, only the PIN is wrong
    t = now()
    if await db.tejas_attempts.find_one({'user_id': u['id'], 'status': 'active', 'deadline': {'$gt': t}}, {'_id': 1}):
        raise HTTPException(409, 'Pehle chalta hua test submit karo. Uske baad account delete ho sakta hai.')
    name = p.get('display_name')
    # a store review account (owner's mark in Students): signed out like any delete, but kept, so the next review signs in again
    kept = p.get('review_account') is True
    done = None if kept else await profiles.update_one({'id': u['id'], 'deleted_at': None}, {'$set': {'deleted_at': t, 'purge_after': t + KEEP, **({'deleted_name': name} if name else {})},
                                                                                      '$unset': {'display_name': '', 'display_key': ''}})
    await sessions.update_many({'user_id': u['id'], 'access_type': 'unverified_phone', 'revoked_at': None}, {'$set': {'revoked_at': t}})
    forget_student(user_id=u['id'])
    from .rapid_fire_link import ended
    await ended(user_id=u['id'], reason='deleted')
    if kept:
        await audit(u['id'], 'review_account_delete_kept', u['id'])
    elif done.modified_count:   # a new request, also after a "Wapas lao": the record starts again
        await asks.update_one({'_id': u['id']}, {'$set': {'requested_at': t, 'purge_after': t + KEEP, 'state': 'waiting', **({'reason': data.reason} if data.reason else {})},
                                                '$unset': {'restored_at': '', 'removed_at': '', **({} if data.reason else {'reason': ''})}}, upsert=True)
        await audit(u['id'], 'student_account_delete_requested', u['id'])
    for cookie in ('access_token', 'refresh_token'):
        response.delete_cookie(cookie, path='/', secure=True, httponly=True, samesite='lax')
    return {'ok': True, 'deleted': True, 'purge_after': t + KEEP, 'days': DAYS,
            'message': f'Aapka account delete ho gaya. Aap har jagah se sign out ho gaye. {DAYS} din ke andar aapka number aur naam hata diye jayenge.'}


async def purge(id, t=None):
    """The removal itself: number, name, PIN, "Meri details" and Mission's friends' numbers. Attempts and their marks stay, without a name."""
    t = t or now()
    done = await profiles.update_one({'id': id, 'deleted_at': {'$ne': None}, 'purged_at': None},
                                     {'$set': {'phone': 'deleted:' + id, 'name': 'Learner', 'purged_at': t},
                                      '$unset': {'pin_hash': '', 'display_name': '', 'display_key': '', 'deleted_name': '', 'marketing_consent': '', 'signup_ref': ''}})
    if not done.modified_count:
        return False
    async for c in db.tejas_invite_contacts.find({'user_id': id, 'removed_at': None}, {'_id': 1}):
        await db.tejas_invite_contacts.update_one({'_id': c['_id']}, {'$set': {'phone': 'removed:' + str(c['_id']), 'name': '', 'removed_at': t}})
    await db.tejas_my_details.update_one({'_id': id}, {'$unset': {'details': ''}, '$set': {'removed_at': t}})
    await asks.update_one({'_id': id}, {'$set': {'state': 'removed', 'removed_at': t}})
    forget_student(user_id=id)
    return True


async def purge_due(limit=200):
    """Run by the server's maintenance: every account whose 30 days are over."""
    t = now()
    n = 0
    async for p in profiles.find({'purge_after': {'$lte': t}, 'deleted_at': {'$ne': None}, 'purged_at': None}, {'_id': 0, 'id': 1}).limit(limit):
        n += await purge(p['id'], t)
    return n


@router.post('/admin/students/{id}/restore')
async def restore(id: str, response: Response, u=Depends(owner)):
    """Wapas lao: within the 30 days only. The student signs in again with his number and PIN."""
    response.headers['Cache-Control'] = 'private, no-store'
    p = await profiles.find_one({'id': id}, {'_id': 0, 'id': 1, 'deleted_at': 1, 'purged_at': 1, 'deleted_name': 1})
    if not p:
        raise HTTPException(404, 'Yeh student nahi mila. List refresh karke dobara dekhiye.')
    if p.get('purged_at'):
        raise HTTPException(409, 'Is account ka number aur naam hat chuke hain. Ab yeh wapas nahi aa sakta.')
    if p.get('deleted_at'):
        name = p.get('deleted_name')
        back = await profiles.update_one({'id': id, 'deleted_at': {'$ne': None}, 'purged_at': None}, {'$unset': {'deleted_at': '', 'purge_after': '', 'deleted_name': ''},
                                         '$set': {'restored_at': now(), **({'display_name': name, 'display_key': name.lower()} if name else {})}})
        if not back.modified_count:   # removed in between
            raise HTTPException(409, 'Is account ka number aur naam hat chuke hain. Ab yeh wapas nahi aa sakta.')
        await asks.update_one({'_id': id}, {'$set': {'state': 'restored', 'restored_at': now()}})
        await audit(u['id'], 'owner_account_restored', id)
    return {'ok': True, 'message': 'Account wapas aa gaya. Student apne number aur PIN se dobara sign in kar sakta hai.'}


@router.post('/admin/students/{id}/purge')
async def purge_now(id: str, response: Response, u=Depends(owner)):
    """Abhi hatao: the owner removes a deleted account's number and name before the 30 days are over."""
    response.headers['Cache-Control'] = 'private, no-store'
    p = await profiles.find_one({'id': id}, {'_id': 0, 'id': 1, 'deleted_at': 1, 'purged_at': 1})
    if not p:
        raise HTTPException(404, 'Yeh student nahi mila. List refresh karke dobara dekhiye.')
    if not p.get('deleted_at'):
        raise HTTPException(409, 'Is student ne account delete nahi maanga hai.')
    if await purge(id):
        await audit(u['id'], 'owner_account_removed_now', id)
    return {'ok': True, 'message': 'Is account ka number, naam aur PIN hata diye gaye. Test ke marks bina naam ke rehte hain.'}
