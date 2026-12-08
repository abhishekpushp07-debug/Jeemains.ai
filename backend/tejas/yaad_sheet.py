"""Matched engine, Phase 2 · the card Excel. Out: every card, one section's, or one upload's as one fixed sheet; each row's address (card id,
places, subject, format, printed key, the question's start) comes filled in, beside what the card shows now for the chapter path, the 10
tags, the scores and the level. Back in: a cell is taken only where it differs from what the card shows now, so a value read out and sent
back unchanged never changes where it came from, and an empty cell takes nothing away. All rows or none, like the High Chance sheet; a
check first (dry) says what would change. What is taken sits in the card's 'sheet_fields': under the owner's own edit, above every AI
reading. No AI, no money. The upload list says, per upload, how many of its cards still miss a field and what reading them would cost."""
import io
import re

from openpyxl import Workbook, load_workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Font, PatternFill

from . import card_fields as CF
from . import exam_pack as EP
from . import matched_grade as G
from . import yaad_cards as Y
from . import yaad_edit as YE
from . import yaad_fill as YF
from .db import db, now

cards = db.tejas_yaad_cards
FIXED = ('Card ID', 'Kahan', 'Subject', 'Format', 'Answer', 'Sawaal', 'Haalat')
PATH = ('Chapter', 'Topic', 'Subtopic')
YID = re.compile(r'^Y[0-9a-f]{20}$')
HC = 'hc-subject:'
BIG = 300          # more cards changed than this: one full refill instead of a narrow one
MAX_ROWS = 20000
KEEP = 10
_GREY = PatternFill('solid', fgColor='E9E9E9')
_PROJ = {'subject': 1, 'type': 1, 'answer': 1, 'text': 1, 'locations.label': 1, 'locations.section': 1, 'card': 1, 'order': 1}


def heads(pack):
    tags = {f['id']: f"{f['id']} {f.get('name') or ''}".strip() for f in pack.data['tags']['fields']}
    return tags, list(FIXED) + list(PATH) + list(tags.values()) + list(pack.score_fields) + ['Level']


def where(unit='', section=''):
    f = {'gone': {'$ne': True}}
    if unit.startswith(HC):
        f['locations'] = {'$elemMatch': {'section': 'High Chance', 'title': unit[len(HC):]}}
    elif unit:
        f['locations.set_id'] = unit
    if section in Y.SECTIONS:
        f['sections'] = section
    return f


def _x(v, n=32000):
    return ILLEGAL_CHARACTERS_RE.sub('', ' '.join(str(v if v is not None else '').split()))[:n]


def shown(c):
    """What the card shows now: (path dict, tags dict, scores dict, level key)."""
    k = c.get('card') or {}
    return ((k.get('path') or {}).get('value') or {}), ((k.get('tags') or {}).get('value') or {}), ((k.get('scores') or {}).get('value') or {}), \
        (k.get('level') or {}).get('value')


def row_out(pack, tags, c):
    path, tg, sc, lv = shown(c)
    locs = c.get('locations') or []
    k = c.get('card') or {}
    state = 'poora' if k.get('state') == 'full' else ('baaki: ' + ', '.join(k.get('missing') or [])) if k else 'bana nahi'
    fixed = [c['_id'], _x('; '.join(x.get('label') or '' for x in locs[:5]) + (f' (+{len(locs) - 5})' if len(locs) > 5 else '')), c.get('subject') or '',
             'Numerical' if c.get('type') == 'integer' else 'MCQ', _x(', '.join(map(str, c.get('answer') or []))), _x(c.get('text'), 300), state]
    return fixed + [path.get(p.lower()) or '' for p in PATH] + [tg.get(f) or '' for f in tags] + [sc.get(f) for f in pack.score_fields] + \
        [pack.level_names.get(lv, '') if lv else '']


def book(pack, rows, chapters):
    """The workbook: 'Cards' (grey = address, never read back), 'Kaise bharein', 'Chapters'."""
    tags, head = heads(pack)
    wb = Workbook()
    ws = wb.active
    ws.title = 'Cards'
    ws.append(head)
    for i, h in enumerate(head, 1):
        cell = ws.cell(row=1, column=i)
        cell.font = Font(bold=True)
        if h in FIXED:
            cell.fill = _GREY
    for r in rows:
        ws.append(r)
    ws.freeze_panes = 'B2'
    for col, w in zip('ABCDEFG', (24, 40, 12, 10, 10, 60, 16)):
        ws.column_dimensions[col].width = w
    how = wb.create_sheet('Kaise bharein')
    for line in (['Grey khaane (Card ID se Haalat tak) sirf pata hain; inhe badalne se kuch nahi badalta.'],
                 ['Sirf woh khaana card mein jata hai jo card ki abhi ki value se alag ho. Khaali khaana kuch nahi hatata.'],
                 ['Aapka apna edit (card par "Badlo") sheet se upar rehta hai; sheet AI ki padhai se upar.'],
                 [f'Score: {pack.lo} se {pack.hi} ke beech poora ank. Difficulty aur Level score se apne aap bante hain; Level likha to woh chalega.'],
                 ['Level: ' + ' / '.join(pack.level_names[k] for k in pack.level_keys)],
                 [f"Tags mein zaroori: {', '.join(pack.tag_required)}. Har tag {pack.tag_chars} akshar tak."],
                 *[[f'{tags[f]}: ' + ' / '.join(v)] for f, v in pack.tag_choices.items()],
                 ['Chapter: "Chapters" sheet ki list se (subject ke hisaab se).']):
        how.append(line)
    how.column_dimensions['A'].width = 120
    ch = wb.create_sheet('Chapters')
    ch.append(['Subject', 'Chapter', 'Topics'])
    for subject, fams in chapters.items():
        for fam, topics in fams.items():
            ch.append([subject, fam, _x(' | '.join(topics))])
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


