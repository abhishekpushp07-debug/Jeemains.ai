"""TEST-ONLY iteration 278 (Phase 2, charan 8): "Badle hue sawaal", the 150 changed Chemistry questions (50 AITS mocks x 3).
The real app in an isolated test DB (kept after the run, its name written to /root/p2/kept_test_dbs.txt; removed only on the owner's word);
storage in memory; no AI. Seeds the website's Drafts the way the uploads make them: the AITS paper (Mock 01-49; new version at Q26-28),
the old chapter-wise test (old version of all 150, and Q29 the same), "Organic Mix 1 / 2 / 3" (the 150 new ones, each printing its own
chapter under its address; Mock 50 has no paper yet), Matched's old cards, and the owner's 150-row sheet (Source A workbook).
A  "Jod banao": 150 offers, 3 per mock; a wrong-subject address is not offered; both copies "Medium"
B  only the owner; stale list refused; nothing written
C  "Inhe purana version maano": old copies to their own record, the paper and Organic Mix copies joined; pressed again the same
D  levels: old question its old card; new question Medium until the sheet ("Nayi sheet mein row nahi")
E  the sheet: dry run, wrong rows, wrong file, "Lagao"; the three locks still hold
F  tags: old words on old, new words on new
G  analysis, Choice list and copy, Misfire: each question by its own chapter
H  "Wapas lo": back to one record; kept on file; again
I  Class 11 / 12: a test of several chapters has none by default
J  the publish rule: a test of several chapters gives each question its own chapter; a one-chapter test is as before
K  nothing in a test, a frozen paper, an attempt or a score is written
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/changed150_iso278.py
"""
import asyncio
import hashlib
import io
import json
import sys
import time
import uuid
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RULES, client  # noqa: E402
from misfire_iso240 import H, T, QID, RESULTS, check, choice, drain, reseed, settings, sit, staff, student, synced  # noqa: E402
from levels_iso271 import analysis, flip, frozen, no_ai, API as LEVELS  # noqa: E402

from openpyxl import Workbook  # noqa: E402

from tejas import chapter_name as CN  # noqa: E402
from tejas import levels as LV  # noqa: E402
from tejas import matched_ai as A  # noqa: E402
from tejas import matched_rubric as R  # noqa: E402
from tejas import matched_sources as MS  # noqa: E402
from tejas import matched_store as S  # noqa: E402
from tejas import question_link as QL  # noqa: E402
from tejas import question_records as QR  # noqa: E402
from tejas.book_publish import base_set  # noqa: E402
from tejas.book_store import identity  # noqa: E402

SLUG, LINKS = 'jee-main', '/api/admin/links/jee-main'
CH = {26: 'Haloalkanes and Haloarenes', 27: 'Alcohols, Phenols and Ethers', 28: 'Aldehydes, Ketones and Carboxylic Acids'}
CHNO = {26: 20, 27: 21, 28: 22}
OLD_SCORE, OLD_LEVEL = {26: 20, 27: 45, 28: 55, 29: 65}, {26: 'easy', 27: 'medium', 28: 'hard', 29: 'extremely_hard'}
NEW_SCORE, NEW_LEVEL = {26: 55, 27: 70, 28: 30}, {26: 'hard', 27: 'extremely_hard', 28: 'easy'}
CHANGED = [(m, q) for m in range(1, 51) for q in (26, 27, 28)]
OM = {i: CHANGED[(i - 1) * 50:i * 50] for i in (1, 2, 3)}
ODD = (2, 26)   # the sheet's row for this address prints another key: its lock stays shut
CTX = {}


def PID(m, q): return QID(f'278P-{m}-{q}')
def OID(m, q): return QID(f'278O-{m}-{q}')
def NID(m, q): return QID(f'278N-{m}-{q}')


def opts(tag):
    return '\n'.join(f'({x}) {tag} option {x}' for x in 'ABCD')


def new_words(m, q):
    return f'TEST new organic question of mock {m} number {q}: which reagent turns compound X{m}x{q} into its product by the mechanism shown?\n' + opts(f'new{m}x{q}')


def old_words(m, q):
    return f'TEST old question of mock {m} number {q}: the oxidation number of the central atom in species Z{m}z{q} is asked here.\n' + opts(f'old{m}z{q}')


def same_words(m):
    return f'TEST unchanged question of mock {m}: the molar mass of the gas G{m} is to be found from the given data.\n' + opts(f'same{m}')


def text(n, m, q, words, ch=None):
    return f'Q{n}\nSource: AITS Mock {m:02d} / Q{q}\n' + (f'CH {ch[0]} / {ch[1]}\n' if ch else '') + words


def dq(qid, n, txt, ans, subject='Chemistry'):
    return {'id': qid, 'number': n, 'original_number': n, 'type': 'mcq', 'answer': ans, 'subject': subject, 'text': txt}


