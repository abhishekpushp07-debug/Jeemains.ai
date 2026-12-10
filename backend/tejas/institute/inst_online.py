"""Run Your Institute, Phase 3 pocket 1: online classes (Super Admin switch "video", Off until turned On).
Live links: the class's teacher (or a manager) adds a Google Meet, Zoom, Microsoft Teams, Jitsi, Webex or YouTube Live link to one class
or to the whole weekly class. The batch's students see Join from 15 minutes before the start until the end; a student's list never carries
the link itself: Join asks for it at that moment (the window is checked here) and who joined is kept for the teacher.
Recorded lectures: a teacher adds a YouTube, Vimeo, Google Drive or Zoom recording link for the batches he teaches, with its subject,
chapter and (optionally) the class it records. JeeLive hosts no video: the player address is built here from the video's id, never from
the pasted text. Students open a lecture and mark it watched; teachers see who opened and who watched.
Own collections only (links, lectures, views, joins): the timetable, Drive and Work are read, never changed, and nothing reaches public JeeLive."""
import re
from datetime import date, datetime, timedelta
from typing import Annotated, Literal, Optional
from urllib.parse import parse_qs, urlsplit

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi import Path as FPath
from pydantic import Field
from pymongo.errors import DuplicateKeyError

from ..db import SafeIndexes, db, now, uid
from ..request_contracts import Payload
from . import inst_parents as PR
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S
from . import inst_timetable as TT
from . import inst_today as TD
from . import inst_work as W

router = APIRouter(prefix='/api/institutes/{iid}/online', tags=['Run Your Institute'])
links = db.tejas_inst_class_links
lectures = db.tejas_inst_lectures
views = db.tejas_inst_lecture_views
joins = db.tejas_inst_class_joins
ID = r'^[0-9a-f-]{36}$'
OPEN_BEFORE = 15   # minutes: Join shows from 15 minutes before the class until it ends
DAYS = 7
PAGE = 30
LECTURES_MAX = 5000
ROSTER_MAX = 2000
CHAIN_MAX = 10     # a weekly class changed "this and later" becomes a new series whose parent keeps the link
NOT_HERE = 'This lecture is not in your institute.'
NO_CLASS = 'This class is not in your institute.'
_STAFF = 'institute_staff_teacher_own_classes_and_batches'
_READ = 'institute_member_reads_own_batches_or_all_if_staff'
_MEMBER = 'institute_student_own_batches'
CONTRACTS = {
    'inst_online.class_list': (_READ, 'normal', 'read'),
    'inst_online.set_link': ('institute_class_teacher_or_manager', 'control', 'idempotent_upsert_per_class_or_series'),
    'inst_online.remove_link': ('institute_class_teacher_or_manager', 'control', 'soft_remove_logged'),
    'inst_online.join': (_MEMBER, 'control', 'window_checked_join_recorded_once_per_student'),
    'inst_online.joined': ('institute_class_teacher_or_manager', 'normal', 'read'),
    'inst_online.lecture_list': (_READ, 'normal', 'read'),
    'inst_online.add_lecture': (_STAFF, 'control', 'single_create_duplicate_checked'),
    'inst_online.lecture_one': (_READ, 'normal', 'read'),
    'inst_online.edit_lecture': ('institute_lecture_adder_or_manager', 'control', 'idempotent_set_logged'),
    'inst_online.remove_lecture': ('institute_lecture_adder_or_manager', 'control', 'soft_remove_logged'),
    'inst_online.opened': (_MEMBER, 'control', 'idempotent_upsert_per_student'),
    'inst_online.watched': (_MEMBER, 'control', 'idempotent_set_per_student'),
}
Bid = Annotated[str, Field(pattern=ID)]
CID, LID = FPath(pattern=ID), FPath(pattern=ID)   # one per parameter name (FastAPI ties a shared Path() to its first name)
MOVED = []   # later pockets: async (iid, lecture) after a lecture changes chapter or subject


class SetLink(Payload):
    url: str = Field(min_length=6, max_length=500)
    scope: Literal['one', 'series'] = 'one'


class RemoveLink(Payload):
    scope: Literal['one', 'series'] = 'one'


class NewLecture(Payload):
    title: str = Field(min_length=2, max_length=120)
    url: str = Field(min_length=6, max_length=500)
    batch_ids: list[Bid] = Field(default_factory=list, max_length=20)
    subject_id: Optional[str] = Field(default=None, pattern=ID)
    chapter: str = Field(default='', max_length=80)
    note: str = Field(default='', max_length=500)
    class_id: Optional[str] = Field(default=None, pattern=ID)


class EditLecture(Payload):
    title: Optional[str] = Field(default=None, min_length=2, max_length=120)
    url: Optional[str] = Field(default=None, min_length=6, max_length=500)
    batch_ids: Optional[list[Bid]] = Field(default=None, min_length=1, max_length=20)
    subject_id: Optional[str] = Field(default=None, pattern=ID)
    no_subject: bool = False
    chapter: Optional[str] = Field(default=None, max_length=80)
    note: Optional[str] = Field(default=None, max_length=500)


class Watched(Payload):
    watched: bool


MODELS = {'inst_online.set_link': SetLink, 'inst_online.remove_link': RemoveLink, 'inst_online.add_lecture': NewLecture,
          'inst_online.edit_lecture': EditLecture, 'inst_online.watched': Watched}
LIMITS = {'inst_online.add_lecture': 4 * 1024, 'inst_online.edit_lecture': 4 * 1024}


# ------------------------------------------------------------------ links: only known video services, only https

