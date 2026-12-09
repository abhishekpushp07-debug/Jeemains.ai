# Contacts A3: "Dost dhundo" on the Mission tab at phone sizes (TEST A 9000004281, read-only). The web preview has no
# address book, so made-up contacts and permission answers are handed in (window.__JL_FAKE_CONTACTS__, development
# preview only), and every /api/rf/contacts answer is made in the browser: nothing reaches our database, and every
# non-GET under /api/jl outside /auth is stopped.
# A: the card, the whole sheet, "Abhi nahi" asks nothing, "Haan" asks the phone once, then the yes, contacts in parts of
#    500 (Indian mobiles only, each once, names tidied) with a progress bar, friends found (Add friend, Challenge),
#    a reload sends nothing, a week later only the changed contact goes, "Contacts band karo".
# B: refused twice: one more ask, then "Settings kholo"; no yes is kept and nothing is read.
# Usage: python3 tests/contacts_card_check.py [width]
import asyncio, json, sys, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = 844
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, errs, blocked = [], [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + f"{W}: " + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

CONTACTS = [{"name": f"Friend {i}", "numbers": [f"98{i:08d}"]} for i in range(1200)] + [
    {"name": "  Rahul   School ", "numbers": ["+91 98765 43210", "09876543210"]},   # one number twice: sent once
    {"name": "US uncle", "numbers": ["+1 415 555 0100"]},                          # not an Indian mobile
    {"name": "Office", "numbers": ["1800 123 456"]},
    {"name": "No number", "numbers": []},
]
FRIENDS = [
    {"pid": "P0000000A", "name": "Rahul R", "avatar": None, "frame": None, "entry": None, "level": 3, "online": True, "seen_ts": None, "crown": None, "friend": False, "saved_as": "Rahul School"},
    {"pid": "P0000000B", "name": "Priya", "avatar": None, "frame": None, "entry": None, "level": 7, "online": False, "seen_ts": None, "crown": None, "friend": True, "saved_as": None},
]

class Server:
    def __init__(self, day_left=5000):
        self.state = {"on": True, "version": "c1", "consent": None, "kept": 0, "last_ts": None, "friends": []}
        self.calls, self.parts, self.day_left = [], [], day_left

    async def handle(self, route):
        r = route.request
        path = r.url.split("/api/rf/contacts", 1)[1]
        body = json.loads(r.post_data) if r.post_data else None
        self.calls.append((r.method, path.split("?")[0], body))
        s = self.state
        if r.method == "GET":
            return await route.fulfill(status=200, json=s, headers={"cache-control": "no-store"})
        if path == "/consent":
            s["consent"] = {"version": body["version"], "ts": time.time()}
            return await route.fulfill(status=200, json=s["consent"])
        if path == "/batch":
            self.parts.append(body["contacts"])
            kept = min(len(body["contacts"]), self.day_left)
            self.day_left -= kept
            s["kept"] += kept
            s["friends"] = [dict(f) for f in FRIENDS]
            return await route.fulfill(status=200, json={"kept": kept, "skipped": len(body["contacts"]) - kept, "left_today": self.day_left})
        if path == "/friend":
            for f in s["friends"]:
                if f["pid"] == body["pid"]:
                    f["friend"] = True
            return await route.fulfill(status=200, json={"friend": FRIENDS[0]})
        if path == "/stop":
            s.update(consent=None, kept=0, friends=[])
            return await route.fulfill(status=200, json={"wiped": 3})
        return await route.fulfill(status=404, json={})

async def signed_in(b, fake, server):
    ctx = await b.new_context(viewport={"width": W, "height": H})
    await ctx.add_init_script("window.__JL_FAKE_CONTACTS__ = " + json.dumps(fake))
    async def jl(route):
        r = route.request
        if r.method != "GET" and "/api/jl/auth" not in r.url:
            blocked.append(r.url); await route.fulfill(status=418, body="{}")
        else:
            await route.continue_()
    await ctx.route("**/api/jl/**", jl)
    await ctx.route("**/api/rf/contacts**", server.handle)
    page = await ctx.new_page()
    page.on("pageerror", lambda x: errs.append(str(x)))
    await page.goto(BASE)
    await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
    await page.fill(tid("entry-phone-input"), "9000004281")
    await page.fill(tid("entry-pin-input"), "4281")
    await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
    await page.click(tid("entry-continue-button"))
    await page.wait_for_selector(tid("home-screen"), timeout=90000)
    return ctx, page

async def mission(page):
    await page.click(tid("tab-mission"))
    await page.wait_for_selector(tid("mission-screen"), timeout=30000)
    await page.wait_for_selector(tid("contacts-card"), timeout=30000)
    await page.locator(tid("contacts-card")).scroll_into_view_if_needed()

async def wait(cond, secs=20):
    t0 = time.time()
    while time.time() - t0 < secs:
        if await cond():
            return True
        await asyncio.sleep(0.25)
    return False

async def fake_of(page):
    return await page.evaluate("window.__JL_FAKE_CONTACTS__.asked || 0")

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])

        # ---- A: permission given ----
        srv = Server()
        ctx, page = await signed_in(b, {"access": {"granted": False, "status": "undetermined", "canAskAgain": True},
                                        "afterAsk": {"granted": True, "status": "granted", "canAskAgain": True}, "contacts": CONTACTS}, srv)
        await mission(page)
        check("card: Dost dhundo with its button", await page.locator(tid("contacts-start")).is_visible() and "Dost dhundo" in await page.locator(tid("contacts-card")).inner_text())
        check("the state is only read until the student acts", srv.calls and all(c[0] == "GET" for c in srv.calls), srv.calls)
        await page.click(tid("contacts-start"))
        await page.wait_for_selector(tid("contacts-sheet"))
        sheet = await page.locator(tid("contacts-sheet")).inner_text()
        check("sheet: what, where, who, when, how to stop", all(w in sheet for w in ("Kya padha jaata hai", "Kahan jaata hai", "Kaun dekhta hai", "Kab bheje jaate hain", "Kaise band karein", "Contacts band karo")), sheet[:200])
        check("sheet: honest about the team", "bheje gaye number (naam ke bina)" in sheet and "band taale" in sheet)
        await page.click(tid("contacts-not-now"))
        await page.wait_for_selector(tid("contacts-sheet"), state="detached")
        check("Abhi nahi: the phone is not asked, no yes kept", await fake_of(page) == 0 and not [c for c in srv.calls if c[0] == "POST"], srv.calls)
        await page.click(tid("contacts-start"))
        await page.click(tid("contacts-yes"))
        ok = await wait(lambda: page.locator(tid("contacts-title")).filter(has_text="2 dost JEELIVE par").count(), 40)
        check("Haan: the phone asked once, then the yes, then the contacts", ok and await fake_of(page) == 1 and [c[1] for c in srv.calls if c[0] == "POST"][:1] == ["/consent"], srv.calls[:3])
        consent = next(c[2] for c in srv.calls if c[1] == "/consent")
        check("the yes names the sheet's version", consent["version"] == "c1" and consent["platform"] in ("android", "ios"), consent)
        sizes = [len(x) for x in srv.parts]
        check("parts of 500: 500, 500, 201", sizes == [500, 500, 201], sizes)
        sent = [c for part in srv.parts for c in part]
        numbers = [c["number"] for c in sent]
        check("only Indian mobiles, each once", len(numbers) == len(set(numbers)) == 1201 and "9876543210" in numbers and not any(n.startswith(("1", "+")) for n in numbers))
        check("names tidied", {"number": "9876543210", "name": "Rahul School"} in sent)
        check("only number and name are sent", all(set(c) == {"number", "name"} for c in sent))
        card = await page.locator(tid("contacts-card")).inner_text()
        check("friends listed by the saved name, Rapid Fire name beside", "Rahul School" in card and (("Rapid Fire: " if W >= 360 else "") + "Rahul R · Level 3 · Online") in card and "Priya" in card, card[:300])
        check("Add friend for a new one, Challenge for a friend", await page.locator(tid("contacts-add-P0000000A")).is_visible() and await page.locator(tid("contacts-challenge-P0000000B")).is_visible())
        await page.click(tid("contacts-add-P0000000A"))
        ok = await wait(lambda: page.locator(tid("contacts-challenge-P0000000A")).count())
        check("Add friend: asked for that player, then Challenge", ok and ("POST", "/friend", {"pid": "P0000000A"}) in srv.calls)
        sw = await page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]")
        check("no sideways scroll", sw[0] <= sw[1], sw)
        small = await page.evaluate("""[...document.querySelectorAll('[data-testid^="contacts-"][role="button"], [data-testid^="contacts-"] [role="button"]')]
            .filter(e => e.offsetParent).map(e => [e.getAttribute('data-testid'), Math.round(e.getBoundingClientRect().height)]).filter(x => x[1] < 44)""")
        check("every button at least 44 px tall", small == [], small)
        await page.screenshot(path=f"/tmp/contacts_{W}.jpeg", quality=40, type="jpeg")
        await page.click(tid("contacts-challenge-P0000000B"))
        ok = await wait(lambda: page.evaluate("location.pathname.startsWith('/rapid/challenge') && location.search.includes('P0000000B')"))
        check("Challenge opens the friend's challenge", ok, await page.evaluate("location.href"))

        n0 = len(srv.parts)
        await page.goto(BASE + "/mission")
        await page.wait_for_selector(tid("contacts-card"), timeout=60000)
        await asyncio.sleep(2)
        check("a reload within the week sends nothing", len(srv.parts) == n0, len(srv.parts))

        await page.evaluate("""(() => { const f = window.__JL_FAKE_CONTACTS__; f.access = f.afterAsk || f.access; f.contacts[3].name = 'Friend 3 new'; })()""")  # the reload re-ran the init script; a phone keeps its permission
        await page.evaluate("Object.keys(localStorage).filter(k => k.startsWith('jl_contacts_at_')).forEach(k => localStorage.removeItem(k))")
        await page.click(tid("tab-index"))
        await page.wait_for_selector(tid("home-screen"))
        await page.click(tid("tab-mission"))
        ok = await wait(lambda: asyncio.sleep(0, len(srv.parts) > n0), 20)
        check("a week later: only the changed contact goes", ok and srv.parts[n0:] == [[{"number": "9800000003", "name": "Friend 3 new"}]], srv.parts[n0:])
        # (the fake list is the one on the page: a reload brings the original back)

        await page.click(tid("contacts-stop"))
        await page.wait_for_selector(tid("contacts-stop-sheet"))
        await page.click(tid("contacts-stop-yes"))
        ok = await wait(lambda: page.locator(tid("contacts-start")).count())
        check("Contacts band karo: asked the server, back to the first card", ok and ("POST", "/stop", {}) in srv.calls)
        await ctx.close()

        # ---- A2: the day's limit ----
        srv = Server(day_left=700)
        ctx, page = await signed_in(b, {"access": {"granted": True, "status": "granted", "canAskAgain": True}, "contacts": CONTACTS}, srv)
        await mission(page)
        await page.click(tid("contacts-start"))
        await page.click(tid("contacts-yes"))
        ok = await wait(lambda: page.locator(tid("contacts-note")).count(), 40)
        check("day's limit: stops after the server's 5,000 and says so", ok and [len(x) for x in srv.parts] == [500, 500] and "Aaj ke 5,000" in await page.locator(tid("contacts-note")).inner_text(), [len(x) for x in srv.parts])
        check("permission already given: the phone is not asked again", await fake_of(page) == 0)
        await ctx.close()

        # ---- B: refused twice ----
        srv = Server()
        no = {"granted": False, "status": "denied", "canAskAgain": True}
        ctx, page = await signed_in(b, {"access": {"granted": False, "status": "undetermined", "canAskAgain": True}, "afterAsk": no, "contacts": CONTACTS}, srv)
        await mission(page)
        await page.click(tid("contacts-start"))
        await page.click(tid("contacts-yes"))
        await page.wait_for_selector(tid("contacts-denied"), timeout=15000)
        check("refused once: the reason and one more ask", (await page.locator(tid("contacts-yes")).inner_text()).strip() == "Ek baar aur poochho")
        await page.click(tid("contacts-yes"))
        await page.wait_for_selector(tid("contacts-blocked"), timeout=15000)
        check("refused again: Settings kholo", await page.locator(tid("contacts-settings")).is_visible() and await fake_of(page) == 2)
        await page.click(tid("contacts-yes"))
        await asyncio.sleep(1)
        check("no third ask from the app", await fake_of(page) == 2)
        check("nothing kept or read without permission", not [c for c in srv.calls if c[0] == "POST"] and not srv.parts, srv.calls)
        await page.click(tid("contacts-not-now"))
        check("Abhi nahi closes; the card stays", await page.locator(tid("contacts-start")).is_visible())
        await ctx.close()

        check("no website writes", blocked == [], blocked)
        check("no page errors", errs == [], errs[:3])
        await b.close()
    print(f"{len(OK)} passed, {len(BAD)} failed at {W}")

asyncio.run(main())