def book(bid, t, title, **payload):
    return {'_id': bid, 'removed': False, 'archived': False, 'created_at': t, 'payload': {'title': title, **payload}}


def mock(mid, bid, label, order, questions, **extra):
    return {'_id': mid, 'book_id': bid, 'label': label, 'order': order, 'questions': questions, 'revision': 1, 'generation': 1, **extra}


def pset(sid, title, number, drafts, topics=None, mix=False):
    t = time.time()
    qs = [{'id': d['id'], 'number': n, 'type': 'mcq', 'subject': 'Chemistry', 'section': 'Chemistry', 'text': QL.body(d['text']), 'options': {x: f'option {x}' for x in 'ABCD'},
           'answer': d['answer'], 'solution': 'TEST_SECRET_SOLUTION', 'difficulty': 'moderate', **({'topic': topics[d['id']]} if (topics or {}).get(d['id']) else {})}
          for n, d in enumerate(drafts, 1)]
    return {'id': sid, 'title': title, 'exam': 'JEE Main', 'year': '', 'status': 'published', 'audience': 'all', 'rules': RULES, 'version': 1, 'revision': 1, 'test_kind': 'chapter',
            'chapter_book_id': 'TEST_book278', 'chapter_subject': 'Chemistry', 'chapter_number': number, 'chapter_title': title, 'live_enabled': True, 'start_at': t - 3600,
            'end_at': t + 30 * 86400, 'rights_report': True, 'attribution': '', 'source': 'TEST', 'created_at': t, 'questions': qs, **({'chapter_mix': True} if mix else {})}


def old_card(m, q):
    key, s = R.card_key(m, q), OLD_SCORE[q]
    return {'_id': key, 'mock': m, 'q': q, 'aits_id': R.aits_id(m, q), 'revision': 0, 'flags': [], 'link': {'state': 'waiting'}, 'sources': {'A': {'row': 'TEST278-A-' + key}},
            'brief': {'subject': 'Chemistry', 'format': 'mcq', 'printed_answer': 'B' if q == 29 else 'A', 'difficulty': s, 'band': R.band(s), 'level': R.level(s)}, 'difficulty': {'value': s}}


async def seed():
    t = time.time()
    await T.tejas_books.insert_many([book('TEST278_paper', t, 'TEST AITS 2026-27', destination={'exam_slug': SLUG, 'series': 'AITS', 'series_id': 'TEST278_series'}),
                                     book('TEST278_old', t + 1, 'TEST Chemistry chapter-wise', destination={'exam_slug': SLUG}, chapters=[{'number': 20}]),
                                     book('TEST278_new', t + 2, 'TEST Organic Mix', destination={'exam_slug': SLUG}, chapters=[{'number': i} for i in (1, 2, 3)])])
    papers = []
    for m in range(1, 50):
        qs = [dq(PID(m, q), q, text(q, m, q, new_words(m, q)), 'C') for q in (26, 27, 28)] + [dq(PID(m, 29), 29, text(29, m, 29, same_words(m)), 'B')]
        if m == 1:   # the paper's Q30 is Physics; the chapter-wise copy at its address is Chemistry: a wrong address, never a "badla hua" question
            qs.append(dq(PID(1, 30), 30, text(30, 1, 30, 'TEST physics question: the range of a projectile thrown at angle T is asked.\n' + opts('phy')), 'B', 'Physics'))
        papers.append(mock(f'TEST278_pm{m:02d}', 'TEST278_paper', f'Mock {m}', m, qs))
    old = [dq(OID(m, q), n, text(n, m, q, old_words(m, q), ('20', 'Haloalkanes and Haloarenes')), 'A') for n, (m, q) in enumerate(CHANGED, 1)]
    old += [dq(OID(m, 29), 150 + m, text(150 + m, m, 29, same_words(m), ('20', 'Haloalkanes and Haloarenes')), 'B') for m in range(1, 50)]
    old.append(dq(OID(1, 30), 200, text(200, 1, 30, 'TEST chemistry question: the pH of a buffer made from W is asked.\n' + opts('edge'), ('20', 'Haloalkanes and Haloarenes')), 'B'))
    olds = mock('TEST278_om', 'TEST278_old', 'Chapter 20', 1, old, chapter={'number': 20, 'title': '20 Haloalkanes and Haloarenes', 'subject': 'Chemistry'}, set_id='TEST278_OLDCH')
    news = {i: [dq(NID(m, q), n, text(n, m, q, new_words(m, q), (CHNO[q], CH[q])), 'C') for n, (m, q) in enumerate(OM[i], 1)] for i in OM}
    mixes = [mock(f'TEST278_nm{i}', 'TEST278_new', f'Organic Mix {i}', i, news[i], chapter={'number': i, 'title': f'Organic Mix {i}', 'subject': 'Chemistry'}, set_id=f'TEST278_OM{i}')
             for i in OM]
    await T.tejas_book_mocks.insert_many(papers + [olds] + mixes)
    CTX['old_drafts'], CTX['new_drafts'] = old, news
    by = {d['id']: d for d in old}
    oldch = [by[OID(m, q)] for m in range(1, 11) for q in (26, 27, 28)] + [by[OID(m, 29)] for m in range(1, 11)]
    await T.tejas_sets.insert_many([pset('TEST278_OLDCH', '20 Haloalkanes and Haloarenes', 20, oldch, CN.own_chapters(oldch))]
                                   + [pset(f'TEST278_OM{i}', f'Organic Mix {i}', i, news[i], CN.own_chapters(news[i]), mix=True) for i in OM])
    keys = CHANGED + [(m, 29) for m in range(1, 50)]
    await S.col('cards').insert_many([old_card(m, q) for m, q in keys])
    await S.col('rows').insert_many([{'_id': 'TEST278-A-' + R.card_key(m, q), 'values': {'path1_topic': f'TEST old topic {q}', 'decisive_concept': f'TEST old concept {q}'}} for m, q in keys])
    await S.col('settings').update_one({'_id': 'levels'}, {'$set': {'rule': R.LEVELS_RULE}}, upsert=True)   # the seeded cards already carry the four levels


