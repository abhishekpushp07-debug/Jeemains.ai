"""Matched › Yaad (Phase 2, pocket 2): the cards come in from every section of the JEE Main database. Reads the website's tests, the High
Chance list and the Score 200 original mocks; writes only tejas_yaad_cards. A question in several places is one card with all its places;
a card whose places have all gone keeps (with no places) and is never deleted. An AITS question the Matched AI has already read gets that
reading as it is (never read again). What students could not see (Drafts, Library, TEST, a closed High Chance subject, an Off mock) is no place."""
import logging
from datetime import datetime, timedelta, timezone

from pymongo import UpdateOne

from . import matched_store as S
from . import yaad_cards as Y
from .db import db, now
from .exam_profile import profile

cards = db.tejas_yaad_cards
IST = timezone(timedelta(hours=5, minutes=30))
log = logging.getLogger(__name__)
A_DAY = 600   # Yaad's own AI calls a day, inside Matched's daily allowance (the owner can change it)
EXAM = profile()['slug']   # the home exam's pack, this database's: a card is only ever compared with a paper of its own exam
SITE_NAMES = {'jee-main': ('JEE Main',), 'neet-ug': ('NEET', 'NEET UG', 'NEET-UG'), 'bitsat': ('BITSAT',)}   # how the website's tests name the exam
SERIES_BY_LINK = profile()['series_section'] == 'AITS'   # JeeLive: an AITS place is a test the Matched AITS cards link; else the home series' days
_LEFT = {'$eq': ['$read.state', 'unread']}
SUMS = {'cards': {'$sum': 1}, 'read': {'$sum': {'$cond': [{'$eq': ['$read.state', 'done']}, 1, 0]}},
        'reused': {'$sum': {'$cond': [{'$eq': ['$read.reused', 'aits']}, 1, 0]}}, 'left': {'$sum': {'$cond': [_LEFT, 1, 0]}},
        'figures': {'$sum': {'$cond': [{'$and': [_LEFT, {'$eq': ['$pictures', True]}, {'$eq': [{'$ifNull': ['$figure', None]}, None]}]}, 1, 0]}}}
SET_KINDS = {'chapter': 'Chapter-wise', 'pyq': 'PYQ', 'shift': 'PYQ', 'mock': 'Mocks'}
SET_FIELDS = {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'test_kind': 1, 'published_at': 1, 'start_at': 1, 'created_at': 1, 'attempt_origin': 1,
              'questions.id': 1, 'questions.number': 1, 'questions.subject': 1, 'questions.type': 1, 'questions.text': 1, 'questions.options': 1,
              'questions.answer': 1, 'questions.accepted_answers': 1, 'questions.disposition': 1, 'questions.topic': 1, 'questions.q_refs': 1, 'series_id': 1}


def hidden(title):
    return str(title or '').strip().upper().startswith('TEST')


async def aits_sets():
    return {c['link']['set_id'] async for c in S.col('cards').find({'link.set_id': {'$exists': True}}, {'link.set_id': 1}) if (c.get('link') or {}).get('set_id')}


async def from_sets(add):
    aits = await aits_sets()
    q = {'exam': {'$in': list(SITE_NAMES[EXAM])}, 'status': 'published', 'archived': {'$ne': True}, 'test_kind': {'$in': list(SET_KINDS)}}
    async for s in db.tejas_sets.find(q, SET_FIELDS):
        title = s.get('display_title') or s.get('title') or ''
        if hidden(title) or s.get('attempt_origin') == 'memory':   # a memory-based paper never joins the database (an NTA paper does, once published)
            continue
        section = Y.SERIES if (s['id'] in aits if SERIES_BY_LINK else bool(s.get('series_id'))) else SET_KINDS[s['test_kind']]
        seen = s.get('published_at') or s.get('start_at') or s.get('created_at')
        for x in s.get('questions') or []:
            if x.get('subject') in Y.SUBJECTS and x.get('type') and x.get('disposition') != 'dropped' and (profile()['numerical'] or x['type'] == 'mcq'):
                add(x, x['subject'], Y.location(section, s['id'], title, x.get('number'), x['id'], seen))


