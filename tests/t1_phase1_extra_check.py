# T1 (Dec 2026) extra Phase 1 checks on made-up papers fx-p1-g..n that live ONLY inside this browser (Playwright route).
# Signed in as TEST 9000004282; every other non-GET to /api/jl outside /auth is stopped (418) and listed.
#   G. Save refused 409, re-read: deadline moved EARLIER (still future), answer mismatch -> clock jumps earlier + conflict box (as before)
#   H. Save refused 409, re-read: deadline EARLIER (still future), answer matches -> clock jumps earlier, no conflict box
#   I. At 00:00 the read says status completed -> result route, no submit POST
#   J. At 00:00 the read returns a malformed body (no deadline/server_now) -> submits as before
#   K. Untimed paper (no deadline) -> never auto-submits, no Time's up
#   L. Get-ready paper (ready_until in future) -> get-ready screen, Begin works, timer runs
#   M. At 00:00 the read gets 500 twice, then the website says more time -> no submit, paper opens again
import asyncio, json, os, re, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/t1_phase1_extra"
OK, BAD, blocked = [], [], []
tid = lambda t: f'[data-testid="{t}"]'

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

QS = [{"id": f"p1q{n}", "number": n, "subject": s, "type": "mcq", "text": f"Fixture question {n}: which option is correct?",
       "options": {"A": "1", "B": "2", "C": "3", "D": "4"}, "asset_count": 0}
      for n, s in [(1, "Physics"), (2, "Physics"), (3, "Chemistry")]]

class Paper:
    def __init__(self, pid, ends_in):
        self.pid = pid
        self.deadline = None if ends_in is None else int(time.time()) + ends_in
        self.log, self.answers = [], {}
        self.refuse_put = None      # None | "mismatch" | "match"
        self.status = "active"
        self.malformed = False
        self.fail_gets = 0          # next N GETs answer 500
        self.ready_until = None
    def body(self):
        if self.malformed:
            return {"id": self.pid, "title": "Fixture paper " + self.pid, "status": "active", "answers": self.answers, "questions": QS}
        b = {"id": self.pid, "title": "Fixture paper " + self.pid, "status": self.status, "server_now": time.time(),
             "deadline": self.deadline, "rules": {"correct": 4, "wrong": -1}, "answers": self.answers, "visited": [], "questions": QS}
        if self.ready_until: b["ready_until"] = self.ready_until
        return b
    def count(self, kind):
        return sum(1 for k, _ in self.log if k == kind)

async def handler(route, paper):
    r = route.request
    u = r.url.split("?")[0]
    root = "/attempts/" + paper.pid
    if r.method == "GET" and u.endswith(root):
        if paper.fail_gets > 0:
            paper.fail_gets -= 1
            paper.log.append(("get-500", time.time()))
            await route.fulfill(status=500, content_type="application/json", body=json.dumps({"detail": "busy"})); return
        paper.log.append(("get", time.time()))
        await route.fulfill(status=200, content_type="application/json", body=json.dumps(paper.body())); return
    if r.method == "POST" and u.endswith(root + "/submit"):
        paper.log.append(("submit", time.time()))
        await route.fulfill(status=200, content_type="application/json", body=json.dumps({"id": paper.pid, "status": "completed"})); return
    if r.method == "POST" and u.endswith(root + "/begin"):
        paper.log.append(("begin", time.time()))
        paper.ready_until = None
        paper.deadline = int(time.time()) + 300
        await route.fulfill(status=200, content_type="application/json", body=json.dumps({"ready_until": None, "deadline": paper.deadline, "server_now": time.time()})); return
    if r.method == "POST" and u.endswith(root + "/visit"):
        body = json.loads(r.post_data or "{}")
        await route.fulfill(status=200, content_type="application/json", body=json.dumps({"visited": [body.get("question_id")]})); return
    if r.method == "PUT" and (root + "/answers/") in u:
        body = json.loads(r.post_data or "{}")
        paper.log.append(("put", time.time()))
        qid = u.rsplit("/", 1)[1]
        acc = {"value": body.get("value", ""), "marked": body.get("marked", False), "revision": body.get("revision", 1), "request_id": body.get("request_id")}
        if paper.refuse_put == "match":
            paper.answers[qid] = acc
        if paper.refuse_put:
            await route.fulfill(status=409, content_type="application/json", body=json.dumps({"detail": "Answer refused."})); return
        paper.answers[qid] = acc
        await route.fulfill(status=200, content_type="application/json", body=json.dumps({"accepted": acc, "current_revision": acc["revision"], "server_now": time.time()})); return
    if r.method == "GET":
        await route.fulfill(status=404, content_type="application/json", body=json.dumps({"detail": "Not found"})); return
    await route.fulfill(status=200, content_type="application/json", body="{}")

async def clock(page):
    t = await page.locator(tid("player-timer")).inner_text()
    s = 0
    for x in [int(x) for x in re.findall(r"\d+", t)]: s = s * 60 + x
    return s

async def visible(page, t):
    return await page.locator(tid(t)).count() > 0 and await page.locator(tid(t)).first.is_visible()

async def wait_for(cond, timeout):
    end = time.time() + timeout
    while time.time() < end:
        if await cond(): return True
        await asyncio.sleep(0.25)
    return False

def counted(paper, kind, n):
    async def c(): return paper.count(kind) >= n
    return c

