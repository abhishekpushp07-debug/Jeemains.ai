"""High Chance 900, Phase 2: the chapter-wise switch, three states, Off as it starts: Off / only the owner's test account (the phone account
marked "Test account" and "Aage ke AITS") / all students. Nothing reads it for students before chapter-wise is built; Off is always
today's High Chance exactly."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field

from . import high_chance as HC
from .auth import owner
from .db import audit
from .request_contracts import Payload

router = APIRouter(prefix='/api/admin/high-chance', tags=['High chance switches'])
STATES = ('off', 'test', 'all')
SAY = {'off': 'Off', 'test': 'sirf test account', 'all': 'sab students'}
CONTRACTS = {'hc_switch.save_chapterwise': ('owner_only_high_chance_list_and_settings', 'control', 'revision_checked_update_audited'),
             'hc_switch.save_ai_pages': ('owner_only_high_chance_list_and_settings', 'control', 'revision_checked_update_audited')}
MOST = 5000


class Chapterwise(Payload):
    state: Literal['off', 'test', 'all']
    expected_revision: int = Field(ge=0, le=10**9)


class AiPages(Payload):
    pages: int = Field(ge=1, le=MOST)
    expected_revision: int = Field(ge=0, le=10**9)


MODELS = {'hc_switch.save_chapterwise': Chapterwise, 'hc_switch.save_ai_pages': AiPages}


async def ai_pages():
    """Today's AI page allowance for reading High Chance PDFs (the owner sets it; 600 until he does)."""
    from .hc_ai_read import PAGES_A_DAY
    cfg = await HC.settings.find_one({'_id': HC.EXAM}, {'ai_pages_a_day': 1}) or {}
    return int(cfg.get('ai_pages_a_day') or PAGES_A_DAY)


async def ai_pages_view():
    from .db import db
    from .hc_ai_read import _day
    day = await db.tejas_hc_ai_daily.find_one({'_id': await _day()}, {'pages': 1}) or {}
    return {'limit': await ai_pages(), 'today': day.get('pages', 0), 'most': MOST}


def state_of(cfg):
    """The chapter-wise switch. Never saved by the owner = "Sab students" (owner's decision, 4 Dec); his own saved choice always wins."""
    s = (cfg or {}).get('chapterwise')
    return s if s in STATES else 'all'


@router.put('/{exam}/chapterwise')
async def save_chapterwise(exam: str, body: Chapterwise, u=Depends(owner)):
    HC._exam(exam)
    await HC.claim(body.expected_revision, u, {'chapterwise': body.state})
    await audit(u['id'], 'High chance chapter-wise switch', 'high-chance:' + HC.EXAM, body.state)
    return {'message': f'Chapter-wise: {SAY[body.state]}. Students ke High Chance page par Chapter-wise, coverage aur "Mere mocks" isi se khulte hain.',
            **(await HC.page())}


@router.put('/{exam}/ai-pages')
async def save_ai_pages(exam: str, body: AiPages, u=Depends(owner)):
    """How many PDF pages AI may read for High Chance in a day (apart from the students' AI solutions). Takes effect at the next page."""
    HC._exam(exam)
    await HC.claim(body.expected_revision, u, {'ai_pages_a_day': body.pages})
    await audit(u['id'], 'High chance AI pages a day', 'high-chance:' + HC.EXAM, str(body.pages))
    return {'message': f'AI roz {body.pages} page tak padhega. Ruki hui PDF agle step mein aage chalegi.', **(await HC.page())}


async def allowed(u):
    """Whether chapter-wise is open to this signed-in user right now; read fresh at every call."""
    if not u:
        return False
    s = state_of(await HC.settings.find_one({'_id': HC.EXAM}, {'chapterwise': 1}))
    if s != 'test':
        return s == 'all'
    from .test_pass import holder
    try:
        await holder(u)
    except HTTPException:
        return False
    return True
