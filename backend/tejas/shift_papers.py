"""2027 Jan Attempt for the app (charan 9): the list door GET /api/shift-papers, each paper's own level sheet (owner), the time rule and the kind
'shift'. Reads the attempt papers, the student's own attempts and the class; writes only the level sheets (audited) and, at publication, a
paper's time. A published paper's questions, an attempt, a score or a rank is never touched."""
import hashlib
import io
import time
from collections import Counter

from fastapi import APIRouter, Depends, File, HTTPException, Path, Query, Response, UploadFile
from starlette.concurrency import run_in_threadpool

from . import matched_rubric as R
from . import matched_sources as MS
from .attempt_papers import ATTEMPTS, attempt_state
from .exam_site import SITE
from .auth import maybe_current, owner
from .canonical import database_now
from .choice import MINUTES, minutes_for
from .db import audit, db, now, sets

router = APIRouter(prefix='/api', tags=['Shift papers'])
sheets = db.tejas_shift_levels
FULL, CAP, OF, RULE, DONE = 75, 180, 75, 'shift-ratio-v1', 'shift-time-ratio-v1'
SOURCE = {'memory': 'memory', 'nta': 'official'}
APP = {'easy': 'easy', 'medium': 'medium', 'hard': 'hard', 'extremely_hard': 'extreme'}
MAX_BYTES, MAX_ROWS, TTL = 5 * 2**20, 300, 15
NUMBER = ('Question', 'Q', 'Q no', 'Q no.', 'Question no', 'Question no.', 'Question number', 'Number', 'No')
MANIFEST = [*[(h, 'q', 'int') for h in NUMBER], ('Subject', 'subject', 'subject'), ('Difficulty /100', 'a_level', 'score'), ('12 Level /100', 'b_level', 'score'),
            *[(MS.RATING_HEADERS[k], k, 'score') for k in R.INPUTS]]
PREFER = ('question tags', 'cards')
SAY = {'no_row': 'Is paper ki level sheet mein is sawaal ki row nahi.', 'subject': 'Sheet ki row ka subject is sawaal ke subject se alag hai.'}
SHORT = {'no_row': 'Sheet mein row nahi', 'subject': 'Subject alag'}
PAPER = {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'questions.id': 1, 'questions.number': 1, 'questions.subject': 1}
_cache, _kind = {}, {}
CONTRACTS = {'shift_papers.papers': ('public_shift_list_own_attempts_only_when_signed_in', 'normal', 'read'),
             'shift_papers.level_sheet': ('owner_only_shift_level_sheet', 'control', 'dry_run_then_all_rows_or_none_audited')}
MODELS = {}


def forget():
    _cache.clear()


def minutes_of(questions, per=None):
    """A whole paper (75) gets 180; a part paper the minutes a question passed in (choice.rates()) or the profile minutes a question, rounded up, 180 at most."""
    if len(questions) >= FULL:
        return CAP
    seen = Counter(q.get('subject') for q in questions if q.get('subject') in (per or MINUTES))
    per = per or MINUTES
    return min(CAP, minutes_for(seen, per)) if seen else None


async def apply_time_once():
    """Server start, the first time only: the papers already there take the rule (each marked; its old time kept)."""
    if await db.tejas_migrations.find_one({'_id': DONE, 'state': 'done'}, {'_id': 1}):
        return 0
    changed = 0
    async for s in sets.find({'catalog_section_id': {'$in': list(ATTEMPTS)}, 'minutes_rule': {'$ne': RULE}}, {'_id': 0, 'id': 1, 'rules.minutes': 1, 'questions.subject': 1}):
        m, old = minutes_of(s.get('questions') or []), (s.get('rules') or {}).get('minutes')
        if not m or old is None:
            continue
        done = await sets.update_one({'id': s['id'], 'minutes_rule': {'$ne': RULE}},
                                     {'$set': {'rules.minutes': m, 'minutes_rule': RULE, 'minutes_before_rule': old}, '$inc': {'revision': 1}})
        changed += done.modified_count
    await db.tejas_migrations.update_one({'_id': DONE}, {'$set': {'state': 'done', 'finished_at': time.time()}, '$inc': {'changed': changed}}, upsert=True)
    return changed