async def open_paper(ctx, paper, errors, wait_sel="player-option-A"):
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errors.append(f"{paper.pid}: {e}"))
    await page.route("**/attempts/" + paper.pid + "**", lambda route: handler(route, paper))
    await page.goto(BASE + "/attempt/" + paper.pid)
    await page.wait_for_selector(tid(wait_sel), timeout=60000)
    return page

async def run(name, fn):
    try:
        await fn()
    except Exception as e:
        check(f"{name}: scenario ran without exception", False, e)

async def main():
    os.makedirs(OUT, exist_ok=True)
    errors = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1)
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

        async def G():
            P = Paper("fx-p1-g", 900)
            page = await open_paper(ctx, P, errors)
            await asyncio.sleep(1)
            P.deadline = int(time.time()) + 200
            P.refuse_put = "mismatch"
            await page.click(tid("player-option-B"))
            check("G: refused save re-reads the paper", await wait_for(counted(P, "get", 2), 10), P.log)
            check("G: conflict box shows (still time, answer differs)", await wait_for(lambda: visible(page, "player-conflict"), 8))
            await asyncio.sleep(1.5)
            left = await clock(page)
            check("G: clock jumps to the EARLIER website end time", 180 <= left <= 200, left)
            check("G: no Time's up, no submit", not await visible(page, "player-time-up") and P.count("submit") == 0, P.log)
            await page.screenshot(path=f"{OUT}/g_earlier_conflict.png")
            await page.close()

        async def H():
            P = Paper("fx-p1-h", 900)
            page = await open_paper(ctx, P, errors)
            await asyncio.sleep(1)
            P.deadline = int(time.time()) + 200
            P.refuse_put = "match"
            await page.click(tid("player-option-C"))
            check("H: refused save re-reads the paper", await wait_for(counted(P, "get", 2), 10), P.log)
            await asyncio.sleep(2)
            check("H: no conflict box (website has this answer)", not await visible(page, "player-conflict"))
            left = await clock(page)
            check("H: clock jumps to the EARLIER website end time", 180 <= left <= 200, left)
            await page.close()

        async def I():
            P = Paper("fx-p1-i", 8)
            page = await open_paper(ctx, P, errors)
            P.status = "completed"
            ok = await wait_for(lambda: asyncio.sleep(0, "/result/" in page.url), 30)
            check("I: completed at the 00:00 read -> result route opens", ok, page.url)
            check("I: no submit POST", P.count("submit") == 0, P.log)
            await page.close()

        async def J():
            P = Paper("fx-p1-j", 8)
            page = await open_paper(ctx, P, errors)
            P.malformed = True
            check("J: malformed read at 00:00 -> submit goes as before", await wait_for(counted(P, "submit", 1), 30), P.log)
            await asyncio.sleep(2)
            check("J: only one submit", P.count("submit") == 1, P.log)
            await page.close()

        async def K():
            P = Paper("fx-p1-k", None)
            page = await open_paper(ctx, P, errors)
            await asyncio.sleep(15)
            check("K: untimed paper never auto-submits", P.count("submit") == 0, P.log)
            check("K: untimed paper shows no Time's up", not await visible(page, "player-time-up"))
            await page.click(tid("player-option-A"))
            check("K: answers still save", await wait_for(counted(P, "put", 1), 8), P.log)
            await page.screenshot(path=f"{OUT}/k_untimed.png")
            await page.close()

        async def L():
            P = Paper("fx-p1-l", 300)
            P.ready_until = time.time() + 50
            page = await open_paper(ctx, P, errors, wait_sel="get-ready-screen")
            check("L: get-ready screen shows", await visible(page, "get-ready-screen"))
            await page.wait_for_selector(tid("get-ready-begin") + ':not([aria-disabled="true"])', timeout=20000)
            await page.screenshot(path=f"{OUT}/l_get_ready.png")
            await page.click(tid("get-ready-begin"))
            check("L: Begin posts /begin", await wait_for(counted(P, "begin", 1), 8), P.log)
            check("L: player opens after Begin", await wait_for(lambda: visible(page, "player-option-A"), 10))
            await asyncio.sleep(1.5)
            left = await clock(page)
            check("L: timer runs on the begin deadline", 280 <= left <= 300, left)
            await page.close()

        async def M():
            P = Paper("fx-p1-m", 8)
            page = await open_paper(ctx, P, errors)
            P.fail_gets = 2
            check("M: Time's up shows", await wait_for(lambda: visible(page, "player-time-up"), 20))
            check("M: two 500 reads", await wait_for(counted(P, "get-500", 2), 40), P.log)
            check("M: no submit while website busy", P.count("submit") == 0, P.log)
            P.deadline = int(time.time()) + 150
            check("M: after busy, more time -> paper opens again", await wait_for(lambda: asyncio.sleep(0, P.count("get") >= 2), 40) and await wait_for(lambda: _gone(page), 5), P.log)
            check("M: still no submit", P.count("submit") == 0, P.log)
            await page.close()

        await asyncio.gather(run("G", G), run("H", H), run("I", I), run("J", J))
        await asyncio.gather(run("K", K), run("L", L), run("M", M))
        await b.close()
    check("no page errors", not errors, errors[:3])
    check("nothing written to the website", not blocked, blocked[:5])
    print(f"\n{len(OK)} passed, {len(BAD)} failed", flush=True)

async def _gone(page):
    return await page.locator(tid("player-time-up")).count() == 0

asyncio.run(main())
