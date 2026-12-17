"""Phase 102 H / I / J: the content checker. Is a NEET UG paper ready for students, is the Student Choice pool ready, and what would a bulk
publish put live? Read only, except the bulk publish, which hands only passing papers to Master's own Live step.
The rules come from where grading takes them: the NEET pattern of the site (180 = 45 × Physics / Chemistry / Botany / Zoology, max 720)
and structure.EXAM_RULES (+4 / −1), applied per question the way scoring.score does (q.scoring or the paper's rules).
Publishing is blocked (gate) only on NeetLive (`content_check` site flag) for NEET UG papers; JeeLive and chapter / High Chance / QA sets are untouched."""
import hashlib, json, math, re
from collections import Counter
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import Field
from .auth import owner
from .db import db, sets, files
from .exam_site import SITE
from .request_contracts import Payload as Input

router = APIRouter(prefix='/api/admin/content-check', tags=['Content checker (owner)'])
CONTRACTS = {'content_check.paper_report': ('owner_only_read_only_paper_check', 'normal', 'read'),
             'content_check.bulk_preview': ('owner_only_read_only_bulk_preview', 'normal', 'read'),
             'content_check.bulk_publish': ('owner_only_publish_passing_papers_only', 'control', 'idempotent_set_audited'),
             'content_check.chapter_pool': ('owner_only_read_only_chapter_pool', 'normal', 'read'),
             'content_check.papers': ('owner_only_read_only_paper_list', 'normal', 'read')}


class Items(Input):
    items: list[str] = Field(min_length=1, max_length=100)


MODELS = {'content_check.bulk_preview': Items, 'content_check.bulk_publish': Items}
EXAM, LETTERS = 'NEET UG', ('A', 'B', 'C', 'D')
SUBJECTS = ('Physics', 'Chemistry', 'Botany', 'Zoology')


def pattern():
    from .structure import EXAM_RULES
    _, correct, wrong = EXAM_RULES[EXAM]
    return {'paper': SITE.get('paper', 180), 'per_subject': SITE.get('per_subject', 45), 'max': SITE.get('score_max', 720), 'correct': correct, 'wrong': wrong}


def nums(qs):
    return sorted(int(q.get('original_number') or q.get('number') or 0) for q in qs)


def labels(q):
    return set((q.get('options') or {}).keys()) or set(q.get('option_labels') or [])


def has_picture(q):
    return any(q.get(k) for k in ('c_refs', 'q_refs')) or bool((q.get('source_regions') or {}).get('question'))


def norm(text):
    return re.sub(r'\W+', ' ', str(text or '')).strip().lower()


def row(key, title, bad, fail, ok_line, failed=None):
    failed = bool(bad) if failed is None else failed
    return {'key': key, 'title': title, 'ok': not failed, 'numbers': list(bad or []), 'line': fail if failed else ok_line}


