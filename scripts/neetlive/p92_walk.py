"""TEST-ONLY Phase 92 (pocket V / JRN-433): proves a CSS change is invisible.
The SAME disposable backend and data (p92_weight.own_backend: its own DB, its own 180-question TEST mock; never the preview's data) serve two
production builds in turn: BEFORE (default /tmp/p92_build_before) and AFTER (default /tmp/p92_build_after), through the same-origin proxy.
Every screen: widths 340 / 390 / 1440 × light / dark, as a signed-out visitor, the tool's student (home, hub, set, player on an in-progress
attempt, result of a submitted one ...) and the tool's owner (Super Admin, Studio).
Per screen and build: a viewport screenshot, plus a hash of EVERY visible element's full computed style, properties sorted (keyed by its DOM
path; script / style / link tags are left out, and so are width / height; animations and transitions are frozen the same way on both sides, the
page clock is fixed to the same instant on both sides, and a screen is read once its element count has settled).
PASS when every screen has the same elements and every element's computed style is identical. Differences are listed per property.
Run: cd /app/backend && python ../scripts/neetlive/p92_walk.py [--before DIR --after DIR] [--quick]   → memory/neetlive/WALK_P92.json"""
import asyncio, json, os, sys, time, uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p92_weight as W  # noqa: E402  (sets the disposable DB name and the site before anything imports the app)

BEFORE = sys.argv[sys.argv.index('--before') + 1] if '--before' in sys.argv else '/tmp/p92_build_before'
AFTER = sys.argv[sys.argv.index('--after') + 1] if '--after' in sys.argv else '/tmp/p92_build_after'
SHOTS = '/tmp/p92_walk'
WIDTHS = [(340, 760), (390, 844), (1440, 900)]
THEMES = ['light', 'dark']
CLOCK = [None]
FREEZE = '*,*::before,*::after{animation-duration:0s!important;animation-delay:0s!important;transition-duration:0s!important;transition-delay:0s!important;caret-color:transparent!important}'
DUMP = """(full) => {
  const skip = new Set(['width','height','inline-size','block-size','min-inline-size','min-block-size','perspective-origin','transform-origin']);
  const out = {}; const els = [...document.body.querySelectorAll('*')].filter(e => !['SCRIPT','STYLE','LINK','META','NOSCRIPT','TEMPLATE','IFRAME'].includes(e.tagName)); let n = 0;
  const vis = (c) => [...c].filter(x => !['SCRIPT','STYLE','LINK','META','NOSCRIPT','TEMPLATE','IFRAME'].includes(x.tagName));
  const path = (e) => { const p = []; while (e && e !== document.body) { const i = e.parentElement ? vis(e.parentElement.children).indexOf(e) : 0; p.push(e.tagName.toLowerCase() + i); e = e.parentElement; } return p.reverse().join('/'); };
  for (const e of els) {
    if (++n > 6000) break;
    const cs = getComputedStyle(e); const parts = [];
    for (let i = 0; i < cs.length; i++) { const k = cs[i]; if (!skip.has(k)) parts.push(k + ':' + cs.getPropertyValue(k)); }
    for (const pe of ['::before', '::after']) { const c2 = getComputedStyle(e, pe); if (c2.content && c2.content !== 'none' && c2.content !== 'normal') { for (let i = 0; i < c2.length; i++) { const k = c2[i]; if (!skip.has(k)) parts.push(pe + k + ':' + c2.getPropertyValue(k)); } } }
    parts.sort(); const s = parts.join(';');
    if (full) { if (full.includes(path(e))) out[path(e)] = parts; continue; }
    let h = 0; for (let i = 0; i < s.length; i++) { h = (h * 31 + s.charCodeAt(i)) | 0; }
    out[path(e)] = h;
  }
  return out;
}"""


