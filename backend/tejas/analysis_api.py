"""Analysis 2.0 API: one request opens the whole analysis. The website and the app use the same calls.
Only the attempt's owner, only after release; other students appear as a name, a score, totals and times, never as answers."""
import json, math, re, zlib
from datetime import datetime, timezone, timedelta
from bson import Binary
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Response
from starlette.concurrency import run_in_threadpool
from .auth import current
from .attempts import owned
from .corrections import with_grade
from .db import db, attempts, now
from .live_window import answers_sealed
from .analysis import Group, rank_at, num, pct, FILTERS, ANALYSIS_VERSION
from .analysis_build import build_analysis
from .analysis_rules import RULES, VERSION, LEVELS, APP_LEVEL, UNFOLD
from .names import names_for
from .request_contracts import LearningsPayload
from . import class_stats, question_records, chapter_name
from . import levels as card_levels
from . import test_accounts, board_live
from . import live_counters as LC
from .live_day import refuse as live_refuse
from tejas_core import score_attempt

router = APIRouter(prefix='/api', tags=['Analysis'])
cache = db.tejas_analysis
timelines = db.tejas_attempt_timeline
learnings = db.tejas_learnings
KEEP_DAYS = 14
TARGET = r'^(topper|top10|average|user:[0-9a-f]{16})$'
VERSION_NAME = r'^[A-Za-z0-9_-]{1,100}$'
LABELS = {'topper': 'Topper', 'top10': 'Top 10% ka average', 'average': 'Class ka average'}
ROW = {'_id': 0, 'user_id': 1, 'handle': 1, 'score': 1, 'submitted_at': 1, 'entry.o': 1, 'entry.secs': 1}
ORDER = [('score', -1), ('submitted_at', 1)]
ROW_TOP = {k.split('.')[0] for k in ROW if k != '_id'}


async def released(id, u):
    a = await owned(id, u)
    if a.get('set_deleted'):
        raise HTTPException(410, 'Yeh test hata diya gaya hai. Sirf Score bacha hai.')
    if a['status'] != 'completed':
        raise HTTPException(409, 'Analysis test submit karne ke baad khulta hai.')
    if answers_sealed(a, a['_database_now']):
        raise HTTPException(403, 'Live exam abhi chal raha hai. Analysis sabka time khatam hone par khulega.')
    if not a.get('ledger'):
        raise HTTPException(409, 'Result abhi ban raha hai. Thodi der mein dobara kholo.', headers={'Retry-After': '2'})
    return a


async def class_state(a, u, bg, version, latest=None, keep=None):
    """(what the student is told about the class, class id or None). Phase 101: `latest` (already read by the caller) is not read again;
    `keep` (a dict) receives the student's own entry, read once with the board's row fields."""
    t, least = a['_database_now'], RULES['compare']['min_finishers']
    from .corrections import resolve
    latest = latest or await resolve(a, 'latest')
    if version != latest:   # Phase 46 T1: class stats and rank are on the latest key (the corrected one once a key is corrected)
        return {'state': 'latest_only' if latest != 'original' else 'original_only'}, None
    if a.get('mode') not in class_stats.MODES:
        return {'state': 'none'}, None
    if u.get('access_type') != 'unverified_phone':
        return {'state': 'staff'}, None
    if a.get('competition_end', 0) > t:
        return {'state': 'sealed', 'release_at': a['competition_end']}, None
    cid = a.get('class_indexed') or await class_stats.record(a, t)
    if not cid:
        return {'state': 'none'}, None
    head = await class_stats.ensure(cid, u['id'], a['set_id'], bg)
    if not head or not head.get('computed_at') or head.get('rules_version') != VERSION:
        return {'state': 'preparing', 'min_finishers': least}, cid
    mine = await class_stats.entries.find_one({'_id': cid + ':' + u['id']}, {'_id': 0, 'updated_at': 1, 'counted': 1, **({k: 1 for k in ROW if k != '_id'} if keep is not None else {})})
    if keep is not None:
        keep['entry'] = mine
    included = bool(mine) and mine['updated_at'] <= head['computed_at']
    live = await board_live.live_stats(cid, None) if board_live.on() else None
    if live is not None:   # Phase 96: the live counts already hold this student once his entry is counted
        included = bool(mine) and mine.get('counted') is not None
        n = live['n'] + (0 if included else 1)
    else:
        n = head['n'] + (0 if included else 1)
    if not included and head.get('n', 0) < class_stats.SMALL_CLASS:
        return {'state': 'preparing', 'min_finishers': least}, cid
    return {'state': 'ready', 'ranked': True, 'n': n, 'computed_at': head['computed_at'],
            'min_finishers': least, 'included': included}, cid