def paper_checks(questions, rules):
    """Every check of REQ-630 except pictures, with plain Hinglish reasons and exact question numbers."""
    P, qs, rules = pattern(), list(questions or []), rules or {}
    count = Counter(q.get('subject') for q in qs)
    wrong_subj = {s: count.get(s, 0) for s in SUBJECTS if count.get(s, 0) != P['per_subject']}
    other = nums([q for q in qs if q.get('subject') not in SUBJECTS])
    out = [row('count', f"{P['paper']} sawaal", [], f"Paper mein {len(qs)} sawaal hain; NEET UG mein {P['paper']} chahiye.", f"{P['paper']} sawaal hain.", len(qs) != P['paper']),
           row('subjects', f"{P['per_subject']} har subject mein", other,
               'Subject ginti galat: ' + ', '.join(f'{s} {n}' for s, n in wrong_subj.items()) + (f' · bina sahi subject ke sawaal: Q {", ".join(map(str, other))}' if other else '')
               + f" (har subject mein {P['per_subject']} chahiye).", 'Physics, Chemistry, Botany, Zoology: 45-45.', bool(other or wrong_subj))]
    bad = nums([q for q in qs if labels(q) != set(LETTERS) or (q.get('render_mode') != 'source' and not has_picture(q) and any(not str(v).strip() for v in (q.get('options') or {}).values()))])
    out.append(row('options', 'Har sawaal mein 4 option (A–D)', bad, f'In sawaalon mein option A–D poore nahi hain: Q {", ".join(map(str, bad))}.', 'Har sawaal mein A, B, C, D hain.'))
    bad = nums([q for q in qs if q.get('disposition') != 'bonus_all' and str(q.get('answer') or '').strip().upper() not in LETTERS])
    out.append(row('key', 'Answer key poori', bad, f'In sawaalon ki answer key nahi hai ya galat hai (A–D mein se ek chahiye): Q {", ".join(map(str, bad))}.', 'Har sawaal ki ek sahi answer key hai.'))
    bad = nums([q for q in qs if not str(q.get('text') or '').strip() and not has_picture(q)])
    out.append(row('text', 'Koi sawaal khaali nahi', bad, f'In sawaalon mein na text hai na picture: Q {", ".join(map(str, bad))}.', 'Har sawaal mein text ya picture hai.'))
    seen, dup = {}, []
    for q in qs:
        k = norm(q.get('text')) + '|' + '|'.join(norm(v) for _, v in sorted((q.get('options') or {}).items()))
        if len(k) > 12:
            if k in seen:
                dup += [seen[k], int(q.get('original_number') or q.get('number') or 0)]
            seen.setdefault(k, int(q.get('original_number') or q.get('number') or 0))
    dup = sorted(set(dup))
    out.append(row('duplicates', 'Koi sawaal do baar nahi', dup, f'Yeh sawaal paper mein do baar hain: Q {", ".join(map(str, dup))}.', 'Koi sawaal dohraya nahi gaya.'))
    bad, total = [], 0
    for q in qs:
        sc = q.get('scoring') or rules
        if sc.get('correct') != P['correct'] or sc.get('wrong') != P['wrong'] or sc.get('skipped', 0) != 0:
            bad.append(int(q.get('original_number') or q.get('number') or 0))
        if q.get('disposition') != 'dropped':
            total += sc.get('correct') or 0
    bad = sorted(bad)
    out.append(row('marking', f"+{P['correct']} / {P['wrong']}, total {P['max']}", bad,
                   (f"In sawaalon ki marking +{P['correct']} / {P['wrong']} nahi hai: Q {', '.join(map(str, bad))}. " if bad else '') + f"Poore paper ka total {total} hai; {P['max']} chahiye.",
                   f"+{P['correct']} / {P['wrong']}, total {P['max']}.", bool(bad) or total != P['max']))
    return out


async def picture_check(s):
    """Every picture a built set shows is proven in storage (picture_proof.prove, the same proof Live waits for)."""
    from .picture_proof import prove, KINDS
    import tejas_storage as store
    try:
        proof = await prove(s)
    except store.StorageError:
        return {'key': 'pictures', 'title': 'Har picture khulti hai', 'ok': False, 'numbers': [], 'line': 'Storage abhi jawab nahi de raha, pictures jaanch nahi paayi. Thodi der baad dobara chalao.'}
    bad_ids = set(((proof or {}).get('bad') or {}).keys()) if proof else set()
    bad = sorted({int(q.get('number') or 0) for q in s.get('questions', []) for k in KINDS for r in q.get(k) or [] if r.get('file_id') in bad_ids})
    failed = bool(proof) and not proof.get('ok')
    return row('pictures', 'Har picture khulti hai', bad, (f'In sawaalon ki picture storage mein nahi mili: Q {", ".join(map(str, bad))}.' if bad else 'Kuch pictures storage mein ek jagah nahi hain.'), 'Saari pictures storage mein hain.', failed or bool(bad))


async def mock_picture_check(m):
    """A read upload (not built yet): every question has its picture regions on pages that exist in the upload."""
    have = {p['number'] async for p in db.tejas_book_pages.find({'book_id': m['book_id']}, {'_id': 0, 'number': 1})}
    bad = nums([q for q in m.get('questions', []) if not all(r.get('page') in have for r in (q.get('source_regions') or {}).get('question', [])) or not has_picture(q) and not str(q.get('text') or '').strip()])
    return row('pictures', 'Har picture khulti hai', bad, f'In sawaalon ki picture upload ke page par nahi mili: Q {", ".join(map(str, bad))}.', 'Har sawaal ki picture upload mein hai.')


async def kind_of(section_id):
    return (await db.tejas_catalog_sections.find_one({'_id': section_id}, {'kind': 1}) or {}).get('kind') if section_id else None