LIVE = (('meet.google.com', 'Google Meet'), ('zoom.us', 'Zoom'), ('teams.microsoft.com', 'Microsoft Teams'), ('teams.live.com', 'Microsoft Teams'),
        ('meet.jit.si', 'Jitsi Meet'), ('webex.com', 'Webex'), ('youtube.com', 'YouTube Live'), ('youtu.be', 'YouTube Live'))
LIVE_SAY = 'Use a Google Meet, YouTube Live, Microsoft Teams or Zoom link (Jitsi and Webex work too).'
REC_SAY = 'Use a YouTube, Vimeo, Google Drive or Zoom recording link.'
YT_ID = re.compile(r'^[A-Za-z0-9_-]{11}$')
DRIVE_ID = re.compile(r'^[A-Za-z0-9_-]{20,80}$')


def _is(host, domain):
    return host == domain or host.endswith('.' + domain)


def _split(raw, say):
    text = (raw or '').strip()
    if re.search(r'[\s<>"\'\\`\x00-\x1f\x7f]', text):
        raise HTTPException(422, 'Paste the link alone, without spaces or other text.')
    if not re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*://', text):
        text = 'https://' + text
    try:
        p = urlsplit(text)
        host, port = (p.hostname or '').lower().rstrip('.'), p.port
    except ValueError:
        raise HTTPException(422, 'This is not a web link. ' + say) from None
    if (p.scheme.lower() not in ('http', 'https') or '@' in p.netloc or port is not None or not re.fullmatch(r'[a-z0-9.-]+', host)
            or '//' in p.path or re.search(r'(^|/)\.{1,2}(/|$)', p.path)):
        raise HTTPException(422, 'This is not a web link. ' + say)
    return p, host


def _clean_url(p, host):
    return f'https://{host}{p.path or "/"}' + (f'?{p.query}' if p.query else '') + (f'#{p.fragment}' if p.fragment else '')


YT_LIVE = re.compile(r'^/(?:live/[A-Za-z0-9_-]{11}|@[A-Za-z0-9_.-]{3,100}/live|channel/[A-Za-z0-9_-]{10,40}/live)/?$')


def live_link(raw):
    """A meeting or live-stream address on a known service: never a bare home page; YouTube only as a video or a channel's live page."""
    p, host = _split(raw, LIVE_SAY)
    path = p.path or '/'
    for domain, label in LIVE:
        if not _is(host, domain):
            continue
        if label == 'YouTube Live':
            vid = path.strip('/') if host == 'youtu.be' else ((parse_qs(p.query).get('v') or [''])[0] if path.rstrip('/') == '/watch' else None)
            if not ((vid is not None and YT_ID.match(vid)) or (host != 'youtu.be' and YT_LIVE.match(path))):
                raise HTTPException(422, "Use the live video's own YouTube link (youtube.com/live/..., a watch link or youtu.be/...).")
        elif len(path.strip('/')) < 3:
            raise HTTPException(422, f'This is the {label} home page. Paste the link of the meeting itself.')
        return {'url': _clean_url(p, host), 'label': label}
    raise HTTPException(422, LIVE_SAY)


def recording(raw):
    """{kind, label, url, embed}: url is rebuilt from the video's id; embed is the only address a player ever loads (None = open it)."""
    p, host = _split(raw, REC_SAY)
    path, q = p.path or '/', parse_qs(p.query)
    if _is(host, 'youtube.com') or _is(host, 'youtube-nocookie.com') or host == 'youtu.be':
        if host == 'youtu.be':
            vid = path.strip('/').split('/')[0]
        elif path.rstrip('/') == '/watch':
            vid = (q.get('v') or [''])[0]
        else:
            m = re.match(r'^/(?:live|shorts|embed|v)/([^/]+)', path)
            vid = m.group(1) if m else ''
        if not YT_ID.match(vid or ''):
            raise HTTPException(422, 'This YouTube link has no video in it. Open the video and copy its link.')
        return {'kind': 'youtube', 'label': 'YouTube', 'url': f'https://www.youtube.com/watch?v={vid}',
                'embed': f'https://www.youtube-nocookie.com/embed/{vid}?rel=0', 'thumb': f'https://i.ytimg.com/vi/{vid}/mqdefault.jpg'}
    if _is(host, 'vimeo.com'):
        m = re.match(r'^/(?:video/)?(\d{5,12})(?:/([0-9a-f]{6,20}))?/?$', path)
        if not m:
            raise HTTPException(422, 'This Vimeo link has no video in it. Open the video and copy its link.')
        h = m.group(2) or (q.get('h') or [''])[0]
        h = h if re.fullmatch(r'[0-9a-f]{6,20}', h or '') else ''
        return {'kind': 'vimeo', 'label': 'Vimeo', 'url': f'https://vimeo.com/{m.group(1)}' + (f'/{h}' if h else ''),
                'embed': f'https://player.vimeo.com/video/{m.group(1)}' + (f'?h={h}' if h else '')}
    if host == 'drive.google.com':
        m = re.match(r'^/file/d/([^/]+)', path)
        fid = m.group(1) if m else (q.get('id') or [''])[0] if path.rstrip('/') in ('/open', '/uc') else ''
        if not DRIVE_ID.match(fid or ''):
            raise HTTPException(422, "Use the Google Drive video's share link (drive.google.com/file/d/...).")
        return {'kind': 'drive', 'label': 'Google Drive', 'url': f'https://drive.google.com/file/d/{fid}/view',
                'embed': f'https://drive.google.com/file/d/{fid}/preview'}
    if _is(host, 'zoom.us') and path.startswith('/rec/'):
        return {'kind': 'zoom', 'label': 'Zoom recording', 'url': _clean_url(p, host), 'embed': None}
    raise HTTPException(422, REC_SAY)


