"""Matched › Yaad (Phase 2, pocket 2): the cards come in from every section of the JEE Main database. Reads the website's tests, the High
Chance list and the Score 200 original mocks; writes only tejas_yaad_cards. A question in several places is one card with all its places;
a card whose places have all gone keeps (with no places) and is never deleted. An AITS question the Matched AI has already read gets that
reading as it is (never read again). What students could not see (Drafts, Library, TEST, a closed High Chance subject, an Off mock) is no place."""
from pymongo import UpdateOne

from . import matched_store as S
from . import yaad_cards as Y
from .db import db, now

cards = db.tejas_yaad_cards
SET_KINDS = {'chapter': 'Chapter-wise', 'pyq': 'PYQ', 'shift': 'PYQ', 'mock': 'Mocks'}
SET_FIELDS = {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'test_kind': 1, 'published_at': 1, 'start_at': 1, 'created_at': 1,
              'questions.id': 1, 'questions.number': 1, 'questions.subject': 1, 'questions.type': 1, 'questions.text': 1, 'questions.options': 1,
              'questions.answer': 1, 'questions.accepted_answers': 1, 'questions.disposition': 1, 'questions.topic': 1, 'questions.q_refs': 1}


def hidden(title):
    return str(title or '').strip().upper().startswith('TEST')


async def aits_sets():
    return {c['link']['set_id'] async for c in S.col('cards').find({'link.set_id': {'$exists': True}}, {'link.set_id': 1}) if (c.get('link') or {}).get('set_id')}


async def from_sets(add):
    aits = await aits_sets()
    q = {'exam': 'JEE Main', 'status': 'published', 'archived': {'$ne': True}, 'test_kind': {'$in': list(SET_KINDS)}}
    async for s in db.tejas_sets.find(q, SET_FIELDS):
        title = s.get('display_title') or s.get('title') or ''
        if hidden(title):
            continue
        section = 'AITS' if s['id'] in aits else SET_KINDS[s['test_kind']]
        seen = s.get('published_at') or s.get('start_at') or s.get('created_at')
        for x in s.get('questions') or []:
            if x.get('subject') in Y.SUBJECTS and x.get('type') and x.get('disposition') != 'dropped':
                add(x, x['subject'], Y.location(section, s['id'], title, x.get('number'), x['id'], seen))


async def from_high_chance(add):
    cfg = await db.tejas_hc_settings.find_one({'_id': 'jee-main'}, {'open': 1}) or {}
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
    places = {(loc['set_id'], loc['question_id']): yid for yid, c in merged.items() for loc in c['locations'] if loc['section'] == 'AITS'}
    out = {}
    async for c in S.col('cards').find({'read.state': 'done', 'link.set_id': {'$in': list({k[0] for k in places})}}, {'link': 1, 'read': 1, 'family': 1, 'paths': 1}):
        yid = places.get((c['link'].get('set_id'), c['link'].get('qid')))
        if yid and yid not in out and (c.get('read') or {}).get('fingerprint'):
            fam = (c.get('family') or {}).get('family')
            out[yid] = {'state': 'done', 'reused': 'aits', 'fingerprint': c['read']['fingerprint'], 'words': c['read'].get('words') or [],
                        'visual': c['read'].get('visual') or {}, 'paths': [{'family': fam, 'topic': '', 'subtopic_family': ''}] if fam else [],
                        'alt_families': list((c.get('family') or {}).get('others') or [])[:2], 'at': c['read'].get('at'), 'model': c['read'].get('model')}
    return out


async def sync():
    """Brings every card up to date. Returns the counts per section (cards, read)."""
    merged, t = await gather(), now()
    reused = await aits_reads(merged)
    have = {c['_id']: c.get('read', {}).get('state') async for c in cards.find({}, {'read.state': 1})}
    ops = []
    for yid, c in merged.items():
        content = {k: c[k] for k in ('subject', 'type', 'text', 'options', 'answer', 'chapter', 'pictures', 'words', 'numbers', 'home')}
        change = {'$set': {'locations': c['locations'], 'sections': c['sections'], 'visible_from': c['visible_from'], 'order': c['order'], 'gone': False,
                           'updated_at': t}, '$setOnInsert': {**content, 'created_at': t}}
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


async def counts():
    rows = {s: {'section': s, 'cards': 0, 'read': 0} for s in Y.SECTIONS}
    async for r in cards.aggregate([{'$match': {'gone': {'$ne': True}}}, {'$unwind': '$sections'},
                                    {'$group': {'_id': '$sections', 'n': {'$sum': 1}, 'read': {'$sum': {'$cond': [{'$eq': ['$read.state', 'done']}, 1, 0]}}}}]):
        if r['_id'] in rows:
            rows[r['_id']].update(cards=r['n'], read=r['read'])
    return [rows[s] for s in Y.SECTIONS]