async def is_shift(set_id):
    if set_id not in _kind:
        if len(_kind) > 2000:
            _kind.clear()
        _kind[set_id] = bool(await sets.find_one({'id': set_id, 'catalog_section_id': {'$in': list(ATTEMPTS)}}, {'_id': 1}))
    return _kind[set_id]


def numbered(questions):
    """{number: question}: the printed number when every question has its own, else the place in the paper."""
    nums = [q.get('number') for q in questions]
    if all(isinstance(n, int) and not isinstance(n, bool) for n in nums) and len(set(nums)) == len(nums):
        return dict(zip(nums, questions))
    return dict(enumerate(questions, 1))


def by_qid(d):
    return {x['qid']: x for x in (d or {}).get('rows') or []}


def counts(questions, rows):
    """The four levels the app shows: a question without a row, or with a shut lock, is Medium."""
    c = Counter((rows.get(q['id']) or {}).get('level') or 'medium' for q in questions)
    return {APP[k]: c.get(k, 0) for k in R.LEVEL_KEYS}


# ---------- the owner's level sheet ----------

def read(raw):
    """(sheet name, [(sheet row, cells)]): the AITS card workbook's columns, a row known by its question number."""
    from openpyxl import load_workbook
    MS.check_file(raw)
    try:
        wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    except Exception:  # noqa: BLE001  a damaged workbook is the owner's to fix, never a crash
        raise MS.SourceError('not_xlsx', 'Workbook khul nahi saki. Excel mein khol kar dobara save karke bhejiye.') from None
    try:
        names = {MS.label(n): n for n in wb.sheetnames}
        name = next((names[s] for s in PREFER if s in names), wb.sheetnames[0])
        head = next(wb[name].iter_rows(max_row=1, values_only=True), None) or ()
        nums = [str(h) for h in head if MS.label(h) in {MS.label(x) for x in NUMBER}]
        if len(nums) > 1:
            raise MS.SourceError('sheet', f'"{name}" mein sawaal ke number ke {len(nums)} column hain ({", ".join(nums[:4])}). Ek hi rakhiye.')
        rows, rep = MS.read_sheet(wb[name], MANIFEST, ())
    finally:
        wb.close()
    if rep['collisions']:
        raise MS.SourceError('sheet', f'"{name}" mein ek column do baar hai: ' + ', '.join(rep['collisions'][:4]) + '.')
    return name, rows


def rows_of(rows, questions):
    """{question id: {qid, n, score, level, why}} for every filled row, or what is wrong (then nothing is applied)."""
    if not any('q' in cells for _, cells in rows):
        raise ValueError('Pehli row mein "Question" (sawaal ka number) ka column chahiye.')
    if len(rows) > MAX_ROWS:
        raise ValueError(f'Sheet mein {MAX_ROWS} se zyada rows hain.')
    by, out, bad = numbered(questions), {}, []
    for n, cells in rows:
        v = {f: c[0] for f, c in cells.items()}
        problems = {c[2] for c in cells.values() if c[2]}
        q, six = by.get(v.get('q')), [v.get(k) for k in R.INPUTS]
        if v.get('q') is None:
            bad.append(f'row {n}: sawaal ka number khaali ya galat')
        elif not q:
            bad.append(f'row {n}: Q{v["q"]} is paper mein nahi')
        elif q['id'] in out:
            bad.append(f'row {n}: Q{v["q"]} sheet mein do baar hai')
        elif 'invalid' in problems:
            bad.append(f'row {n}: score 0–100 ka poora number nahi')
        elif 'subject' in problems:
            bad.append(f'row {n}: subject Physics / Chemistry / Mathematics nahi')
        elif any(x is not None for x in six) and None in six:
            bad.append(f'row {n}: difficulty ke chhe score mein se koi khaali hai')
        else:
            score = R.difficulty(v)[0] if None not in six else v['a_level'] if v.get('a_level') is not None else v.get('b_level')
            if score is None:
                bad.append(f'row {n}: koi score nahi (chhe score, ya "Difficulty /100")')
                continue
            lock = bool(v.get('subject')) and v['subject'] != q.get('subject')
            out[q['id']] = {'qid': q['id'], 'n': v['q'], 'score': score, 'level': None if lock else R.level(score), 'why': 'subject' if lock else ''}
    if bad:
        raise ValueError('Sheet nahi lagi, kuch nahi badla. ' + '; '.join(bad[:8]) + (f' (aur {len(bad) - 8})' if len(bad) > 8 else '') + '.')
    if not out:
        raise ValueError('Sheet mein koi bhari row nahi hai.')
    return out


