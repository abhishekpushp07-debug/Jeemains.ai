# Solution Stage A (pockets 1, 3, 4, 5; 4 Dec 2026): the clock and the submit follow the website's pack v7 rules. Nothing
# new shows to a student. Played on made-up papers (fx-sa-*) that live only inside this check: the website never sees
# them. Signed in as TEST 9000004282; every non-GET to the real website outside /auth is stopped (418) and listed.
#   R. A save receipt carries a new end time      -> the clock takes it.
#   V. A visit reply carries a new end time       -> the clock takes it.
#   L. Save refused answer_locked                 -> the website's sentence, no "another device" box, the phone's change
#                                                    goes, the website's answer shows, a mark changed with it is sent alone.
#   O. Save refused solution_open                 -> the sentence, no box, the answer waits on the phone, then goes.
#   K. A refusal carries a new end time           -> the clock takes it.
#   S. 00:00                                      -> the light status read, then the submit with {"auto": true}.
#   N. 00:00 but the website says not_yet_ended   -> no submit, the clock to its end time, the paper continues.
#   M. The student's Submit                       -> {"manual": true}.
import asyncio, json, os, re, sys, time
from playwright.async_api import async_playwright
WIDTH = int(sys.argv[1]) if len(sys.argv) > 1 else 390  # python3 tests/solution_stage_a_check.py [390|340]

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/solution_stage_a"
OK, BAD, blocked = [], [], []
tid = lambda t: f'[data-testid="{t}"]'
LOCKED = 'Is sawaal ka solution dekh liya hai, isliye jawab pakka ho gaya. Sirf "Mark for review" badal sakte hain.'
OPEN = "Ek solution abhi khula hai. Pehle use band kijiye."
EARLY = "Paper ka samay abhi baaki hai, isliye abhi apne-aap submit nahi hua."

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""), flush=True)

QS = [{"id": f"saq{n}", "number": n, "subject": s, "type": "mcq", "text": f"Fixture question {n}: which option is correct?",
       "options": {"A": "1", "B": "2", "C": "3", "D": "4"}, "asset_count": 0}
      for n, s in [(1, "Physics"), (2, "Physics"), (3, "Chemistry")]]

class Paper:
    def __init__(self, pid, ends_in, from_open=False):
        # from_open: the website's end time is counted from the paper's first read (not from when the test made it),
        # so a slow app start under load cannot eat the seconds the case needs (iteration 194).
        self.pid, self.deadline, self.ends_in, self.from_open = pid, time.time() + ends_in, ends_in, from_open
        self.log, self.answers, self.bodies = [], {}, []
        self.receipt_deadline = self.visit_deadline = None
        self.locked, self.sheet_open, self.early_once = set(), False, None
        self.refusal_deadline = None
    def body(self):
        return {"id": self.pid, "title": "Fixture paper " + self.pid, "status": "active", "server_now": time.time(),
                "deadline": self.deadline, "rules": {"correct": 4, "wrong": -1}, "answers": self.answers, "visited": [], "questions": QS}
    def count(self, kind):
        return sum(1 for k, _ in self.log if k == kind)
    def refusal(self, code, msg, **extra):
        if self.refusal_deadline:  # one website: its refusal and its next read say the same end time
            self.deadline = self.refusal_deadline
        return {"data": None, "error": {"code": code, "message": msg, "deadline": self.refusal_deadline or self.deadline,
                "server_now": time.time(), **extra}, "meta": {"api_version": "1", "request_id": "fx"}}

def envelope(data):
    return json.dumps({"data": data, "error": None, "meta": {"api_version": "1", "request_id": "fx"}})

