"""Phase 111 (NeetLive flag `launch_switches`): the owner's "Sara switch on kro ... AI automatically na chale".
apply_once(): at startup, when the one-time marker `launch_switches_v1` is absent, every switch on the ON list is turned On, each change
audited, then the marker is written. With the marker present nothing changes, so a switch the owner later turns Off stays Off.
summary(): Super Admin home's "Switches" card: each switch On / Off, a plain reason and its link. JeeLive never enters (flag off)."""
import time

from fastapi import APIRouter, Depends
from pymongo.errors import DuplicateKeyError

from .auth import owner
from .db import audit, db, now
from .exam_site import SITE

router = APIRouter(prefix='/api/admin', tags=['Launch switches'])
FLAGS, CHOICE = db.tejas_site_flags, db.tejas_choice_settings
MARKER = 'launch_switches_v1'
BY = 'launch_switches_v1'
AI_LINE = 'AI sirf aapke button dabane par chalta hai'


def _choice_exam():
    from .exam_profile import slug   # Student Choice settings are kept per exam slug (choice.EXAMS: slug -> key)
    return slug()


# (id, label, where it lives, the plain reason, the Super Admin link)
ON = [
    ('witcircle_rank', 'Rank (NEET rank & college predictor)', 'flag', 'Witcircle ke app server se NTA tables, AIR aur college tools; address na ho to page pehle jaisa', '/super-admin/witcircle'),
    ('witcircle_rapid_fire', 'Rapid Fire relay', 'flag', 'Address (WITCIRCLE_SERVER_URL) aane tak chup: koi request nahi, Quiz button chhupa', '/super-admin/witcircle'),
    ('rapid_fire', 'Rapid Fire one sign-in', 'flag', 'Arena link (build value) aane tak button chhupa rehta hai; link aate hi ek hi sign-in', '/super-admin/witcircle'),
    ('witcircle_feed', 'Witcircle feed', 'flag', 'Key (WITCIRCLE_FEED_KEY) aane tak har request mana: koi data bahar nahi', '/super-admin/witcircle'),
    ('witcard_feed', 'Wit Card feed', 'flag', 'Key (WITCARD_FEED_KEY) aane tak har request mana', '/super-admin/witcircle'),
    ('witcircle_pings', 'Witcircle "kuch badla" pings', 'flag', 'Server address aur key aane tak kuch nahi bhejta', '/super-admin/witcircle'),
    ('seo', 'Google pages + PYQ pages', 'seo', 'Sirf publish hue sawaalon wale pages dikhte hain; khaali pages Google par nahi (noindex)', '/super-admin'),
    ('one_solution', 'Sirf mera hal dikhao (One solution)', 'flag', 'Jahan sawaal ka apna hal hai wahi dikhta hai; koi AI nahi', '/super-admin/solution'),
    ('app_first', 'App first (Android)', 'flag', 'Signed-out Home ki jhalak: sirf naam, tarikh aur ginti; koi AI nahi', '/super-admin'),
    ('student_choice', 'Student Choice (chapter chuno, random)', 'choice', 'Khula: sawaal kam hon to student ko "Sawaal jaldi aa rahe hain", khaali test kabhi nahi banta', '/super-admin/choice'),
]
OFF = [
    ('live_day', 'Live day pauses', 'On ka matlab rokna hai (starts, PDF, board…): sirf live din par zaroorat ho to', '/super-admin/live-day'),
    ('series_hub', 'NEET series hub', 'Tarikhein abhi placeholder hain: asli tarikh daalne ke baad kholo', '/super-admin'),
    ('card_ai_students', 'Card AI for students', 'Student ke dabane par AI chalta (paisa): band', '/super-admin/solution'),
    ('yaad', 'Yaad', 'On hone par restart ke baad AI reading khud chal sakti hai: band', '/super-admin/matched'),
    ('matched_ai', 'Matched AI reading', 'On hone par 15-minute upkeep AI ko khud jaga deta hai: band', '/super-admin/matched'),
    ('auto_reread', 'Auto re-read', 'Khud se AI se dobara padhna: band', '/super-admin'),
    ('play_store', 'Play Store badge', 'Link nahi hai abhi', '/super-admin'),
    ('infra', 'Redis / CDN / queue', 'Accounts nahi hain: aaj ka MongoDB raasta chalta hai', '/super-admin/infra'),
]