async def bump():
    """A sheet changed: saved analyses of these papers are made again on their next read, and the list door says so."""
    from . import levels as LV
    await LV.settings.update_one({'_id': LV.EXAM}, {'$inc': {'shift_gen': 1}, '$setOnInsert': {'revision': 0}}, upsert=True)
    LV.forget()
    forget()


@router.post('/admin/shift-papers/{set_id}/level-sheet')
async def level_sheet(set_id: str = Path(pattern=r'^[A-Za-z0-9_-]{3,100}$'), dry: bool = Query(False), file: UploadFile = File(...), u=Depends(owner)):
    """One paper's own level sheet. All rows or none; it replaces the paper's earlier sheet. dry=true reads and checks it and says what
    would change, writing nothing (the owner then presses "Lagao")."""
    s = await sets.find_one({'id': set_id, 'catalog_section_id': {'$in': list(ATTEMPTS)}, 'archived': {'$ne': True}}, PAPER)
    if not s:
        raise HTTPException(404, 'Yeh paper 2027 Jan Attempt mein nahi mila. Reload kijiye.')
    if not s.get('questions'):
        raise HTTPException(422, 'Is paper mein abhi koi sawaal nahi.')
    raw = await file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES or not (file.filename or '').lower().endswith('.xlsx'):
        raise HTTPException(422, '5 MB tak ki .xlsx sheet chuniye.')
    try:
        name, rows = await run_in_threadpool(read, raw)
        found = rows_of(rows, s['questions'])
    except MS.SourceError as exc:
        raise HTTPException(422, exc.say) from None
    except ValueError as exc:
        raise HTTPException(422, str(exc)[:900]) from None
    have = by_qid(await sheets.find_one({'_id': set_id, 'off': {'$ne': True}}, {'rows': 1}))
    changed = sum(have.get(k) != v for k, v in found.items()) + sum(1 for k in have if k not in found)
    left, locked = len(s['questions']) - len(found), sum(1 for r in found.values() if r['why'])
    said = {'rows': len(found), 'questions': len(s['questions']), 'levels': counts(s['questions'], found), 'without_row': left, 'locked': locked, 'changed': changed, 'sheet': name}
    tail = (f' {left} sawaal ki row nahi: woh "Medium" gine jayenge.' if left else '') + (f' {locked} row ka subject paper se alag: woh "Medium".' if locked else '')
    if dry:
        return {'dry_run': True, **said, 'message': f'Dry run theek: {len(found)} rows sahi hain, {changed} badlengi.{tail} Abhi kuch nahi badla; lagane ke liye "Lagao" dabaiye.'}
    t, fname, who = now(), (file.filename or '')[:120], (u.get('name') or u.get('email') or 'Owner')[:80]
    await sheets.update_one({'_id': set_id}, {'$set': {'rows': list(found.values()), 'filename': fname, 'sha': hashlib.sha256(raw).hexdigest(), 'at': t,
                                                       'by': u['id'], 'by_name': who, 'off': False}, '$setOnInsert': {'created_at': t}}, upsert=True)
    await bump()
    title = s.get('display_title') or s.get('title') or set_id
    await audit(u['id'], '2027 Jan Attempt: level sheet', set_id, f'{len(found)} rows ({fname}) on {title}. Only levels; no question, attempt or score is changed.'[:300])
    return {**said, 'message': f'{len(found)} rows lag gayi ({title}).{tail}', 'level_sheet': (await lines([set_id])).get(set_id)}


async def lines(ids):
    """{set id: its level sheet in one line} for the owner's rows in Master."""
    got = {d['_id']: d async for d in sheets.find({'_id': {'$in': list(ids)}, 'off': {'$ne': True}}, {'rows': 1, 'filename': 1, 'at': 1, 'by_name': 1})}
    if not got:
        return {}
    qs = {s['id']: s.get('questions') or [] async for s in sets.find({'id': {'$in': list(got)}}, {'_id': 0, 'id': 1, 'questions.id': 1})}
    return {i: {'filename': d.get('filename') or '', 'rows': len(d.get('rows') or []), 'questions': len(qs.get(i, [])), 'at': d.get('at'), 'by': d.get('by_name') or '',
                'levels': counts(qs.get(i, []), by_qid(d))} for i, d in got.items()}