async def handler(route, paper):
    r = route.request
    u = r.url.split("?")[0]
    root = "/attempts/" + paper.pid
    if r.method == "GET" and u.endswith(root):
        if paper.from_open and not paper.count("get"):
            paper.deadline = time.time() + paper.ends_in
        paper.log.append(("get", time.time()))
        await route.fulfill(status=200, content_type="application/json", body=envelope(paper.body())); return
    if r.method == "GET" and u.endswith(root + "/status"):
        paper.log.append(("status", time.time()))
        await route.fulfill(status=200, content_type="application/json", body=envelope({"id": paper.pid, "status": "active",
            "deadline": paper.deadline, "server_now": time.time(), "solution_open": None})); return
    if r.method == "POST" and u.endswith(root + "/submit"):
        body = json.loads(r.post_data or "{}")
        paper.bodies.append({k: v for k, v in body.items() if k != "timeline"})
        if paper.early_once is not None:
            paper.deadline, paper.early_once = time.time() + paper.early_once, None
            paper.log.append(("submit-early", time.time()))
            await route.fulfill(status=409, content_type="application/json", body=json.dumps(paper.refusal("not_yet_ended", EARLY))); return
        paper.log.append(("submit", time.time()))
        await route.fulfill(status=202, content_type="application/json", body=envelope({"id": paper.pid, "status": "completed"})); return
    if r.method == "POST" and u.endswith(root + "/visit"):
        body = json.loads(r.post_data or "{}")
        paper.log.append(("visit", time.time()))
        reply = {"visited": [body.get("question_id")], "server_now": time.time(), "deadline": paper.deadline}
        if paper.visit_deadline:
            paper.deadline, paper.visit_deadline = paper.visit_deadline, None
            reply["deadline"] = paper.deadline
        await route.fulfill(status=200, content_type="application/json", body=envelope(reply)); return
    if r.method == "PUT" and (root + "/answers/") in u:
        body = json.loads(r.post_data or "{}")
        qid = u.rsplit("/", 1)[1]
        paper.log.append(("put", time.time()))
        paper.bodies.append({"put": qid, "value": body.get("value"), "marked": body.get("marked")})
        old = paper.answers.get(qid, {"value": "", "marked": False, "revision": 0})
        changes_value = (body.get("value") or "") != (old.get("value") or "")
        if paper.sheet_open and changes_value:
            paper.log.append(("put-open", time.time()))
            await route.fulfill(status=409, content_type="application/json", body=json.dumps(paper.refusal("solution_open", OPEN, open_question_id="saq3"))); return
        if qid in paper.locked and changes_value:
            paper.log.append(("put-locked", time.time()))
            await route.fulfill(status=409, content_type="application/json", body=json.dumps(paper.refusal("answer_locked", LOCKED, question_id=qid))); return
        acc = {"value": body.get("value", ""), "marked": body.get("marked", False), "revision": body.get("revision", 1), "request_id": body.get("request_id")}
        paper.answers[qid] = acc
        receipt = {"accepted": acc, "current_revision": acc["revision"], "server_now": time.time(), "deadline": paper.deadline}
        if paper.receipt_deadline:
            paper.deadline, paper.receipt_deadline = paper.receipt_deadline, None
            receipt["deadline"] = paper.deadline
        await route.fulfill(status=200, content_type="application/json", body=envelope(receipt)); return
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

async def text_of(page, t):
    return (await page.locator(tid(t)).first.inner_text()) if await visible(page, t) else ""

async def wait_for(cond, timeout):
    end = time.time() + timeout
    while time.time() < end:
        if await cond(): return True
        await asyncio.sleep(0.25)
    return False

def soon(fn):
    async def c(): return fn()
    return c

async def selected(page, k):
    return ", selected" in (await page.locator(tid("player-option-" + k)).get_attribute("aria-label") or "")

async def open_paper(ctx, paper, errors):
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    t0, auth = time.time(), []
    page.on("response", lambda r: auth.append((r.status, round(time.time() - t0, 1))) if "/api/jl/auth/session" in r.url else None)
    await page.route("**/attempts/" + paper.pid + "**", lambda route: handler(route, paper))
    await page.goto(BASE + "/attempt/" + paper.pid)
    try:
        # the app's start-up session check may use its retries under a long run's load: up to 150 s before the paper shows
        await page.wait_for_selector(tid("player-timer"), timeout=150000)
        await page.wait_for_selector(tid("player-option-A"), timeout=30000)
    except Exception:
        await page.screenshot(path=f"{OUT}/open_failed_{paper.pid}.png")
        slow = await page.locator(tid("session-verifying")).count() > 0
        print("WEBSITE SESSION SLOW" if slow else "OPEN FAILED", paper.pid, page.url, paper.log, paper.bodies, "auth/session:", auth, flush=True)
        raise
    return page

