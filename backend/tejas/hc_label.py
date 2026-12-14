"""High Chance "Machine se kaato" (pocket 2): the worker and the "AI se padho" door. A High Chance PDF sent with "Machine se kaato" is
received by the main machine as usual; then this reads every page's printed text (free, no AI, seconds for 500 pages), keeps what it
understood (the samajh-card) and cuts the questions into the subject's list through the same keeper as "AI se padho" (hc_whole.keep:
private pictures, once each, "Theek karo" with the reason). A PDF the machine does not understand stops with a clear message, and
"AI se padho" then reads that same PDF with AI, without uploading it again."""
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from starlette.concurrency import run_in_threadpool

from . import high_chance as HC
from .auth import owner
from .book_pdf import inspect_many
from .book_store import fence, lock_book, renew, save_book, unlock
from .db import audit, now
from .hc_label_read import understand
from pydantic import Field
from .hc_pdf import ID, Ask
from .request_contracts import Payload
from .step_guard import beat

router = APIRouter(prefix='/api/admin/high-chance', tags=['High chance PDFs'])


class AiAsk(Ask):
    cost_pages: int | None = Field(default=None, ge=0, le=100000)   # the AI pages the owner was shown before the press


CONTRACTS = {'hc_label.read_with_ai': ('owner_only_high_chance_pdf_reader_switch', 'control', 'revision_checked_update_audited'),
             'hc_label.ai_cost': ('owner_only_high_chance_pdf_reading_cost_no_ai', 'normal', 'read')}
MODELS = {'hc_label.read_with_ai': AiAsk}


async def cost_of(pages):
    """What "AI se padho" will spend, shown before the press: one AI page a PDF page, against the owner's daily AI page allowance."""
    from .hc_switch import ai_pages_view
    v = await ai_pages_view()
    left = max(0, v['limit'] - v['today'])
    days = 0 if pages <= left else -(-(pages - left) // max(1, v['limit']))
    return {'pages': pages, 'a_day': v['limit'], 'today_used': v['today'], 'today_left': left, 'more_days': days, 'paid': True,
            'message': f"AI se padho: {pages} AI page (AI balance se). Aaj {left} / {v['limit']} bache" + (f'; baaki agle {days} din mein.' if days else '; aaj hi ho jayega.')}


@router.get('/{exam}/pdfs/book/{id}/ai-cost')
async def ai_cost(exam: str, id: str = ID, u=Depends(owner)):
    HC._exam(exam)
    from .book_store import load_book
    book = await load_book(id)
    if not book or not (book.payload.get('destination') or {}).get('high_chance'):
        raise HTTPException(404, 'Yeh High Chance PDF nahi mili.')
    return await cost_of(int(book.payload.get('pages') or 0))


def why_not(card):
    return ('PHY-001 jaise label nahi mile' if not card['label'] else 'label mile, par sawaal nahi kate' if not card['questions']
            else 'key table (QUESTION / KEY) nahi mili')


async def pages_of(book, source):
    rows = await run_in_threadpool(inspect_many, source, [{'action': 'text', 'page': n} for n in range(1, book.payload['pages'] + 1)], 25,
                                   lambda: beat(book.id, 'hc text'))
    return [r['lines'] for r in rows]


def finished(card, added, kept):
    plain = card['questions'] - card['chapters']
    return (f"{card['questions']} sawaal mile \u00b7 {added} list mein jude" + (f' \u00b7 {kept} theek karne hain' if kept else '')
            + (f" ({card['missing']} key mein hain par sawaal nahi mile)" if card.get('missing') else '')
            + (f' \u00b7 {plain} ka chapter kitaab mein nahi chhapa' if plain else '') + '.')


async def step(book, token, source):
    """One step of a "Machine se kaato" PDF: first understand (and show the card), then cut. True when there is more to do now."""
    from .hc_whole import keep
    p, subject = book.payload, book.payload['destination']['high_chance']
    await fence(book, token)
    card, qs = understand(await pages_of(book, source), subject)   # the same text gives the same answer every time
    p['hc_read'] = p['pages']
    if not (p.get('hc_card') or {}).get('ok'):
        p['hc_card'] = card
        if not card['ok']:
            p['message'] = f'Machine ko yeh PDF samajh nahi aayi: {why_not(card)}. "AI se padho" dabaiye; PDF dobara daalni nahi padegi.'
            book.state = 'failed'
            await save_book(book, token)
            return False
        book.state, p['message'] = 'matching', f"Machine ne PDF samajh li: {card['questions']} sawaal. Ab kaat kar list mein jode ja rahe hain."
        await save_book(book, token)
        return True
    await renew(book, token)
    added, kept = await keep(book, token, source, subject, qs)
    p['hc_result'] = {'pages': p['pages'], 'questions': card['questions'], 'added': added, 'held': kept, 'unread_pages': 0, 'dropped': 0, 'at': now()}
    p['message'] = finished(card, added, kept)
    book.state = 'published'
    await save_book(book, token)
    return False


@router.post('/{exam}/pdfs/book/{id}/read-with-ai')
async def read_with_ai(exam: str, body: AiAsk, bg: BackgroundTasks, id: str = ID, u=Depends(owner)):
    """"AI se padho" on a machine PDF the machine did not understand: that same PDF, read by AI from page 1."""
    HC._exam(exam)
    book, token = await lock_book(id)
    try:
        p = book.payload
        if (book.removed or not (p.get('destination') or {}).get('high_chance') or p.get('hc_reader') != 'machine' or book.state != 'failed'
                or (p.get('hc_card') or {}).get('ok', True)):
            raise HTTPException(409, 'Yeh PDF ab is tarah AI se nahi padhi ja sakti. Page reload kijiye.')
        from .exam_profile import profile as _pf
        if body.cost_pages is None and _pf()['paper'] > 100:   # NeetLive: the press must carry the cost it was shown (JeeLive's door unchanged)
            raise HTTPException(409, 'Pehle AI ka kharcha dekhiye, phir dabaiye.')
        if body.cost_pages is not None and body.cost_pages != int(p.get('pages') or 0):
            raise HTTPException(409, 'AI ka kharcha badal gaya. Kharcha dobara dekhiye, phir dabaiye.')
        await HC.claim(body.expected_revision, u)
        for k in ('hc_card', 'hang', 'stuck_round'):
            p.pop(k, None)
        p.update(hc_reader='ai', hc_read=0, message='AI har page padhega. Sawaal aakhir mein list mein judenge.')
        book.state, book.paused = 'reading', False
        await save_book(book, token)
    finally:
        await unlock(book, token)
    from .book_imports import dispatch
    await dispatch(book, bg)
    await audit(u['id'], 'High chance PDF read with AI', f'book:{id}', f"{(p.get('title') or '')[:120]}: machine did not understand it; AI reads it now; {p.get('pages')} AI pages")
    return {'message': 'AI se padhna shuru. Har page padhte hi yahin dikhega.', **(await HC.page())}
