"""TEST-ONLY (Dec 2026, testing agent) adversarial checks for Rapid Fire no-sign-in-wall Phase 1 (tejas/rapid_fire_link.py).
Same harness as rapid_fire_link_api.py: isolated tejas_isolated_* DB, fake Rapid Fire server (MockTransport), TEST key in-process only.
Drops only its own DB. Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/rapid_fire_link_adv.py"""
import asyncio, json, secrets, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as B  # noqa: E402  (isolated DB first)
from book_publishing_iso170 import H, check, client, mkstaff  # noqa: E402
import httpx  # noqa: E402
import rapid_fire_link_api as T  # noqa: E402  (helpers + TEST key; its main() is not run)
from tejas import rapid_fire_link as R  # noqa: E402

RET = T.RET


def body(r):
    j = r.json()
    return j['data'] if isinstance(j, dict) and 'meta' in j and 'data' in j else j


async def code_for(c, ch, **kw):
    r = await T.connect(c, ch, **kw)
    return r, T.where(r)[2].get('code')


async def main():
    R.httpx = SimpleNamespace(AsyncClient=T.Fake, HTTPError=httpx.HTTPError)
    R.PUSH_WAITS = (0, 0, 0)
    own, _ = await mkstaff('owner', 'rfadv')
    s = T.server()

    # Envelope shape (contract section A says JSON answers use {data,error,meta})
    ca, a = await T.student('+919822200001')
    await H.TDB.tejas_phone_profiles.update_one({'id': a['id']}, {'$set': {'display_name': 'TEST_Zebulon', 'name': 'TEST_Zebulon'}})
    v, ch = T.pkce()
    r, code = await code_for(ca, ch)
    loc = r.headers.get('location', '')
    check('Location has no phone/name/user id/sid', all(x not in loc for x in ('9822200001', 'Zebulon', a['id'], 'sid', 'pin')), loc)
    check('connect 302 has Referrer-Policy no-referrer', r.headers.get('referrer-policy') == 'no-referrer', dict(r.headers))

    # 1. concurrent double exchange x10 -> exactly one 200
    rs = await asyncio.gather(*[T.server().post('/api/rapid-fire/exchange', json={'code': code, 'verifier': v, 'return_to': RET}) for _ in range(10)])
    sc = [x.status_code for x in rs]
    check('10 concurrent exchanges of one code: exactly one 200, nine 400', sc.count(200) == 1 and sc.count(400) == 9, sc)
    ok = next(x for x in rs if x.status_code == 200)
    print('RAW exchange body:', ok.text[:300])
    link_a = body(ok)['link']
    check('exchange returns display name, not phone in name', body(ok)['student']['name'] == 'TEST_Zebulon', ok.text)
    check('only one link row created by the race', await H.TDB.tejas_rf_links.count_documents({'user_id': a['id']}) == 1)
    check('exchange 200 headers: Cache-Control no-store', 'no-store' in ok.headers.get('cache-control', ''), dict(ok.headers))
    bad = next(x for x in rs if x.status_code == 400)
    check('exchange 400 headers: Cache-Control no-store', 'no-store' in bad.headers.get('cache-control', ''), dict(bad.headers))

    # check headers
    r = await s.post('/api/rapid-fire/check', json={'links': [link_a]})
    check('check 200 headers: no-store', r.status_code == 200 and 'no-store' in r.headers.get('cache-control', ''), dict(r.headers))
    r = await T.server('').post('/api/rapid-fire/check', json={'links': [link_a]})
    check('check 403 headers: no-store', r.status_code == 403 and 'no-store' in r.headers.get('cache-control', ''), dict(r.headers))

    # 2. exchange after the website session expired -> 400
    v2, ch2 = T.pkce()
    _, code2 = await code_for(ca, ch2)
    sid = (await H.TDB.tejas_rf_codes.find_one({'_id': T.sha(code2)}))['sid']
    real_exp = (await H.TDB.tejas_sessions.find_one({'id': sid}))['expires_at']
    await H.TDB.tejas_sessions.update_one({'id': sid}, {'$set': {'expires_at': datetime.now(timezone.utc) - timedelta(seconds=5)}})
    r = await s.post('/api/rapid-fire/exchange', json={'code': code2, 'verifier': v2, 'return_to': RET})
    check('exchange after website session expired: 400', r.status_code == 400, r.text)
    check('check of a link whose session expired: false', await T.alive(link_a) == {link_a: False})
    await H.TDB.tejas_sessions.update_one({'id': sid}, {'$set': {'expires_at': real_exp}})
    check('ended link never comes back true after session restored', await T.alive(link_a) == {link_a: False})

    # 3. pin_version bumped directly in DB -> check false
    cb, b = await T.student('+919822200002')
    link_b, _ = await T.link_for(cb)
    check('fresh link for B is true', link_b and await T.alive(link_b) == {link_b: True}, link_b)
    await H.TDB.tejas_phone_profiles.update_one({'id': b['id']}, {'$inc': {'pin_version': 1}})
    check('after pin_version bump in DB: check false', await T.alive(link_b) == {link_b: False})

    # 4. return_to variants -> 400
    anon = client()
    for label, rt in [('trailing slash', RET + '/'), ('http scheme', RET.replace('https://', 'http://')),
                      ('uppercase host', RET.replace('jeelive-mobile.emergent.host', 'JEELIVE-MOBILE.EMERGENT.HOST')),
                      ('fragment', RET + '#x'), ('userinfo', RET.replace('https://', 'https://evil@'))]:
        r = await T.connect(anon, ch, return_to=rt)
        check(f'connect return_to {label}: 400', r.status_code == 400, (r.status_code, r.headers.get('location')))

    # 5. state 129 chars / challenge '=' padding -> 400 (contract: 400 = bad state / challenge)
    r = await T.connect(anon, ch, state='a' * 129)
    check('state with 129 chars: 400', r.status_code == 400, (r.status_code, r.text[:200]))
    r = await T.connect(anon, ch, state='a' * 128)
    check('state with 128 chars: 302 (boundary ok)', r.status_code == 302, r.status_code)
    r = await T.connect(anon, ch + '=')
    check("challenge 43 + '=' padding (44 chars): 400", r.status_code == 400, (r.status_code, r.text[:200]))
    r = await T.connect(anon, ch[:42] + '=')
    check("challenge 42 + '=' (43 chars): 400", r.status_code == 400, (r.status_code, r.text[:200]))
    r = await T.connect(anon, ch, state='state-0123456789abc=')
    check("state with '=': 400", r.status_code == 400, r.status_code)

    # 6/7. strict contracts
    r = await s.post('/api/rapid-fire/check', json={'links': []})
    check('check with 0 links: 422', r.status_code == 422, (r.status_code, r.text[:200]))
    v3, ch3 = T.pkce()
    _, code3 = await code_for(cb, ch3)   # B's session still has pin_version mismatch -> new sign-in needed; use C
    cc, c_ = await T.student('+919822200003')
    _, code3 = await code_for(cc, ch3)
    r = await s.post('/api/rapid-fire/exchange', json={'code': code3, 'verifier': v3, 'return_to': RET, 'extra': 1})
    check('exchange with extra field: 422', r.status_code == 422, (r.status_code, r.text[:200]))
    r = await s.post('/api/rapid-fire/check', json={'links': [link_a], 'x': 1})
    check('check with extra field: 422', r.status_code == 422, r.status_code)
    r = await s.post('/api/rapid-fire/check', json={'links': 'abc'})
    check('check with links as string: 422', r.status_code == 422, r.status_code)
    r = await s.post('/api/rapid-fire/check', json={'links': [123]})
    check('check with non-string id: 422', r.status_code == 422, r.status_code)
    r = await s.post('/api/rapid-fire/check', json={'links': [secrets.token_urlsafe(32) for _ in range(500)]})
    check('check with exactly 500 ids: 200 (under 32KB limit)', r.status_code == 200 and len(body(r)['links']) == 500, (r.status_code, r.text[:200]))
    r = await s.post('/api/rapid-fire/check', json={'links': ['x' * 60] * 500})
    check('check with 500 malformed ids: never 500 (200 all false, or 413/422)', r.status_code in (413, 422)
          or (r.status_code == 200 and not any(body(r)['links'].values())), r.status_code)
    r = await s.post('/api/rapid-fire/check', json={'links': [secrets.token_urlsafe(48) * 3 for _ in range(500)]})
    check('check body above 32KB: 413', r.status_code == 413, r.status_code)

    # 8. key that is a prefix of the real key / key + suffix / lowercased
    for label, k in [('prefix', T.KEY[:-1]), ('key+suffix', T.KEY + 'x'), ('24-char prefix', T.KEY[:24])]:
        r1 = await T.server(k).post('/api/rapid-fire/exchange', json={'code': code3, 'verifier': v3, 'return_to': RET})
        r2 = await T.server(k).post('/api/rapid-fire/check', json={'links': [link_a]})
        check(f'X-JL-Relay {label}: 403 on exchange and check', r1.status_code == 403 and r2.status_code == 403, (r1.status_code, r2.status_code))
    r = await s.post('/api/rapid-fire/exchange', json={'code': code3, 'verifier': v3, 'return_to': RET})
    check('code not spent by the wrong-key tries: 200 after', r.status_code == 200, r.text)
    link_c = body(r)['link']

    # 9. logout with only the refresh cookie still ends the link
    cc.cookies.delete('access_token')
    T.PUSHES.clear()
    r = await cc.post('/api/auth/logout')
    await T.settle()
    check('logout with only refresh cookie: 200 and the link ends', r.status_code == 200 and await T.alive(link_c) == {link_c: False}, r.text)
    check('...and Rapid Fire is told signed_out', T.PUSHES == [{'links_sha256': [T.sha(link_c)], 'reason': 'signed_out'}], T.PUSHES)

    # extras: code minted, then student signs out before the swap -> 400
    cd, _ = await T.student('+919822200004')
    v4, ch4 = T.pkce()
    _, code4 = await code_for(cd, ch4)
    await cd.post('/api/auth/logout')
    r = await s.post('/api/rapid-fire/exchange', json={'code': code4, 'verifier': v4, 'return_to': RET})
    check('code minted, then website sign-out, then swap: 400', r.status_code == 400, r.text)
    # owner with prompt=signup -> guest
    check('owner + prompt=signup: guest', T.where(await T.connect(own, ch, 'signup'))[2].get('guest') == '1')
    # owner switch with extra field / non-bool -> 422 ; state endpoint public
    check('switch with string on: 422 (strict)', (await own.put('/api/admin/rapid-fire', json={'on': 'true'})).status_code == 422)
    check('switch still Off', body(await anon.get('/api/rapid-fire/state')) == {'one_sign_in': False})


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('completed without exception', False, repr(e))
    finally:
        R.httpx = httpx
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in B.RESULTS if not r[1]]
        print('dropped', H.TEST_DB)
        print(f'TOTAL {len(B.RESULTS)} PASS {len(B.RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