# ------------------------------------------------------------------ shared reads

async def _on(iid, u, roles=None):
    await S.need_part('video')
    inst, m = await S.need(iid, u, roles)
    if m['role'] in S.OFFICE_ROLES:
        raise HTTPException(403, 'Online classes are for teachers and students.')
    return inst, m


async def _class(iid, cid):
    c = await TT.classes.find_one({'id': cid, 'institute_id': iid, 'status': {'$in': ['scheduled', 'cancelled']}}, {'_id': 0})
    if not c:
        raise HTTPException(404, NO_CLASS)
    return c


def _window(c):
    d = date.fromisoformat(c['date'])
    day = datetime(d.year, d.month, d.day, tzinfo=TT.IST)
    return day + timedelta(minutes=c['start'] - OPEN_BEFORE), day + timedelta(minutes=c['end'])


def _teaches(c, u, m):
    return m['role'] in S.MANAGE or c['teacher_id'] == u['id']


async def _chains(iid, sids):
    """{series_id: [it, its parent, ...]}: a weekly class changed "this and later" keeps the link of the series it came from."""
    known, todo = {}, set(sids)
    for _ in range(CHAIN_MAX):
        if not todo:
            break
        async for s in TT.series.find({'institute_id': iid, 'id': {'$in': list(todo)}}, {'_id': 0, 'id': 1, 'parent_id': 1}):
            known[s['id']] = s.get('parent_id')
        todo = {p for p in known.values() if p and p not in known} - set(todo)
    out = {}
    for sid in sids:
        path, cur = [], sid
        while cur and cur not in path and len(path) < CHAIN_MAX:
            path.append(cur)
            cur = known.get(cur)
        out[sid] = path
    return out


async def links_for(iid, rows, offs=None):
    """{class_id: link} in effect: the class's own link, else "no link for this class", else its weekly class's link.
    offs (a set), when given, collects the classes switched to "no link for this class"."""
    chain = await _chains(iid, {r['series_id'] for r in rows if r.get('series_id')})
    targets = ['class:' + r['id'] for r in rows] + ['series:' + s for p in chain.values() for s in p]
    found = {x['target']: x async for x in links.find({'institute_id': iid, 'target': {'$in': targets}, 'status': {'$in': ['active', 'off']}}, {'_id': 0})}
    out = {}
    for r in rows:
        own = found.get('class:' + r['id'])
        if own:
            if own['status'] == 'active':
                out[r['id']] = {**own, 'scope': 'one'}
            elif offs is not None:
                offs.add(r['id'])
            continue
        for s in chain.get(r.get('series_id'), []):
            x = found.get('series:' + s)
            if x and x['status'] == 'active':
                out[r['id']] = {**x, 'scope': 'series'}
                break
    return out


async def _recordings(iid, class_ids, batch_ids=None):
    find = {'institute_id': iid, 'status': 'active', 'class_id': {'$in': list(class_ids)}}
    if batch_ids is not None:
        find['batch_ids'] = {'$in': list(batch_ids)}
    out = {}
    async for x in lectures.find(find, {'_id': 0, 'id': 1, 'title': 1, 'class_id': 1}).sort('created_at', 1):
        out.setdefault(x['class_id'], []).append({'id': x['id'], 'title': x['title']})
    return out


def _link_out(x, c, student):
    opens, closes = _window(c)
    t = TT.ist_now()
    out = {'label': x['label'], 'scope': x['scope'], 'opens_at': int(opens.timestamp()), 'closes_at': int(closes.timestamp()),
           'open': opens <= t <= closes, 'over': t > closes, 'inline': bool(live_embed(x))}
    if not student:
        out['url'] = x['url']
    return out


def live_embed(x):
    """A YouTube Live link with its video in it plays inside JeeLive (built from the video's id); every other live link opens its own app."""
    if x['label'] != 'YouTube Live':
        return None
    try:
        return recording(x['url'])['embed'] + '&autoplay=1'
    except HTTPException:
        return None


# ------------------------------------------------------------------ live classes

@router.get('/classes')
async def class_list(iid: str = S.IID, day: Optional[str] = Query(None, pattern=TT.DAY), batch: Optional[str] = Query(None, pattern=ID),
                     u=Depends(S.account)):
    _, m = await _on(iid, u)
    role, today = m['role'], TT.ist_now().date().isoformat()
    student = role == 'student'
    mine = await W._my_batches(iid, u) if student else None
    first = day or today
    TT._day(first)
    last = (date.fromisoformat(first) + timedelta(days=DAYS - 1)).isoformat()
    find = {'institute_id': iid, 'date': {'$gte': first, '$lte': last}, 'status': 'scheduled'}
    if student:
        find['batch_id'] = {'$in': [b for b in mine if not batch or b == batch]}
    else:
        if role == 'teacher':
            find['teacher_id'] = u['id']
        if batch:
            find['batch_id'] = batch
    rows = await TT.classes.find(find, {'_id': 0}).sort([('date', 1), ('start', 1)]).to_list(1000)
    holidays = await TT.holiday_days(iid, first, last)
    rows = [r for r in rows if not TT.hidden_by_holiday(r, holidays)]
    shown = await TT.views(iid, rows, holidays)
    offs = set()
    got = await links_for(iid, rows, offs)
    recs = await _recordings(iid, [r['id'] for r in rows], mine)
    joined = {}
    if not student and rows:
        roster = await PE.enrol.distinct('user_id', {'institute_id': iid, 'batch_id': {'$in': list({r['batch_id'] for r in rows})}, 'status': 'active'})
        async for g in joins.aggregate([{'$match': {'institute_id': iid, 'class_id': {'$in': [r['id'] for r in rows]}, 'user_id': {'$in': roster}}},
                                        {'$group': {'_id': '$class_id', 'n': {'$sum': 1}}}]):
            joined[g['_id']] = g['n']
    items = []
    t = TT.ist_now()
    for r, v in zip(rows, shown):
        item = {**v, 'link': _link_out(got[r['id']], r, student) if r['id'] in got else None, 'recordings': recs.get(r['id'], []),
                'over': t > _window(r)[1]}
        if not student:
            item.update(can_link=_teaches(r, u, m), joined=joined.get(r['id'], 0), link_off=r['id'] in offs)
        items.append(item)
    return {'from': first, 'to': last, 'today': today, 'role': role, 'server_now': now(), 'items': items}


