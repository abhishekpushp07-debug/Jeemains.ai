"""\"Meri details\" kept with the account (the app's rank.profile.v1): one per account, the same on the phone and in the browser.
GET /api/profile/rank-details -> {rank_details: <shape> | null, at: <ms>}; PUT the same body. The newer "at" wins; null with an "at" = removed.
Removed with the account (account_delete.purge)."""
import time
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field
from pymongo.errors import DuplicateKeyError

from .auth import current
from .db import db
from .request_contracts import Payload

router = APIRouter(prefix='/api/profile', tags=['Meri details'])
details = db.tejas_my_details
_OWN = 'own_account_rank_details_only'
CONTRACTS = {'rank_details.read': (_OWN, 'normal', 'read'), 'rank_details.save': (_OWN, 'control', 'newer_at_wins'),
             'rank_details.class_level': ('own_account_class_level_only', 'control', 'idempotent_set')}
SKEW_MS = 10 * 60 * 1000
Value = Annotated[str, Field(max_length=40)] | int | float | bool | None


class Jee(Payload):
    marks: Value = None
    pct: Value = None
    rank: Value = None
    level: Value = None
    category: Value = None
    female: Value = None
    pwd: Value = None
    state: Value = None


class Comedk(Payload):
    marks: Value = None
    rank: Value = None


class Bitsat(Payload):
    score: Value = None


class RankProfile(Payload):
    at: int | float | None = None
    jee: Jee | None = None
    comedk: Comedk | None = None
    bitsat: Bitsat | None = None


class RankDetails(Payload):
    rank_details: RankProfile | None
    at: int = Field(ge=0, le=2**53)


MODELS = {'rank_details.save': RankDetails}


def view(doc):
    doc = doc or {}
    return {'rank_details': doc.get('details'), 'at': int(doc.get('at') or 0)}


@router.get('/rank-details')
async def read(u=Depends(current)):
    return view(await details.find_one({'_id': u['id']}, {'details': 1, 'at': 1}))


@router.put('/rank-details')
async def save(body: RankDetails, u=Depends(current)):
    if body.at > time.time() * 1000 + SKEW_MS:
        raise HTTPException(422, 'Phone ka samay aage hai. Samay theek karke dobara save karo.')
    shape = body.rank_details.model_dump(exclude_none=True) if body.rank_details else None
    # Only a newer "at" writes; an older one leaves what is kept (its insert meets the kept row), and the answer says what is kept.
    try:
        await details.update_one({'_id': u['id'], '$or': [{'at': {'$lt': body.at}}, {'at': {'$exists': False}}]},
                                 {'$set': {'details': shape, 'at': body.at, 'user_id': u['id']}, '$unset': {'removed_at': ''}}, upsert=True)
    except DuplicateKeyError:
        pass
    return view(await details.find_one({'_id': u['id']}, {'details': 1, 'at': 1}))


class ClassLevel(Payload):
    class_level: Literal[11, 12, 'dropper'] | None


@router.put('/class-level')
async def class_level(body: ClassLevel, u=Depends(current)):
    """Phase 107 E (NeetLive only): the student's class, 11 / 12 / dropper (null = not told). Read back in /auth/me as class_level."""
    from .exam_site import SITE
    from .db import db
    if not SITE.get('app_keys') or u.get('access_type') != 'unverified_phone':
        raise HTTPException(404, 'Not Found')
    await db.tejas_phone_profiles.update_one(   # Phase 108 fix: phone students live here (107 wrote to tejas_users, so /auth/me never read it back)
        {'id': u['id']}, {'$set': {'class_level': body.class_level}})
    from .auth import forget_student
    forget_student(user_id=u['id'])   # the 20 s student cache would otherwise answer /auth/me with the old class
    return {'class_level': body.class_level}


MODELS['rank_details.class_level'] = ClassLevel
