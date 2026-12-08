"""Matched engine, Phase 2 · the owner's own edit of one database card: chapter path, the 10 tags, any score, the level. Kept in the card's
'owner_fields', which beat the owner's sheets and every AI reading (card_fields); a part the owner empties goes back to them. The paper's
fixed facts (subject, format, printed key) are never editable here. Each save is audited and the card keeps its last 20 saves."""
from . import exam_pack as EP
from . import matched_ai as A
from . import matched_grade as G
from . import yaad_fill as YF
from .db import db, now

cards = db.tejas_yaad_cards
PARTS = ('path', 'tags', 'scores', 'level')
KEEP = 20


def _t(v, n):
    return ' '.join(str(v or '').split())[:n]


async def chapters(subject):
    """{chapter family: [topics]} of the subject from Matched's chapter list (empty where the list is not there)."""
    lines, fams = await A._topics(subject)
    out = {f: [] for f in fams}
    for line in lines:
        fam, topic = (line.split(' | ') + ['', ''])[:2]
        if fam in out and topic and topic not in out[fam]:
            out[fam].append(topic)
    return out


def clean(pack, body, chapter_list):
    """The owner's parts, checked. body: {path?, tags?, scores?, level?, clear?}. Returns {part: value or None (None = give it back)};
    raises ValueError with the sentence the owner reads."""
    out = {p: None for p in body.get('clear') or [] if p in PARTS}
    if body.get('path') is not None:
        p = body['path']
        path = {'chapter': _t(p.get('chapter'), 200), 'topic': _t(p.get('topic'), 200), 'subtopic': _t(p.get('subtopic'), 300)}
        if not path['chapter']:
            raise ValueError('Chapter khaali nahi ho sakta (poora raasta hatana ho to "Mera hatao" dabaiye).')
        known = {G.norm(c): c for c in chapter_list}
        if known and G.norm(path['chapter']) not in known:
            raise ValueError(f"\"{path['chapter']}\" Matched ki chapter list mein nahi hai. List se chuniye.")
        path['chapter'] = known.get(G.norm(path['chapter']), path['chapter'])
        out['path'] = path
    if body.get('tags') is not None:
        try:
            out['tags'] = pack.tags(body['tags'])
        except ValueError:
            need = ', '.join(f for f in pack.tag_required)
            raise ValueError(f'Tags mein {need} bharna zaroori hai; chhune wale khaane sirf apni list ke shabd lete hain.') from None
    if body.get('scores') is not None:
        sc = {}
        for f, v in body['scores'].items():
            if f not in pack.score_fields:
                raise ValueError(f'"{f}" card ka score khaana nahi hai.')
            if v is not None and pack.score(v) is None:
                raise ValueError(f'{f.replace("_", " ")}: {pack.lo} se {pack.hi} ke beech poora ank.')
            sc[f] = pack.score(v)
        out['scores'] = sc
    if body.get('level') is not None:
        lv = body['level']
        if lv and lv not in pack.level_keys:
            raise ValueError('Level apni list se chuniye.')
        out['level'] = lv or None
    return out


def merged(old, parts):
    """The card's owner layer after this save, and the parts that really changed."""
    new, changed = dict(old or {}), []
    for p, v in parts.items():
        if p == 'scores' and v is not None:
            sc = {**(new.get('scores') or {}), **v}
            v = {k: x for k, x in sc.items() if x is not None} or None
        if (new.get(p) or None) != v:
            changed.append(p)
            if v is None:
                new.pop(p, None)
            else:
                new[p] = v
    return new, changed


async def options(yid, pack_id=YF.PACK):
    c = await cards.find_one({'_id': yid, 'gone': {'$ne': True}}, {'subject': 1, 'owner_fields': 1, 'owner_history': 1})
    if not c:
        return None
    pack = EP.load(pack_id)
    return {'id': yid, 'mine': c.get('owner_fields') or {}, 'history': (c.get('owner_history') or [])[::-1][:5], 'chapters': await chapters(c.get('subject')),
            'choices': {f: list(v) for f, v in pack.tag_choices.items()}, 'required': list(pack.tag_required), 'scale': [pack.lo, pack.hi]}


async def save(yid, body, actor, pack_id=YF.PACK):
    """(the owner's card view after the save, the parts that changed); None when the card is not there."""
    c = await cards.find_one({'_id': yid, 'gone': {'$ne': True}}, {'subject': 1, 'owner_fields': 1})
    if not c:
        return None, []
    pack = EP.load(pack_id)
    parts = clean(pack, body, list(await chapters(c.get('subject'))) if body.get('path') is not None else [])
    new, changed = merged(c.get('owner_fields'), parts)
    if changed:
        t = now()
        res = await cards.update_one({'_id': yid, 'owner_fields': c.get('owner_fields')} if c.get('owner_fields') is not None else
                                     {'_id': yid, 'owner_fields': {'$exists': False}},
                                     {'$set': {'owner_fields': new, 'owner_at': t},
                                      '$push': {'owner_history': {'$each': [{'at': t, 'by': actor, 'parts': changed}], '$slice': -KEEP}}})
        if not res.modified_count:
            raise ValueError('Card abhi kisi aur ne badla. Dobara khol kar save kijiye.')
        await YF.fill(pack_id, ids=[yid])
    return await YF.one(yid, pack_id), changed