def class_subjects(groups, n, least):
    """Subject scores of the class average, the top 10% and the topper, next to the student's own on the Overview."""
    if n < 2:
        return None
    by = {k: {s['name']: s for s in (groups.get(k) or {}).get('subjects', [])} for k in ('average', 'top10', 'topper')}
    wide = n >= least
    return [{'name': name, 'topper': top['score'], 'average': by['average'][name]['score'] if wide and name in by['average'] else None,
             'top10': by['top10'][name]['score'] if wide and name in by['top10'] else None,
             'average_accuracy': by['average'][name]['accuracy'] if wide and name in by['average'] else None} for name, top in by['topper'].items()]


async def load(a, u, bg, version='latest'):
    """(analysis, class id, cache key): built once and kept until the key, the class statistics, the time record or the display name change."""
    from .corrections import resolve
    version = await resolve(a, version)   # Phase 46 T1: the latest key version is the default
    klass, cid = await class_state(a, u, bg, version)
    tl = await timelines.find_one({'_id': a['id']}, {'_id': 0, 'count': 1}) or {}
    name = u.get('display_name') or ''
    key = a['id'] + ':' + version
    # Chapter names from the join (All India papers, the owner's switch): '' while it is Off, and then nothing here differs from before.
    jod = await question_records.names_mark(a['series_id']) if a.get('series_id') else ''
    # The card's level (the owner's switches in Level aur Tags): '' while this paper's home is Off, and then nothing here differs from before.
    lvl = await card_levels.mark_for(a)
    from .solution_rules import seen as seen_of
    per, seen = seen_of(a)   # solution opened during the paper (fixed once it is submitted)
    floor = a.get('test_kind') == 'pyq' or a.get('exam') == 'BITSAT'   # owner, 30 Nov: no level yet = Medium on PYQ and BITSAT papers
    mark = [ANALYSIS_VERSION, VERSION, klass['state'], klass.get('computed_at', 0), tl.get('count', 0), name, klass.get('included', True)] + (['jod:' + jod] if jod else []) + (['lvl:' + lvl] if lvl else []) + (['floor:1'] if floor else []) + ([f"sol:{seen['count']}"] if seen['count'] else [])
    if board_live.on() and klass['state'] == 'ready' and cid:
        mark.append('bl:' + str(board_live.version(cid)))   # Phase 96: a change of the class's counts builds the analysis again
    hit = await cache.find_one({'_id': key, 'user_id': u['id'], 'mark': mark}, {'_id': 0, 'z': 1})
    if hit:
        return json.loads(zlib.decompress(hit['z'])), cid, key
    stats = await class_stats.stats.find_one({'_id': cid}, {'_id': 0, 'groups': 0}) if klass['state'] == 'ready' else None
    if stats is not None and board_live.on():
        stats = await board_live.live_stats(cid, stats)   # Phase 96: places from the live counts (the same as the board)
    graded = await with_grade(a, version)
    result = score_attempt(graded)
    if jod:
        names = await question_records.chapter_names([q['id'] for q in result['questions']])
        for q in result['questions']:
            if not q.get('topic') and names.get(q['id']):
                q['topic'] = names[q['id']]  # a label for this analysis only: the paper, the answers and the score are not written
    await chapter_name.label(a, result['questions'])   # one chapter, one name, without its number (a label only)
    if stats:
        above = await class_stats.entries.find_one({'cohort_id': cid, 'score': {'$gt': result['summary']['score']}, 'user_id': {'$nin': await test_accounts.others(u['id'])}},
                                                   {'_id': 0, 'handle': 1, 'score': 1, 'user_id': 1}, sort=[('score', 1), ('submitted_at', 1)])
        if above:
            above_name = (await names_for([above['user_id']])).get(above['user_id'])
            klass['above'] = {'handle': above['handle'], 'score': above['score'], 'name': above_name or class_stats.learner(above['handle'])}
    events = (await timelines.find_one({'_id': a['id']}, {'_id': 0, 'events': 1}) or {}).get('events')
    hints = await class_stats.hints_for(a['set_id'])
    cards = await card_levels.for_questions(a, result['questions']) if lvl else None   # a label for this analysis only: nothing is written into the paper or the attempt
    from .choice import rates
    await rates()   # warm the owner's minutes for the analysis par (sync build)
    analysis = await run_in_threadpool(build_analysis, graded, result, stats, RULES, events, hints, klass, {'name': name}, cards, floor)
    analysis['set_id'] = a['set_id']   # the paper's tags door (/api/question-tags/<set_id>)
    if seen['count']:   # plan Phase 3: "Solution dekha" in the analysis and its PDF; a paper without it stays exactly as before
        locked = set((a.get('live_solution') or {}).get('locked') or [])
        for q in analysis['questions']:
            if q['id'] in locked:
                q['solution_seen'], q['solution_seconds'] = True, per.get(q['id'], 0)
        analysis['solution_seen'] = seen
    if stats and klass.get('ranked'):
        groups = (await class_stats.stats.find_one({'_id': cid}, {'_id': 0, 'groups.average.subjects': 1, 'groups.top10.subjects': 1, 'groups.topper.subjects': 1}) or {}).get('groups') or {}
        analysis['overview']['class_subjects'] = class_subjects(groups, stats['n'], RULES['compare']['min_finishers'])
    packed = Binary(zlib.compress(json.dumps(analysis, separators=(',', ':')).encode(), 6))  # about a tenth of the plain size
    await cache.update_one({'_id': key}, {'$set': {'attempt_id': a['id'], 'user_id': u['id'], 'mark': mark, 'z': packed,
                                                 'expires_at': datetime.now(timezone.utc) + timedelta(days=KEEP_DAYS)},
                                        '$unset': {'pdf': '', 'png': ''}}, upsert=True)
    return analysis, cid, key