async def from_high_chance(add):
    cfg = await db.tejas_hc_settings.find_one({'_id': EXAM}, {'open': 1}) or {}
    open_ = [s for s in Y.SUBJECTS if (cfg.get('open') or {}).get(s) is True]
    async for i in db.tejas_hc_items.find({'subject': {'$in': open_}, 'removed': {'$ne': True}}, {'question': 1, 'subject': 1, 'import_title': 1,
                                                                                                   'source_number': 1, 'added_at': 1}):
        x = i.get('question') or {}
        if x.get('type'):
            tag = x.get('source_label') or ''
            add(x, i['subject'], Y.location('High Chance', 'hc:' + i['_id'], i['subject'], i.get('source_number'), i['_id'], i.get('added_at'), tag))


async def from_score200(add):
    names = {'bloodline': 'Bloodline', 'wingfire': 'Wing Fire'}
    async for p in db.tejas_choice_papers.find({'test_kind': 'score200', 'user_id': None, 'open': True, 'score200.kind': 'original'},
                                               {'id': 1, 'title': 1, 'created_at': 1, 'score200': 1, 'questions': 1}):
        section = names.get((p.get('score200') or {}).get('series'))
        for x in p.get('questions') or [] if section else []:
            if x.get('subject') in Y.SUBJECTS and x.get('type'):
                add(x, x['subject'], Y.location(section, p['id'], p.get('title'), x.get('number'), x['id'], p.get('created_at')))


async def gather():
    """{yaad id: (content, [locations])} of everything students can see now."""
    got = {}

    def add(q, subject, loc):
        yid = Y.yaad_id(q, subject)
        if yid not in got:
            got[yid] = (Y.card_of(q, subject, loc), [])
        if not any(x['set_id'] == loc['set_id'] and x['question_id'] == loc['question_id'] for x in got[yid][1]):
            got[yid][1].append(loc)
    for source in (from_sets, from_high_chance, from_score200):
        await source(add)
    return Y.merge(got)


async def aits_reads(merged):
    """{yaad id: the Matched AI's finished AITS reading} for cards with an AITS place (read once, kept as it is)."""
    places = {(loc['set_id'], loc['question_id']): yid for yid, c in merged.items() for loc in c['locations'] if loc['section'] == 'AITS'}   # JeeLive's AITS only
    out = {}
    async for c in S.col('cards').find({'read.state': 'done', 'link.set_id': {'$in': list({k[0] for k in places})}}, {'link': 1, 'read': 1, 'family': 1, 'paths': 1}):
        yid = places.get((c['link'].get('set_id'), c['link'].get('qid')))
        if yid and yid not in out and (c.get('read') or {}).get('fingerprint'):
            fam = (c.get('family') or {}).get('family')
            out[yid] = {'state': 'done', 'reused': 'aits', 'fingerprint': c['read']['fingerprint'], 'words': c['read'].get('words') or [],
                        'visual': c['read'].get('visual') or {}, 'paths': [{'family': fam, 'topic': '', 'subtopic_family': ''}] if fam else [],
                        'alt_families': list((c.get('family') or {}).get('others') or [])[:2], 'at': c['read'].get('at'), 'model': c['read'].get('model')}
    return out


async def joined(merged):
    """The owner's joins (card_join, "Ek sawaal, do bhasha"): a joined card's places live on the card it joined; it keeps none itself."""
    async for j in db.tejas_yaad_joins.find({'undone': {'$ne': True}}, {'into': 1}):
        src, dst = j['_id'], j.get('into')
        if src in merged and dst and dst != src:
            mine = merged[dst]['locations'] if dst in merged else []
            locs = mine + [x for x in merged[src]['locations'] if not any(x['set_id'] == m['set_id'] and x['question_id'] == m['question_id'] for m in mine)]
            merged[dst] = Y.merge({dst: (merged.get(dst) or merged[src], locs)})[dst]
            del merged[src]
    return merged


