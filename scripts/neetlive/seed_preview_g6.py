"""TEST-ONLY (NeetLive Phase 62, REQ-376): the preview's G6 series fixture, for root's independent G6 check. TEST data only; idempotent.
- A separate hidden TEST series "TEST G6 Series (fixture)" (id TEST-neet-g6-series): 3 days from today (IST), 180 minutes, +4/-1.
  The code cannot show a series hub to TEST students only, so the series stays hidden (shown False) and is checked through the
  owner's own path (Master > the series' days, where the owner previews early). The real All India NEET series is never touched.
- Day 1 (today) carries "TEST NEET G6 series day 1 (fixture)": a 180-question TEST paper, open only to the TEST students below
  (audience restricted), so a TEST student starts it as a live series attempt today, at any hour (re-run once each new IST day: the fixture rolls). Days 2 and 3 stay empty.
Run:    cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/seed_preview_g6.py
Remove: cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/seed_preview_g6.py --remove
"""
import os, sys, time
from datetime import datetime, timedelta, timezone
sys.path.insert(0, os.path.dirname(__file__))
from seed_preview_g4 import paper, unwrap  # noqa: E402
from seed_preview_g5 import DB, owner, student  # noqa: E402

SID, NAME, TITLE = 'TEST-neet-g6-series', 'TEST G6 Series (fixture)', 'TEST NEET G6 series day 1 (fixture)'
STUDENTS = [('9000062062', '6262', 'TEST G6 Student'), ('9000054054', '5454', None), ('6000000933', '4821', None)]
REAL = 'all-india-neet-2026-27'


def today():
    return (datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).date()


def make_series():
    real = DB.tejas_series.find_one({'id': REAL}, {'_id': 0})
    if DB.tejas_series.find_one({'id': SID}):
        return
    DB.tejas_series.insert_one({'_id': SID, 'id': SID, 'exam_slug': 'neet-ug', 'section_id': 'neet-ug:mocks', 'title': NAME,
                                'first_date': today().isoformat(), 'days': 3, 'open_time': real['open_time'], 'last_start': real['last_start'],
                                'close_time': real.get('close_time', '23:59'), 'shown': False, 'builtin': False, 'pattern': real['pattern'],
                                'test_fixture': True, 'created_at': time.time()})


def make_paper(o):
    s = DB.tejas_sets.find_one({'title': TITLE, 'archived': {'$ne': True}})
    if not s:
        r = o.post('/api/admin/master/types/neet-ug:mocks/written', json={'title': TITLE}); assert r.status_code == 200, r.text[:300]
        sid = unwrap(r)['id']
        r = o.post(f'/api/admin/master/written/{sid}/paste', json={'text': paper().replace('NEET 2025', 'NEET G6')}); assert r.status_code == 200, r.text[:300]
        s = DB.tejas_sets.find_one({'id': sid})
    sid = s['id']
    DB.tejas_sets.update_one({'id': sid}, {'$set': {'audience': 'restricted', 'allowed_phones': ['+91' + p for p, _, _ in STUDENTS]}})
    if s['status'] != 'published':
        DB.tejas_sets.update_one({'id': sid}, {'$unset': {'series_import': ''}})
    if s['status'] != 'published':
        r = o.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': sid}], 'to': 'live'}); assert r.status_code == 200, r.text[:300]
        for _ in range(60):
            if DB.tejas_sets.find_one({'id': sid})['status'] == 'published':
                break
            time.sleep(1)
    DB.tejas_sets.update_one({'id': sid}, {'$set': {'series_import': True}})   # a built paper the series may take (after it is Live)
    return sid


def main():
    o = owner()
    before = DB.tejas_series.find_one({'id': REAL}, {'_id': 0, 'shown': 1, 'first_date': 1, 'placeholder_dates': 1})
    if '--remove' in sys.argv:
        for s in DB.tejas_sets.find({'title': {'$regex': '^' + TITLE}, 'archived': {'$ne': True}, 'series_id': SID}, {'id': 1}):
            DB.tejas_sets.update_one({'id': s['id']}, {'$unset': {'series_id': '', 'series_date': '', 'series_window': ''}})
            print('paper to Library', o.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': s['id']}], 'to': 'library'}).status_code)
        print('series removed', DB.tejas_series.delete_one({'id': SID}).deleted_count)
        return
    for p, pin, name in STUDENTS:
        student(p, pin, name)
    make_series()
    sid = make_paper(o)
    day = today().isoformat()
    if DB.tejas_sets.find_one({'id': sid}).get('series_date') != day and DB.tejas_attempts.find_one({'set_id': sid}, {'_id': 1}):
        # A new day: the old day-1 paper has TEST attempts (a series day takes only a fresh paper), so it goes to the Library and a fresh one is made.
        old = DB.tejas_sets.find_one({'id': sid}, {'series_date': 1})
        DB.tejas_sets.update_one({'id': sid}, {'$unset': {'series_id': '', 'series_date': '', 'series_window': ''}, '$set': {'title': f"{TITLE} old {old.get('series_date')}"}})
        print('old paper to Library', sid, o.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': sid}], 'to': 'library'}).status_code)
        sid = make_paper(o)
    if DB.tejas_sets.find_one({'id': sid}).get('series_date') != day:
        # The owner can only give a day that has not opened, so the paper is given tomorrow through the real API, then this TEST
        # series and its paper are moved back one day on the TEST data (a TEST clock), so day 1 is open today.
        nxt = (today() + timedelta(days=1)).isoformat()
        DB.tejas_series.update_one({'id': SID}, {'$set': {'first_date': nxt}})
        r = o.post(f'/api/admin/master/series/{SID}/assign', json={'kind': 'set', 'id': sid, 'date': nxt}); assert r.status_code == 200, r.text[:300]
        w = DB.tejas_sets.find_one({'id': sid})['series_window']
        w = {k: (v - 86400 if isinstance(v, (int, float)) else v) for k, v in w.items()}
        DB.tejas_series.update_one({'id': SID}, {'$set': {'first_date': day}})
        DB.tejas_sets.update_one({'id': sid}, {'$set': {'series_date': day, 'series_window': w, 'start_at': w['opens_at'], 'end_at': w['closes_at']}})
    w = DB.tejas_sets.find_one({'id': sid})['series_window']
    if w['opens_at'] > time.time():
        # Before today's open time, the same TEST clock opens day 1 now, so the fixture is "open today" at any hour (it closes as before).
        DB.tejas_sets.update_one({'id': sid}, {'$set': {'series_window.opens_at': time.time() - 60, 'start_at': time.time() - 60}})
    s = DB.tejas_sets.find_one({'id': sid}, {'_id': 0, 'series_id': 1, 'series_date': 1, 'status': 1, 'audience': 1, 'questions': 1})
    after = DB.tejas_series.find_one({'id': REAL}, {'_id': 0, 'shown': 1, 'first_date': 1, 'placeholder_dates': 1})
    print('fixture series', SID, 'days', day, '+2; paper', sid, s['status'], s['audience'], len(s['questions']), 'questions, day', s['series_date'])
    print('real series untouched:', before == after, after)


main()
