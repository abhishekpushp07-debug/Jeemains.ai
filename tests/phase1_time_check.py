# Phase 1 (2 Dec 2026): before every automatic submit at 00:00 the phone reads the paper once more and the website's
# clock decides. Played on a made-up paper (fx-p1-*) that lives only inside this check: the website never sees it.
# Signed in as TEST 9000004282; every non-GET to the real website outside /auth is stopped (418) and listed.
#   A. Time moved on the website  -> "Time's up" shows (as today), then no submit, the clock runs on, the paper opens.
#   B. Time really over            -> one read, then the submit, in that order.
#   C. No line when it reads       -> no submit while offline; the submit goes once the line is back.
#   D. A try on its way            -> a new end time arriving meanwhile ends it: no submit.
#   E. Manual Submit               -> as before: straight to the submit, no extra read.
#   F. Save refused, paper re-read -> the new end time is taken; over on the website: Time's up, no "another device" box.
import asyncio, json, os, re, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/phase1_time"
OK, BAD, blocked = [], [], []
tid = lambda t: f'[data-testid="{t}"]'

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""), flush=True)

QS = [{"id": f"p1q{n}", "number": n, "subject": s, "type": "mcq", "text": f"Fixture question {n}: which option is correct?",
       "options": {"A": "1", "B": "2", "C": "3", "D": "4"}, "asset_count": 0}
      for n, s in [(1, "Physics"), (2, "Physics"), (3, "Chemistry")]]

class Paper:
    """One made-up paper: its end time is what the 'website' says right now; every call is written down."""
    def __init__(self, pid, ends_in):
        self.pid, self.deadline = pid, int(time.time()) + ends_in
        self.log, self.offline, self.slow_next, self.answers = [], False, False, {}
        self.refuse_put = self.refuse_get = False
    def body(self):
        return {"id": self.pid, "title": "Fixture paper " + self.pid, "status": "active", "server_now": time.time(),
                "deadline": self.deadline, "rules": {"correct": 4, "wrong": -1}, "answers": self.answers, "visited": [], "questions": QS}
    def count(self, kind):
        return sum(1 for k, _ in self.log if k == kind)

async def handler(route, paper):
    r = route.request
    u = r.url.split("?")[0]
    root = "/attempts/" + paper.pid
    if r.method == "GET" and u.endswith(root):
        if paper.offline:
            paper.log.append(("get-offline", time.time())); await route.abort(); return
        if paper.refuse_get:
            paper.log.append(("get-refused", time.time()))
            await route.fulfill(status=404, content_type="application/json", body=json.dumps({"detail": "Not found"})); return
        snap = json.dumps(paper.body())
        paper.log.append(("get", time.time()))
        if paper.slow_next:
            paper.slow_next = False
            paper.log.append(("slow-start", time.time()))
            await asyncio.sleep(3.5)
        await route.fulfill(status=200, content_type="application/json", body=snap); return
    if r.method == "POST" and u.endswith(root + "/submit"):
        paper.log.append(("submit", time.time()))
        await route.fulfill(status=200, content_type="application/json", body=json.dumps({"id": paper.pid, "status": "completed"})); return
    if r.method == "POST" and u.endswith(root + "/visit"):
        body = json.loads(r.post_data or "{}")
        await route.fulfill(status=200, content_type="application/json", body=json.dumps({"visited": [body.get("question_id")]})); return
    if r.method == "PUT" and (root + "/answers/") in u:
        body = json.loads(r.post_data or "{}")
        paper.log.append(("put", time.time()))
        if paper.refuse_put:
            await route.fulfill(status=409, content_type="application/json", body=json.dumps({"detail": "Answer refused."})); return
        qid = u.rsplit("/", 1)[1]
        acc = {"value": body.get("value", ""), "marked": body.get("marked", False), "revision": body.get("revision", 1), "request_id": body.get("request_id")}
        paper.answers[qid] = acc
        await route.fulfill(status=200, content_type="application/json", body=json.dumps({"accepted": acc, "current_revision": acc["revision"], "server_now": time.time()})); return
    if r.method == "GET":
        await route.fulfill(status=404, content_type="application/json", body=json.dumps({"detail": "Not found"})); return
    await route.fulfill(status=200, content_type="application/json", body="{}")

async def clock(page):
    t = await page.locator(tid("player-timer")).inner_text()
    parts = [int(x) for x in re.findall(r"\d+", t)]
    s = 0
    for x in parts: s = s * 60 + x
    return s

async def visible(page, t):
    return await page.locator(tid(t)).count() > 0 and await page.locator(tid(t)).first.is_visible()

async def wait_for(cond, timeout):
    end = time.time() + timeout
    while time.time() < end:
        if await cond(): return True
        await asyncio.sleep(0.25)
    return False

async def open_paper(ctx, paper, errors):
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.route("**/attempts/" + paper.pid + "**", lambda route: handler(route, paper))
    await page.goto(BASE + "/attempt/" + paper.pid)
    await page.wait_for_selector(tid("player-timer"), timeout=60000)
    await page.wait_for_selector(tid("player-option-A"), timeout=30000)
    return page