async def applies(s):
    """A NEET UG paper on NeetLive: not a chapter test, not High Chance's own PDF, not QA-only."""
    return bool(SITE.get('content_check') and s.get('exam') == EXAM and not s.get('qa_only') and not s.get('chapter_book_id') and not s.get('high_chance_upload') and s.get('test_kind') != 'chapter'
                and await kind_of(s.get('catalog_section_id')) != 'chapters')


def digest(s):
    """Phase 102 Z1: what a student would see and be scored on (number, subject, text, options, key, disposition, marking): nothing volatile."""
    keep = ('number', 'subject', 'section', 'type', 'text', 'options', 'option_labels', 'answer', 'disposition', 'scoring', 'c_refs', 'q_refs')
    rules = {k: (s.get('rules') or {}).get(k) for k in ('correct', 'wrong', 'skipped')}
    body = [{k: q.get(k) for k in keep} for q in s.get('questions') or []]
    return hashlib.sha256(json.dumps([rules, body], sort_keys=True, default=str).encode()).hexdigest()


async def remember(s):
    """A passing NEET UG paper keeps the digest of what passed (additive field `content_check_digest`)."""
    await sets.update_one({'id': s['id']}, {'$set': {'content_check_digest': digest(s)}})


def held_line(v):
    return 'Paper Live nahi hua, pehle yeh theek karo: ' + ' '.join(c['line'] for c in v['checks'] if not c['ok'])


async def relive(s):
    """Off → Live (Z1): no digest (legacy) → as before; same digest → no re-check; changed → check again, refuse on failure (the paper stays
    Off and unchanged), remember the new digest on a pass. Pictures are proven by the Off → Live picture hold, as before."""
    if not s.get('content_check_digest') or not await applies(s):
        return None
    now = digest(s)
    if now == s['content_check_digest']:
        return None
    v = verdict(paper_checks(s.get('questions'), s.get('rules')))
    if not v['ok']:
        return held_line(v)
    await sets.update_one({'id': s['id']}, {'$set': {'content_check_digest': now}})
    return None


def verdict(checks):
    return {'ok': all(c['ok'] for c in checks), 'checks': checks, 'failing': [c['key'] for c in checks if not c['ok']]}


async def gate(s):
    """Raises 400 with the failing checks when a NeetLive NEET UG paper is not ready; nothing about the paper changes.
    Pictures: an uploaded book's paper was just proven by its own publish step (picture_proof via book_publish.proven), so only other papers are proven here."""
    if not await applies(s):
        return
    checks = paper_checks(s.get('questions'), s.get('rules'))
    if not s.get('book_import_id') and s.get('id') and any(r.get('file_id') for q in s.get('questions') or [] for k in ('q_refs', 's_refs', 'c_refs') for r in q.get(k) or []):
        checks.append(await picture_check(s))
    v = verdict(checks)
    if not v['ok']:
        raise HTTPException(400, held_line(v))
    s['content_check_digest'] = digest(s)   # publish_ready saves it with the new set; publish_validated stores it below
    if s.get('id') and await sets.find_one({'id': s['id']}, {'_id': 1}):
        await remember(s)


async def report_of(item):
    """item: a set id or a read upload's mock id. → {id, kind, title, ok, checks, failing, state}"""
    s = await sets.find_one({'id': item}, {'_id': 0})
    if s:
        checks = paper_checks(s.get('questions'), s.get('rules')) + [await picture_check(s)]
        return {'id': item, 'kind': 'set', 'title': s.get('display_title') or s.get('title'), 'state': s.get('status'), 'checked': await applies(s), **verdict(checks)}
    m = await db.tejas_book_mocks.find_one({'_id': item, 'archived': {'$ne': True}}, {'_id': 1, 'book_id': 1, 'label': 1, 'state': 1, 'set_id': 1, 'questions': 1, 'rules': 1})
    if not m:
        raise HTTPException(404, 'Yeh paper nahi mila. Reload karo.')
    checks = paper_checks(m.get('questions'), m.get('rules')) + [await mock_picture_check(m)]
    return {'id': item, 'kind': 'book_mock', 'title': m.get('label'), 'state': m.get('state'), 'checked': (m.get('rules') or {}).get('exam') == EXAM, **verdict(checks)}


@router.get('/sets/{item}')
async def paper_report(item: str, u=Depends(owner)):
    return await report_of(item[:80])