# ---------- Level aur Tags ----------

async def shown_ids():
    from .structure import visibility
    return [i for i, s in (await visibility())['attempt_shown'].items() if s in ATTEMPTS]


async def level_row(cfg):
    """The row of Level aur Tags: the Live papers, how many have a sheet, and their questions' levels."""
    shown = await shown_ids()
    papers = await sets.find({'id': {'$in': shown}}, PAPER).to_list(len(shown)) if shown else []
    got = {d['_id']: by_qid(d) async for d in sheets.find({'_id': {'$in': [p['id'] for p in papers]}, 'off': {'$ne': True}}, {'rows': 1})} if papers else {}
    card, medium, reasons = 0, 0, Counter()
    for p in papers:
        for q in (p.get('questions') or []) if p['id'] in got else []:
            x = got[p['id']].get(q['id'])
            if x and x.get('level'):
                card += 1
            else:
                medium += 1
                reasons['subject' if x else 'no_row'] += 1
    return {'key': 'shift', 'name': '2027 Jan Attempt', 'source': 'Har paper ki apni level sheet se; sheet nahi to students ke result se', 'switch': True,
            'on': bool(cfg.get('shift')), 'at': cfg.get('shift_at'), 'by': cfg.get('shift_by_name') or '', 'questions': card + medium, 'card': card, 'medium': medium,
            'papers': len(papers), 'no_sheet': len(papers) - len(got), 'reasons': [{'code': c, 'say': SHORT[c], 'n': n} for c, n in reasons.most_common()]}


async def unrowed():
    """The owner's list: questions of a Live paper with a sheet that show "Medium" (no row, or the row's subject is not the paper's)."""
    shown = await shown_ids()
    got = {d['_id']: by_qid(d) async for d in sheets.find({'_id': {'$in': shown}, 'off': {'$ne': True}}, {'rows': 1})} if shown else {}
    out = []
    async for s in sets.find({'id': {'$in': list(got)}}, PAPER).sort([('pyq_date', 1), ('pyq_shift', 1), ('id', 1)]):
        title = s.get('display_title') or s.get('title') or ''
        for n, q in numbered(s.get('questions') or []).items():
            x = got[s['id']].get(q['id'])
            if not x or not x.get('level'):
                code = 'subject' if x else 'no_row'
                out.append({'address': '', 'where': f'{title} · Q{n}'[:160], 'subject': q.get('subject') or '', 'code': code, 'say': SAY[code]})
    return out


async def levels_of(set_id):
    """{question id: level or None} from the paper's own sheet; None when the paper has no sheet (its level is then the students' results)."""
    d = await sheets.find_one({'_id': set_id, 'off': {'$ne': True}}, {'rows': 1})
    return {x['qid']: x.get('level') for x in d['rows']} if d else None


# ---------- the app's list door ----------

