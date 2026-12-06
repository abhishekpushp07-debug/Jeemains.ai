# Solution Stage B (pockets 6-16; 4 Dec 2026): the button, the sheet, the lock, the 10 minutes, on made-up papers
# (fx-sb-*) whose "website" lives only inside this check and follows pack v7 (plan/website_pack_v7). Signed in as TEST
# 9000004282; every non-GET to the real website outside /auth is stopped (418) and listed.
# Run alone (never beside another browser check):  python3 tests/solution_stage_b_check.py [390|340]
import asyncio, json, os, re, struct, sys, time, zlib
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
WIDTH = int(sys.argv[1]) if len(sys.argv) > 1 else 390
OUT = f"/tmp/solution_stage_b_{WIDTH}"
OK, BAD, blocked = [], [], []
tid = lambda t: f'[data-testid="{t}"]'
LOCKED = 'Is sawaal ka solution dekh liya hai, isliye jawab pakka ho gaya.'
TIME_OVER = "Is sawaal ke solution ke 10 minute poore ho gaye. Solution result mein milega."
SAVE_FIRST = "Pehle aapke jawab save ho rahe hain."

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:260]}]" if info else ""), flush=True)

def png(w=120, h=60):
    raw = b"".join(b"\x00" + bytes([230, 40, 60]) * w for _ in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
PNG = png()

QS = [{"id": f"sbq{n}", "number": n, "subject": s, "type": "mcq", "text": f"Fixture question {n}: which option is correct?",
       "options": {"A": "1", "B": "2", "C": "3", "D": "4"}, "asset_count": 0}
      for n, s in [(1, "Physics"), (2, "Physics"), (3, "Chemistry")]]

class Paper:
    """One made-up paper with the website's Solution rules (pack v7 §2)."""
    def __init__(self, pid, ends_in=900, offered=True, get_ready=False, sheet=600, untimed=False):
        self.pid, self.offered, self.sheet, self.untimed = pid, offered, sheet, untimed
        self.deadline = None if untimed else time.time() + ends_in
        self.ready_until = time.time() + 60 if get_ready else None
        self.started_at = time.time()
        self.answers, self.log, self.opens, self.closes = {}, [], [], []
        self.q = {x["id"]: {"has": True, "locked": False, "seconds_used": 0, "time_over": False} for x in QS}
        self.open, self.version, self.total_left = None, 0, 17520.0
        self.put_mode = None  # None | "abort" | "busy"
        self.open_refuse, self.open_abort_once, self.keys = None, False, {}
    def now(self): return time.time()
    def block(self):
        if not self.offered:
            return {"offered": False, "reason": "switch_off", "reason_text": "Is tarah ke paper mein Solution abhi band hai.", "server_now": self.now(), "version": 0}
        b = {"offered": True, "reason": "", "server_now": self.now(), "version": self.version,
             "per_question_seconds": None if self.untimed else 600, "total_seconds": None if self.untimed else 17520,
             "total_left": None if self.untimed else self.total_left, "open": self.open, "questions": self.q}
        return b
    def body(self):
        return {"id": self.pid, "title": "Fixture paper " + self.pid, "status": "active", "server_now": self.now(), "deadline": self.deadline,
                "started_at": self.started_at, "ready_until": self.ready_until, "rules": {"correct": 4, "wrong": -1, "minutes": 15}, "answers": self.answers, "visited": [],
                "questions": QS, "count": len(QS), "solution": self.block()}
    def content(self, qid):
        return {"question_id": qid, "type": "mcq", "answer": "B", "source_option_labels": {}, "solution": "Fixture solution text for " + qid,
                "solution_kind": "written", "render_mode": "typed", "solution_asset_count": 1,
                "pictures": [f"/api/attempts/{self.pid}/questions/{qid}/asset/solution/0"], "ai_solution": None}
    def count(self, kind): return sum(1 for k, *_ in self.log if k == kind)
    def kinds(self): return [k for k, *_ in self.log]
    def refusal(self, status, code, msg, **extra):
        return status, {"data": None, "error": {"code": code, "message": msg, "deadline": self.deadline, "server_now": self.now(), **extra}, "meta": {"api_version": "1"}}

def env_ok(data): return json.dumps({"data": data, "error": None, "meta": {"api_version": "1", "request_id": "fx"}})

async def handler(route, P):
    r = route.request
    u = r.url.split("?")[0]
    root = "/attempts/" + P.pid
    body = json.loads(r.post_data or "{}") if r.method in ("POST", "PUT") else {}
    async def ok(data, status=200): await route.fulfill(status=status, content_type="application/json", body=env_ok(data))
    async def refuse(pair): await route.fulfill(status=pair[0], content_type="application/json", body=json.dumps(pair[1]))
    if r.method == "GET" and u.endswith(root):
        P.log.append(("get",)); return await ok(P.body())
    if r.method == "GET" and u.endswith(root + "/status"):
        P.log.append(("status",)); return await ok({"id": P.pid, "status": "active", "deadline": P.deadline, "server_now": P.now(), "solution_open": P.open})
    if r.method == "GET" and u.endswith(root + "/solution"):
        P.log.append(("state",)); return await ok({"solution": P.block(), "status": "active", "deadline": P.deadline, "server_now": P.now()})
    if r.method == "GET" and "/asset/solution/" in u:
        qid = u.split("/questions/")[1].split("/")[0]
        P.log.append(("picture", qid))
        if not P.open or P.open["question_id"] != qid:
            return await route.fulfill(status=403, content_type="application/json", body=json.dumps({"detail": "closed"}))
        return await route.fulfill(status=200, content_type="image/png", body=PNG)
    if r.method == "GET" and (root + "/solution/") in u:
        qid = u.rsplit("/", 1)[1]
        P.log.append(("content", qid))
        if not P.open or P.open["question_id"] != qid:
            return await refuse(P.refusal(409, "closed", 'Yeh solution abhi band hai. Dekhne ke liye "Solution" dabaiye.', question_id=qid))
        return await ok({"solution": P.content(qid), "deadline": P.deadline, "server_now": P.now()})
    if r.method == "POST" and u.endswith(root + "/solution/open"):
        qid, key = body.get("question_id"), body.get("request_key")
        P.log.append(("open", qid, key)); P.opens.append(body)
        if P.open_abort_once:
            P.open_abort_once = False; P.log.append(("open-lost",)); return await route.abort()
        if key in P.keys and P.keys[key] == qid and P.open and P.open["question_id"] == qid:
            return await ok({"solution": P.content(qid), "state": P.block(), "deadline": P.deadline, "server_now": P.now(), "duplicate": True})
        if P.open_refuse:
            code, msg = P.open_refuse; P.open_refuse = None
            if code == "question_time_over": P.q[qid]["time_over"] = True; P.version += 1
            return await refuse(P.refusal(409, code, msg, question_id=qid))
        if P.open:
            return await refuse(P.refusal(409, "solution_open", "Ek solution abhi khula hai. Pehle use band kijiye.", open_question_id=P.open["question_id"]))
        if P.q[qid]["locked"]:
            return await refuse(P.refusal(409, "already_seen", "Is sawaal ka solution ek baar dekh liya. Ab yeh result mein milega.", question_id=qid))
        now = P.now()
        left = (P.deadline - now) if P.deadline else 0
        P.open = {"question_id": qid, "opened_at": now, "until": now + P.sheet, "question_left": float(P.sheet), "paper_left": left, "ends_paper": False}
        if P.deadline: P.deadline = now + left + P.sheet
        P.q[qid]["locked"] = True; P.version += 1; P.keys[key] = qid
        return await ok({"solution": P.content(qid), "state": P.block(), "deadline": P.deadline, "server_now": now, "duplicate": False})
    if r.method == "POST" and u.endswith(root + "/solution/close"):
        qid = body.get("question_id")
        P.log.append(("close", qid)); P.closes.append(qid)
        if not P.open or P.open["question_id"] != qid:
            return await ok({"closed": False, "seconds": 0, "state": P.block(), "status": "active", "deadline": P.deadline, "server_now": P.now()})
        now = P.now(); used = now - P.open["opened_at"]
        if P.deadline: P.deadline = now + P.open["paper_left"]
        P.total_left -= used; P.q[qid]["seconds_used"] = used; P.open = None; P.version += 1
        return await ok({"closed": True, "seconds": used, "state": P.block(), "status": "active", "deadline": P.deadline, "server_now": now})
    if r.method == "POST" and u.endswith(root + "/begin"):
        P.ready_until = None; P.log.append(("begin",))
        return await ok({"ready_until": None, "deadline": P.deadline, "server_now": P.now()})
    if r.method == "POST" and u.endswith(root + "/visit"):
        P.log.append(("visit",)); return await ok({"visited": [body.get("question_id")], "deadline": P.deadline, "server_now": P.now()})
    if r.method == "PUT" and (root + "/answers/") in u:
        qid = u.rsplit("/", 1)[1]
        P.log.append(("put", qid, body.get("value"), body.get("marked")))
        if P.put_mode == "abort": return await route.abort()
        if P.put_mode == "busy": return await route.fulfill(status=503, content_type="application/json", body=json.dumps({"data": None, "error": {"code": "busy", "message": "busy"}, "meta": {"api_version": "1"}}))
        old = P.answers.get(qid, {"value": "", "marked": False, "revision": 0})
        changes = (body.get("value") or "") != (old.get("value") or "")
        if P.open and changes: return await refuse(P.refusal(409, "solution_open", "Ek solution abhi khula hai. Pehle use band kijiye.", open_question_id=P.open["question_id"]))
        if P.q[qid]["locked"] and changes: return await refuse(P.refusal(409, "answer_locked", LOCKED + ' Sirf "Mark for review" badal sakte hain.', question_id=qid))
        acc = {"value": body.get("value", ""), "marked": body.get("marked", False), "revision": body.get("revision", 1), "request_id": body.get("request_id")}
        P.answers[qid] = acc
        return await ok({"accepted": acc, "current_revision": acc["revision"], "server_now": P.now(), "deadline": P.deadline})
    if r.method == "POST" and u.endswith(root + "/submit"):
        P.log.append(("submit",)); return await ok({"id": P.pid, "status": "completed"}, 202)
    if r.method == "GET":
        return await route.fulfill(status=404, content_type="application/json", body=json.dumps({"detail": "Not found"}))
    await route.fulfill(status=200, content_type="application/json", body="{}")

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
def seen(t):
    async def c(page): return await visible(page, t)
    return c
async def disabled(page, t):
    return await page.locator(tid(t)).first.get_attribute("aria-disabled") == "true"
async def clock(page):
    s = 0
    for x in [int(x) for x in re.findall(r"\d+", await page.locator(tid("player-timer")).inner_text())]: s = s * 60 + x
    return s
async def position(page):
    return await text_of(page, "player-subject-position")

async def open_paper(ctx, P, errors, wait="player-option-A"):
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    t0, auth = time.time(), []
    page.on("response", lambda r: auth.append((r.status, round(time.time() - t0, 1))) if "/api/jl/auth/session" in r.url else None)
    await page.route("**/attempts/" + P.pid + "**", lambda route: handler(route, P))
    await page.goto(BASE + "/attempt/" + P.pid)
    try:
        # the app's start-up session check may use its retries under a long run's load: up to 150 s (iteration 194)
        await page.wait_for_selector(tid(wait), timeout=150000)
    except Exception:
        await page.screenshot(path=f"{OUT}/open_failed_{P.pid}.png")
        slow = await page.locator(tid("session-verifying")).count() > 0
        print("WEBSITE SESSION SLOW" if slow else "OPEN FAILED", P.pid, P.log, "auth/session:", auth, flush=True); raise
    await asyncio.sleep(0.8)
    return page

async def main():
    os.makedirs(OUT, exist_ok=True)
    errors = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": WIDTH, "height": 844}, device_scale_factor=2)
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

        # 1. Not offered (switch off): nothing new anywhere.
        P = Paper("fx-sb-off", offered=False)
        page = await open_paper(ctx, P, errors)
        check("off: no Solution row", not await visible(page, "player-solution-row"))
        check("off: no rule card", not await visible(page, "player-solution-rules"))
        check("off: options, star, mark, How sure as always", not await disabled(page, "player-option-A") and await visible(page, "player-confidence") and not await disabled(page, "player-mark-button"))
        await page.screenshot(path=f"{OUT}/1_off.png")
        await page.close()

        # 2. Get Ready: the teal choice card (on by default) with the website's rule lines; nothing above the question.
        P = Paper("fx-sb-ready", get_ready=True)
        page = await open_paper(ctx, P, errors, wait="get-ready-screen")
        check("ready: the Solution choice card shows", await wait_for(lambda: visible(page, "get-ready-solution-choice"), 10))
        check("ready: the toggle is on by default", await _attr(page, "get-ready-solution-toggle", "aria-checked", "true"))
        check("ready: it says Haan, dekhne hain", await _is(page, "get-ready-solution-choice-label", "Haan, dekhne hain"), await text_of(page, "get-ready-solution-choice-label"))
        tb = await page.locator(tid("get-ready-solution-toggle")).bounding_box()
        check("ready: the toggle is 48 px high or more and inside the screen", tb and tb["height"] >= 48 and tb["x"] >= 0 and tb["x"] + tb["width"] <= WIDTH, tb)
        cb = await page.locator(tid("get-ready-solution-choice")).bounding_box()
        rb = await page.locator(tid("get-ready-rules")).bounding_box()
        check("ready: the card comes before the six old rules", cb and rb and cb["y"] < rb["y"], (cb, rb))
        lines = [await text_of(page, f"get-ready-solution-choice-line-{i}") for i in range(3)]
        check("ready: line 1 as the website writes it", lines[0].startswith("Har sawaal par") and "jawab pakka" in lines[0], lines[0])
        check("ready: line 2 (the clock stops)", "ghadi rukti hai" in lines[1], lines[1])
        check("ready: line 3 with the website's minutes (10, 292)", "10 minute" in lines[2] and "292 minute" in lines[2], lines[2])
        check("ready: the six old rules still there", await visible(page, "get-ready-rules"))
        await page.screenshot(path=f"{OUT}/2_get_ready.png")
        await page.click(tid("get-ready-begin"))
        check("ready: Begin opens the paper", await wait_for(lambda: visible(page, "player-option-A"), 15))
        check("ready: no rule card on the question screen", not await visible(page, "player-solution-rules") and not await visible(page, "get-ready-solution-choice"))
        check("ready: the button is on", await wait_for(lambda: _is(page, "player-solution-label", "Solution"), 5) and await _enabled(page, "player-solution-button"))
        await page.close()

        # 2b. The student turns it off on Get Ready: a grey "Solution band" on every question, for the whole paper.
        P = Paper("fx-sb-band", get_ready=True)
        page = await open_paper(ctx, P, errors, wait="get-ready-solution-toggle")
        await page.click(tid("get-ready-solution-toggle"))
        check("band: the toggle is off", await wait_for(lambda: _attr(page, "get-ready-solution-toggle", "aria-checked", "false"), 4))
        check("band: it says Nahi dekhne", await _is(page, "get-ready-solution-choice-label", "Nahi dekhne"), await text_of(page, "get-ready-solution-choice-label"))
        check("band: the rule lines give way to the off line", not await visible(page, "get-ready-solution-choice-line-0") and await visible(page, "get-ready-solution-choice-off"))
        await page.screenshot(path=f"{OUT}/2b_get_ready_off.png")
        await page.click(tid("get-ready-solution-toggle"))
        check("band: on again before the paper starts", await wait_for(lambda: _attr(page, "get-ready-solution-toggle", "aria-checked", "true"), 4))
        await page.click(tid("get-ready-solution-toggle"))
        check("band: off again", await wait_for(lambda: _attr(page, "get-ready-solution-toggle", "aria-checked", "false"), 4))
        await page.click(tid("get-ready-begin"))
        check("band: Begin opens the paper", await wait_for(lambda: visible(page, "player-option-A"), 15))
        check("band: Solution band on question 1", await wait_for(lambda: _is(page, "player-solution-label", "Solution band"), 5), await text_of(page, "player-solution-label"))
        check("band: grey and closed to a press", await disabled(page, "player-solution-button"))
        await page.locator(tid("player-solution-button")).click(force=True)
        await asyncio.sleep(1.5)
        check("band: no open sent, no sheet", P.count("open") == 0 and not await visible(page, "solution-sheet"), P.kinds())
        check("band: answers, star and mark work as always", not await disabled(page, "player-option-A") and not await disabled(page, "player-mark-button") and await visible(page, "player-confidence"))
        await page.screenshot(path=f"{OUT}/2b_band.png")
        await page.click(tid("player-next-button"))
        check("band: Solution band on question 2 too", await wait_for(lambda: _is(page, "player-solution-label", "Solution band"), 5), await text_of(page, "player-solution-label"))
        await page.reload()
        await page.wait_for_selector(tid("player-option-A"), timeout=60000)
        check("band: still band after the app opens again", await wait_for(lambda: _is(page, "player-solution-label", "Solution band"), 8), await text_of(page, "player-solution-label"))
        check("band: no toggle inside the paper", not await visible(page, "get-ready-solution-toggle"))
        await page.close()

        # 3. Opened straight (no Get Ready): no rule card on the question screen; the button is on (the default).
        P = Paper("fx-sb-once")
        page = await open_paper(ctx, P, errors)
        await asyncio.sleep(2)
        check("straight: no rule card on the question screen", not await visible(page, "player-solution-rules") and not await visible(page, "get-ready-solution-choice"))
        check("straight: the button is on", await _is(page, "player-solution-label", "Solution"), await text_of(page, "player-solution-label"))
        await page.close()

        # 4. The button and its states.
        P = Paper("fx-sb-look")
        P.q["sbq2"]["has"] = False
        P.q["sbq3"]["locked"] = True
        P.answers = {"sbq3": {"value": "C", "marked": False, "revision": 1, "request_id": "fx-r"}}
        page = await open_paper(ctx, P, errors)
        check("look: Solution on question 1", await text_of(page, "player-solution-label") == "Solution", await text_of(page, "player-solution-label"))
        check("look: its accessible name", await page.locator(tid("player-solution-button")).get_attribute("aria-label") == "Is sawaal ka solution kholo")
        bb = await page.locator(tid("player-solution-button")).bounding_box()
        check("look: 44 px high or more", bb and bb["height"] >= 44, bb)
        head = await page.locator(tid("player-star-button")).bounding_box()
        card = await page.locator(tid("question-reading-surface")).bounding_box()
        check("look: its own row, between the head row and the card", bb and head and card and bb["y"] >= head["y"] + head["height"] - 1 and bb["y"] + bb["height"] <= card["y"] + 1, (head, bb, card))
        check("look: inside the screen", bb and bb["x"] >= 0 and bb["x"] + bb["width"] <= WIDTH, bb)
        await page.screenshot(path=f"{OUT}/4_button.png")
        await page.click(tid("player-next-button"))
        check("look: Solution nahi (has false)", await wait_for(lambda: _text(page, "player-solution-label", "Solution nahi"), 5), await text_of(page, "player-solution-label"))
        await page.click(tid("player-next-subject"))
        check("look: seen once = Solution result mein milega", await wait_for(lambda: _text(page, "player-solution-label", "Solution result mein milega"), 5), await text_of(page, "player-solution-label"))
        check("look: locked = pink band with the website's sentence", LOCKED in await text_of(page, "player-solution-locked"))
        check("look: locked = options closed", await disabled(page, "player-option-A") and await disabled(page, "player-option-C"))
        check("look: locked = Clear closed", await disabled(page, "player-clear-button"))
        check("look: locked = How sure? hidden", not await visible(page, "player-confidence"))
        check("look: locked = both review marks open", not await disabled(page, "player-mark-button"))
        await page.screenshot(path=f"{OUT}/4_locked.png")
        puts = P.count("put")
        await page.click(tid("player-mark-button"))
        check("look: Mark for review saves on a locked question", await wait_for(soon(lambda: any(k[0] == "put" and k[1] == "sbq3" and k[3] is True for k in P.log)), 8), P.log[-3:])
        await page.click(tid("player-star-button"))
        check("look: the star works too", await wait_for(soon(lambda: P.count("put") >= puts + 2 and P.answers["sbq3"]["marked"] is False), 8), P.answers.get("sbq3"))
        check("look: the answer stayed the website's C", P.answers["sbq3"]["value"] == "C")
        # Offline: Internet chahiye.
        await page.click(tid("player-subject-physics"))
        await page.wait_for_selector(tid("player-option-A"), timeout=5000)
        await page.click(tid("player-prev-button"))  # Physics remembers Q2 (no solution there): back to Q1
        check("look: back on Q1", await wait_for(lambda: _pos(page, "Q 1"), 5), await position(page))
        P.put_mode = "abort"
        await page.click(tid("player-option-D"))
        check("look: offline = Internet chahiye", await wait_for(lambda: _text(page, "player-solution-label", "Internet chahiye"), 10), await text_of(page, "player-solution-label"))
        check("look: offline = the button cannot be pressed", await disabled(page, "player-solution-button"))
        P.put_mode = None
        check("look: line back = Solution again", await wait_for(lambda: _text(page, "player-solution-label", "Solution"), 20), await text_of(page, "player-solution-label"))
        await page.click(tid("player-palette-button"))
        await page.wait_for_selector(tid("player-palette-sheet"), timeout=5000)
        check("look: an open palette dims it (cannot be pressed)", await disabled(page, "player-solution-button"))
        await page.click(tid("palette-back"))
        check("look: palette closed = Solution can be pressed again", await wait_for(lambda: _enabled(page, "player-solution-button"), 5))
        await page.close()

        # 5. An answer not yet on the website: the solution does not open.
        P = Paper("fx-sb-first")
        page = await open_paper(ctx, P, errors)
        P.put_mode = "busy"
        await page.click(tid("player-option-A"))
        await asyncio.sleep(1.2)
        await page.click(tid("player-solution-button"))
        check("first: the line says answers are being saved", await wait_for(lambda: _text(page, "player-solution-note", SAVE_FIRST), 15), await text_of(page, "player-solution-note"))
        check("first: no open was asked", P.count("open") == 0, P.kinds())
        P.put_mode = None
        await asyncio.sleep(6)
        await page.click(tid("player-solution-button"))
        check("first: once saved, the open goes", await wait_for(soon(lambda: P.count("open") == 1), 15), P.kinds())
        ks = P.kinds()
        check("first: the answer was on the website before the open", "open" in ks and P.answers.get("sbq1", {}).get("value") == "A", ks)
        await page.close()

        # 6. Open, read, close.
        P = Paper("fx-sb-main", ends_in=480)
        page = await open_paper(ctx, P, errors)
        await page.click(tid("player-option-C"))
        await asyncio.sleep(1.5)
        await page.click(tid("player-solution-button"))
        check("open: the sheet opens", await wait_for(lambda: visible(page, "solution-sheet"), 10), P.kinds())
        o = P.opens[-1] if P.opens else {}
        check("open: the body names the question and a request key (8-100)", o.get("question_id") == "sbq1" and 8 <= len(o.get("request_key", "")) <= 100, o)
        ks = P.kinds()
        check("open: the pending answer went first", ks.index("open") > max(i for i, k in enumerate(ks) if k == "put"), ks)
        check("open: title", "SOLUTION · Question 1" in await text_of(page, "solution-sheet-title"), await text_of(page, "solution-sheet-title"))
        cd = await text_of(page, "solution-sheet-countdown")
        check("open: the sheet's own countdown (~10:00)", "Is sawaal ke liye bacha" in cd and ("10:00" in cd or "09:5" in cd), cd)
        pc = await text_of(page, "solution-sheet-paper-clock")
        check("open: the paper clock stopped at what was left (~8 min)", "Paper ki ghadi ruki hai" in pc and re.search(r"· (7:[0-5]\d|8:00)$", pc.strip()), pc)
        check("open: the lock line", "jawab ab pakka" in await text_of(page, "solution-sheet-locked"))
        check("open: the key line", "Sahi jawab B" in await text_of(page, "solution-sheet-key"), await text_of(page, "solution-sheet-key"))
        check("open: the written solution", "Fixture solution text" in await text_of(page, "solution-sheet-text"))
        check("open: the picture loads", await wait_for(lambda: visible(page, "solution-sheet-image-0-bitmap"), 20), [k for k in P.log if k[0] == "picture"])
        await page.screenshot(path=f"{OUT}/6_sheet.png")
        await asyncio.sleep(2.2)
        cd2 = await text_of(page, "solution-sheet-countdown")
        check("open: the countdown runs", cd2 != cd, (cd, cd2))
        check("open: the paper clock stays stopped", await text_of(page, "solution-sheet-paper-clock") == pc)
        player_clock = await clock(page)
        check("open: the top clock behind the sheet stands at the same time", abs(player_clock - (int(pc.strip().split("· ")[-1].split(":")[0]) * 60 + int(pc.strip().split(":")[-1]))) <= 1, (player_clock, pc))
        await page.click(tid("solution-sheet-close"))
        check("close: the close goes", await wait_for(soon(lambda: P.closes == ["sbq1"]), 8), P.kinds())
        check("close: the sheet is gone", await wait_for(lambda: _not(page, "solution-sheet"), 6))
        check("close: back on question 1", "1" in (await position(page)).split("of")[0], await position(page))
        check("close: the question is locked now", await wait_for(lambda: visible(page, "player-solution-locked"), 5) and await disabled(page, "player-option-A"))
        check("close: the button says result", await text_of(page, "player-solution-label") == "Solution result mein milega")
        left = await clock(page)
        check("close: the paper clock runs again from what was left (~7:5x)", 440 <= left <= 480, left)
        await asyncio.sleep(2.2)
        check("close: and it counts down", await clock(page) < left, (left, await clock(page)))
        pics = sum(1 for k in P.log if k[0] == "picture")
        await asyncio.sleep(2)
        check("close: the picture is not asked again after closing", sum(1 for k in P.log if k[0] == "picture") == pics, [k for k in P.log if k[0] == "picture"])
        await page.screenshot(path=f"{OUT}/6_after_close.png")
        await page.close()

        # 7. A refusal on open: the website's sentence, and the state read again.
        P = Paper("fx-sb-refuse")
        P.open_refuse = ("question_time_over", TIME_OVER)
        page = await open_paper(ctx, P, errors)
        await page.click(tid("player-solution-button"))
        check("refuse: the website's sentence", await wait_for(lambda: _text(page, "player-solution-note", TIME_OVER), 8), await text_of(page, "player-solution-note"))
        check("refuse: the state read again", await wait_for(soon(lambda: P.count("state") >= 1), 6), P.kinds())
        check("refuse: the button follows it", await wait_for(lambda: _text(page, "player-solution-label", "Solution result mein milega"), 6))
        check("refuse: no sheet, no box", not await visible(page, "solution-sheet") and not await visible(page, "player-conflict"))
        await page.close()

        # 8. The open's answer lost on the way: the same key again brings the same sheet.
        P = Paper("fx-sb-lost")
        P.open_abort_once = True
        page = await open_paper(ctx, P, errors)
        await page.click(tid("player-solution-button"))
        check("lost: a line says so", await wait_for(lambda: visible(page, "player-solution-note"), 8))
        await asyncio.sleep(1)
        await page.click(tid("player-solution-button"))
        check("lost: the sheet opens on the second press", await wait_for(lambda: visible(page, "solution-sheet"), 10), P.kinds())
        keys = [x.get("request_key") for x in P.opens]
        check("lost: the same request key both times", len(keys) == 2 and keys[0] == keys[1], keys)
        await asyncio.sleep(1.2)  # the web's Modal listens for Escape once its slide-in has finished
        await page.keyboard.press("Escape")
        check("back: Escape / Android back closes the sheet (not the paper)", await wait_for(soon(lambda: P.closes == ["sbq1"]), 6) and not await visible(page, "player-exit-sheet"), P.kinds())
        await page.close()

        # 9. The 10 minutes end (shortened here): next question; at a subject's end the next subject; at the paper's end the palette.
        P = Paper("fx-sb-ten", sheet=4)
        page = await open_paper(ctx, P, errors)
        await page.click(tid("player-solution-button"))
        check("ten: sheet open", await wait_for(lambda: visible(page, "solution-sheet"), 10))
        check("ten: closes by itself at its end", await wait_for(soon(lambda: P.closes == ["sbq1"]), 12), P.kinds())
        check("ten: the next question opens (Q2)", await wait_for(lambda: _pos(page, "Q 2"), 6), await position(page))
        await page.click(tid("player-solution-button")) if await text_of(page, "player-solution-label") == "Solution" else None
        if P.opens and P.opens[-1].get("question_id") == "sbq2":
            check("ten: Q2's end -> next subject's first question (Q3)", await wait_for(lambda: _pos(page, "Q 3"), 14), await position(page))
        else:
            check("ten: Q2 sheet opened", False, P.kinds())
        await page.click(tid("player-solution-button"))
        check("ten: Q3 sheet open", await wait_for(lambda: visible(page, "solution-sheet"), 10))
        check("ten: the paper's last -> the question palette", await wait_for(lambda: visible(page, "player-palette-sheet"), 14), P.kinds())
        await page.screenshot(path=f"{OUT}/9_palette.png")
        await page.close()

        # 10. The app opens again with a sheet open (or it was opened on another device): the sheet comes back.
        P = Paper("fx-sb-again")
        now = time.time()
        P.open = {"question_id": "sbq2", "opened_at": now - 30, "until": now + 570, "question_left": 570.0, "paper_left": 300.0, "ends_paper": False}
        P.q["sbq2"]["locked"] = True; P.version = 1; P.deadline = now + 870
        page = await open_paper(ctx, P, errors, wait="solution-sheet")
        check("again: the sheet is back", await visible(page, "solution-sheet"))
        check("again: its content read again", await wait_for(soon(lambda: P.count("content") >= 1), 8), P.kinds())
        check("again: for its question", "Question 2" in await text_of(page, "solution-sheet-title"))
        check("again: the content shows", await wait_for(lambda: visible(page, "solution-sheet-key"), 8))
        await page.click(tid("solution-sheet-x"))
        check("again: closed with the X", await wait_for(soon(lambda: P.closes == ["sbq2"]), 6))
        await page.close()

        # 11. Its time ran out while the phone was away: back on the same question, nothing moves on by itself.
        P = Paper("fx-sb-away")
        now = time.time()
        P.open = {"question_id": "sbq1", "opened_at": now - 610, "until": now - 10, "question_left": 0.0, "paper_left": 300.0, "ends_paper": False}
        P.q["sbq1"]["locked"] = True; P.version = 1; P.deadline = now + 290
        page = await open_paper(ctx, P, errors, wait="player-timer")
        check("away: it is closed", await wait_for(soon(lambda: P.closes == ["sbq1"]), 10), P.kinds())
        await asyncio.sleep(2)
        check("away: still on Q1 (not moved on)", await _pos(page, "Q 1"), await position(page))
        check("away: no sheet", not await visible(page, "solution-sheet"))
        await page.close()

        # 12. Untimed paper: no countdown, no stopped-clock chip.
        P = Paper("fx-sb-untimed", untimed=True, get_ready=True)
        page = await open_paper(ctx, P, errors, wait="get-ready-solution-choice")
        check("untimed: Get Ready says no clock, two lines only", "ghadi nahi" in await text_of(page, "get-ready-solution-choice-line-1") and not await visible(page, "get-ready-solution-choice-line-2"), await text_of(page, "get-ready-solution-choice-line-1"))
        await page.click(tid("get-ready-begin"))
        await page.wait_for_selector(tid("player-solution-button"), timeout=15000)
        await page.click(tid("player-solution-button"))
        check("untimed: the sheet opens", await wait_for(lambda: visible(page, "solution-sheet"), 10))
        check("untimed: no countdown, no clock chip", not await visible(page, "solution-sheet-countdown") and not await visible(page, "solution-sheet-paper-clock"))
        await page.click(tid("solution-sheet-close"))
        check("untimed: closes", await wait_for(soon(lambda: P.closes == ["sbq1"]), 6))
        await page.close()

        await b.close()
    check("no page errors", not errors, errors[:3])
    check("nothing written to the website", not blocked, blocked[:5])
    print(f"\n{len(OK)} passed, {len(BAD)} failed  (width {WIDTH})", flush=True)

async def _not(page, t): return not await visible(page, t)
async def _enabled(page, t): return not await disabled(page, t)
async def _text(page, t, want): return want in await text_of(page, t)
async def _pos(page, want): return (await position(page)).startswith(want)
async def _is(page, t, want): return await text_of(page, t) == want
async def _attr(page, t, name, want): return await page.locator(tid(t)).count() > 0 and await page.locator(tid(t)).first.get_attribute(name) == want

asyncio.run(main())