async def main():
    os.makedirs(OUT, exist_ok=True)
    errors = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        await page.close()

        # A. The website moved the end time while the paper is open here.
        A = Paper("fx-p1-a", 9)
        page = await open_paper(ctx, A, errors)
        loads = A.count("get")
        A.deadline = int(time.time()) + 150
        check("A: Time's up shows at 00:00, as today", await wait_for(lambda: visible(page, "player-time-up"), 20))
        await page.screenshot(path=f"{OUT}/a_times_up.png")
        check("A: then the paper is read once more", await wait_for(lambda: asyncio.sleep(0, A.count("get") > loads), 15), A.log)
        check("A: Time's up goes, the paper opens again", await wait_for(lambda: _gone(page), 6))
        await asyncio.sleep(1.5)
        left = await clock(page)
        check("A: the clock runs to the website's new end time", 120 <= left <= 150, left)
        check("A: no submit", A.count("submit") == 0, A.log)
        check("A: options can be tapped again", await page.locator(tid("player-option-A")).get_attribute("aria-disabled") != "true")
        await page.click(tid("player-option-A"))
        check("A: an answer saves again", await wait_for(lambda: asyncio.sleep(0, A.count("put") >= 1), 8))
        await page.screenshot(path=f"{OUT}/a_open_again.png")
        await page.close()

        # B. Time really over on the website: one read, then the submit.
        B = Paper("fx-p1-b", 8)
        page = await open_paper(ctx, B, errors)
        loads = B.count("get")
        check("B: submit goes after 00:00", await wait_for(lambda: asyncio.sleep(0, B.count("submit") == 1), 30), B.log)
        kinds = [k for k, _ in B.log]
        at = kinds.index("submit")
        check("B: the paper was read right before the submit", kinds[:at].count("get") == loads + 1 and kinds[at - 1] == "get", kinds)
        await asyncio.sleep(2)
        check("B: only one submit", B.count("submit") == 1, kinds)
        await page.close()

        # C. No line at the read: no submit while offline, the submit once the line is back.
        C = Paper("fx-p1-c", 8)
        page = await open_paper(ctx, C, errors)
        C.offline = True
        check("C: Time's up shows", await wait_for(lambda: visible(page, "player-time-up"), 20))
        check("C: two reads tried offline", await wait_for(lambda: asyncio.sleep(0, C.count("get-offline") >= 2), 40), C.log)
        check("C: no submit while offline", C.count("submit") == 0, C.log)
        await page.screenshot(path=f"{OUT}/c_offline.png")
        C.offline = False
        check("C: the submit goes once the line is back", await wait_for(lambda: asyncio.sleep(0, C.count("submit") == 1), 45), C.log)
        await page.close()

        # D. A try on its way: its read is slow and still says "over"; a new end time arrives meanwhile (the app comes back
        # to the front and reads the paper). The old try ends there: no submit.
        D = Paper("fx-p1-d", 8)
        page = await open_paper(ctx, D, errors)
        D.slow_next = True
        check("D: Time's up shows", await wait_for(lambda: visible(page, "player-time-up"), 20))
        check("D: the slow read starts", await wait_for(lambda: asyncio.sleep(0, D.count("slow-start") == 1), 15), D.log)
        D.deadline = int(time.time()) + 150
        await page.evaluate("""() => { const set = v => Object.defineProperty(document, 'visibilityState', { value: v, configurable: true });
          set('hidden'); document.dispatchEvent(new Event('visibilitychange'));
          setTimeout(() => { set('visible'); document.dispatchEvent(new Event('visibilitychange')); }, 300); }""")
        check("D: the paper opens on the new end time", await wait_for(lambda: _gone(page), 10), D.log)
        await asyncio.sleep(5)
        check("D: the old try sent no submit", D.count("submit") == 0, D.log)
        left = await clock(page)
        check("D: clock on the new end time", 120 <= left <= 150, left)
        await page.close()

        # E. Manual Submit: as before, straight to the submit (no extra read of the paper).
        E = Paper("fx-p1-e", 900)
        page = await open_paper(ctx, E, errors)
        await asyncio.sleep(1)
        before = E.count("get")
        await page.click(tid("player-submit-top"))
        await page.wait_for_selector(tid("player-confirm-submit"), timeout=10000)
        await page.click(tid("player-confirm-submit"))
        check("E: manual submit goes", await wait_for(lambda: asyncio.sleep(0, E.count("submit") == 1), 15), E.log)
        ek = [k for k, _ in E.log]
        check("E: no extra read before it", ek[:ek.index("submit")].count("get") == before if "submit" in ek else False, ek)
        await page.close()

        # F. A refused save, the paper read again: its end time (already over on the website) is taken.
        F = Paper("fx-p1-f", 900)
        page = await open_paper(ctx, F, errors)
        await asyncio.sleep(1)
        F.deadline = int(time.time()) - 5
        F.refuse_put = True
        await page.click(tid("player-option-B"))
        check("F: the refused save reads the paper again", await wait_for(lambda: asyncio.sleep(0, F.count("get") >= 2), 10), F.log)
        check("F: Time's up shows from the website's end time", await wait_for(lambda: visible(page, "player-time-up"), 8))
        check("F: no 'another device' box", not await visible(page, "player-conflict"))
        await page.screenshot(path=f"{OUT}/f_time_from_website.png")
        check("F: then the submit", await wait_for(lambda: asyncio.sleep(0, F.count("submit") == 1), 30), F.log)
        await page.close()

        # G. The read at 00:00 refused outright (404, not offline or busy): nothing clear, so the submit goes as before.
        G = Paper("fx-p1-g", 8)
        page = await open_paper(ctx, G, errors)
        G.refuse_get = True
        check("G: refused read -> submit as before", await wait_for(lambda: asyncio.sleep(0, G.count("submit") == 1), 30), G.log)
        gk = [k for k, _ in G.log]
        check("G: the refused read came right before it", "submit" in gk and gk[gk.index("submit") - 1] == "get-refused", gk)
        await page.close()

        await b.close()
    check("no page errors", not errors, errors[:3])
    check("nothing written to the website", not blocked, blocked[:5])
    print(f"\n{len(OK)} passed, {len(BAD)} failed", flush=True)

async def _gone(page):
    return await page.locator(tid("player-time-up")).count() == 0

asyncio.run(main())
