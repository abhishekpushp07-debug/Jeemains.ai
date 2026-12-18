"""TEST-ONLY Phase 109 D (REQ-712 / 713, Q-110): the owner-only app-team downloads on Super Admin › App connection.
Owner gets the 4 files (bytes = the shipped assets); student 403, signed-out 401; unknown / traversal names 404; JeeLive (app_keys off) 404.
The merged handover marks the answers and asks exactly the 5 open questions; no file holds a key value (generated test key + every env secret).
Disposable DB, dropped. Run: cd /app/backend && python tests/app_files_iso109.py"""
import asyncio, os, re, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS, client, mkstaff, _oj  # noqa: E402
from g5_accounts_iso43 import signup, num  # noqa: E402
from tejas import app_keys as K, structure  # noqa: E402
from tejas.exam_site import SITE  # noqa: E402

NAMES = ['NEETLIVE_APP_API_V1.md', 'APP_TEAM_HANDOVER.md', 'chapter_crosswalk_v1.json', 'app_chapters_v1.json']


def secret_values():
    """Every env value that looks like a secret (never printed): keys / tokens / passwords / URLs with credentials."""
    out = []
    for k, v in os.environ.items():
        if v and len(v) >= 12 and re.search(r'KEY|SECRET|TOKEN|PASSWORD|MONGO_URL', k):
            out.append(v)
    env = Path(__file__).resolve().parent.parent / '.env'
    for line in env.read_text().splitlines():
        if '=' in line:
            k, v = line.split('=', 1); v = v.strip().strip('"')
            if len(v) >= 12 and re.search(r'KEY|SECRET|TOKEN|PASSWORD|MONGO_URL', k):
                out.append(v)
    return out


async def main():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own109f')
    stu, _ = await signup(num()); anon = client()
    made = _oj(await own.post('/api/admin/app-keys', json={}))
    fresh = (made.get('data') or made).get('key')
    check('a TEST app key was generated for the scan (value never printed)', isinstance(fresh, str) and len(fresh) >= 32)
    lst = _oj(await own.get('/api/admin/app-files'))
    got = [f['name'] for f in (lst.get('data') or lst)['files']]
    check('owner: the list has exactly the 4 app-team files', got == NAMES, got)
    check('the list counts the open questions from the handover file (6)', (lst.get('data') or lst).get('open_questions') == 6, (lst.get('data') or lst).get('open_questions'))
    blobs = {}
    for n in NAMES:
        r = await own.get(f'/api/admin/app-files/{n}')
        blobs[n] = r.content
        check(f'owner downloads {n}: 200, attachment, no-store, bytes = the shipped asset', r.status_code == 200 and 'attachment' in r.headers.get('content-disposition', '')
              and 'no-store' in r.headers.get('cache-control', '') and r.content == K.FILES[n].read_bytes(), r.status_code)
    for n in ('APP_TEAM_HANDOVER.md', 'chapter_crosswalk_v1.json'):
        s, a = await stu.get(f'/api/admin/app-files/{n}'), await anon.get(f'/api/admin/app-files/{n}')
        check(f'{n}: student 403, signed-out 401', s.status_code == 403 and a.status_code == 401, (s.status_code, a.status_code))
    s, a = await stu.get('/api/admin/app-files'), await anon.get('/api/admin/app-files')
    check('the list: student 403, signed-out 401', s.status_code == 403 and a.status_code == 401, (s.status_code, a.status_code))
    bad = [(p, (await own.get(p)).status_code) for p in ('/api/admin/app-files/server.py', '/api/admin/app-files/..%2Fserver.py', '/api/admin/app-files/.env')]
    check('unknown or traversal names: 404 (only the 4 listed files)', all(c == 404 for _, c in bad), bad)
    hand = blobs['APP_TEAM_HANDOVER.md'].decode()
    openq = hand.split('## Still open', 1)[-1]
    asked = re.findall(r'^\d+\. \*\*\((P10\d Q\d)\)', openq, flags=re.M)
    check('handover asks exactly the 6 open questions (P107 Q2, Q3, Q4; P108 Q1, Q3; P109 Q1 NEET Rapid Fire links)', asked == ['P107 Q2', 'P107 Q3', 'P107 Q4', 'P108 Q1', 'P108 Q3', 'P109 Q1'], asked)
    check('handover marks the app team\'s answers "answered ✓" (5 items, incl. Experimental Skills and no key for Rank)',
          hand.count('answered ✓') == 5 and 'Experimental Skills' in hand.split('## Still open')[0] and 'No key' in hand, hand.count('answered ✓'))
    check('handover: the testing address is never for students; live slot is jeelive-mobile.emergent.host', 'never for students' in hand and 'jeelive-mobile.emergent.host' in hand)
    check('handover: /api/rank/meta named as JEE Main\'s (never NEET); the v2 card package is private and not shown; no on-site Quiz promised',
          "JEE Main's" in hand and 'kept private' in hand and 'does not show the cards' in hand and 'NeetLive Quiz' not in hand and 'RAPID_FIRE_RETURN_URLS' in hand)
    check('no app-team file uses the word "Witcard(s)" for Quiz cards', not [n for n, b in blobs.items() if re.search(rb'(?i)witcards?\b', b)], [n for n, b in blobs.items() if re.search(rb'(?i)witcards?\b', b)])
    secrets_ = [v for v in secret_values() if v] + [fresh]
    leaks = [n for n, b in blobs.items() if any(v.encode() in b for v in secrets_)]
    check(f'no file holds a key value ({len(secrets_)} values scanned: env secrets + the fresh app key; none printed)', not leaks, leaks)
    tok = re.compile(rb'(?<![A-Za-z0-9_\-/.])[A-Za-z0-9_\-]{40,}(?![A-Za-z0-9_\-/.])')
    keyish = [n for n, b in blobs.items() for t in tok.findall(b) if re.search(rb'[a-z]', t) and re.search(rb'[A-Z]', t)]   # ids / sha256 are lower-case hex
    check('no file holds a key-looking long token (≥ 40 url-safe chars, mixed case; hex ids / sha256 are not keys)', not keyish, keyish)
    SITE['app_keys'] = False
    r = await own.get('/api/admin/app-files')
    check('JeeLive (app_keys off): 404 even for the owner', r.status_code == 404, r.status_code)
    SITE['app_keys'] = True
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e)[:200])
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        for r in bad:
            print('FAIL', r[0], r[2:] if len(r) > 2 else '', flush=True)
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