def sheet(rows, evidence=True, extra=()):
    """The owner's 150-row sheet in the AITS card workbook's format (Source A: Question Tags + Search Evidence)."""
    wb = Workbook()
    ws = wb.active
    ws.title = 'Question Tags'
    heads = [h for h, _, _ in MS.A_TAGS]
    ws.append(heads)
    for m, q in list(rows) + list(extra):
        s = NEW_SCORE.get(q, 50)
        row = {'AITS ID': R.aits_id(m, q) if m <= 50 else f'AITS-M{m:02d}-Q{q:02d}', 'Mock': m, 'Question': q, 'Subject': 'Chemistry', 'Answer format': 'Single-correct MCQ',
               'Printed answer': 'D' if (m, q) == ODD else 'C', 'Primary chapter': CH.get(q, ''), 'Primary topic': f'TEST new topic {q}', 'Difficulty /100': s,
               **{MS.RATING_HEADERS[k]: s for k in R.INPUTS}}
        ws.append([row.get(h) for h in heads])
    if evidence:
        e = wb.create_sheet('Search Evidence')
        e.append([h for h, _, _ in MS.A_EVIDENCE])
        for m, q in list(rows) + list(extra):
            row = {'AITS ID': R.aits_id(m, q) if m <= 50 else f'AITS-M{m:02d}-Q{q:02d}', 'Subject': 'Chemistry', 'Printed answer': 'D' if (m, q) == ODD else 'C',
                   'Decisive concept': f'TEST new concept {q}'}
            e.append([row.get(h) for h, _, _ in MS.A_EVIDENCE])
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def send(c, raw, dry, name='TEST_badle_150.xlsx'):
    return c.post(LINKS + '/new-sheet' + ('?dry=true' if dry else ''), files={'file': (name, raw, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')})


def rid(m, q, old=False):
    return identity('question-record', SLUG, 'aitsmock', m, q, *(('purana',) if old else ()))


async def recs():
    return {r['_id']: r async for r in T.tejas_question_records.find({'exam_slug': SLUG})}


async def view(own):
    return (await own.get(LINKS)).json()


def by_number(an):
    return {q['number']: q for q in an['questions']}


async def bands(c, aid):
    r, an = await analysis(c, aid)
    return r, an, {q['number']: q.get('band', 'ABSENT') for q in an['questions']} if an else {}


async def fp():
    """A fingerprint of what this work must never write: every test, attempt, answer sheet and frozen paper."""
    out = {}
    for n in ('tejas_sets', 'tejas_attempts', 'tejas_ledgers', 'tejas_packs', 'tejas_choice_papers', 'tejas_book_mocks', 'tejas_books'):
        h = hashlib.sha256()
        async for d in T[n].find({}, {'analysis': 0, 'analysis_cache': 0}).sort('_id', 1):
            h.update(json.dumps(d, sort_keys=True, default=str).encode())
        out[n] = h.hexdigest()
    return out


# ------------------------------------------------------------------ pockets

async def offers(own):
    r = await own.post(LINKS + '/run')
    v = r.json()
    b, rs = v.get('badle') or {}, await recs()
    check('A "Jod banao": 150 addresses offered as "badle hue sawaal", 3 in each of the 50 mocks (Mock 50 has no paper yet: the newest upload is the new version)',
          r.status_code == 200 and b.get('offers_total') == 150 and len(b['offers']) == 150 and b['done_total'] == 0 and b['expected'] == 150
          and b['per_mock'] == [{'mock': m, 'n': 3} for m in range(1, 51)] and sorted((o['mock'], o['q']) for o in b['offers']) == CHANGED, (r.status_code, {k: v for k, v in b.items() if k not in ('offers', 'done')}))
    one = next(o for o in b['offers'] if (o['mock'], o['q']) == (4, 27))
    want = hashlib.sha1(QL.letters(QL.body(text(1, 4, 27, old_words(4, 27), ('20', 'Haloalkanes and Haloarenes')))).encode()).hexdigest()
    check('A each offer names the old copy (its words, where it is) and the new one (AITS paper and Organic Mix), with the lock that stayed shut',
          one['address'] == 'AITS Mock 04 / Q27' and one['subject'] == 'Chemistry' and one['old'] == [want] and len(one['old_at']) == 1 and 'Chapter-wise' in one['old_at'][0]
          and 'Chapter 20' not in one['old_at'][0] and len(one['new_at']) == 2 and any(x.startswith('AITS paper') for x in one['new_at']) and any('Organic Mix 1' in x for x in one['new_at'])
          and one['say'].startswith('Pata wahi'), one)
    m50 = next(o for o in b['offers'] if (o['mock'], o['q']) == (50, 26))
    check('A Mock 50 (no paper): the Organic Mix copy is the new one, the older chapter-wise copy the old one', len(m50['new_at']) == 1 and 'Organic Mix 3' in m50['new_at'][0]
          and 'TEST Chemistry chapter-wise' in m50['old_at'][0], m50)
    edge = rs[rid(1, 30)]
    check('A a paper question (Physics) and a chapter-wise copy (Chemistry) at one address: in "Aap dekhiye", never offered as a new version', edge['state'] == 'review' and 'offer' not in edge
          and any(x['address'] == 'AITS Mock 01 / Q30' for x in v['review']), (edge['state'], edge.get('offer')))
    check('A the unchanged question (Q29) is joined as before; no "purana" record yet; counts as before', all(rs[rid(m, 29)]['state'] == 'linked' for m in range(1, 50))
          and not [k for k, x in rs.items() if x.get('version')] and v['counts']['review'] == 151 and v['counts']['linked'] == 49 and v['counts']['changed'] == 0, v['counts'])
    check('A each paper row: 3 to look at; Mock 01 one more (the wrong address)', [(m['mock'], m['questions'], m['linked'], m['review']) for m in v['mocks']]
          == [(1, 5, 1, 4)] + [(m, 4, 1, 3) for m in range(2, 50)], v['mocks'][:3])
    CTX['offers'] = b['offers']
    return v


async def doors(own, rev, riya):
    anon = client()
    items = [{'id': o['id'], 'old': o['old']} for o in CTX['offers']]
    codes = []
    for c in (anon, rev, riya):
        codes += [(await c.post(LINKS + '/old-versions', json={'items': items[:2]})).status_code, (await c.post(LINKS + '/old-versions/undo', json={'id': 'x' * 36})).status_code,
                  (await send(c, sheet(CHANGED[:3]), True)).status_code]
    check('B only the owner: no login 401, a reviewer and a student 403, on all three doors', codes == [401] * 3 + [403] * 6, codes)
    before = await recs()
    r = await own.post(LINKS + '/old-versions', json={'items': [{'id': items[0]['id'], 'old': ['0' * 40]}]})
    check('B a list that is not what the screen shows (another words mark): refused 409 with the owner\'s words; nothing written',
          r.status_code == 409 and 'badal gayi' in r.text and await T.tejas_question_versions.count_documents({}) == 0 and await recs() == before, (r.status_code, r.text[:200]))
    r1 = await own.post('/api/admin/links/no-such-exam/old-versions', json={'items': items[:1]})
    r2 = await send(own, sheet(CHANGED[:3]), True)
    r3 = await own.post('/api/admin/links/no-such-exam/new-sheet', files={'file': ('x.xlsx', sheet(CHANGED[:3]), 'application/octet-stream')})
    r4 = await own.post(LINKS + '/old-versions', json={'items': [{'id': items[0]['id'], 'old': []}]})
    check('B an unknown exam: 404 (both doors); an empty words list: refused 422', (r1.status_code, r3.status_code, r4.status_code) == (404, 404, 422) and r2.status_code == 200,
          (r1.status_code, r2.status_code, r3.status_code, r4.status_code))


async def split(own):
    items = [{'id': o['id'], 'old': o['old']} for o in CTX['offers']]
    r = await own.post(LINKS + '/old-versions', json={'items': items})
    v = r.json()
    b, rs = v.get('badle') or {}, await recs()
    check('C "Inhe purana version maano" (all 150): told so; the list is empty; 150 split, still 3 per mock', r.status_code == 200 and v.get('message', '').startswith('150 pate par')
          and b['offers_total'] == 0 and b['done_total'] == 150 and len(b['done']) == 150 and b['per_mock'] == [{'mock': m, 'n': 3} for m in range(1, 51)], (r.status_code, v.get('message'), b.get('done_total')))
    main = [rs[rid(m, q)] for m, q in CHANGED]
    old = [rs.get(rid(m, q, True)) for m, q in CHANGED]
    check('C the address\'s record: the AITS paper and the Organic Mix copy joined (Mock 50: Organic Mix alone), marked new',
          all(x['version'] == 'new' and 'offer' not in x for x in main) and all(x['state'] == 'linked' and sorted(p['side'] for p in x['places']) == ['chapter', 'paper'] for x in main[:147])
          and all(x['state'] == 'chapter' and len(x['places']) == 1 for x in main[147:]) and all(OID(m, q) not in x['qids'] for x, (m, q) in zip(main, CHANGED)),
          [(x['state'], x.get('version'), len(x['places'])) for x in main[:2] + main[-1:]])
    check('C the old copy: on a record of its own (same address, "purana"), with its words, answer and chapter', all(x and x['version'] == 'old' and x['state'] == 'chapter' and x['qids'] == [OID(m, q)]
          and x['answer'] == 'A' and x['address'] == f'AITS Mock {m:02d} / Q{q}' and x['chapter']['name'] == 'Haloalkanes and Haloarenes' for x, (m, q) in zip(old, CHANGED)), old[0] and {k: old[0][k] for k in ('state', 'version', 'qids', 'answer')})
    check('C the AITS analysis chapter name of a new paper question is its Organic Mix copy\'s own chapter', rs[rid(4, 27)]['chapter']['name'] == CH[27] and rs[rid(4, 27)]['chapter_ok'] is True,
          rs[rid(4, 27)].get('chapter'))
    check('C counts: 150 more records (each version its own); nothing "changed"; the wrong address still to look at; paper rows not counted twice',
          v['counts']['records'] == 150 + 49 + 1 + 150 and v['counts']['review'] == 1 and v['counts']['changed'] == 0 and v['counts']['linked'] == 49 + 147
          and [(m['mock'], m['questions'], m['linked'], m['review']) for m in v['mocks']] == [(1, 5, 4, 1)] + [(m, 4, 4, 0) for m in range(2, 50)], (v['counts'], v['mocks'][:2]))
    d = await T.tejas_question_versions.find_one({'address': 'AITS Mock 04 / Q27'})
    n = await T.tejas_audits.count_documents({'action': 'Changed questions: old version'})
    check('C the decision is kept with who and when, and on the audit', bool(d and d['by_name'] and d['at'] and d['off'] is False and len(d['old']) == 1) and n == 1, (d, n))
    r2 = await own.post(LINKS + '/run')
    again = await recs()
    strip = lambda x: {k: v for k, v in x.items() if k not in ('run', 'updated_at')}   # noqa: E731
    check('C "Dobara jodo": the very same records; nothing offered again', r2.status_code == 200 and {k: strip(x) for k, x in again.items()} == {k: strip(x) for k, x in rs.items()}
          and r2.json()['badle']['offers_total'] == 0, r2.status_code)


async def levels_before_sheet(own, riya):
    _, an, lv = await bands(riya, CTX['old_aid'])
    want = {n: OLD_LEVEL[q] for n, q in enumerate([q for m in range(1, 11) for q in (26, 27, 28)] + [29] * 10, 1)}
    check('D old chapter test, after the split: each old question its old card\'s level', lv == want, (lv, want))
    _, an, lv = await bands(riya, CTX['om_aid'])
    check('D Organic Mix 1, before the sheet: every new question "Medium"', set(lv.values()) == {'medium'} and len(lv) == 50, lv)
    paper = await LV.lookup([PID(4, 27), PID(4, 29), NID(4, 27)])
    check('D the AITS paper\'s new question and its Organic Mix copy: no card yet (reason "no_new_card"); the unchanged one its card',
          paper[PID(4, 27)][:2] == (None, 'no_new_card') and paper[NID(4, 27)][:2] == (None, 'no_new_card') and paper[PID(4, 29)][0] == 'extremely_hard', paper)
    r = await own.get(LEVELS + '/medium', params={'home': 'chapters', 'reason': 'no_new_card'})
    check('D the owner\'s list says why: "Nayi sheet mein row nahi" for the 150 new chapter-wise questions', r.status_code == 200 and r.json()['total'] == 150
          and '150 wali nayi sheet' in r.json()['items'][0]['say'], r.text[:300])


async def the_sheet(own, riya):
    n0 = await S.col('new_cards').count_documents({})
    r = await send(own, sheet(CHANGED), True)
    d = r.json()
    check('E dry run: 150 rows right, 149 changed questions will get their level (one prints another key), nothing written',
          r.status_code == 200 and d['dry_run'] is True and d['rows'] == 150 and d['joined'] == 149 and d['waiting'] == 0 and d['changed'] == 150
          and d['levels'] == {'easy': 50, 'medium': 0, 'hard': 50, 'extremely_hard': 50, 'none': 0} and 'Lagao' in d['message'] and n0 == 0
          and await S.col('new_cards').count_documents({}) == 0, (r.status_code, d))
    bad = await send(own, sheet(CHANGED, extra=[(99, 1)]), False)
    check('E a row outside Mock 1-50: "Sheet nahi lagi, kuch nahi badla", with the row', bad.status_code == 422 and 'Sheet nahi lagi' in bad.text and 'row 152' in bad.text
          and await S.col('new_cards').count_documents({}) == 0, bad.text[:300])
    wb = Workbook()
    wb.active.title = 'Kuch aur'
    o = io.BytesIO()
    wb.save(o)
    x1, x2 = await send(own, o.getvalue(), True), await send(own, b'not a workbook', True, 'x.csv')
    x3 = await send(own, sheet(CHANGED, evidence=False), True)
    check('E another workbook: told which sheets are wanted; not .xlsx: refused; Search Evidence missing: told', x1.status_code == 422 and 'Question Tags' in x1.text and 'Cards' in x1.text
          and x2.status_code == 422 and '.xlsx' in x2.text and x3.status_code == 422 and 'Search Evidence' in x3.text, (x1.text[:200], x2.text[:120], x3.text[:200]))
    mark = (await own.get(LEVELS)).json()['revision'], await LV.state()
    r = await send(own, sheet(CHANGED), False)
    d = r.json()
    b = d.get('badle') or {}
    check('E "Lagao": 150 cards; the screen shows the sheet, and each split address its new level (one "Printed key alag")', r.status_code == 200 and d['message'].startswith('150 rows lag gayi')
          and await S.col('new_cards').count_documents({}) == 150 and b['cards'] == 150 and b['sheet']['rows'] == 150 and b['sheet']['filename'] == 'TEST_badle_150.xlsx'
          and sum(1 for x in b['done'] if x['level']) == 149 and next(x for x in b['done'] if (x['mock'], x['q']) == ODD)['reason'] == 'Printed key alag', (r.status_code, d.get('message')))
    LV.forget()
    check('E the level mark moved, so saved analyses are made again', (await LV.state())['mark'] != mark[1]['mark'], '')
    _, an, lv = await bands(riya, CTX['om_aid'])
    want = {n: NEW_LEVEL[q] if (m, q) != ODD else 'medium' for n, (m, q) in enumerate(OM[1], 1)}
    check('E Organic Mix 1: each new question its level from the new sheet; the one with another key "Medium"', lv == want, [(n, lv.get(n), want[n]) for n in list(want)[:6]])
    _, an, lv = await bands(riya, CTX['old_aid'])
    check('E the old chapter test: still the old cards\' levels (the new sheet never lands on an old question)',
          lv == {n: OLD_LEVEL[q] for n, q in enumerate([q for m in range(1, 11) for q in (26, 27, 28)] + [29] * 10, 1)}, lv)
    paper = await LV.lookup([PID(4, 27), PID(50, 26), NID(50, 26), OID(4, 27)])
    check('E the AITS paper question: its new level too; Mock 50 (no paper) Organic Mix copy too; the old copy its old one',
          paper[PID(4, 27)][0] == NEW_LEVEL[27] and paper[NID(50, 26)][0] == NEW_LEVEL[26] and paper[OID(4, 27)][0] == OLD_LEVEL[27] and paper[PID(50, 26)][0] is None, paper)
    again = await send(own, sheet(CHANGED[:3]), True)
    check('E the same rows again (dry run): nothing would change', again.status_code == 200 and again.json()['changed'] == 0 and again.json()['rows'] == 3, again.text[:200])


async def tags(own, riya):
    r = await flip(own, 'tags', True)
    assert r.status_code == 200, r.text[:200]
    LV.forget()
    om, old = (await riya.get('/api/question-tags/TEST278_OM1')).json(), (await riya.get('/api/question-tags/TEST278_OLDCH')).json()
    num = {d['id']: n for n, d in enumerate(CTX['new_drafts'][1], 1)}
    t_om = {num[x['question_id']]: x['tags'].get('topic') for x in om.get('questions') or []}
    t_old = {x['question_id']: x['tags'].get('topic') for x in old.get('questions') or []}
    check('F tags: an Organic Mix question has the new sheet\'s words; the one with another key none', len(t_om) == 49 and all(v.startswith('TEST new topic') for v in t_om.values())
          and next(n for n, (m, q) in enumerate(OM[1], 1) if (m, q) == ODD) not in t_om, t_om)
    check('F tags: the old chapter test keeps the old words; never a new tag on an old question', len(t_old) == 40 and all(v.startswith('TEST old topic') for v in t_old.values()), t_old)
    r = await flip(own, 'tags', False)
    assert r.status_code == 200


async def chapters(own, riya):
    _, an = await analysis(riya, CTX['om_aid'])
    topics = {q['number']: q.get('topic') for q in an['questions']}
    names = sorted({c['name'] for s in an['performance']['subjects'] for c in s.get('chapters') or []})
    check('G Organic Mix 1 analysis: each question by its own chapter (never "Organic Mix 1"); the chapter rows are the three real chapters',
          topics == {n: CH[q] for n, (m, q) in enumerate(OM[1], 1)} and names == sorted(CH.values()), (names, list(topics.items())[:4]))
    await synced(riya)
    rows = {(g['subject'], g['chapter']) async for g in T.tejas_misfires.find({'attempt_id': CTX['om_aid']}, {'subject': 1, 'chapter': 1})}
    check('G Misfire: the wrong and left Organic Mix questions are under their own chapters', rows == {('Chemistry', c) for c in CH.values()}, rows)
    r = await settings(own, pick=True)
    assert r.status_code == 200, r.text[:200]
    h = (await riya.get('/api/choice/home')).json()
    chem = [c['title'] for s in h['subjects'] if s['name'] == 'Chemistry' for c in s['chapters']]
    check('G Student Choice: "Organic Mix 1 / 2 / 3" are three lines of their own in the chapter list', all(f'Organic Mix {i}' in chem for i in (1, 2, 3)) and 'Haloalkanes and Haloarenes' in chem, chem)
    picks = [choice.token_of('TEST278_OM1', NID(*OM[1][i])) for i in (0, 1, 2)]
    r = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'question_ids': picks})
    assert r.status_code in (200, 201), r.text[:300]
    aid, _ = await sit(riya, r.json()['set_id'], {0: 'A'})   # a made paper is frozen (its questions copied) on its first Start
    p = await T.tejas_choice_papers.find_one({'id': r.json()['set_id']})
    check('G a Student Choice copy of an Organic Mix question carries its own chapter', sorted(q.get('topic') for q in p.get('questions') or []) == sorted(CH.values()),
          [q.get('topic') for q in p.get('questions') or []])
    _, an = await analysis(riya, aid)
    got = {q.get('topic'): q.get('band') for q in an['questions']}
    check('G that Choice paper: its level is the new question\'s (Chapter-wise switch), its chapter its own', got == {CH[q]: NEW_LEVEL[q] for q in (26, 27, 28)}, got)


async def undo(own, riya):
    b = (await view(own))['badle']
    d = next(x for x in b['done'] if (x['mock'], x['q']) == (1, 26))
    r = await own.post(LINKS + '/old-versions/undo', json={'id': d['id']})
    v, rs = r.json(), await recs()
    keep = await T.tejas_question_versions.find_one({'_id': d['id']})
    check('H "Wapas lo": that address is one record again, to look at and offered again; the decision is kept on file as taken back',
          r.status_code == 200 and v['badle']['offers_total'] == 1 and v['badle']['done_total'] == 149 and rs[rid(1, 26)]['state'] == 'review' and 'version' not in rs[rid(1, 26)]
          and rs[rid(1, 26, True)]['state'] == 'gone' and keep and keep['off'] is True and keep['off_by'], (r.status_code, v.get('badle', {}).get('offers_total'), keep))
    lk = await LV.lookup([PID(1, 26), OID(1, 26), NID(1, 26)])
    check('H while one record again, all three copies "Medium" (no card on either version)', all(lk[q][:2] == (None, 'differs') for q in lk), lk)
    r2 = await own.post(LINKS + '/old-versions/undo', json={'id': d['id']})
    check('H "Wapas lo" again on the same: 404 with the owner\'s words', r2.status_code == 404 and 'nahi mila' in r2.text, r2.text[:200])
    o = next(x for x in v['badle']['offers'] if (x['mock'], x['q']) == (1, 26))
    r3 = await own.post(LINKS + '/old-versions', json={'items': [{'id': o['id'], 'old': o['old']}]})
    lk = await LV.lookup([PID(1, 26), OID(1, 26)])
    check('H pressed again: split again, the levels as before', r3.status_code == 200 and r3.json()['badle']['done_total'] == 150 and lk[PID(1, 26)][0] == NEW_LEVEL[26]
          and lk[OID(1, 26)][0] == OLD_LEVEL[26] and (await T.tejas_question_versions.find_one({'_id': d['id']}))['off'] is False, lk)


async def classes(own, riya):
    cat = (await riya.get('/api/exam-navigation/jee-main/catalogue', params={'kind': 'chapters', 'per_page': 100})).json()
    items = {x['id']: x.get('class_level', 'ABSENT') for x in cat.get('items') or []}
    check('I Class 11 / 12: a test of several chapters (Organic Mix) has none by the app\'s list; the old chapter 20 test Class 12',
          all(items.get(f'TEST278_OM{i}') is None for i in (1, 2, 3)) and items.get('TEST278_OLDCH') == 12, items)
    r = await own.put('/api/admin/levels/jee-main/classes/TEST278_OM1', json={'class_level': 12})
    lst = {x['id']: x for x in (await own.get('/api/admin/levels/jee-main/classes')).json()['items']}
    check('I the owner may still give one: Organic Mix 1 Class 12 (its default stays none)', r.status_code == 200 and lst['TEST278_OM1']['class_level'] == 12
          and lst['TEST278_OM1']['default'] is None and lst['TEST278_OM2']['class_level'] is None, (r.status_code, lst.get('TEST278_OM1')))


def publish_rule():
    om = CN.own_chapters(CTX['new_drafts'][1])
    check('J publish rule: a test whose questions print several chapters gives each question its own chapter (from "CH NN / ..." under its address)',
          om == {d['id']: CH[q] for d, (_, q) in zip(CTX['new_drafts'][1], OM[1])}, list(om.items())[:2])
    check('J publish rule: a one-chapter test (every question "CH 20 / ...") is as before: no question chapter of its own', CN.own_chapters(CTX['old_drafts']) == {}, '')
    plain = [{'id': 'x1', 'text': 'Q1\nSome words without any address'}, {'id': 'x2', 'text': 'Q2\nSource: AITS Mock 01 / Q2\nwords'}]
    check('J publish rule: questions without the chapter line: nothing', CN.own_chapters(plain) == {}, '')
    bk = SimpleNamespace(payload={'title': 'TEST Organic Mix', 'filename': 'om.pdf'}, owner_id='TEST')
    rules = {'minutes': 120, 'correct': 4, 'wrong': -1, 'mechanic': 'standard', 'exam': 'JEE Main'}
    mk = lambda ch: SimpleNamespace(rules=rules, chapter=ch, order=1, label='Chapter 1')   # noqa: E731
    qs = [{'id': 'a', 'topic': CH[26], 'solution_kind': 'answer_key_only'}, {'id': 'b', 'topic': CH[27], 'solution_kind': 'answer_key_only'}]
    try:
        mix = base_set(bk, mk({'title': 'Organic Mix 1', 'subject': 'Chemistry', 'number': 1}), qs, {'exam_key': 'JEE Main'})
        one = base_set(bk, mk({'title': '20 Haloalkanes and Haloarenes', 'subject': 'Chemistry', 'number': 20}), [{'id': 'a', 'solution_kind': 'answer_key_only'}], {'exam_key': 'JEE Main'})
        check('J the test record: "chapter_mix" only on a test of several chapters; title from the PDF heading', mix.get('chapter_mix') is True and mix['title'] == 'Organic Mix 1'
              and mix['test_kind'] == 'chapter' and 'chapter_mix' not in one, (mix.get('chapter_mix'), one.get('chapter_mix')))
    except Exception as e:  # noqa: BLE001
        check('J the test record: "chapter_mix" only on a test of several chapters', False, repr(e))


async def main():
    assert not H.leftover_real_handles()
    A.call_model = no_ai
    choice.reset()
    await reseed()
    await seed()
    own, rev, riya = await staff('owner'), await staff('reviewer'), await student('9811127801')
    await offers(own)
    for k in ('chapters', 'aits'):
        r = await flip(own, k, True)
        assert r.status_code == 200, r.text[:200]
    LV.forget()
    old_aid, _ = await sit(riya, 'TEST278_OLDCH', {0: 'A'})
    om_aid, _ = await sit(riya, 'TEST278_OM1', {0: 'C', 1: 'A'})
    CTX.update(old_aid=old_aid, om_aid=om_aid)
    _, _, lv = await bands(riya, old_aid)
    check('A before the split: the old chapter test\'s changed questions "Medium" (copies differ), the unchanged one its card', all(lv[n] == 'medium' for n in range(1, 31))
          and all(lv[n] == 'extremely_hard' for n in range(31, 41)), lv)
    _, _, lv = await bands(riya, om_aid)
    check('A before the split: every Organic Mix question "Medium"', set(lv.values()) == {'medium'}, lv)
    f0 = await fp()
    fz = await frozen('TEST278_OLDCH', old_aid), await frozen('TEST278_OM1', om_aid)
    await doors(own, rev, riya)
    await split(own)
    await levels_before_sheet(own, riya)
    await the_sheet(own, riya)
    await tags(own, riya)
    await undo(own, riya)
    await classes(own, riya)
    publish_rule()
    check('K the old chapter test and Organic Mix 1: their tests, frozen papers, answers and marks exactly as before',
          (await frozen('TEST278_OLDCH', old_aid), await frozen('TEST278_OM1', om_aid)) == fz, '')
    f1 = await fp()
    check('K no test, Draft, upload, attempt, answer sheet or frozen paper was written by the split, the sheet or "Wapas lo"', f1 == f0, [k for k in f0 if f0[k] != f1[k]])
    await chapters(own, riya)
    check('no real DB handle touched', not H.leftover_real_handles())


def keep_db():
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} changed150_iso278 {int(time.time())}\n')
    print('TEST DB KEPT:', H.TEST_DB)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        keep_db()
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
