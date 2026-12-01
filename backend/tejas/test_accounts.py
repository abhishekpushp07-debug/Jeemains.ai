"""Test accounts: the owner marks a student account in Super Admin › Students to check screens with it. Such an account is left out of
other students' leaderboards (a day's and the whole series'), of the day's series rank and of the CEO's counts; the account itself still
sees its own result, analysis and its own place on a leaderboard. Only the mark is written; a PIN is never written anywhere by this."""
import time
from fastapi import APIRouter, Depends, HTTPException, Response
from .auth import owner
from .db import audit, db, now

router = APIRouter(prefix='/api/admin', tags=['Owner test accounts'])
profiles = db.tejas_phone_profiles
TTL = 30
_cache = {}
_OWN = 'owner_only_test_account_mark_no_pin'
CONTRACTS = {'test_accounts.mark': (_OWN, 'control', 'idempotent_set_audited'), 'test_accounts.unmark': (_OWN, 'control', 'idempotent_unset_audited'),
             'test_accounts.review_on': (_OWN, 'control', 'idempotent_set_audited'), 'test_accounts.review_off': (_OWN, 'control', 'idempotent_unset_audited')}
MODELS = {}


async def ids():
    """Every test account's id, kept for a few seconds (a handful of accounts)."""
    hit = _cache.get('ids')
    if hit and hit[0] > time.monotonic():
        return hit[1]
    out = frozenset(await profiles.distinct('id', {'test_account': True}))
    _cache['ids'] = (time.monotonic() + TTL, out)
    return out


async def others(me):
    """The test accounts that are not this student: these are the ones he never sees."""
    return sorted((await ids()) - {me})


def forget():
    _cache.clear()


async def _set(id, on, u):
    change = {'$set': {'test_account': True, 'test_account_at': now(), 'test_account_by': u['id']}} if on else \
        {'$unset': {'test_account': '', 'test_account_at': '', 'test_account_by': '', 'test_pass': '', 'test_pass_at': '', 'test_pass_by': ''},
         '$set': {'test_account_off_at': now()}}
    done = await profiles.update_one({'id': id, 'test_account': {'$ne': True} if on else True}, change)
    if not done.matched_count and not await profiles.find_one({'id': id}, {'_id': 1}):
        raise HTTPException(404, 'Yeh student nahi mila. List refresh karke dobara dekhiye.')
    if done.modified_count:
        forget()
        from .class_stats import recount
        await recount(id)   # his classes are counted again without him (or with him again)
        await audit(u['id'], 'owner_test_account_' + ('on' if on else 'off'), id)


@router.post('/students/{id}/test-account')
async def mark(id: str, response: Response, u=Depends(owner)):
    response.headers['Cache-Control'] = 'private, no-store'
    await _set(id, True, u)
    return {'ok': True, 'test_account': True, 'message': 'Test account laga. Yeh account ab doosre students ke leaderboard, series rank aur CEO ki ginti mein nahi dikhega.'}


@router.delete('/students/{id}/test-account')
async def unmark(id: str, response: Response, u=Depends(owner)):
    response.headers['Cache-Control'] = 'private, no-store'
    await _set(id, False, u)
    return {'ok': True, 'test_account': False, 'message': 'Test account hataya. Yeh account ab sabke saath gina jayega.'}


# Store review accounts (owner, 30 Nov): the Play Store and App Store reviewers press "Account delete"; such an account answers and signs out
# like any delete, but is never deleted, so the next review signs in with the same number and PIN.
async def _review(id, on, u):
    change = {'$set': {'review_account': True, 'review_account_at': now(), 'review_account_by': u['id']}} if on else \
        {'$unset': {'review_account': '', 'review_account_at': '', 'review_account_by': ''}}
    done = await profiles.update_one({'id': id, **({'review_account': {'$ne': True}, 'deleted_at': None} if on else {'review_account': True})}, change)
    if not done.matched_count:
        p = await profiles.find_one({'id': id}, {'_id': 0, 'id': 1, 'deleted_at': 1})
        if not p:
            raise HTTPException(404, 'Yeh student nahi mila. List refresh karke dobara dekhiye.')
        if on and p.get('deleted_at'):
            raise HTTPException(409, 'Is student ne account delete maanga hai. Pehle "Wapas lao" dabaiye, phir Store review account lagaiye.')
    if done.modified_count:
        await audit(u['id'], 'owner_review_account_' + ('on' if on else 'off'), id)


@router.post('/students/{id}/review-account')
async def review_on(id: str, response: Response, u=Depends(owner)):
    response.headers['Cache-Control'] = 'private, no-store'
    await _review(id, True, u)
    return {'ok': True, 'review_account': True, 'message': 'Store review account laga. Delete dabane par yeh account sign out hoga, par kabhi mitega nahi.'}


@router.delete('/students/{id}/review-account')
async def review_off(id: str, response: Response, u=Depends(owner)):
    response.headers['Cache-Control'] = 'private, no-store'
    await _review(id, False, u)
    return {'ok': True, 'review_account': False, 'message': 'Store review account hataya. Ab delete maangne par yeh account baaki students ki tarah delete hoga.'}