def on():
    return bool(SITE.get('launch_switches'))


async def _is_on(sid, kind):
    if kind == 'seo':
        d = await FLAGS.find_one({'_id': 'seo'}) or {}
        return bool(d.get('google_pages') and d.get('pyq'))
    if kind == 'choice':
        d = await CHOICE.find_one({'_id': _choice_exam()}) or {}
        return bool(d.get('pick') and d.get('random'))
    return bool((await FLAGS.find_one({'_id': sid}, {'on': 1}) or {}).get('on'))


async def _turn_on(sid, kind):
    t = now()
    if kind == 'seo':
        await FLAGS.update_one({'_id': 'seo'}, {'$set': {'google_pages': True, 'pyq': True, 'by': BY}}, upsert=True)
    elif kind == 'choice':
        await CHOICE.update_one({'_id': _choice_exam()}, {'$set': {'pick': True, 'random': True, 'updated_by': BY, 'updated_at': t}, '$inc': {'revision': 1}}, upsert=True)
    else:
        await FLAGS.update_one({'_id': sid}, {'$set': {'on': True, 'by': BY, 'at': time.time() if sid.startswith('witc') else t}}, upsert=True)


async def apply_once():
    """REQ-737 / 738: once per database. Returns the switches it turned On ([] when the marker already exists)."""
    if not on():
        return []
    try:
        await FLAGS.insert_one({'_id': MARKER, 'state': 'applying', 'at': now()})
    except DuplicateKeyError:
        return []
    changed = []
    for sid, label, kind, _, _ in ON:
        if not await _is_on(sid, kind):
            await _turn_on(sid, kind)
            await audit(BY, 'Launch switch On (one time)', sid, label)
            changed.append(sid)
    await FLAGS.update_one({'_id': MARKER}, {'$set': {'state': 'done', 'changed': changed, 'done_at': now()}})
    from . import witcircle_relay
    witcircle_relay._flags.clear()
    try:
        from . import choice
        choice._settings.clear()
    except Exception:  # noqa: BLE001
        pass
    return changed


async def summary():
    rows = [{'id': sid, 'label': label, 'on': await _is_on(sid, kind), 'reason': why, 'link': link} for sid, label, kind, why, link in ON]
    rows += [{'id': sid, 'label': label, 'on': False, 'reason': why, 'link': link, 'stays_off': True} for sid, label, why, link in OFF]
    for r in rows:   # the stays-Off ones report their real state where one exists
        if r['id'] in ('card_ai_students',):
            r['on'] = bool((await FLAGS.find_one({'_id': r['id']}, {'on': 1}) or {}).get('on'))
        elif r['id'] == 'yaad':
            r['on'] = bool((await db.tejas_yaad_settings.find_one({'_id': 'yaad'}, {'on': 1}) or {}).get('on'))
        elif r['id'] == 'matched_ai':
            from . import matched_store
            r['on'] = bool((await matched_store.settings()).get('ai_on'))
        elif r['id'] == 'auto_reread':
            r['on'] = bool(SITE.get('auto_reread'))
    m = await FLAGS.find_one({'_id': MARKER}, {'_id': 0, 'state': 1, 'done_at': 1}) or {}
    return {'switches': rows, 'ai_line': AI_LINE, 'applied': m.get('state') == 'done', 'applied_at': m.get('done_at')}


@router.get('/switches')
async def switches(u=Depends(owner)):
    from fastapi import HTTPException
    if not on():
        raise HTTPException(404, 'Not Found')
    return await summary()


CONTRACTS = {'launch_switches.switches': ('owner_only_switches_summary', 'normal', 'read')}