async def listing():
    """One row a shift: only the paper students should take now (NTA over memory-based). Kept a few seconds."""
    hit = _cache.get('list')
    if hit and hit[0] > time.monotonic():
        return hit[1]
    from . import levels as LV
    from .structure import sections
    shown = await shown_ids()
    on = (await LV.state()).get('shift')
    cfg = await LV.settings.find_one({'_id': LV.EXAM}, {'shift_at': 1}) or {}
    fields = {**PAPER, 'pyq_date': 1, 'pyq_shift': 1, 'attempt_origin': 1, 'rules': 1, 'published_at': 1, 'created_at': 1, 'questions.scoring': 1, 'questions.disposition': 1}
    rows = await sets.find({'id': {'$in': shown}}, fields).to_list(len(shown)) if shown else []
    got = {d['_id']: d async for d in sheets.find({'_id': {'$in': [r['id'] for r in rows]}, 'off': {'$ne': True}}, {'rows': 1, 'at': 1})} if rows and on else {}
    papers = []
    for r in sorted(rows, key=lambda r: (r.get('pyq_date') or '', r.get('pyq_shift') or 0, r['id'])):
        qs, rules, sheet = r.get('questions') or [], r.get('rules') or {}, got.get(r['id'])
        # Phase 37: a site without shifts (NEET, one paper a year) names the row by its paper date, never "shift"
        p = {**({'shift': f"{r.get('pyq_date')}-s{r.get('pyq_shift')}"} if SITE['shifts'] else {'paper': r.get('pyq_date') or ''}), 'set_id': r['id'], 'source': SOURCE.get(r.get('attempt_origin'), 'memory'), 'count': len(qs), 'of': OF,
             'minutes': rules.get('minutes'), 'maximum': sum((q.get('scoring') or rules).get('correct', 0) for q in qs if q.get('disposition', 'standard') != 'dropped'),
             'title': r.get('display_title') or r.get('title') or '',
             'updated_at': int(max(r.get('published_at') or r.get('created_at') or 0, (sheet or {}).get('at') or 0, cfg.get('shift_at') or 0))}
        if sheet and qs:
            p['levels'] = counts(qs, by_qid(sheet))
        papers.append(p)
    home = next((k for k, a in ATTEMPTS.items() if a['exam'] == SITE['home']), next(iter(ATTEMPTS)))
    sec = await sections.find_one({'_id': home}, {'hidden': 1}) or {}
    out = {'tile': 'off' if sec.get('hidden') else 'on', 'papers': papers}
    _cache['list'] = (time.monotonic() + TTL, out)
    return out


async def firsts(u, ids):
    """{set id: the first finished attempt, the ranked one: score, maximum, rank, n}; rank and n are null until the class has counted it."""
    from . import class_stats as CS
    from . import test_accounts
    from .analysis import rank_at
    from .analysis_rules import VERSION
    out, others = {}, None
    async for r in db.tejas_attempts.aggregate([
            {'$match': {'user_id': u['id'], 'set_id': {'$in': ids}, 'status': 'completed', 'mode': {'$nin': ['preview', 'retry']}}},
            {'$sort': {'submitted_at': 1, 'id': 1}},
            {'$group': {'_id': '$set_id', 'a': {'$first': {'summary': '$summary', 'cid': '$class_indexed'}}}}]):
        a, rank, n = r['a'], None, None
        cid = a.get('cid')
        head = await CS.stats.find_one({'_id': cid}, {'n': 1, 'scores': 1, 'computed_at': 1, 'rules_version': 1, 'left_out': 1}) if cid else None
        mine = await CS.entries.find_one({'_id': cid + ':' + u['id']}, {'score': 1, 'updated_at': 1}) if head else None
        if head and mine and head.get('computed_at') and head.get('rules_version') == VERSION and head.get('scores') and mine['updated_at'] <= head['computed_at']:
            others = await test_accounts.others(u['id']) if others is None else others
            hidden = await CS.still_in(head, cid, others)
            rank = rank_at(head, mine['score']).get('rank', 1) - sum(1 for x in hidden if x > mine['score'])
            n = head['n'] - len(hidden)
        summary = a.get('summary') or {}
        out[r['_id']] = {'score': summary.get('score'), 'maximum': summary.get('maximum'), 'rank': rank, 'n': n}
    return out


@router.get('/shift-papers')
async def papers(response: Response, u=Depends(maybe_current)):
    """The app's 2027 Jan Attempt list. Without sign-in: the papers; signed in, also the student's own state on each."""
    base = await listing()
    if not u:
        return base
    response.headers['Cache-Control'] = 'private, no-store'
    ids = [p['set_id'] for p in base['papers']]
    if not ids:
        return base
    stamp = await database_now()
    latest, results = await attempt_state(u['id'], ids, stamp)
    first = await firsts(u, ids)
    rows = []
    for p in base['papers']:
        own = latest.get(p['set_id']) or {}
        a = own.get('attempt')
        rows.append({**p, 'attempt': {**a, 'resumable': a['status'] == 'active', 'result_available': a['status'] == 'completed'} if a else None,
                     'latest_result_id': results.get(p['set_id']), 'attempt_count': own.get('count', 0), 'first': first.get(p['set_id'])})
    return {**base, 'papers': rows}