def versus(you, them, kind, label, extra=None):
    """You against another student or a group: totals only, where the gap is biggest, and what the gap is made of."""
    theirs = {s['name']: s for s in them['subjects']}
    subjects, split = [], []
    for s in you['subjects']:
        o = theirs.get(s['name'])
        if not o:
            continue
        subjects.append({'name': s['name'], 'you': s['score'], 'them': o['score'], 'gap': num(o['score'] - s['score'])})
        mine = s['score'] / s['attempted'] if s['attempted'] else 0
        rate = o['score'] / o['attempted'] if o['attempted'] else 0
        # gap = (their extra attempts at their marks per attempt) + (your attempts at the difference in marks per attempt)
        split.append({'name': s['name'], 'volume': num((o['attempted'] - s['attempted']) * rate), 'quality': num(s['attempted'] * (rate - mine))})
    subjects.sort(key=lambda g: -g['gap'])
    levels = [{'level': l, 'you': you['difficulty'][l]['accuracy'], 'them': them['difficulty'][l]['accuracy']} for l in LEVELS if you['difficulty'][l]['count']]
    return {'available': True, 'kind': kind, 'label': label, 'profile': them, 'gap': num(them['score'] - you['score']),
            'by_subject': subjects, 'by_difficulty': levels, 'split': split,
            'split_total': {k: num(sum(s[k] for s in split)) for k in ('volume', 'quality')}, **(extra or {})}