async def export(unit='', section='', pack_id=YF.PACK):
    """(xlsx bytes, rows) of the asked cards in the reading order."""
    pack = EP.load(pack_id)
    tags, _ = heads(pack)
    rows = [row_out(pack, tags, c) async for c in cards.find(where(unit, section), _PROJ).sort([('order', 1), ('_id', 1)]).limit(MAX_ROWS)]
    chapters = {s: await YE.chapters(s) for s in Y.SUBJECTS}
    from starlette.concurrency import run_in_threadpool
    return await run_in_threadpool(book, pack, rows, chapters), len(rows)


def read(raw, pack):
    """[(row number, {head: value})] of the 'Cards' sheet's rows that have a Card ID. Raises ValueError for a sheet that is not this one."""
    wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    ws = wb['Cards'] if 'Cards' in wb.sheetnames else wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    head = [str(h or '').strip() for h in next(it, ())]
    _, known = heads(pack)
    if 'Card ID' not in head:
        raise ValueError('Is sheet mein "Card ID" ka khaana nahi hai. Yahin se download ki hui sheet bhariye.')
    cols = {i: h for i, h in enumerate(head) if h in known and h not in FIXED[1:]}
    out = []
    for n, r in enumerate(it, 2):
        row = {h: r[i] for i, h in cols.items() if i < len(r)}
        if str(row.get('Card ID') or '').strip():
            out.append((n, row))
        if len(out) > MAX_ROWS:
            raise ValueError(f'Ek sheet mein {MAX_ROWS} card tak.')
    wb.close()
    return out


def _same(a, b):
    return G.norm(a) == G.norm(b)


def changes(pack, tags, row, c, chapter_list):
    """({part: value} that differs from what the card shows, [problems]) of one row."""
    path, tg, sc, lv = shown(c)
    out, bad = {}, []
    ch = _x(row.get('Chapter'), 200)
    if ch:
        new = {'chapter': ch, 'topic': _x(row.get('Topic'), 200), 'subtopic': _x(row.get('Subtopic'), 300)}
        if not all(_same(new[p], path.get(p)) for p in CF.PARTS):
            known = {G.norm(x): x for x in chapter_list}
            if known and G.norm(ch) not in known:
                bad.append(f'Chapter "{ch}" {c.get("subject")} ki list mein nahi')
            else:
                out['path'] = {**new, 'chapter': known.get(G.norm(ch), ch)}
    given = {f: _x(row.get(h), pack.tag_chars) for f, h in tags.items() if h in row and _x(row.get(h))}
    if given and any(not _same(v, tg.get(f)) for f, v in given.items()):
        full = {f: given.get(f) or tg.get(f) or '' for f in pack.tag_fields}
        wrong = [f for f in pack.tag_choices if f in given and given[f].upper().replace(' ', '_') not in pack.tag_choices[f]]
        if wrong:
            bad.append(', '.join(wrong) + ' apni list ke shabd se')
        else:
            try:
                out['tags'] = pack.tags(full)
            except ValueError:
                bad.append('tags mein ' + ', '.join(pack.tag_required) + ' zaroori')
    got = {}
    for f in pack.score_fields:
        v = row.get(f)
        if v is None or str(v).strip() == '':
            continue
        s = pack.score(v)
        if s is None:
            bad.append(f'{f}: {pack.lo} se {pack.hi} ke beech poora ank')
        elif s != sc.get(f):
            got[f] = s
    if got:
        out['scores'] = got
    if _x(row.get('Level')):
        k = CF.level_key(pack, row.get('Level'))
        if not k:
            bad.append('Level: ' + ' / '.join(pack.level_names[x] for x in pack.level_keys))
        elif k != lv:
            out['level'] = k
    return out, bad