async def setup(br):
    """The tool's student (a submitted attempt for the result, then an in-progress one for the player) and its owner, all in the disposable DB."""
    import bcrypt
    from book_publishing_iso170 import H
    em, pw = f'p92-owner-{uuid.uuid4().hex[:6]}@example.com', 'P92!' + uuid.uuid4().hex[:12]
    await H.TDB.tejas_users.insert_one({'id': str(uuid.uuid4()), 'name': 'P92 Owner', 'email': em, 'role': 'owner', 'credential_generation': 0,
                                        'password_hash': bcrypt.hashpw(pw.encode(), bcrypt.gensalt(4)).decode(), 'created_at': time.time()})
    base = f'http://127.0.0.1:{W.PORT}'
    stu = await br.new_context(base_url=base)
    r = await stu.request.post('/api/auth/phone/signup', data={**W.STUDENT, 'confirm_pin': W.STUDENT['pin']}); assert r.status == 200, await r.text()
    async def start():
        await stu.request.post(f'/api/sets/{W.MOCK}/preflight', data={})
        j = await (await stu.request.post(f'/api/sets/{W.MOCK}/start', data={'start_key': 'p92w-' + uuid.uuid4().hex[:8], 'device_checked': True})).json()
        return (j.get('data') or j).get('id')
    done = await start()
    j = await (await stu.request.get(f'/api/attempts/{done}')).json()
    qs = (j.get('data') or j).get('questions') or []
    for k, q in enumerate(qs[:30]):
        await stu.request.put(f'/api/attempts/{done}/answers/{q["id"]}', data={'value': 'ABCD'[k % 4], 'revision': 1, 'request_id': str(uuid.uuid4())})
    await stu.request.post(f'/api/attempts/{done}/submit', data={'manual': True})
    for _ in range(90):
        if (await stu.request.get(f'/api/attempts/{done}/results')).status == 200:
            break
        await asyncio.sleep(1)
    live = await start()
    own = await br.new_context(base_url=base)
    r = await own.request.post('/api/auth/login', data={'email': em, 'password': pw}); assert r.status == 200, await r.text()
    sto, oso = await stu.storage_state(), await own.storage_state()
    await stu.close(); await own.close()
    return sto, oso, done, live


def screens(done, live):
    pub = ['/', '/login', '/signup', '/guides', '/neet-ug/pyq', '/privacy', '/contact', '/nope-404']
    stu = ['/home', '/exams', '/exams/neet-ug', '/exams/neet-ug/mocks', '/my-tests', '/profile', '/series/all-india-neet', f'/sets/{W.MOCK}',
           f'/attempts/{live}', f'/results/{done}', '/rank', '/book-series', '/mission', '/competitions']
    own = ['/super-admin', '/super-admin/uploads', '/studio']
    if '--quick' in sys.argv:
        pub, stu, own = pub[:2], stu[:3] + stu[8:10], own[:1]
    return [('pub', p) for p in pub] + [('stu', p) for p in stu] + [('own', p) for p in own]


async def shoot(br, states, who, path, w, h, theme, side, full=None):
    ctx = await br.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 800, has_touch=w < 800, storage_state=states.get(who),
                               reduced_motion='reduce', color_scheme=theme)
    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    await ctx.clock.set_fixed_time(CLOCK[0])   # the same instant on both sides: timers and 'x min ago' read the same
    pg = await ctx.new_page()
    await pg.goto(f'http://127.0.0.1:{W.PORT}{path}', wait_until='load', timeout=90000)
    try:
        await pg.wait_for_load_state('networkidle', timeout=15000)
    except Exception:  # noqa: BLE001
        pass
    await pg.add_style_tag(content=FREEZE)
    last, same = -1, 0
    for _ in range(30):   # the screen is settled when its element count holds for 3 checks in a row
        n = await pg.evaluate('document.body.querySelectorAll("*").length')
        same = same + 1 if n == last else 0
        last = n
        if same >= 3:
            break
        await pg.wait_for_timeout(400)
    await pg.evaluate("document.fonts && document.fonts.ready")
    await pg.wait_for_timeout(700)
    name = f"{who}{path.replace('/', '_')[:60]}_{w}_{theme}"
    if full is None:
        os.makedirs(f'{SHOTS}/{side}', exist_ok=True)
        await pg.screenshot(path=f'{SHOTS}/{side}/{name}.png')
    res = await pg.evaluate(DUMP, full)
    landed = await pg.evaluate('location.pathname')
    await ctx.close()
    return name, landed, res