async def on_card_levels(analysis, cid, stats, target, entry, out):
    """A paper that shows card levels, or a PYQ/BITSAT paper with questions counted as Medium: the other side's right and wrong are counted
    again on the levels this analysis shows (the class's saved totals are by students' levels). Totals only, as everywhere in Compare."""
    bands = analysis['difficulty'].get('bands')
    if not bands and not analysis['difficulty'].get('medium'):
        return out
    frame, qs = stats['frame'], {q['id']: q for q in analysis['questions']}
    if target == 'average':
        q = (await class_stats.stats.find_one({'_id': cid}, {'_id': 0, 'q': 1}) or {}).get('q') or {}
        tally, n = [[(q.get(f['id']) or {}).get(k, 0) for k in ('correct', 'incorrect', 'skipped')] for f in frame], stats['n']
    else:
        top = 1 if target == 'topper' else max(1, math.ceil(stats['n'] / 10))
        codes = [entry['o']] if entry else [e['entry']['o'] async for e in class_stats.entries.find({'cohort_id': cid}, {'_id': 0, 'entry.o': 1}).sort(ORDER).limit(top)]
        codes = [o for o in codes if len(o) == len(frame)]
        tally, n = [[sum(o[i] == c for o in codes) for c in 'cws'] for i in range(len(frame))], len(codes)

    def table(key):
        g = {}
        for f, (c, w, s) in zip(frame, tally):
            x = qs.get(f['id'])
            if x:
                t = g.setdefault(x['difficulty'] if key == 'difficulty' else x['band'] or 'unrated', [0, 0, 0, 0])
                t[0], t[1], t[2], t[3] = t[0] + 1, t[1] + c, t[2] + w, t[3] + s
        return g
    acc = lambda t: pct(t[1], t[1] + t[2]) if t else None   # noqa: E731
    lv, bd, mine, d = table('difficulty'), table('band'), analysis['difficulty'], max(n, 1)
    out['by_difficulty'] = [{'level': l, 'you': mine['all'][l]['accuracy'], 'them': acc(lv.get(l))} for l in LEVELS if mine['all'][l]['count']]
    if bands:
        out['by_band'] = [{'band': b, 'you': bands['all'][b]['accuracy'], 'them': acc(bd.get(b))} for b in bands['order'] if bands['all'][b]['count']]
        out['by_level'] = [{'level': APP_LEVEL[d['band']], 'you': d['you'], 'them': d['them']} for d in out['by_band'] if d['band'] in APP_LEVEL]
    else:
        out['by_level'] = [{'level': APP_LEVEL[UNFOLD[d['level']]], 'you': d['you'], 'them': d['them']} for d in out['by_difficulty'] if d['level'] in UNFOLD]
    out['profile'] = {**out['profile'], 'difficulty': {l: {'count': t[0], 'correct': num(t[1] / d), 'incorrect': num(t[2] / d), 'skipped': num(t[3] / d),
                                                          'attempted': num((t[1] + t[2]) / d), 'accuracy': acc(t)} for l in LEVELS for t in [lv.get(l) or [0, 0, 0, 0]]}}
    return out


def times_of(frame, qt):
    return {f['id']: t for f, t in zip(frame, qt)} if qt else None


async def compare_with(analysis, cid, target):
    klass, kind = analysis['class'], target.split(':')[0]
    off = lambda reason: {'available': False, 'kind': kind, 'reason': reason}
    if klass['state'] == 'sealed':
        return off('Compare result release hone ke baad khulega.')
    if klass['state'] != 'ready' or not cid:
        return off('Compare ke liye class ka data abhi taiyaar nahi hai. Thodi der mein dobara dekho.')
    stats = await class_stats.stats.find_one({'_id': cid}, {'_id': 0, 'q': 0})
    you, least = analysis['you'], RULES['compare']['min_finishers']
    if len(stats['frame']) != len(analysis['questions']) + analysis['paper']['not_opened_bonus']:
        return off('Is result ke liye Compare uplabdh nahi hai.')
    if target in LABELS:
        if target == 'topper' and stats['n'] < 2:
            return off('Abhi sirf aapne yeh paper diya hai. Doosra student aate hi Topper se Compare khul jaayega.')
        if target != 'topper' and stats['n'] < least:
            return off(f"Class aur Top 10% ka average kam se kam {least} students ke baad dikhta hai. Abhi {stats['n']} students ne diya hai.")
        group = dict(stats['groups'][target])
        return await on_card_levels(analysis, cid, stats, target, None,
                                    versus(you, group, target, LABELS[target], {'score': group['score'], 'times': times_of(stats['frame'], group.pop('qt', None)), 'n': group['n']}))
    e = await class_stats.entries.find_one({'cohort_id': cid, 'handle': target[5:]}, {'entry': 1, 'score': 1, 'handle': 1, 'user_id': 1})
    if not e or len(e['entry']['o']) != len(stats['frame']):
        return off('Is student ka data abhi jud raha hai. Thodi der mein dobara dekho.' if stats.get('pending') else 'Yeh student is paper ke leaderboard mein nahi mila.')
    group = Group(stats['frame'], stats.get('duration') or 0).add(e['entry'])
    name = (await names_for([e['user_id']])).get(e['user_id']) or class_stats.learner(e['handle'])
    return await on_card_levels(analysis, cid, stats, 'user', e['entry'], versus(you, group.profile(you['maximum']), 'user', name, {
        'score': e['score'], 'handle': e['handle'], 'times': times_of(stats['frame'], group.times()), **rank_at(await board_live.live_stats(cid, stats), e['score'])}))