async def main():
    os.makedirs(OUT, exist_ok=True)
    errors = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": WIDTH, "height": 844}, device_scale_factor=2)
        # notes the moment "Time's up" is drawn, so a short appearance between two polls is not missed (iteration 194)
        await ctx.add_init_script("""(() => { const seen = () => { if (!window.__timeUpAt && document.querySelector('[data-testid="player-time-up"]')) window.__timeUpAt = Date.now(); };
            new MutationObserver(seen).observe(document, { childList: true, subtree: true }); })()""")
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

        # R. The save receipt moves the end time (a Solution opened on the website): the clock takes it.
        R = Paper("fx-sa-r", 300)
        page = await open_paper(ctx, R, errors)
        await asyncio.sleep(1)
        check("R: clock first on the paper's end time", 280 <= await clock(page) <= 300, await clock(page))
        R.receipt_deadline = time.time() + 900
        await page.click(tid("player-option-A"))
        check("R: the answer is saved", await wait_for(soon(lambda: R.count("put") >= 1), 8), R.log)
        check("R: the clock takes the receipt's end time", await wait_for(lambda: _between(page, 880, 900), 5), await clock(page))
        check("R: no 'another device' box", not await visible(page, "player-conflict"))
        await page.close()

        # V. The visit reply moves the end time.
        V = Paper("fx-sa-v", 300)
        page = await open_paper(ctx, V, errors)
        await asyncio.sleep(1)
        V.visit_deadline = time.time() + 1500
        await page.click(tid("player-next-button"))
        check("V: the next question is visited", await wait_for(soon(lambda: V.count("visit") >= 2), 8), V.log)
        check("V: the clock takes the visit's end time", await wait_for(lambda: _between(page, 1480, 1500), 5), await clock(page))
        await page.close()

        # L. answer_locked: the website keeps B; the phone tries A together with a review mark.
        L = Paper("fx-sa-l", 900)
        L.answers = {"saq1": {"value": "B", "marked": False, "revision": 1, "request_id": "fx-r1"}}
        L.locked = {"saq1"}
        L.refusal_deadline = time.time() + 1200
        page = await open_paper(ctx, L, errors)
        await asyncio.sleep(1)
        check("L: the website's answer B shows at the start", await selected(page, "B"))
        await page.click(tid("player-mark-button"))
        await page.click(tid("player-option-A"))
        check("L: the save is refused answer_locked", await wait_for(soon(lambda: L.count("put-locked") >= 1), 8), L.log)
        check("L: the website's sentence shows as it is", await wait_for(lambda: _has_text(page, "player-error", LOCKED), 5), await text_of(page, "player-error"))
        check("L: no 'another device' box", not await visible(page, "player-conflict"))
        await page.screenshot(path=f"{OUT}/l_locked.png")
        check("L: the website's answer B shows again (A is gone)", await wait_for(lambda: _sel(page, "B", "A"), 5))
        check("L: the clock takes the refusal's end time", await wait_for(lambda: _between(page, 1180, 1200), 5), await clock(page))
        check("L: the mark is sent alone, with the website's answer", await wait_for(soon(lambda: any(x.get("put") == "saq1" and x["value"] == "B" and x["marked"] for x in L.bodies)), 20), L.bodies)
        check("L: then everything is saved", await wait_for(lambda: _has_text(page, "player-save-label", "Saved"), 8), await text_of(page, "player-save-label"))
        check("L: the mark stays", L.answers.get("saq1", {}).get("marked") is True and L.answers["saq1"]["value"] == "B", L.answers)
        check("L: A was asked only once (no loop)", sum(1 for x in L.bodies if x.get("put") == "saq1" and x["value"] == "A") == 1, L.bodies)
        await page.close()

        # O. solution_open: a sheet is open on another device; the answer waits on the phone.
        O = Paper("fx-sa-o", 900)
        O.sheet_open = True
        page = await open_paper(ctx, O, errors)
        await asyncio.sleep(1)
        await page.click(tid("player-option-C"))
        check("O: the save is refused solution_open", await wait_for(soon(lambda: O.count("put-open") >= 1), 8), O.log)
        check("O: the website's sentence shows as it is", await wait_for(lambda: _has_text(page, "player-error", OPEN), 5), await text_of(page, "player-error"))
        check("O: no 'another device' box", not await visible(page, "player-conflict"))
        check("O: the answer waits on the phone", "pending" in (await text_of(page, "player-save-label")).lower(), await text_of(page, "player-save-label"))
        check("O: the phone still shows the student's C", await selected(page, "C"))
        await page.screenshot(path=f"{OUT}/o_sheet_open.png")
        O.sheet_open = False
        check("O: once closed there, the answer goes", await wait_for(soon(lambda: O.answers.get("saq1", {}).get("value") == "C"), 30), O.log)
        check("O: then saved, the sentence gone", await wait_for(lambda: _has_text(page, "player-save-label", "Saved"), 8) and not await visible(page, "player-error"))
        await page.close()

        # S. 00:00 really over: the light status, then {"auto": true}. 25 s: room for a slow page load before 00:00.
        S = Paper("fx-sa-s", 25)
        page = await open_paper(ctx, S, errors)
        gets = S.count("get")
        check("S: the submit goes after 00:00", await wait_for(soon(lambda: S.count("submit") == 1), 50), S.log)
        kinds = [k for k, _ in S.log]
        at = kinds.index("submit") if "submit" in kinds else 0
        check("S: the light status was read right before it", at > 0 and kinds[at - 1] == "status", kinds)
        check("S: no whole-paper read at 00:00", kinds[:at].count("get") == gets, kinds)
        check("S: the body says auto", S.bodies and S.bodies[-1] == {"auto": True}, S.bodies)
        await asyncio.sleep(2)
        check("S: only one submit", S.count("submit") == 1, kinds)
        await page.close()

        # N. 00:00 on the phone, but the website still has time (not_yet_ended): the paper continues.
        N = Paper("fx-sa-n", 8, from_open=True)
        N.early_once = 120
        page = await open_paper(ctx, N, errors)
        async def time_up_seen():
            return await visible(page, "player-time-up") or bool(await page.evaluate("window.__timeUpAt || 0"))
        check("N: Time's up shows at 00:00, as today", await wait_for(time_up_seen, 20))
        check("N: the auto submit is refused not_yet_ended", await wait_for(soon(lambda: N.count("submit-early") == 1), 20), N.log)
        check("N: Time's up goes, the paper opens again", await wait_for(lambda: _gone(page), 6))
        await asyncio.sleep(1.5)
        left = await clock(page)
        check("N: the clock runs to the website's end time", 100 <= left <= 120, left)
        check("N: no completed submit", N.count("submit") == 0, N.log)
        check("N: its sentence is not shown (the paper simply continues)", not await _has_text(page, "player-error", EARLY))
        check("N: options can be tapped again", await page.locator(tid("player-option-A")).get_attribute("aria-disabled") != "true")
        await page.click(tid("player-option-A"))
        check("N: an answer saves again", await wait_for(soon(lambda: N.count("put") >= 1), 8), N.log)
        await page.screenshot(path=f"{OUT}/n_continues.png")
        await page.close()

        # M. The student's own Submit: {"manual": true}.
        M = Paper("fx-sa-m", 900)
        page = await open_paper(ctx, M, errors)
        await asyncio.sleep(1)
        await page.click(tid("player-submit-top"))
        await page.wait_for_selector(tid("player-confirm-submit"), timeout=10000)
        await page.click(tid("player-confirm-submit"))
        check("M: the submit goes", await wait_for(soon(lambda: M.count("submit") == 1), 15), M.log)
        check("M: the body says manual", M.bodies and M.bodies[-1] == {"manual": True}, M.bodies)
        check("M: the result opens", await wait_for(soon(lambda: "/result/" in page.url), 10), page.url)
        await page.close()

        await b.close()
    check("no page errors", not errors, errors[:3])
    check("nothing written to the website", not blocked, blocked[:5])
    print(f"\n{len(OK)} passed, {len(BAD)} failed", flush=True)

async def _gone(page):
    return await page.locator(tid("player-time-up")).count() == 0

async def _between(page, lo, hi):
    return lo <= await clock(page) <= hi

async def _has_text(page, t, want):
    return want in await text_of(page, t)

async def _sel(page, yes, no):
    return await selected(page, yes) and not await selected(page, no)

asyncio.run(main())