def pixel_diff(name):
    from PIL import Image, ImageChops
    a, b = Image.open(f'{SHOTS}/before/{name}.png').convert('RGB'), Image.open(f'{SHOTS}/after/{name}.png').convert('RGB')
    if a.size != b.size:
        return -1
    d = ImageChops.difference(a, b).convert('L').point(lambda v: 255 if v > 16 else 0)
    return sum(d.histogram()[255:])


async def main():
    from playwright.async_api import async_playwright
    H, proc = await W.own_backend()
    srv = W.ThreadingHTTPServer(('127.0.0.1', W.PORT), W.Proxy)
    srv.handle_error = lambda *a: None   # a browser closing a socket early is not an error here
    W.threading.Thread(target=srv.serve_forever, daemon=True).start()
    out = {'before': BEFORE, 'after': AFTER, 'screens': {}, 'widths': [w for w, _ in WIDTHS], 'themes': THEMES}
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()
            sto, oso, done, live = await setup(br)
            import datetime; CLOCK[0] = datetime.datetime.fromtimestamp(time.time() + 60, datetime.timezone.utc)
            states = {'pub': None, 'stu': sto, 'own': oso}
            plan = [(who, path, w, h, t) for who, path in screens(done, live) for w, h in WIDTHS for t in THEMES]
            got = {}
            W.BUILD = BEFORE   # warm-up, not recorded: the first read of a result builds its analysis on the server
            for who, path in screens(done, live):
                await shoot(br, states, who, path, 390, 844, 'light', 'warm', full=[])
            for side, build in (('before', BEFORE), ('after', AFTER)):
                W.BUILD = build
                for who, path, w, h, t in plan:
                    name, landed, res = await shoot(br, states, who, path, w, h, t, side)
                    got.setdefault(name, {})[side] = (landed, res, (who, path, w, h, t))
                print(side, 'screens', len(plan))
            bad = 0
            for name, s in got.items():
                (la, ra, key), (lb, rb, _) = s['before'], s['after']
                miss = sorted(set(ra) ^ set(rb))
                diff = sorted(k for k in set(ra) & set(rb) if ra[k] != rb[k])
                row = {'landed': [la, lb], 'elements': [len(ra), len(rb)], 'structure_diff': len(miss), 'style_diff': len(diff), 'pixels_changed': pixel_diff(name)}
                if diff:   # name the properties that differ (first 5 elements)
                    paths = diff[:5]
                    W.BUILD = BEFORE; fa = (await shoot(br, states, *key, 'before', full=paths))[2]
                    W.BUILD = AFTER; fb = (await shoot(br, states, *key, 'after', full=paths))[2]
                    row['props'] = {k: sorted(set(fa.get(k, [])) ^ set(fb.get(k, [])))[:12] for k in paths}
                if miss:
                    row['structure_paths'] = miss[:5]
                if la != lb or miss or diff:
                    bad += 1
                out['screens'][name] = row
            await br.close()
    finally:
        proc.terminate(); proc.wait(10)
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('disposable DB dropped', H.TEST_DB)
    out['total'], out['identical'] = len(out['screens']), len(out['screens']) - bad
    json.dump(out, open('/app/memory/neetlive/WALK_P92.json', 'w'), indent=1)
    for n, r in out['screens'].items():
        if r['style_diff'] or r['structure_diff'] or r['landed'][0] != r['landed'][1]:
            print('DIFF', n, {k: v for k, v in r.items() if k != 'props'}, json.dumps(r.get('props', {}))[:600])
    print(f"WALK P92 screens {out['total']} identical {out['identical']} · {'PASS' if not bad else 'FAIL'}")


if __name__ == '__main__':
    asyncio.run(main())