async def notes_for(a, u):
    """This attempt's 3 learnings and the ones written after the mock before it."""
    mine = await learnings.find_one({'_id': a['id'], 'user_id': u['id']}, {'_id': 0, 'items': 1}) or {}
    before = await learnings.find_one({'user_id': u['id'], 'submitted_at': {'$lt': a.get('submitted_at') or 0}, 'items.0': {'$exists': True}},
                                      {'items': 1, 'title': 1}, sort=[('submitted_at', -1)])
    return {'mine': mine.get('items', []), 'previous': {'attempt_id': before['_id'], 'title': before.get('title'), 'items': before['items']} if before else None}


@router.get('/attempts/{id}/analysis')
async def read_analysis(id: str, bg: BackgroundTasks, mode: str = Query('personal', pattern='^(personal|comparative)$'),
                        compare: str = Query('topper', pattern=TARGET), score_version: str = Query('latest', pattern=VERSION_NAME), u=Depends(current)):
    await live_refuse('analysis')   # Phase 98 G: "Analysis baad mein" (Off: nothing changes)
    a = await released(id, u)
    analysis, cid, _ = await load(a, u, bg, score_version)
    if mode == 'comparative':
        analysis['compare'] = await compare_with(analysis, cid, compare)
    return {**analysis, 'view': mode, 'learnings': await notes_for(a, u), 'server_now': a['_database_now']}


@router.get('/attempts/{id}/analysis/questions')
async def analysis_questions(id: str, bg: BackgroundTasks, filter: str = Query('all', pattern='^(all|' + '|'.join(FILTERS) + ')$'),
                             score_version: str = Query('latest', pattern=VERSION_NAME), u=Depends(current)):
    await live_refuse('analysis')
    analysis, _, _ = await load(await released(id, u), u, bg, score_version)
    rows = [q for q in analysis['questions'] if filter == 'all' or FILTERS[filter](q)]
    return {'filter': filter, 'total': len(rows), 'time_data': analysis['time_data'], 'items': rows}


@router.put('/attempts/{id}/learnings')
async def save_learnings(id: str, data: LearningsPayload, u=Depends(current)):
    """Is test se 3 seekh: private to the student, shown again on the next mock."""
    a = await attempts.find_one({'id': id, 'user_id': u['id'], 'status': 'completed'}, {'_id': 0, 'title': 1, 'exam': 1, 'submitted_at': 1})
    if not a:
        raise HTTPException(404, 'Attempt not found.')
    items = [x for x in (' '.join(item.split()) for item in data.items) if x]
    await learnings.update_one({'_id': id}, {'$set': {'user_id': u['id'], 'title': a.get('title'), 'exam': a.get('exam'),
                                                     'submitted_at': a.get('submitted_at') or 0, 'items': items, 'updated_at': now()}}, upsert=True)
    await cache.update_many({'attempt_id': id}, {'$unset': {'pdf': ''}})
    return {'items': items}


def board_row(e, names, stats, me, hidden=(), shown=()):
    o = e['entry']['o']
    right, wrong = o.count('c'), o.count('w')
    name = names.get(e['user_id'])
    rank = rank_at(stats, e['score']).get('rank')   # None when the class has no counted students yet
    # hidden: test accounts the class still counts (taken out); shown: the viewer, a test account the class leaves out (put back on his own board)
    rank = None if rank is None else rank - sum(1 for s in hidden if s > e['score']) + sum(1 for s in shown if s > e['score'])
    return {'rank': rank, 'name': name or class_stats.learner(e['handle']), 'named': bool(name), 'handle': e['handle'],
            'score': e['score'], 'attempted': right + wrong, 'accuracy': pct(right, right + wrong), 'time': e['entry'].get('secs'), 'is_you': e['user_id'] == me}