@router.get('/papers')
async def papers(u=Depends(owner)):
    """NEET UG papers the owner may check: read uploads not yet Live, and drafts / Off / Live sets of Mock tests, PYQ and series."""
    out = []
    async for m in db.tejas_book_mocks.find({'archived': {'$ne': True}, 'set_id': None, 'rules.exam': EXAM}, {'_id': 1, 'label': 1, 'state': 1}).limit(200):
        out.append({'id': m['_id'], 'kind': 'book_mock', 'title': m.get('label'), 'state': m.get('state')})
    async for s in sets.find({'exam': EXAM, 'status': {'$in': ['draft', 'published']}, 'qa_only': {'$ne': True}, 'chapter_book_id': None},
                             {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'status': 1, 'catalog_section_id': 1}).limit(300):
        if await kind_of(s.get('catalog_section_id')) != 'chapters':
            out.append({'id': s['id'], 'kind': 'set', 'title': s.get('display_title') or s.get('title'), 'state': s.get('status')})
    return {'items': out}


@router.post('/bulk-preview')
async def bulk_preview(body: Items, u=Depends(owner)):
    rows = []
    for i in dict.fromkeys(body.items):
        try:
            rows.append(await report_of(i[:80]))
        except HTTPException as exc:
            rows.append({'id': i, 'ok': False, 'title': '', 'checks': [], 'failing': ['missing'], 'line': exc.detail})
    return {'items': rows, 'publishable': [r['id'] for r in rows if r['ok']], 'blocked': [r['id'] for r in rows if not r['ok']]}


@router.post('/bulk-publish')
async def bulk_publish(body: Items, bg: BackgroundTasks, u=Depends(owner)):
    """Checks again, then hands only the passing papers to Master's own Live step (its clash, picture and day rules still apply)."""
    from .master import StatusInput, change_status
    pre = await bulk_preview(body, u)
    kinds = {r['id']: r.get('kind') for r in pre['items']}
    passing = [{'kind': kinds[i], 'id': i} for i in pre['publishable']]
    for i in pre['publishable']:
        s = kinds[i] == 'set' and await sets.find_one({'id': i}, {'_id': 0})
        if s and await applies(s):
            await remember(s)
    done = await change_status(StatusInput(items=passing, to='live'), bg, u) if passing else {'done': 0, 'skipped': [], 'message': '0 mocks set Live.'}
    blocked = [{'id': r['id'], 'title': r.get('title'), 'reason': ' '.join(c['line'] for c in r.get('checks', []) if not c['ok']) or r.get('line', '')} for r in pre['items'] if not r['ok']]
    return {**done, 'blocked': blocked}


@router.get('/chapters')
async def chapter_pool(u=Depends(owner)):
    """Student Choice pool (the live chapter-wise questions it draws from): ready questions per subject and syllabus chapter, and what is short
    for the limits in use (max per subject, else the paper split over the subjects)."""
    from . import choice as CH, syllabus as SY
    from .exam_profile import key as exam_key
    pool = await CH._load_pool()
    st = await CH.settings_of(exam_key())
    subjects = list(pool['by_subject'])
    need = {s: st.get('max_per_subject') or CH.split_of(st.get('max_questions') or CH.TOP, subjects)[s] for s in subjects}
    rows = {}
    for c in pool['chapters'].values():
        name = (SY.resolve(c['title'], c['subject']) or {}).get('name')
        key = (c['subject'], name or c['title'])
        rows[key] = rows.get(key, 0) + c['count']
    out = []
    for s in subjects:
        names = [c['name'] for c in SY.chapters() if c['subject'] == s]
        floor = math.ceil(need[s] / max(1, len(names))) if names else 1
        chapters = [{'name': n, 'ready': rows.get((s, n), 0), 'min': floor, 'short': rows.get((s, n), 0) < floor} for n in names]
        chapters += [{'name': n, 'ready': v, 'min': floor, 'short': v < floor, 'outside_syllabus': True} for (sub, n), v in rows.items() if sub == s and n not in names]
        total = sum(len(pool['bank'][s][t]) for t in pool['bank'][s])
        out.append({'subject': s, 'ready': total, 'need': need[s], 'short': total < need[s], 'chapters': chapters, 'short_chapters': sum(c['short'] for c in chapters)})
    return {'subjects': out, 'limits': {'max_questions': st.get('max_questions'), 'max_per_subject': st.get('max_per_subject')},
            'rule': 'Har subject mein kam se kam "need" taiyaar sawaal; har chapter mein kam se kam "min" (need ÷ syllabus ke chapter).'}
