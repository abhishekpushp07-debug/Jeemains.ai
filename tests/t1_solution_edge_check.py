# T1 independent edge checks for Solution during a paper (pack v7), iteration 186. Made-up papers fx-t1e-* are played
# inside the browser; every non-GET to the real website outside /auth is stopped (418) and listed. TEST 9000004282.
# Run alone:  python3 tests/t1_solution_edge_check.py [390|340]
import asyncio, json, os, re, sys, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
WIDTH = int(sys.argv[1]) if len(sys.argv) > 1 else 390
ONLY = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None  # e.g. bonus,ends,lost
want = lambda n: ONLY is None or n in ONLY
OUT = f"/tmp/t1_sol_edge_{WIDTH}"
OK, BAD, blocked = [], [], []
tid = lambda t: f'[data-testid="{t}"]'
LOCKED = 'Is sawaal ka solution dekh liya hai, isliye jawab pakka ho gaya.'

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

def mcq(n, s, **x): return {"id": f"e{n}", "number": n, "subject": s, "type": "mcq", "text": f"Edge question {n}?", "options": {"A": "1", "B": "2", "C": "3", "D": "4"}, "asset_count": 0, **x}
BASIC = [mcq(1, "Physics"), mcq(2, "Physics"), mcq(3, "Chemistry")]

class Paper:
    def __init__(self, pid, qs=BASIC, ends_in=900, sheet=600, rules=None):
        self.pid, self.qs, self.sheet = pid, qs, sheet
        self.deadline = time.time() + ends_in
        self.rules = rules or {"correct": 4, "wrong": -1, "minutes": 15}
        self.answers, self.log, self.opens = {}, [], []
        self.q = {x["id"]: {"has": True, "locked": False, "seconds_used": 0, "time_over": False} for x in qs}
        self.open, self.version, self.total_left, self.offered = None, 0, 17520.0, True
        self.close_abort, self.bonus_at, self.pics = 0, None, False
        self.refuse_once, self.open_delay, self.ends_paper, self.keys, self.submitted = None, 0, False, {}, None
    def now(self): return time.time()
    def block(self):
        if not self.offered:  # as the live website writes it (sample 21): version 0
            return {"offered": False, "reason": "switch_off", "reason_text": "Is tarah ke paper mein Solution abhi band hai.", "server_now": self.now(), "version": 0}
        return {"offered": True, "reason": "", "server_now": self.now(), "version": self.version, "per_question_seconds": 600,
                "total_seconds": 17520, "total_left": self.total_left, "open": self.open, "questions": self.q}
    def body(self):
        return {"id": self.pid, "title": "Edge paper " + self.pid, "status": "completed" if self.submitted else "active", "server_now": self.now(),
                "deadline": self.deadline, "ready_until": None, "rules": self.rules, "answers": self.answers, "visited": [],
                "questions": self.qs, "count": len(self.qs), "solution": self.block(), "bonus_unlocked_at": self.bonus_at}
    def content(self, qid):
        return {"question_id": qid, "type": "mcq", "answer": "B", "source_option_labels": {}, "solution": "Edge solution for " + qid,
                "solution_kind": "written", "render_mode": "typed", "solution_asset_count": 1 if self.pics else 0,
                "pictures": [f"/api/attempts/{self.pid}/questions/{qid}/asset/solution/0"] if self.pics else [], "ai_solution": None}
    def count(self, kind): return sum(1 for k, *_ in self.log if k == kind)
    def refusal(self, status, code, msg, **extra):
        return status, {"data": None, "error": {"code": code, "message": msg, "deadline": self.deadline, "server_now": self.now(), **extra}, "meta": {"api_version": "1"}}
    def open_sheet(self, qid):  # what the website does on an open (here or on another device)
        now = self.now(); left = self.deadline - now
        until = now + self.sheet
        self.open = {"question_id": qid, "opened_at": now, "until": until, "question_left": float(self.sheet), "paper_left": left, "ends_paper": self.ends_paper}
        self.deadline = until if self.ends_paper else now + left + self.sheet
        self.q[qid]["locked"] = True; self.version += 1

