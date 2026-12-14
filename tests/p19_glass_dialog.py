# TEST-ONLY (iteration 369b): question-map drawn colours + glass text worst case (over white AND black) on an open student dialog
# (a2-info popover = role=dialog) and a toast (if the share button raises one), dark + light. Result page is route-mocked.
import asyncio, json, sys
sys.path.insert(0, '/app/tests')
from playwright.async_api import async_playwright
from p18_retest import BASE, AID, mocks
from p19_walk import GLASS


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th in ('dark', 'light'):
            c = await b.new_context(viewport={'width': 390, 'height': 844}, permissions=['clipboard-read', 'clipboard-write'])
            await c.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{th}')}}catch(e){{}}")
            pg = await c.new_page(); await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'}); await mocks(pg, result=True)
            await pg.goto(BASE + f'/results/{AID}', wait_until='domcontentloaded'); await pg.wait_for_timeout(5000)
            q = await pg.evaluate("""()=>{const o={}; for(const k of ['correct','incorrect','skipped']){const e=document.querySelector('.a2-qcell.o-'+k); if(e){const c=getComputedStyle(e); o[k]={bg:c.backgroundColor,border:c.borderColor,style:c.borderStyle}}} return o}""")
            print(th, 'QMAP', json.dumps(q))
            await pg.locator('[data-testid=a2-info-rank]').first.click(); await pg.wait_for_timeout(600)
            g = await pg.evaluate(GLASS); dl = [x for x in g if 'dialog' in x['g'] or 'a2-info-pop' in x['g']]
            print(th, 'DIALOG', len(dl), 'fails', [x for x in dl if x['fail']][:4], 'min', min([min(x['w'], x['b']) for x in dl] or [None]))
            await pg.screenshot(path=f'/tmp/p19_dialog_{th}.jpg', type='jpeg', quality=40)
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
            try:
                await pg.locator('[data-testid=a2-share-scorecard]').first.click(); await pg.wait_for_timeout(1200)
            except Exception as e: print('share click', str(e)[:80])
            n = await pg.locator('[data-sonner-toast]').count()
            if n == 0:  # fall back: a sonner toast via the app's own toaster is not reachable from outside; record
                print(th, 'TOAST none raised by share; dialogs:', await pg.locator('[role=dialog]').count())
                g2 = await pg.evaluate(GLASS); dl2 = [x for x in g2 if 'dialog' in x['g'].lower() or x['g'].startswith('fixed')]
                print(th, 'SHARE-DIALOG glass rows', len(g2), 'fails', [x for x in g2 if x['fail'] and not x['dis']][:4])
            else:
                g2 = await pg.evaluate(GLASS); t = [x for x in g2 if 'toast' in x['g'].lower() or x['g'] == '']
                print(th, 'TOAST', n, json.dumps([x for x in g2 if x['fail']][:4]), 'min', min([min(x['w'], x['b']) for x in g2] or [None]))
                await pg.screenshot(path=f'/tmp/p19_toast_{th}.jpg', type='jpeg', quality=40)
            await c.close()
        await b.close()
asyncio.run(main())
