"""TEST-ONLY (7 Dec 2026) SEO Phase 1 pocket 10: GET /api/admin/seo/search-students. Isolated DB (iso_harness_book170): scripted student
profiles with the signup_source sign-up already saves, a TEST_ student and an owner-test account that must be left out, a TEST owner and
reviewer. Drops only its own DB. Run: cd /app/backend && python tests/seo_students_api.py"""
import asyncio, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as B  # noqa: E402  (imports the harness first: isolated DB)
from book_publishing_iso170 import H, check, client, mkstaff  # noqa: E402

DAY = 86400


def prof(i, src=None, age=1, **more):
    return {'id': f'stu-{i}', 'name': f'Student {i}', 'phone': f'+9190000000{i:02d}', 'created_at': time.time() - age * DAY,
            **({'signup_source': src} if src is not None else {}), **more}


async def main():
    rows = [prof(1, {'referrer': 'www.google.com', 'landing': '/jee-main/pyq/2025-jan-22-shift-1/q2'}),
            prof(2, {'referrer': 'www.google.co.in', 'landing': '/jee-main/pyq/2025-jan-22-shift-1/q2'}),
            prof(3, {'referrer': 'com.google.android.googlequicksearchbox', 'landing': '/jee-main/pyq/physics/rotational-motion'}),
            prof(4, {'referrer': 'www.bing.com', 'landing': '/jee-main/pyq/2025-jan-22-shift-1'}),
            prof(5, {'referrer': 'duckduckgo.com', 'landing': '/guides/jee-main-syllabus'}),
            prof(6, {'referrer': 'l.instagram.com', 'landing': '/'}),
            prof(7, {'utm_source': 'whatsapp', 'landing': '/'}),
            prof(8),
            prof(9, {'referrer': 'www.google.com', 'landing': '/'}, age=20),
            prof(10, {'referrer': 'notgoogle.example', 'landing': '/'}),
            prof(11, {'referrer': 'www.google.com', 'landing': '/jee-main/pyq'}, name='TEST_student'),
            prof(12, {'referrer': 'www.google.com', 'landing': '/jee-main/pyq'}, test_account=True),
            prof(13, {'referrer': 'www.google.com', 'landing': '/jee-main/pyq'}, age=200),
            prof(14, {'referrer': 'google.evil.com', 'landing': '/'}), prof(15, {'referrer': 'accounts.google.com', 'landing': '/'}),
            prof(16, {'referrer': 'mail.yahoo.com', 'landing': '/'}), prof(17, {'referrer': 'www.google.com.evil.net', 'landing': '/'}),
            prof(18, {'referrer': 'search.yahoo.com', 'landing': '/jee-main/pyq/2025-jan-22-shift-1/'})]
    await H.TDB.tejas_phone_profiles.insert_many(rows)
    own, _ = await mkstaff('owner', 'sss')
    rev, _ = await mkstaff('reviewer', 'sss')
    anon = client()
    check('signed out: 401', (await anon.get('/api/admin/seo/search-students')).status_code == 401)
    check('reviewer: 403', (await rev.get('/api/admin/seo/search-students')).status_code == 403)
    check('days 0 refused (422)', (await own.get('/api/admin/seo/search-students?days=0')).status_code == 422)
    check('days 366 refused (422)', (await own.get('/api/admin/seo/search-students?days=366')).status_code == 422)

    r = await own.get('/api/admin/seo/search-students?days=7')
    d = r.json()
    check('7 days: 200', r.status_code == 200, r.text)
    check('7 days: 14 sign-ups (TEST_, owner-test, older left out)', d['signups'] == 14, d)
    check('7 days: 6 from search (Google x3 incl. Google app, Bing, DuckDuckGo, search.yahoo; look-alikes and mail/accounts not)',
          d['from_search'] == 6 and d['share'] == 43, d)
    eng = {e['name']: e['count'] for e in d['engines']}
    check('engines split', eng == {'Google': 3, 'Bing': 1, 'DuckDuckGo': 1, 'Yahoo': 1}, eng)
    kinds = {e['name']: e['count'] for e in d['landings']}
    check('first page kinds (a trailing slash is still the paper)', kinds == {'PYQ question': 2, 'PYQ chapter': 1, 'PYQ paper': 2, 'Guide': 1}, kinds)
    check('top page first: the q2 page with 2', d['top_pages'][0] == {'path': '/jee-main/pyq/2025-jan-22-shift-1/q2', 'count': 2}, d['top_pages'])
    text = r.text
    check('no names or numbers in the answer', 'Student' not in text and '+91' not in text and 'stu-' not in text, text[:200])

    d = (await own.get('/api/admin/seo/search-students?days=30')).json()
    check('30 days: the 20-day-old Google sign-up counts, Home kind', d['signups'] == 15 and d['from_search'] == 7 and
          {e['name']: e['count'] for e in d['landings']}.get('Home') == 1, d)
    check('nothing written', await H.TDB.tejas_phone_profiles.count_documents({}) == 18)


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('completed without exception', False, repr(e))
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in B.RESULTS if not r[1]]
        print('dropped', H.TEST_DB)
        print(f'TOTAL {len(B.RESULTS)} PASS {len(B.RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