def env_ok(data): return json.dumps({"data": data, "error": None, "meta": {"api_version": "1", "request_id": "fx"}})

async def handler(route, P):
    r = route.request
    u = r.url.split("?")[0]
    root = "/attempts/" + P.pid
    body = json.loads(r.post_data or "{}") if r.method in ("POST", "PUT") else {}
    async def ok(data, status=200): await route.fulfill(status=status, content_type="application/json", body=env_ok(data))
    async def refuse(pair): await route.fulfill(status=pair[0], content_type="application/json", body=json.dumps(pair[1]))
    st = "completed" if P.submitted else "active"
    if r.method == "GET" and u.endswith(root):
        P.log.append(("get",)); return await ok(P.body())
    if r.method == "GET" and u.endswith(root + "/status"):
        P.log.append(("status",)); return await ok({"id": P.pid, "status": st, "deadline": P.deadline, "server_now": P.now(), "solution_open": P.open})
    if r.method == "GET" and u.endswith(root + "/solution"):
        P.log.append(("state",)); return await ok({"solution": P.block(), "status": st, "deadline": P.deadline, "server_now": P.now()})
    if r.method == "GET" and "/asset/solution/" in u:
        qid = u.split("/questions/")[1].split("/")[0]; P.log.append(("picture", qid))
        if not P.open or P.open["question_id"] != qid: return await route.fulfill(status=403, body="{}")
        return await route.fulfill(status=200, content_type="image/png", body=open("/app/frontend/assets/images/jeelive-adaptive.png", "rb").read())
    if r.method == "GET" and (root + "/solution/") in u:
        qid = u.rsplit("/", 1)[1]; P.log.append(("content", qid))
        if not P.open or P.open["question_id"] != qid:
            return await refuse(P.refusal(409, "closed", 'Yeh solution abhi band hai.', question_id=qid))
        return await ok({"solution": P.content(qid), "deadline": P.deadline, "server_now": P.now()})
    if r.method == "POST" and u.endswith(root + "/solution/open"):
        qid, key = body.get("question_id"), body.get("request_key")
        P.log.append(("open", qid, key)); P.opens.append(body)
        if P.open_delay: await asyncio.sleep(P.open_delay)
        if key in P.keys and P.keys[key] == qid and P.open and P.open["question_id"] == qid:
            return await ok({"solution": P.content(qid), "state": P.block(), "deadline": P.deadline, "server_now": P.now(), "duplicate": True})
        if P.refuse_once:
            status, code, msg = P.refuse_once; P.refuse_once = None
            return await refuse(P.refusal(status, code, msg, question_id=qid))
        if not P.offered: return await refuse(P.refusal(403, "switch_off", "Solution abhi band hai.", reason="switch_off"))
        if P.open: return await refuse(P.refusal(409, "solution_open", "Ek solution abhi khula hai. Pehle use band kijiye.", open_question_id=P.open["question_id"]))
        if P.q[qid]["locked"]: return await refuse(P.refusal(409, "already_seen", "Is sawaal ka solution ek baar dekh liya.", question_id=qid))
        P.open_sheet(qid); P.keys[key] = qid
        return await ok({"solution": P.content(qid), "state": P.block(), "deadline": P.deadline, "server_now": P.now(), "duplicate": False})
    if r.method == "POST" and u.endswith(root + "/solution/close"):
        qid = body.get("question_id"); P.log.append(("close", qid))
        if P.close_abort: P.close_abort -= 1; return await route.abort()
        if not P.open or P.open["question_id"] != qid:
            return await ok({"closed": False, "seconds": 0, "state": P.block(), "status": st, "deadline": P.deadline, "server_now": P.now()})
        now = P.now(); used = now - P.open["opened_at"]
        if not P.open["ends_paper"]: P.deadline = now + P.open["paper_left"]
        P.total_left = max(0, P.total_left - used); P.q[qid]["seconds_used"] = used; P.open = None; P.version += 1
        return await ok({"closed": True, "seconds": used, "state": P.block(), "status": st, "deadline": P.deadline, "server_now": now})
    if r.method == "POST" and u.endswith(root + "/bonus"):
        P.log.append(("bonus",)); P.bonus_at = P.now(); return await ok({"bonus_unlocked_at": P.bonus_at, "deadline": P.deadline, "server_now": P.now()})
    if r.method == "POST" and u.endswith(root + "/visit"):
        P.log.append(("visit",)); return await ok({"visited": [body.get("question_id")], "deadline": P.deadline, "server_now": P.now()})
    if r.method == "PUT" and (root + "/answers/") in u:
        qid = u.rsplit("/", 1)[1]; P.log.append(("put", qid, body.get("value"), body.get("marked")))
        old = P.answers.get(qid, {"value": "", "marked": False})
        changes = (body.get("value") or "") != (old.get("value") or "")
        if P.open and changes: return await refuse(P.refusal(409, "solution_open", "Ek solution abhi khula hai. Pehle use band kijiye.", open_question_id=P.open["question_id"]))
        if P.q.get(qid, {}).get("locked") and changes: return await refuse(P.refusal(409, "answer_locked", LOCKED, question_id=qid))
        acc = {"value": body.get("value", ""), "marked": body.get("marked", False), "revision": body.get("revision", 1), "request_id": body.get("request_id")}
        P.answers[qid] = acc
        return await ok({"accepted": acc, "current_revision": acc["revision"], "server_now": P.now(), "deadline": P.deadline})
    if r.method == "POST" and u.endswith(root + "/submit"):
        P.log.append(("submit", body)); P.submitted = body
        return await ok({"id": P.pid, "status": "completed"}, 202)
    if r.method == "GET":
        return await route.fulfill(status=404, content_type="application/json", body=json.dumps({"detail": "Not found"}))
    await route.fulfill(status=200, content_type="application/json", body="{}")