@router.get('/attempts/{id}/leaderboard')
async def leaderboard(id: str, bg: BackgroundTasks, q: str = Query('', max_length=20), u=Depends(current)):
    """This paper's leaderboard: top 50, the students around you, and a search by name or rank. Names and totals only."""
    await live_refuse('board')   # Phase 98 G: "Board baad mein"
    a = await released(id, u)
    if board_live.on():   # Phase 96: no analysis build on a board read; the class state is the same one the analysis is built on
        from .corrections import resolve
        b = {**a, 'class_indexed': a['class_prev']} if a.get('class_prev') and await board_live.regrading(a['set_id']) else a   # G: the old board until the new key's is complete
        v = await resolve(a, 'latest')
        kept = {}
        klass, cid = await class_state(b, u, bg, v, latest=v, keep=kept)
        title = a.get('title')
    else:
        analysis, cid, _ = await load(a, u, bg)
        klass, title = analysis['class'], analysis['title']
        kept = None
    if klass['state'] != 'ready' or not cid:
        return {'state': klass['state'], 'n': 0, 'rows': [], 'around': [], 'found': [], 'release_at': klass.get('release_at')}
    E = class_stats.entries
    live = await board_live.live_stats(cid, {}) if board_live.on() else None   # Phase 96: n / scores / left_out all come from the live counts
    stats = live if live else await class_stats.stats.find_one({'_id': cid}, {'_id': 0, 'scores': 1, 'n': 1, 'left_out': 1})
    # The owner's test accounts are left out of every other student's board (and out of the ranks shown on it); each one still sees itself.
    others = await test_accounts.others(u['id'])
    hide = {'user_id': {'$nin': others}} if others else {}
    hidden = await class_stats.still_in(stats, cid, others)
    top = await board_live.cached((cid, tuple(sorted(others)), 'top'), lambda: E.find({'cohort_id': cid, **hide}, ROW).sort(ORDER).limit(50).to_list(50))
    if kept and 'entry' in kept:   # Phase 101: the entry class_state read (the same document), with the board's row fields only
        mine = {k: v for k, v in kept['entry'].items() if k in ROW_TOP} if kept['entry'] else None
    else:
        mine = await E.find_one({'cohort_id': cid, 'user_id': u['id']}, ROW)
    around = []
    if mine:
        s, t = mine['score'], mine['submitted_at']
        up = {'cohort_id': cid, **hide, '$or': [{'score': {'$gt': s}}, {'score': s, 'submitted_at': {'$lt': t}}]}
        down = {'cohort_id': cid, **hide, '$or': [{'score': {'$lt': s}}, {'score': s, 'submitted_at': {'$gt': t}}]}
        if board_live.on():   # Phase 101: the 5 above and the 5 below in one aggregate (each side its own indexed match, sort, limit)
            got = await E.aggregate([{'$match': up}, {'$sort': {'score': 1, 'submitted_at': -1}}, {'$limit': 5}, {'$project': ROW}, {'$addFields': {'_side': 0}},
                                     {'$unionWith': {'coll': E.name, 'pipeline': [{'$match': down}, {'$sort': {'score': -1, 'submitted_at': 1}}, {'$limit': 5},
                                                                                  {'$project': ROW}, {'$addFields': {'_side': 1}}]}}]).to_list(10)
            above, below = [], []
            for x in got:
                (above if x.pop('_side') == 0 else below).append(x)
        else:
            above = await E.find(up, ROW).sort([('score', 1), ('submitted_at', -1)]).limit(5).to_list(5)
            below = await E.find(down, ROW).sort(ORDER).limit(5).to_list(5)
        around = above[::-1] + [mine] + below
    found, term = [], ' '.join(q.split()).lower()
    if term.isdigit() and len(term) <= 6 and int(term) >= 1:
        found = await E.find({'cohort_id': cid, **hide}, ROW).sort(ORDER).skip(int(term) - 1).limit(1).to_list(1)
    elif term:
        code = re.fullmatch(r'(?:learner\s*)?([0-9a-f]{2,16})', term)
        if code:
            found = await E.find({'cohort_id': cid, **hide, 'handle': {'$regex': '^' + code.group(1)}}, ROW).limit(20).to_list(20)
        named = [i for i in await db.tejas_phone_profiles.distinct('id', {'display_key': {'$regex': '^' + re.escape(term)}}) if i not in others]
        if named:
            found += await E.find({'cohort_id': cid, 'user_id': {'$in': named[:500]}}, ROW).sort(ORDER).limit(20).to_list(20)
    names = await names_for([e['user_id'] for e in top + around + found])
    shown = [mine['score']] if mine and u['id'] in await test_accounts.ids() and u['id'] in (stats.get('left_out') or ()) else []
    view = lambda items: [board_row(e, names, stats, u['id'], hidden, shown if e['user_id'] != u['id'] else ()) for e in items]
    return {'state': 'ready', 'n': stats['n'] - len(hidden) + len(shown), 'title': title, 'rows': view(top), 'around': view(around), 'found': view(found), 'query': term,
            'you': board_row(mine, names, stats, u['id'], hidden) if mine else None, 'min_finishers': klass['min_finishers']}