async def _series_target(iid, c, u, m):
    if not c.get('series_id'):
        raise HTTPException(422, 'This is a one-off class. Add the link to this class only.')
    s = await TT.series.find_one({'id': c['series_id'], 'institute_id': iid}, {'_id': 0, 'teacher_id': 1})
    if m['role'] not in S.MANAGE and (s or {}).get('teacher_id') != u['id']:
        raise HTTPException(403, "Only the weekly class's own teacher or a manager sets one link for all its classes.")
    return 'series:' + c['series_id']


async def _put_link(iid, target, change):
    try:
        await links.update_one({'institute_id': iid, 'target': target}, {'$set': change, '$setOnInsert': {'id': uid(), 'created_at': now()}}, upsert=True)
    except DuplicateKeyError:   # two saves at the same moment: the other one made the row, so this one simply updates it
        await links.update_one({'institute_id': iid, 'target': target}, {'$set': change})


@router.put('/classes/{cid}/link')
async def set_link(body: SetLink, iid: str = S.IID, cid: str = CID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    c = await _class(iid, cid)
    if not _teaches(c, u, m):
        raise HTTPException(403, "Only the class's teacher or a manager adds its link.")
    if c['status'] != 'scheduled':
        raise HTTPException(409, 'This class was cancelled.')
    if body.scope == 'one' and TT.ist_now() > _window(c)[1]:
        raise HTTPException(409, 'This class is over. Add its recording under Recordings instead.')
    v = live_link(body.url)
    target = await _series_target(iid, c, u, m) if body.scope == 'series' else 'class:' + cid
    t = now()
    await _put_link(iid, target, {'url': v['url'], 'label': v['label'], 'status': 'active', 'by': u['id'], 'at': t})
    if body.scope == 'series':   # this class follows the weekly link again, even if it had its own or "no link"
        await links.update_one({'institute_id': iid, 'target': 'class:' + cid, 'status': {'$in': ['active', 'off']}},
                               {'$set': {'status': 'removed', 'removed_at': t, 'removed_by': u['id']}})
    await S.log(iid, u, 'class link set', f"{target} {v['label']}")
    which = 'each class of this weekly class' if body.scope == 'series' else 'the class'
    return {'link': {'label': v['label'], 'url': v['url'], 'scope': body.scope},
            'message': f"{v['label']} link saved. Students of the batch see Join from {OPEN_BEFORE} minutes before {which}."}


@router.post('/classes/{cid}/link/remove')
async def remove_link(body: RemoveLink, iid: str = S.IID, cid: str = CID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    c = await _class(iid, cid)
    if not _teaches(c, u, m):
        raise HTTPException(403, "Only the class's teacher or a manager changes its link.")
    t = now()
    gone = {'status': 'removed', 'removed_at': t, 'removed_by': u['id']}
    if body.scope == 'series':
        await _series_target(iid, c, u, m)
        chain = (await _chains(iid, {c['series_id']}))[c['series_id']]
        await links.update_many({'institute_id': iid, 'target': {'$in': ['series:' + s for s in chain]}, 'status': 'active'}, {'$set': gone})
        await S.log(iid, u, 'class link removed', 'series:' + c['series_id'])
        return {'message': 'The weekly link is removed. Classes with their own link keep it.'}
    now_link = (await links_for(iid, [c])).get(cid)
    if not now_link:
        raise HTTPException(404, 'This class has no online link to remove.')
    if now_link['scope'] == 'series':
        await _put_link(iid, 'class:' + cid, {'status': 'off', 'url': None, 'label': None, 'by': u['id'], 'at': t})
        msg = 'This class has no online link now. The other classes keep the weekly link.'
    else:
        await links.update_one({'institute_id': iid, 'target': 'class:' + cid, 'status': 'active'}, {'$set': gone})
        msg = ("This class's own link is removed. It now uses the weekly link." if (await links_for(iid, [c])).get(cid)
               else 'The link is removed from this class.')
    await S.log(iid, u, 'class link removed', 'class:' + cid)
    return {'message': msg}


@router.post('/classes/{cid}/join')
async def join(iid: str = S.IID, cid: str = CID, u=Depends(S.account)):
    _, m = await _on(iid, u)
    c = await _class(iid, cid)
    if m['role'] == 'student':
        if c['batch_id'] not in await W._my_batches(iid, u):
            raise HTTPException(404, NO_CLASS)
    elif not _teaches(c, u, m):
        raise HTTPException(403, "Only the class's teacher, a manager or its students join from here.")
    if c['status'] != 'scheduled' or TT.hidden_by_holiday(c, await TT.holiday_days(iid, c['date'], c['date'])):
        raise HTTPException(409, 'This class is off today.')
    x = (await links_for(iid, [c])).get(cid)
    if not x:
        raise HTTPException(404, 'This class has no online link.')
    opens, closes = _window(c)
    t = TT.ist_now()
    if m['role'] == 'student' and not opens <= t <= closes:
        raise HTTPException(409, f"Join opens {OPEN_BEFORE} minutes before the class." if t < opens else 'This class is over.')
    if m['role'] == 'student':
        await joins.update_one({'class_id': cid, 'user_id': u['id']}, {'$setOnInsert': {'institute_id': iid, 'batch_id': c['batch_id'], 'first_at': now()},
                                                                    '$set': {'last_at': now()}, '$inc': {'times': 1}}, upsert=True)
    return {'url': x['url'], 'label': x['label'], 'embed': live_embed(x)}


@router.get('/classes/{cid}/joined')
async def joined(iid: str = S.IID, cid: str = CID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    c = await _class(iid, cid)
    if not _teaches(c, u, m):
        raise HTTPException(403, "Only the class's teacher or a manager sees who joined.")
    roster = await PE.enrol.distinct('user_id', {'institute_id': iid, 'batch_id': c['batch_id'], 'status': 'active'})
    came = {j['user_id']: j async for j in joins.find({'institute_id': iid, 'class_id': cid, 'user_id': {'$in': roster}},
                                                      {'_id': 0, 'user_id': 1, 'first_at': 1, 'times': 1})}
    shown = roster[:ROSTER_MAX]
    who = await S.names(set(shown), iid)
    rows = [{'id': s, 'name': who.get(s, 'Student'), 'joined_at': (came.get(s) or {}).get('first_at'), 'times': (came.get(s) or {}).get('times', 0)}
            for s in shown]
    rows.sort(key=lambda x: (x['joined_at'] is None, x['joined_at'] or 0, x['name'].lower()))
    return {'items': rows, 'joined': len(came), 'students': len(roster)}


# ------------------------------------------------------------------ recorded lectures

def _search(title, chapter):
    return S.text(f'{title} {chapter}').lower()


async def _names(iid, rows):
    bids = {b for r in rows for b in r['batch_ids']}
    sids = {r['subject_id'] for r in rows if r.get('subject_id')}
    b = {x['id']: x['name'] for x in await T.batches.find({'institute_id': iid, 'id': {'$in': list(bids)}}, {'_id': 0, 'id': 1, 'name': 1}).to_list(len(bids) or 1)}
    s = {x['id']: x['name'] for x in await T.subjects.find({'institute_id': iid, 'id': {'$in': list(sids)}}, {'_id': 0, 'id': 1, 'name': 1}).to_list(len(sids) or 1)}
    who = await S.names({r['by'] for r in rows}, iid)
    cids = [r['class_id'] for r in rows if r.get('class_id')]
    cls = {c['id']: {'date': c['date'], 'start': TT.hm(c['start']), 'end': TT.hm(c['end'])}
           for c in await TT.classes.find({'institute_id': iid, 'id': {'$in': cids}}, {'_id': 0, 'id': 1, 'date': 1, 'start': 1, 'end': 1}).to_list(len(cids) or 1)}
    return b, s, who, cls


def _lecture(r, names):
    b, s, who, cls = names
    return {'id': r['id'], 'title': r['title'], 'chapter': r.get('chapter') or '', 'note': r.get('note') or '', 'video': r['video'],
            'batch_ids': r['batch_ids'], 'batches': [b.get(i, 'Batch') for i in r['batch_ids']],
            'subject': {'id': r['subject_id'], 'name': s.get(r['subject_id'], '')} if r.get('subject_id') else None,
            'class': {'id': r['class_id'], **cls[r['class_id']]} if r.get('class_id') in cls else None,
            'by': {'id': r['by'], 'name': who.get(r['by'], 'Teacher')}, 'created_at': r['created_at'], 'updated_at': r.get('updated_at')}


async def _students_of(iid, batch_ids):
    return set(await PE.enrol.distinct('user_id', {'institute_id': iid, 'batch_id': {'$in': list(batch_ids)}, 'status': 'active'}))


async def _stats(iid, rows):
    by_batch = {}
    async for e in PE.enrol.find({'institute_id': iid, 'batch_id': {'$in': list({b for r in rows for b in r['batch_ids']})}, 'status': 'active'},
                                 {'_id': 0, 'batch_id': 1, 'user_id': 1}):
        by_batch.setdefault(e['batch_id'], set()).add(e['user_id'])
    seen = {}
    async for v in views.find({'lecture_id': {'$in': [r['id'] for r in rows]}}, {'_id': 0, 'lecture_id': 1, 'user_id': 1, 'watched_at': 1}):
        seen.setdefault(v['lecture_id'], []).append(v)
    out = {}
    for r in rows:
        students = set().union(*(by_batch.get(b, set()) for b in r['batch_ids']))
        vs = [v for v in seen.get(r['id'], []) if v['user_id'] in students]
        out[r['id']] = {'students': len(students), 'opened': len(vs), 'watched': sum(1 for v in vs if v.get('watched_at'))}
    return out


def _may_see(r, u, m, taught):
    return m['role'] in S.MANAGE or r['by'] == u['id'] or bool(set(r['batch_ids']) & taught)


async def _visible(iid, u, m):
    """The lectures this member may read, as a Mongo filter (students: their batches; teachers: theirs or their batches'; managers: all)."""
    find = {'institute_id': iid, 'status': 'active'}
    if m['role'] == 'student':
        find['batch_ids'] = {'$in': await W._my_batches(iid, u)}
    elif m['role'] == 'teacher':
        find['$or'] = [{'by': u['id']}, {'batch_ids': {'$in': list(await W._taught(iid, u))}}]
    return find


@router.get('/lectures')
async def lecture_list(iid: str = S.IID, q: str = Query('', max_length=60), subject: Optional[str] = Query(None, pattern=ID),
                       batch: Optional[str] = Query(None, pattern=ID), page: int = Query(1, ge=1, le=500), u=Depends(S.account)):
    _, m = await _on(iid, u)
    find = await _visible(iid, u, m)
    more = []
    if batch:
        more.append({'batch_ids': batch})
    if subject:
        more.append({'subject_id': subject})
    text = S.text(q).lower()
    if text:
        more.append({'search': {'$regex': re.escape(text)}})
    if more:
        find = {'$and': [find, *more]}
    total = await lectures.count_documents(find)
    rows = await lectures.find(find, {'_id': 0}).sort([('created_at', -1), ('id', 1)]).skip((page - 1) * PAGE).limit(PAGE).to_list(PAGE)
    names = await _names(iid, rows)
    items = [_lecture(r, names) for r in rows]
    if m['role'] == 'student':
        mine = {v['lecture_id']: v async for v in views.find({'user_id': u['id'], 'lecture_id': {'$in': [r['id'] for r in rows]}}, {'_id': 0})}
        for i in items:
            v = mine.get(i['id']) or {}
            i['mine'] = {'opened_at': v.get('first_at'), 'watched_at': v.get('watched_at')}
    else:
        st = await _stats(iid, rows)
        for i, r in zip(items, rows):
            i['stats'] = st[r['id']]
            i['can_edit'] = m['role'] in S.MANAGE or r['by'] == u['id']
    subjects = await T.subjects.find({'institute_id': iid, 'status': 'active'}, {'_id': 0, 'id': 1, 'name': 1}).sort('name_key', 1).to_list(100)
    return {'items': items, 'total': total, 'page': page, 'pages': max(1, -(-total // PAGE)), 'subjects': subjects, 'role': m['role']}


async def _lecture_doc(iid, lid, u, m):
    r = await lectures.find_one({'id': lid, 'institute_id': iid, 'status': 'active'}, {'_id': 0})
    if not r:
        raise HTTPException(404, NOT_HERE)
    if m['role'] == 'student':
        if not set(r['batch_ids']) & set(await W._my_batches(iid, u)):
            raise HTTPException(404, NOT_HERE)
    elif not _may_see(r, u, m, await W._taught(iid, u) if m['role'] == 'teacher' else set()):
        raise HTTPException(404, NOT_HERE)
    return r


async def _batches_ok(iid, ids, u, m, free=()):
    """free: a class's own batch, which that class's teacher (a substitute too) may give its recording to."""
    if await T.batches.count_documents({'institute_id': iid, 'id': {'$in': ids}, 'status': 'active'}) != len(ids):
        raise HTTPException(404, 'One of these batches is not in your institute.')
    if m['role'] == 'teacher' and set(ids) - set(free) - await W._taught(iid, u):
        raise HTTPException(403, 'A teacher adds lectures only for the batches he teaches.')


async def _subject_ok(iid, sid):
    if sid and not await T.subjects.find_one({'institute_id': iid, 'id': sid, 'status': 'active'}, {'_id': 1}):
        raise HTTPException(404, 'This subject is not in your institute.')


async def _not_twice(iid, url, ids, skip=None):
    find = {'institute_id': iid, 'status': 'active', 'video.url': url, 'batch_ids': {'$in': ids}}
    if skip:
        find['id'] = {'$ne': skip}
    same = await lectures.find_one(find, {'_id': 0, 'title': 1})
    if same:
        raise HTTPException(409, f'This video is already a lecture for these batches ("{same["title"]}").')


@router.post('/lectures')
async def add_lecture(body: NewLecture, iid: str = S.IID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    v = recording(body.url)
    ids, c = list(dict.fromkeys(body.batch_ids)), None
    if body.class_id:
        c = await _class(iid, body.class_id)
        if not _teaches(c, u, m):
            raise HTTPException(403, "Only the class's teacher or a manager adds its recording.")
        if c['status'] != 'scheduled':
            raise HTTPException(409, 'This class was cancelled.')
        if not TT.begun(c):
            raise HTTPException(409, 'Add the recording once the class has begun.')
        ids = list(dict.fromkeys([c['batch_id'], *ids]))
    if not ids:
        raise HTTPException(422, 'Pick at least one batch.')
    await _batches_ok(iid, ids, u, m, free=(c['batch_id'],) if c else ())
    subject = c['subject_id'] if c else body.subject_id
    await _subject_ok(iid, subject)
    await _not_twice(iid, v['url'], ids)
    if await lectures.count_documents({'institute_id': iid, 'status': 'active'}, limit=LECTURES_MAX) >= LECTURES_MAX:
        raise HTTPException(409, f'An institute keeps up to {LECTURES_MAX} lectures. Remove old ones first.')
    title, chapter = S.text(body.title), S.text(body.chapter)
    if len(title) < 2:
        raise HTTPException(422, 'Write a title for the lecture.')
    doc = {'id': uid(), 'institute_id': iid, 'title': title, 'chapter': chapter, 'note': body.note.strip(), 'video': v, 'batch_ids': ids,
           'subject_id': subject, 'class_id': c['id'] if c else None, 'search': _search(title, chapter), 'status': 'active', 'by': u['id'], 'created_at': now()}
    await lectures.insert_one(dict(doc))
    await S.log(iid, u, 'lecture added', f"{title} ({v['label']})")
    return {'item': _lecture(doc, await _names(iid, [doc])), 'message': 'Lecture added. Students of these batches see it under Online classes.'}


@router.get('/lectures/{lid}')
async def lecture_one(iid: str = S.IID, lid: str = LID, u=Depends(S.account)):
    _, m = await _on(iid, u)
    r = await _lecture_doc(iid, lid, u, m)
    item = _lecture(r, await _names(iid, [r]))
    if m['role'] == 'student':
        v = await views.find_one({'lecture_id': lid, 'user_id': u['id']}, {'_id': 0}) or {}
        return {'item': {**item, 'mine': {'opened_at': v.get('first_at'), 'watched_at': v.get('watched_at'), 'at': v.get('at'), 'length': v.get('length')}}}
    students = await _students_of(iid, r['batch_ids'])
    seen = {v['user_id']: v async for v in views.find({'lecture_id': lid, 'user_id': {'$in': list(students)}}, {'_id': 0})}
    who = await S.names(students, iid)
    rows = [{'id': s, 'name': who.get(s, 'Student'), 'opened_at': (seen.get(s) or {}).get('first_at'), 'watched_at': (seen.get(s) or {}).get('watched_at'),
             'opens': (seen.get(s) or {}).get('opens', 0)} for s in list(students)[:ROSTER_MAX]]
    rows.sort(key=lambda x: (bool(x['watched_at']), bool(x['opened_at']), x['name'].lower()))
    return {'item': {**item, 'can_edit': m['role'] in S.MANAGE or r['by'] == u['id'],
                     'stats': {'students': len(students), 'opened': sum(1 for x in rows if x['opened_at']), 'watched': sum(1 for x in rows if x['watched_at'])}},
            'students': rows}


def _editor(r, u, m):
    if not (m['role'] in S.MANAGE or r['by'] == u['id']):
        raise HTTPException(403, 'Only the teacher who added this lecture or a manager changes it.')


@router.patch('/lectures/{lid}')
async def edit_lecture(body: EditLecture, iid: str = S.IID, lid: str = LID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    r = await _lecture_doc(iid, lid, u, m)
    _editor(r, u, m)
    change = {}
    if body.url is not None:
        change['video'] = recording(body.url)
    if body.batch_ids is not None:
        ids = list(dict.fromkeys(body.batch_ids))
        if r.get('class_id'):
            c = await TT.classes.find_one({'id': r['class_id'], 'institute_id': iid}, {'_id': 0, 'batch_id': 1})
            if c and c['batch_id'] not in ids:
                raise HTTPException(422, 'A class recording always stays with that class\'s batch.')
        await _batches_ok(iid, ids, u, m, free=(c['batch_id'],) if r.get('class_id') and c else ())
        change['batch_ids'] = ids
    if not r.get('class_id') and body.no_subject:
        change['subject_id'] = None
    elif not r.get('class_id') and body.subject_id is not None:
        await _subject_ok(iid, body.subject_id)
        change['subject_id'] = body.subject_id
    if body.title is not None:
        change['title'] = S.text(body.title)
        if len(change['title']) < 2:
            raise HTTPException(422, 'Write a title for the lecture.')
    if body.chapter is not None:
        change['chapter'] = S.text(body.chapter)
    if body.note is not None:
        change['note'] = body.note.strip()
    if not change:
        raise HTTPException(422, 'Nothing to change.')
    if 'video' in change or 'batch_ids' in change:
        await _not_twice(iid, change.get('video', r['video'])['url'], change.get('batch_ids', r['batch_ids']), skip=lid)
    new = {**r, **change}
    placed_elsewhere = ('chapter' in change and change['chapter'].lower() != S.text(r.get('chapter')).lower()) or ('subject_id' in change and change['subject_id'] != r.get('subject_id'))
    change.update(search=_search(new['title'], new.get('chapter') or ''), updated_at=now(), updated_by=u['id'])
    update = {'$set': change, **({'$unset': {'pos': ''}} if placed_elsewhere else {})}
    await lectures.update_one({'id': lid, 'institute_id': iid, 'status': 'active'}, update)
    if placed_elsewhere:
        for hook in MOVED:   # the courses pocket puts it at the end of its new chapter
            await hook(iid, {**new, **change})
    await S.log(iid, u, 'lecture changed', f"{new['title']}: {', '.join(sorted(k for k in change if k not in ('search', 'updated_at', 'updated_by')))}")
    return {'item': _lecture({**new, **change}, await _names(iid, [new])), 'message': 'Lecture saved.'}


@router.post('/lectures/{lid}/remove')
async def remove_lecture(iid: str = S.IID, lid: str = LID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    r = await _lecture_doc(iid, lid, u, m)
    _editor(r, u, m)
    await lectures.update_one({'id': lid, 'institute_id': iid, 'status': 'active'}, {'$set': {'status': 'removed', 'removed_at': now(), 'removed_by': u['id']}})
    await S.log(iid, u, 'lecture removed', r['title'])
    return {'message': f'"{r["title"]}" is removed. Students no longer see it.'}


async def _student_lecture(iid, lid, u):
    _, m = await _on(iid, u)
    if m['role'] != 'student':
        raise HTTPException(403, 'Only students mark lectures.')
    return await _lecture_doc(iid, lid, u, m)


@router.post('/lectures/{lid}/opened')
async def opened(iid: str = S.IID, lid: str = LID, u=Depends(S.account)):
    await _student_lecture(iid, lid, u)
    t = now()
    await views.update_one({'lecture_id': lid, 'user_id': u['id']}, {'$setOnInsert': {'institute_id': iid, 'first_at': t}, '$set': {'last_at': t}, '$inc': {'opens': 1}}, upsert=True)
    return {'opened': True}


@router.post('/lectures/{lid}/watched')
async def watched(body: Watched, iid: str = S.IID, lid: str = LID, u=Depends(S.account)):
    await _student_lecture(iid, lid, u)
    t = now()
    await views.update_one({'lecture_id': lid, 'user_id': u['id']},
                           {'$setOnInsert': {'institute_id': iid, 'first_at': t, 'opens': 0}, '$set': {'last_at': t, 'watched_at': t if body.watched else None}}, upsert=True)
    return {'watched_at': t if body.watched else None, 'message': 'Marked as watched.' if body.watched else 'Marked as not watched yet.'}


# ------------------------------------------------------------------ Today and the parent's page

async def _today_hook(iid, u, m):
    """A student's Today: today's classes he can join online, and recorded lectures from the last 7 days he has not opened."""
    if m['role'] != 'student' or not (await S.settings())['parts'].get('video'):
        return {}
    day, mine = TT.ist_now().date().isoformat(), await W._my_batches(iid, u)
    rows = await TT.classes.find({'institute_id': iid, 'date': day, 'status': 'scheduled', 'batch_id': {'$in': mine}}, {'_id': 0}).sort('start', 1).to_list(200)
    holidays = await TT.holiday_days(iid, day, day)
    rows = [r for r in rows if not TT.hidden_by_holiday(r, holidays)]
    got = await links_for(iid, rows)
    live = [{'class_id': r['id'], **_link_out(got[r['id']], r, True)} for r in rows if r['id'] in got]
    ids = await lectures.distinct('id', {'institute_id': iid, 'status': 'active', 'batch_ids': {'$in': mine}, 'created_at': {'$gte': now() - 7 * 86400}})
    seen = await views.count_documents({'lecture_id': {'$in': ids}, 'user_id': u['id']}) if ids else 0
    return {'online': {'live': [x for x in live if not x['over']], 'new_lectures': len(ids) - seen, 'week_lectures': len(ids), 'server_now': now()}}


async def _week(iid, sid, mine):
    """The child's last 7 days: lectures given and watched, and the ones he has not opened at all (newest first, up to 20 named)."""
    rows = await lectures.find({'institute_id': iid, 'status': 'active', 'batch_ids': {'$in': mine}, 'created_at': {'$gte': now() - 7 * 86400}},
                               {'_id': 0, 'id': 1, 'title': 1, 'chapter': 1, 'subject_id': 1, 'created_at': 1}).sort('created_at', -1).to_list(LECTURES_MAX)
    got = {v['lecture_id']: v async for v in views.find({'lecture_id': {'$in': [r['id'] for r in rows]}, 'user_id': sid}, {'_id': 0, 'lecture_id': 1, 'watched_at': 1})}
    shut = [r for r in rows if r['id'] not in got]
    sids = list({r['subject_id'] for r in shut[:20] if r.get('subject_id')})
    subs = {s['id']: s['name'] for s in await T.subjects.find({'institute_id': iid, 'id': {'$in': sids}}, {'_id': 0, 'id': 1, 'name': 1}).to_list(len(sids) or 1)}
    return {'given': len(rows), 'watched': sum(1 for v in got.values() if v.get('watched_at')), 'unopened': len(shut),
            'list': [{'id': r['id'], 'title': r['title'], 'chapter': r.get('chapter') or '', 'subject': subs.get(r.get('subject_id'), ''), 'at': r['created_at']}
                     for r in shut[:20]]}


async def _child_hook(iid, sid):
    if not (await S.settings())['parts'].get('video'):
        return {}
    mine = await PE.enrol.distinct('batch_id', {'institute_id': iid, 'user_id': sid, 'status': 'active'})
    ids = await lectures.distinct('id', {'institute_id': iid, 'status': 'active', 'batch_ids': {'$in': mine}, 'created_at': {'$gte': now() - 30 * 86400}})
    seen = await views.count_documents({'lecture_id': {'$in': ids}, 'user_id': sid, 'watched_at': {'$ne': None}}) if ids else 0
    return {'lectures': {'given': len(ids), 'watched': seen, 'days': 30, 'week': await _week(iid, sid, mine)}}


TD.EXTRA.append(_today_hook)
PR.CHILD_EXTRA.append(_child_hook)


async def indexes():
    lk = SafeIndexes(links)
    await lk.create_index([('institute_id', 1), ('target', 1)], unique=True)
    lc = SafeIndexes(lectures)
    await lc.create_index('id', unique=True)
    await lc.create_index([('institute_id', 1), ('status', 1), ('created_at', -1)])
    await lc.create_index([('institute_id', 1), ('status', 1), ('batch_ids', 1), ('created_at', -1)])
    await lc.create_index([('institute_id', 1), ('class_id', 1)], sparse=True)
    await SafeIndexes(views).create_index([('lecture_id', 1), ('user_id', 1)], unique=True)
    await SafeIndexes(views).create_index([('user_id', 1), ('lecture_id', 1)])
    j = SafeIndexes(joins)
    await j.create_index([('class_id', 1), ('user_id', 1)], unique=True)
    await j.create_index([('institute_id', 1), ('class_id', 1)])