async def visible(page, t): return await page.locator(tid(t)).count() > 0 and await page.locator(tid(t)).first.is_visible()
async def text_of(page, t): return (await page.locator(tid(t)).first.inner_text()) if await visible(page, t) else ""
async def disabled(page, t): return await page.locator(tid(t)).first.get_attribute("aria-disabled") == "true"
async def wait_for(cond, timeout):
    end = time.time() + timeout
    while time.time() < end:
        if await cond(): return True
        await asyncio.sleep(0.25)
    return False
def soon(fn):
    async def c(): return fn()
    return c
async def clock(page):
    s = 0
    for x in [int(x) for x in re.findall(r"\d+", await page.locator(tid("player-timer")).inner_text())]: s = s * 60 + x
    return s

async def open_paper(ctx, P, errors, wait="player-solution-row"):
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.route("**/attempts/" + P.pid + "**", lambda route: handler(route, P))
    await page.goto(BASE + "/attempt/" + P.pid)
    try: await page.wait_for_selector(tid(wait), timeout=60000)
    except Exception:
        await page.screenshot(path=f"{OUT}/open_failed_{P.pid}.png"); print("OPEN FAILED", P.pid, P.log, flush=True); raise
    if await visible(page, "player-solution-rules"): await page.click(tid("player-solution-rules-close"))
    await asyncio.sleep(0.8)
    return page

async def run(name, fn):
    try: await fn()
    except Exception as e: check(name + ": ran without exception", False, repr(e))