async def stored(key, field, make):
    """The file made once for this analysis; a changed analysis drops it."""
    from .brand_palette import SIG  # a palette change draws the picture again
    hit = await cache.find_one({'_id': key, field: {'$exists': True}, field + '_palette': SIG}, {'_id': 0, field: 1})
    if hit:
        return bytes(hit[field])
    data = await run_in_threadpool(make)
    await cache.update_one({'_id': key}, {'$set': {field: Binary(data), field + '_palette': SIG}})
    return data


_pdf_asks = {}
PDF_BUSY = 'PDF ban raha hai. Ek minute baad phir se try karo.'


def pdf_wait(uid, t):
    """Phase 95 H: at most SITE['pdf_limit'] report PDFs a minute per student, in each process (None: no limit, as before)."""
    from .exam_site import SITE
    limit = SITE.get('pdf_limit')
    if not limit:
        return 0
    q = [x for x in _pdf_asks.get(uid, ()) if x > t - 60]
    if len(q) >= limit:
        _pdf_asks[uid] = q
        return max(1, int(q[0] + 60 - t) + 1)
    _pdf_asks[uid] = q + [t]
    return 0


@router.get('/attempts/{id}/analysis/report.pdf')
async def report_pdf(id: str, bg: BackgroundTasks, score_version: str = Query('latest', pattern=VERSION_NAME), u=Depends(current)):
    from .analysis_pdf import render, file_name
    import time as _t
    await live_refuse('pdf')   # Phase 98 F: "PDF roko"
    wait = pdf_wait(u['id'], _t.time())
    if wait:
        raise HTTPException(429, PDF_BUSY, headers={'Retry-After': str(wait)})
    a = await released(id, u)
    analysis, _, key = await load(a, u, bg, score_version)
    notes = await notes_for(a, u)
    LC.GAUGE['pdf'] += 1
    try:
        pdf = await stored(key, 'pdf', lambda: render(analysis, notes))
    finally:
        LC.GAUGE['pdf'] -= 1
    return Response(pdf, media_type='application/pdf', headers={'Content-Disposition': f'attachment; filename="{file_name(analysis)}.pdf"', 'Cache-Control': 'private, no-store'})


@router.get('/attempts/{id}/analysis/share.png')
async def share_image(id: str, bg: BackgroundTasks, score_version: str = Query('latest', pattern=VERSION_NAME), u=Depends(current)):
    from .analysis_pdf import share_png, file_name
    await live_refuse('share')   # Phase 98 F: "Share picture roko"
    analysis, _, key = await load(await released(id, u), u, bg, score_version)
    png = await stored(key, 'png', lambda: share_png(analysis))
    return Response(png, media_type='image/png', headers={'Content-Disposition': f'inline; filename="{file_name(analysis)}.png"', 'Cache-Control': 'private, no-store'})


@router.get('/competitions/{id}/compare/{key}')
async def compare_learner(id: str, key: str, bg: BackgroundTasks, u=Depends(current)):
    """You against one student from this paper's leaderboard. Totals only: the other student's answers are never returned."""
    if not re.fullmatch('[0-9a-f]{16}', key):
        raise HTTPException(404, 'Yeh student is paper ke leaderboard mein nahi mila.')
    mine = await attempts.find_one({'set_id': id, 'user_id': u['id'], 'status': 'completed', 'mode': {'$in': list(class_stats.MODES)},
                                    'competition_end': {'$exists': True}}, {'_id': 0, 'id': 1})
    if not mine:
        raise HTTPException(404, 'Compare ke liye pehle yeh paper khud submit karna hoga.')
    analysis, cid, _ = await load(await released(mine['id'], u), u, bg)
    o = analysis['overview']
    return {'attempt_id': mine['id'], 'title': analysis['title'], 'exam': analysis['exam'], 'time_data': analysis['time_data'], 'copy': analysis['copy'],
            'class': analysis['class'], 'questions': analysis['questions'], 'you': {**analysis['you'], **{k: o.get(k) for k in ('rank', 'of', 'percentile')}},
            'compare': await compare_with(analysis, cid, 'user:' + key)}
