"""TEST-ONLY 9 Dec 2026, Matched Phase 2 pocket D: "AI wale level aur tags students ko". Isolated test DB, synthetic cards, no AI call.
Proves: Off (default) lets no AI-filled chapter, topic, subtopic, tags or level through (a formula level built from any AI score counts as AI);
the owner's and sheet values always pass; On lets the AI ones through; the owner screen counts AI-filled cards; owner only; audited.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/card_student_iso1209.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, RESULTS, check, client, mkstaff  # noqa: E402

DB = H.TDB
TAGS = {'F1': 'projectile'}


def card(path_from, tags_from, level_from, score_from=None):
    return {'exam': 'jee-main', 'path': {'value': {'chapter': 'Kinematics', 'topic': 'Projectile', 'subtopic': 'Time of flight'},
                                         'from': {'chapter': path_from[0], 'topic': path_from[1], 'subtopic': path_from[2]}},
            'tags': {'value': TAGS, 'from': tags_from}, 'scores': {'value': {}, 'from': score_from or {}},
            'level': {'value': 'hard', 'from': level_from}, 'state': 'full', 'missing': []}


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    from tejas import card_student as C, exam_pack as EP
    pack = EP.load('jee-main')
    inputs = list(pack.inputs)
    sheet = card(('sheet:AITS', 'sheet:AITS', 'sheet:AITS'), 'sheet:Card sheet', 'sheet:AITS')
    mixed = card(('website', 'ai:Yaad', 'ai:PYQ'), 'ai:Yaad', 'formula', {f: 'sheet:AITS' for f in inputs[:-1]} | {inputs[-1]: 'ai:Yaad'})
    formula_sheet = card(('owner', 'owner', 'owner'), 'owner', 'formula', {f: 'sheet:AITS' for f in inputs})

    v = C.view(sheet, False, pack)
    check('Off: sheet chapter/topic/subtopic, tags and level all pass', v == {'chapter': 'Kinematics', 'topic': 'Projectile', 'subtopic': 'Time of flight', 'tags': TAGS, 'level': 'hard'}, v)
    v = C.view(mixed, False, pack)
    check('Off: the website chapter passes, AI topic and subtopic do not', v['chapter'] == 'Kinematics' and v['topic'] is None and v['subtopic'] is None, v)
    check('Off: AI tags do not pass', v['tags'] is None, v)
    check('Off: a formula level with one AI score does not pass', v['level'] is None, v)
    v = C.view(formula_sheet, False, pack)
    check('Off: a formula level from sheet scores only passes', v['level'] == 'hard' and v['tags'] == TAGS, v)
    v = C.view(mixed, True, pack)
    check('On: the AI values pass', v == {'chapter': 'Kinematics', 'topic': 'Projectile', 'subtopic': 'Time of flight', 'tags': TAGS, 'level': 'hard'}, v)
    check('an empty card gives nothing', C.view({}, True, pack) == {'chapter': None, 'topic': None, 'subtopic': None, 'tags': None, 'level': None})

    await DB.tejas_yaad_cards.insert_many([{'_id': 'TEST_c1', 'card': sheet}, {'_id': 'TEST_c2', 'card': mixed}, {'_id': 'TEST_c3', 'card': formula_sheet},
                                           {'_id': 'TEST_c4', 'card': mixed, 'gone': True}])
    own, _ = await mkstaff('owner', 'cs1209')
    stu, anon = client(), client()
    await stu.post('/api/auth/phone/signup', json={'phone': '9512345621', 'pin': '4826', 'confirm_pin': '4826'})
    r = await own.get('/api/admin/matched/card-ai-students')
    d = r.json() if r.status_code == 200 else {}
    check('owner screen: Off at first', r.status_code == 200 and d.get('on') is False, r.text[:200])
    check('owner screen counts AI-filled cards (gone cards left out)', d.get('ai_filled') == {'level': 1, 'path': 1, 'tags': 1, 'cards': 3}, d.get('ai_filled'))
    check('Off in the database means off for students', await C.on() is False)
    for who, c, code in (('student', stu, 403), ('visitor', anon, 401)):
        g, p = await c.get('/api/admin/matched/card-ai-students'), await c.put('/api/admin/matched/card-ai-students', json={'on': True})
        check(f'{who} cannot read or flip it', g.status_code == code and p.status_code == code, (g.status_code, p.status_code))
    r = await own.put('/api/admin/matched/card-ai-students', json={'on': True})
    check('owner turns it On', r.status_code == 200 and r.json().get('on') is True, r.text[:200])
    check('On is seen at once', await C.on() is True)
    r = await own.put('/api/admin/matched/card-ai-students', json={'on': False})
    check('owner turns it Off again', r.status_code == 200 and await C.on() is False, r.text[:200])
    r = await own.put('/api/admin/matched/card-ai-students', json={'on': 1, 'extra': 2})
    check('unknown fields are refused', r.status_code == 422, r.status_code)
    n = await DB.tejas_audits.count_documents({'action': 'Card AI fields to students'})
    check('every flip is audited', n == 2, n)
    left = await DB.tejas_yaad_cards.count_documents({})
    check('cards are never changed by the switch', left == 4 and (await DB.tejas_yaad_cards.find_one({'_id': 'TEST_c2'}))['card'] == mixed, left)

    ok = sum(1 for x in RESULTS if x[1])
    print(f'TOTAL {len(RESULTS)} PASS {ok} FAIL {len(RESULTS) - ok}')

asyncio.run(main())