async def take(raw, filename, actor, dry, pack_id=YF.PACK):
    """The owner's filled sheet: checked whole; with dry only says what would change; else writes all of it. Raises ValueError (nothing changed)."""
    pack = EP.load(pack_id)
    tags, _ = heads(pack)
    from starlette.concurrency import run_in_threadpool
    try:
        rows = await run_in_threadpool(read, raw, pack)
    except ValueError:
        raise
    except Exception:  # noqa: BLE001  a damaged workbook
        raise ValueError('Yeh .xlsx sheet khul nahi payi. Excel mein dobara save karke bhejiye.') from None
    if not rows:
        raise ValueError('Sheet mein koi card nahi hai.')
    ids = [str(r.get('Card ID')).strip() for _, r in rows]
    have = {c['_id']: c async for c in cards.find({'_id': {'$in': [i for i in ids if YID.match(i)]}, 'gone': {'$ne': True}},
                                                  {'subject': 1, 'card': 1, 'owner_fields': 1, 'sheet_fields': 1})}
    lists = {s: list(await YE.chapters(s)) for s in Y.SUBJECTS}
    bad, todo, seen = [], {}, set()
    for (n, r), yid in zip(rows, ids):
        if yid not in have:
            bad.append(f'row {n}: card "{yid[:30]}" nahi mila')
            continue
        if yid in seen:
            bad.append(f'row {n}: yeh card sheet mein do baar hai')
            continue
        seen.add(yid)
        got, why = changes(pack, tags, r, have[yid], lists.get(have[yid].get('subject'), []))
        bad += [f'row {n}: {w}' for w in why]
        old = have[yid].get('sheet_fields') or {}
        if 'scores' in got:   # a cell the sheet already gave (shown or not, e.g. under the owner's edit) is no change
            got['scores'] = {f: v for f, v in got['scores'].items() if (old.get('scores') or {}).get(f) != v} or None
        got = {p: v for p, v in got.items() if v is not None and (p == 'scores' or old.get(p) != v)}
        if got:
            todo[yid] = got
    if bad:
        raise ValueError('Sheet nahi lagi, kuch nahi badla. ' + '; '.join(bad[:8]) + (f' (aur {len(bad) - 8})' if len(bad) > 8 else '') + '.')
    parts = {p: sum(p in g for g in todo.values()) for p in YE.PARTS}
    under = sum(any(p in (have[y].get('owner_fields') or {}) for p in g) for y, g in todo.items())
    said = {'rows': len(rows), 'changed': len(todo), 'parts': parts, 'under_owner': under}
    if dry or not todo:
        return {**said, 'dry_run': bool(dry)}
    t = now()
    for yid, got in todo.items():
        old = have[yid].get('sheet_fields') or {}
        new = {**old, **got, **({'scores': {**(old.get('scores') or {}), **got['scores']}} if 'scores' in got else {})}
        await cards.update_one({'_id': yid}, {'$set': {'sheet_fields': new, 'sheet_at': t},
                                              '$push': {'sheet_history': {'$each': [{'at': t, 'by': actor, 'file': str(filename or '')[:120], 'parts': sorted(got)}],
                                                                          '$slice': -KEEP}}})
    await (YF.fill(pack_id) if len(todo) > BIG else YF.fill(pack_id, ids=list(todo)))
    return {**said, 'dry_run': False}


async def uploads(q='', pack_id=YF.PACK):
    """The newest uploads (a test, a Score 200 paper, a High Chance subject): cards, cards still missing a field, still to read and its price."""
    from . import yaad_padhai as YP
    from . import yaad_sync as YS
    unit = {'$cond': [{'$eq': ['$locations.section', 'High Chance']}, {'$concat': [HC, '$locations.title']}, '$locations.set_id']}
    pipe = [{'$match': {'gone': {'$ne': True}}}, {'$unwind': '$locations'},
            {'$group': {'_id': unit, 'section': {'$first': '$locations.section'}, 'title': {'$first': '$locations.title'},
                        'seen': {'$max': '$locations.visible_from'}, 'cards': {'$sum': 1},
                        'missing': {'$sum': {'$cond': [{'$eq': ['$card.state', 'needs_ai']}, 1, 0]}},
                        'to_read': {'$sum': {'$cond': [{'$and': [{'$eq': ['$card.state', 'needs_ai']}, {'$eq': [{'$ifNull': ['$ai_read', None]}, None]}]}, 1, 0]}}}}]
    if q.strip():
        pipe.append({'$match': {'title': {'$regex': re.escape(q.strip()[:60]), '$options': 'i'}}})
    pipe += [{'$sort': {'seen': -1, '_id': 1}}, {'$limit': 40}]
    rate, a_day = await YP.rates(), await YS.a_day()
    return {'items': [{'unit': r['_id'], 'section': r['section'], 'title': r['title'], 'seen': r['seen'], 'cards': r['cards'], 'missing': r['missing'],
                       'to_read': r['to_read'], 'estimate': YP.estimate(r['to_read'], rate, a_day) if r['to_read'] else None}
                      async for r in cards.aggregate(pipe)]}


async def unit_ids(unit):
    from . import yaad_padhai as YP
    return [c['_id'] async for c in cards.find({**where(unit), **YP.TODO}, {'_id': 1}).sort([('order', 1), ('_id', 1)])]