async def main():
    os.makedirs(OUT, exist_ok=True)
    errors = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": WIDTH, "height": 844}, device_scale_factor=1)
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url}"); await route.fulfill(status=418, body="{}")
            else: await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        storage = await ctx.storage_state()
        await page.close()

        async def s1():  # double tap -> one open only; Escape closes
            P = Paper("fx-t1e-dbl"); P.open_delay = 1.5
            pg = await open_paper(ctx, P, errors)
            await pg.locator(tid("player-solution-button")).dblclick()
            await asyncio.sleep(0.3); await pg.click(tid("player-solution-button"), force=True)
            check("dbl: sheet opens", await wait_for(lambda: visible(pg, "solution-sheet"), 10))
            await asyncio.sleep(1)
            check("dbl: exactly one POST open", len(P.opens) == 1, P.opens)
            await pg.keyboard.press("Escape")
            check("dbl: Escape closes the sheet (POST close)", await wait_for(soon(lambda: P.count("close") == 1), 6), P.log[-4:])
            check("dbl: sheet gone, same question locked", await wait_for(lambda: visible(pg, "player-solution-locked"), 6) and not await visible(pg, "solution-sheet"))
            await pg.close()
        if want("dbl"): await run("dbl", s1)

        async def s2():  # sheet opened on another device arrives via a save receipt deadline change
            P = Paper("fx-t1e-other")
            pg = await open_paper(ctx, P, errors)
            before = await clock(pg)
            P.open_sheet("e2")
            await pg.click(tid("player-mark-button"))
            check("other: phone re-reads /solution after the receipt", await wait_for(soon(lambda: P.count("state") >= 1), 8), [k[0] for k in P.log])
            check("other: sheet comes up", await wait_for(lambda: visible(pg, "solution-sheet"), 8))
            check("other: title Question 2", "Question 2" in await text_of(pg, "solution-sheet-title"), await text_of(pg, "solution-sheet-title"))
            check("other: content read via GET /solution/e2", await wait_for(soon(lambda: ("content", "e2") in P.log), 6))
            check("other: key shows", await wait_for(lambda: visible(pg, "solution-sheet-key"), 6))
            pc = await text_of(pg, "solution-sheet-paper-clock")
            check("other: paper clock stopped at paper_left", "ruki" in pc and abs(before - (lambda s: int(s[0]) * 60 + int(s[1]))(re.findall(r"(\d+):(\d+)", pc)[0])) <= 4, (before, pc))
            await pg.screenshot(path=f"{OUT}/2_other_device.png")
            await pg.click(tid("solution-sheet-close"))
            check("other: close POST", await wait_for(soon(lambda: P.count("close") == 1), 6))
            await pg.close()
        if want("other"): await run("other", s2)

        async def s3():  # ends_paper: sheet end = paper end -> submit {auto: true}
            P = Paper("fx-t1e-ends", sheet=8); P.ends_paper = True; P.total_left = 8
            pg = await open_paper(ctx, P, errors)
            await pg.click(tid("player-solution-button"))
            check("ends: sheet opens", await wait_for(lambda: visible(pg, "solution-sheet"), 8))
            check("ends: ends_paper warning shows", await visible(pg, "solution-sheet-ends-paper"))
            await pg.screenshot(path=f"{OUT}/3_ends_paper.png")
            check("ends: submit sent after the sheet time", await wait_for(soon(lambda: P.submitted is not None), 35), P.log[-8:])
            check("ends: submit body carries auto: true (no manual)", P.submitted.get("auto") is True and "manual" not in P.submitted, P.submitted)
            kinds = [k[0] for k in P.log]
            check("ends: status read before submit", "status" in kinds and kinds.index("status") < kinds.index("submit") if "submit" in kinds else False, kinds[-10:])
            check("ends: one submit only", P.count("submit") == 1, P.count("submit"))
            await pg.close()
        if want("ends"): await run("ends", s3)

        async def s4():  # solution_open refusal while pressing; request_key_reused handled
            P = Paper("fx-t1e-refuse")
            P.refuse_once = (409, "solution_open", "Ek solution abhi khula hai. Pehle use band kijiye.")
            pg = await open_paper(ctx, P, errors)
            await pg.click(tid("player-solution-button"))
            check("refuse: website sentence in the note", await wait_for(lambda: visible(pg, "player-solution-note"), 6) and "abhi khula hai" in await text_of(pg, "player-solution-note"), await text_of(pg, "player-solution-note"))
            check("refuse: state re-read", await wait_for(soon(lambda: P.count("state") >= 1), 6))
            check("refuse: no sheet", not await visible(pg, "solution-sheet"))
            P.refuse_once = (409, "request_key_reused", "Yeh request key pehle kisi aur kaam mein lagi.")
            await pg.click(tid("player-solution-button"))
            check("reused: sheet opens after a fresh key", await wait_for(lambda: visible(pg, "solution-sheet"), 8), P.opens)
            keys = [o["request_key"] for o in P.opens]
            check("reused: 3 opens, last two keys differ", len(keys) == 3 and keys[1] != keys[2], keys)
            await pg.click(tid("solution-sheet-close"))
            await pg.close()
        if want("refuse"): await run("refuse", s4)

        async def s5():  # switch turned off mid-paper (version 0, as live) - before and after an open
            P = Paper("fx-t1e-off0")
            pg = await open_paper(ctx, P, errors)
            P.offered = False; P.deadline += 30
            await pg.click(tid("player-mark-button"))
            check("off(v0): button row gone after the switch goes off", await wait_for(lambda: _not(pg, "player-solution-row"), 8), [k[0] for k in P.log][-5:])
            await pg.close()
            P = Paper("fx-t1e-off2")
            pg = await open_paper(ctx, P, errors)
            await pg.click(tid("player-solution-button"))
            await wait_for(lambda: visible(pg, "solution-sheet"), 8)
            await pg.click(tid("solution-sheet-close"))
            await wait_for(soon(lambda: P.count("close") == 1), 6)
            await pg.click(tid("player-next-button")); await asyncio.sleep(1)
            P.offered = False; P.deadline += 30
            await pg.click(tid("player-mark-button"))
            await wait_for(soon(lambda: P.count("state") >= 1), 8); await asyncio.sleep(1.5)
            gone = not await visible(pg, "player-solution-row")
            check("off(after open, version 2 -> 0): button row gone", gone, await text_of(pg, "player-solution-label"))
            if not gone:
                await pg.click(tid("player-solution-button")); await asyncio.sleep(2)
                print("   note after press:", await text_of(pg, "player-solution-note"), "| row still:", await visible(pg, "player-solution-row"), flush=True)
                await pg.screenshot(path=f"{OUT}/5_switch_off_stuck.png")
            await pg.close()
        if want("off"): await run("off", s5)

        async def s6():  # integer + piece questions locked
            qs = [mcq(1, "Physics"), {"id": "e2", "number": 2, "subject": "Physics", "type": "integer", "text": "Integer edge?", "asset_count": 0},
                  mcq(3, "Physics", pieces=[{"part": "q", "w": 300, "h": 40}, {"part": "A", "w": 80, "h": 20}, {"part": "B", "w": 80, "h": 20}, {"part": "C", "w": 80, "h": 20}, {"part": "D", "w": 80, "h": 20}])]
            P = Paper("fx-t1e-kinds", qs=qs)
            P.q["e2"]["locked"] = True; P.q["e3"]["locked"] = True
            P.answers = {"e2": {"value": "42", "marked": False, "revision": 1}, "e3": {"value": "B", "marked": False, "revision": 1}}
            pg = await open_paper(ctx, P, errors)
            await pg.click(tid("player-next-button"))
            await pg.wait_for_selector(tid("player-integer-input"), timeout=8000)
            inp = pg.locator(tid("player-integer-input"))
            ro = await inp.evaluate("e => e.readOnly || e.disabled")
            check("int: locked input not editable", ro, ro)
            await inp.click(force=True); await pg.keyboard.type("7"); await asyncio.sleep(1)
            check("int: value stays the website's 42, no PUT of a new value", await inp.input_value() == "42" and not any(k[0] == "put" and k[1] == "e2" and k[2] != "42" for k in P.log), (await inp.input_value(), P.log[-3:]))
            check("int: pink lock band", LOCKED in await text_of(pg, "player-solution-locked"))
            check("int: How sure hidden", not await visible(pg, "player-confidence"))
            await pg.screenshot(path=f"{OUT}/6_int_locked.png")
            await pg.click(tid("player-next-button"))
            check("piece: piece options present", await wait_for(lambda: visible(pg, "player-option-A"), 8))
            check("piece: piece options disabled", await disabled(pg, "player-option-A") and await disabled(pg, "player-option-C"))
            await pg.click(tid("player-option-C"), force=True); await asyncio.sleep(1)
            check("piece: no PUT changing the answer", not any(k[0] == "put" and k[1] == "e3" and k[2] == "C" for k in P.log), P.log[-3:])
            check("piece: mark still saves", (await pg.click(tid("player-mark-button"))) is None and await wait_for(soon(lambda: any(k[0] == "put" and k[1] == "e3" and k[3] is True for k in P.log)), 6))
            await pg.screenshot(path=f"{OUT}/6_piece_locked.png")
            await pg.close()
        if want("kinds"): await run("kinds", s6)

        async def s7():  # bonus paper: main all answered, bonus question waiting
            qs = [mcq(1, "Physics"), mcq(2, "Physics"), mcq(3, "Physics", bonus=True)]
            P = Paper("fx-t1e-bonus", qs=qs, rules={"correct": 4, "wrong": -1, "minutes": 15, "bonus_rule": "Answer all main questions to unlock bonus."})
            P.answers = {"e1": {"value": "A", "marked": False, "revision": 1}, "e2": {"value": "B", "marked": False, "revision": 1}}
            pg = await open_paper(ctx, P, errors)
            check("bonus: row present on a main question", await visible(pg, "player-solution-row"))
            await pg.click(tid("player-palette-button"))
            check("bonus: Enter bonus offered in palette", await wait_for(lambda: visible(pg, "player-bonus-open"), 5))
            await pg.click(tid("player-bonus-open")); await pg.wait_for_selector(tid("player-bonus-confirm"), timeout=5000)
            await pg.click(tid("player-bonus-confirm"))
            check("bonus: entered", await wait_for(soon(lambda: P.count("bonus") == 1), 6))
            await asyncio.sleep(1.5)
            if await visible(pg, "palette-back"): await pg.click(tid("palette-back"))
            for _ in range(3):
                if "Edge question 3" in await text_of(pg, "player-question-text"): break
                await pg.click(tid("player-next-button")); await asyncio.sleep(0.8)
            check("bonus: on the bonus question", "Edge question 3" in await text_of(pg, "player-question-text"), await text_of(pg, "player-question-text"))
            check("bonus: Solution row on the bonus question", await text_of(pg, "player-solution-label") == "Solution", await text_of(pg, "player-solution-label"))
            await pg.click(tid("player-solution-button"))
            check("bonus: sheet opens on bonus question", await wait_for(lambda: visible(pg, "solution-sheet"), 8))
            await pg.click(tid("solution-sheet-close")); await asyncio.sleep(1)
            check("bonus: bonus question locked after close", await visible(pg, "player-solution-locked"))
            await pg.screenshot(path=f"{OUT}/7_bonus.png")
            await pg.close()
        if want("bonus"): await run("bonus", s7)

        async def s9():  # 10-minute end navigation: subject end -> next subject first; paper end -> palette
            P = Paper("fx-t1e-nav", sheet=6)
            pg = await open_paper(ctx, P, errors)
            await pg.click(tid("player-next-button")); await asyncio.sleep(0.8)
            await pg.click(tid("player-solution-button"))
            check("nav: sheet on Q2", await wait_for(lambda: visible(pg, "solution-sheet"), 8))
            t0 = await clock(pg); await asyncio.sleep(3); t1 = await clock(pg)
            check("nav: top clock frozen while open", t0 == t1, (t0, t1))
            check("nav: auto close at until", await wait_for(soon(lambda: P.count("close") == 1), 12))
            check("nav: moved to Chemistry first question", await wait_for(lambda: _q(pg, "Edge question 3"), 6), await text_of(pg, "player-question-text"))
            await pg.click(tid("player-solution-button"))
            await wait_for(lambda: visible(pg, "solution-sheet"), 8)
            check("nav: paper end -> palette", await wait_for(soon(lambda: P.count("close") == 2), 12) and await wait_for(lambda: visible(pg, "player-palette-sheet"), 6))
            await pg.screenshot(path=f"{OUT}/9_palette.png")
            await pg.close()
        if want("nav"): await run("nav", s9)

        async def s10():  # a close that is lost on the way: notice, retried until it lands
            P = Paper("fx-t1e-lost"); P.close_abort = 1
            pg = await open_paper(ctx, P, errors)
            await pg.click(tid("player-solution-button"))
            await wait_for(lambda: visible(pg, "solution-sheet"), 8)
            await pg.click(tid("solution-sheet-close"))
            check("lost: sheet hidden at once", await wait_for(lambda: _not(pg, "solution-sheet"), 4))
            check("lost: offline close notice", await wait_for(lambda: visible(pg, "solution-close-offline"), 6))
            check("lost: retried and landed", await wait_for(soon(lambda: P.count("close") >= 2 and P.open is None), 14), P.log[-4:])
            check("lost: notice gone after", await wait_for(lambda: _not(pg, "solution-close-offline"), 6))
            await pg.close()
        if want("lost"): await run("lost", s10)

        async def s11():  # settled sheet covers the screen; its countdown ticks
            P = Paper("fx-t1e-settle")
            pg = await open_paper(ctx, P, errors)
            await pg.click(tid("player-solution-button"))
            await wait_for(lambda: visible(pg, "solution-sheet"), 8); await asyncio.sleep(2)
            bb = await pg.locator(tid("solution-sheet")).bounding_box()
            check("settle: sheet covers the screen", bb and bb["y"] <= 2 and bb["height"] >= 840, bb)
            c0 = await text_of(pg, "solution-sheet-countdown"); await asyncio.sleep(2.2); c1 = await text_of(pg, "solution-sheet-countdown")
            check("settle: sheet countdown ticks", c0 != c1, (c0, c1))
            await pg.screenshot(path=f"{OUT}/11_settled.png")
            await pg.click(tid("solution-sheet-x"))
            check("settle: X closes", await wait_for(soon(lambda: P.count("close") == 1), 6))
            await pg.close()
        if want("settle"): await run("settle", s11)

        async def s12():  # another device opened a sheet while this phone has an answer to save
            P = Paper("fx-t1e-otherpend")
            pg = await open_paper(ctx, P, errors)
            P.open_sheet("e3")
            await pg.click(tid("player-option-B"))
            check("pend: refusal makes the phone show the other sheet", await wait_for(lambda: visible(pg, "solution-sheet"), 10), P.log[-5:])
            check("pend: no conflict box", not await visible(pg, "player-conflict"))
            await pg.click(tid("solution-sheet-close"))
            check("pend: close POST", await wait_for(soon(lambda: P.count("close") == 1), 6))
            check("pend: the waiting answer B is saved after", await wait_for(soon(lambda: P.answers.get("e1", {}).get("value") == "B"), 25), P.log[-6:])
            check("pend: Q1 not locked", not await visible(pg, "player-solution-locked"))
            await pg.close()
        if want("pend"): await run("pend", s12)

        async def s13():  # palette dims the button; pictures only while open
            P = Paper("fx-t1e-dim"); P.pics = True
            pg = await open_paper(ctx, P, errors)
            await pg.click(tid("player-palette-button")); await asyncio.sleep(1)
            check("dim: palette open -> button disabled", await disabled(pg, "player-solution-button"))
            await pg.click(tid("palette-back")); await asyncio.sleep(1)
            check("dim: palette closed -> button usable", not await disabled(pg, "player-solution-button"))
            await pg.click(tid("player-solution-button"))
            check("pics: picture shows while open", await wait_for(lambda: visible(pg, "solution-sheet-image-0"), 10), P.log[-4:])
            n = P.count("picture")
            await pg.click(tid("solution-sheet-close")); await asyncio.sleep(3)
            check("pics: picture not asked again after close", P.count("picture") == n and n >= 1, (n, P.count("picture")))
            await pg.close()
        if want("dim"): await run("dim", s13)

        async def s14():  # press Solution, then Next while the open is still on its way
            P = Paper("fx-t1e-move"); P.open_delay = 2.5
            pg = await open_paper(ctx, P, errors)
            await pg.click(tid("player-solution-button")); await asyncio.sleep(0.3)
            nxt_off = await disabled(pg, "player-next-button")
            await pg.click(tid("player-next-button"), force=True); await asyncio.sleep(0.5)
            print("   move: Next disabled while opening:", nxt_off, "| position now:", await text_of(pg, "player-subject-position"), flush=True)
            await wait_for(lambda: visible(pg, "solution-sheet"), 8)
            check("move: sheet is for the pressed question (Q1)", "Question 1" in await text_of(pg, "solution-sheet-title"), await text_of(pg, "solution-sheet-title"))
            await pg.click(tid("solution-sheet-close")); await asyncio.sleep(1.2)
            q = await text_of(pg, "player-question-text")
            check("move: after close the student is back on the question whose solution was seen", "Edge question 1" in q, q)
            await pg.close()
        if want("move"): await run("move", s14)

        # Tablet 900: side panel; head row not moved, row inside the column
        tctx = await b.new_context(viewport={"width": 900, "height": 1100}, storage_state=storage)
        await tctx.route("**/api/jl/**", jl)
        async def s8():
            P = Paper("fx-t1e-tab")
            pg = await open_paper(tctx, P, errors)
            bb = await pg.locator(tid("player-solution-button")).bounding_box()
            head = await pg.locator(tid("player-star-button")).bounding_box()
            card = await pg.locator(tid("question-reading-surface")).bounding_box()
            check("tab: row between head and card", bb and head and card and bb["y"] >= head["y"] + head["height"] - 1 and bb["y"] + bb["height"] <= card["y"] + 1, (head, bb, card))
            check("tab: button right-aligned within card column", bb and card and abs((bb["x"] + bb["width"]) - (card["x"] + card["width"])) <= 24, (bb, card))
            await pg.click(tid("player-solution-button"))
            check("tab: sheet opens full-screen", await wait_for(lambda: visible(pg, "solution-sheet"), 8))
            await pg.screenshot(path=f"{OUT}/8_tablet_sheet.png")
            await pg.click(tid("solution-sheet-close")); await asyncio.sleep(1)
            await pg.screenshot(path=f"{OUT}/8_tablet.png")
            await pg.close()
        if want("tab"): await run("tab", s8)
        await b.close()
    check("no page errors", not errors, errors[:3])
    check("nothing written to the real website", not blocked, blocked[:5])
    print(f"\nRESULT {len(OK)}/{len(OK) + len(BAD)} passed at {WIDTH}px; failed: {BAD}")

async def _not(page, t): return not await visible(page, t)
async def _q(page, want): return want in await text_of(page, "player-question-text")
asyncio.run(main())