async def sync():
    """Brings every card up to date. Returns the counts per section (cards, read)."""
    merged, t = await joined(await gather()), now()
    reused = await aits_reads(merged)
    have = {c['_id']: c.get('read', {}).get('state') async for c in cards.find({}, {'read.state': 1})}
    ops = []
    for yid, c in merged.items():
        content = {k: c[k] for k in ('subject', 'type', 'text', 'options', 'answer', 'chapter', 'pictures', 'words', 'numbers', 'home')}
        change = {'$set': {'locations': c['locations'], 'sections': c['sections'], 'visible_from': c['visible_from'], 'order': c['order'], 'gone': False,
                           'exam': EXAM, 'updated_at': t}, '$setOnInsert': {**content, 'created_at': t}}
        if yid in reused and have.get(yid) in (None, 'unread', 'failed'):
            change['$set']['read'] = reused[yid]
        elif yid not in have:
            change['$setOnInsert']['read'] = {'state': 'unread', 'tries': 0}
        ops.append(UpdateOne({'_id': yid}, change, upsert=True))
    gone = [k for k in have if k not in merged]
    if gone:
        await cards.update_many({'_id': {'$in': gone}}, {'$set': {'locations': [], 'sections': [], 'gone': True, 'updated_at': t}})
    for n in range(0, len(ops), 500):
        await cards.bulk_write(ops[n:n + 500], ordered=False)
    await db.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'synced_at': t, 'cards': len(merged)}}, upsert=True)
    return await counts()


async def nightly(at=None):
    """The 15-minute upkeep, once a night at about 2:30 AM India time: Yaad takes in what was published since and lets go of what was
    hidden, deleted or turned TEST (sync() above: no AI, every reading kept). Only after Yaad has been brought in once (never starts Yaad
    by itself); one night = one refresh however many upkeep runs or servers land between 2:30 and 5 AM. Never raises."""
    at = at or now()
    t = datetime.fromtimestamp(at, IST)
    if not ((2, 30) <= (t.hour, t.minute) and t.hour < 5):
        return False
    night = t.strftime('%Y-%m-%d')
    try:
        won = await db.tejas_yaad_settings.update_one({'_id': 'yaad', 'synced_at': {'$exists': True}, 'night': {'$ne': night}},
                                                      {'$set': {'night': night}})
        if not won.modified_count:
            return False
        await sync()
        return True
    except Exception:  # noqa: BLE001  the next upkeep run of the same night tries again
        log.exception('Yaad nightly refresh')
        try:
            await db.tejas_yaad_settings.update_one({'_id': 'yaad', 'night': night}, {'$unset': {'night': 1}})
        except Exception:  # noqa: BLE001
            pass
        return False


async def counts():
    """Per section: cards, read, readings reused from AITS, still to read, pictures still to read, and their AI calls (no AI)."""
    rows = {s: {'section': s, **{k: 0 for k in SUMS}, 'calls': 0} for s in Y.SECTIONS}
    async for r in cards.aggregate([{'$match': {'gone': {'$ne': True}}}, {'$unwind': '$sections'}, {'$group': {'_id': '$sections', **SUMS}}]):
        if r['_id'] in rows:
            rows[r['_id']].update({k: r[k] for k in SUMS}, calls=r['left'] + r['figures'])
    return [rows[s] for s in Y.SECTIONS]


async def a_day():
    st = await db.tejas_yaad_settings.find_one({'_id': 'yaad'}, {'calls_a_day': 1}) or {}
    return int(st.get('calls_a_day') or A_DAY)


async def cost(used_today):
    """The whole of Yaad, each card once: the reading calls still to come (one Opus read per card left, one picture reading per card left
    with an unread picture) and the day they finish at Yaad's daily limit (a day = Matched's UTC day, it turns at 5:30 AM India time).
    Shift matching uses calls of the same limit as well. No AI, nothing started."""
    t = {k: 0 for k in SUMS}
    async for r in cards.aggregate([{'$match': {'gone': {'$ne': True}}}, {'$group': {'_id': None, **SUMS}}]):
        t.update({k: r[k] for k in SUMS})
    limit, calls = await a_day(), t['left'] + t['figures']
    rest = max(0, limit - int(used_today or 0))
    days = 0 if calls <= rest else -(-(calls - rest) // limit)
    finish = (datetime.now(timezone.utc).date() + timedelta(days=days)).isoformat() if calls else None
    return {**t, 'calls': calls, 'a_day': limit, 'today_left': rest, 'days': days, 'finish': finish}
