"""The browser arena signs students in on jeelive.ai itself (website contract v2, backend/rf_website.py).

Preview tests: TEST accounts sign in on the real website (its own /api/auth/phone and /api/auth/logout), and the
website's one-time code comes back to the preview instead of the live app. The website only ever returns to the live
address (the only one registered with it), so the test browser turns that single hop around; everything else is the
real thing: the website's connect page, the swap with the app's server key, the website's check of the link and its
sign-out. Redirect hops cannot be intercepted by the test browser, so the two hops of a bounce are made page
navigations here, and the live address itself is never reached. Nothing personal is printed."""
import json

SITE = "https://jeelive.ai"
LIVE = "https://jeelive-mobile.emergent.host"


def _hop(url):
    return f"<!doctype html><meta name=referrer content=no-referrer><script>location.replace({json.dumps(url)})</script>"


async def allow_bounce(ctx, base, log=None):
    """This test browser may ask the website from the preview, and the website's answer comes back to the preview.
    `log` (a list) gets one word per hop: "bounce", "code", "guest", "stay"."""
    await ctx.add_cookies([{"name": "jl_rf_bounce_test", "value": "1", "url": base}])

    async def ours(route):
        resp = await route.fetch(max_redirects=0)
        loc = resp.headers.get("location", "")
        if loc.startswith(SITE + "/"):
            log is not None and log.append("bounce")
            await route.fulfill(status=200, content_type="text/html", headers={"Cache-Control": "no-store"}, body=_hop(loc))
        else:
            log is not None and log.append("stay")
            await route.fulfill(response=resp)

    async def theirs(route):
        resp = await route.fetch(max_redirects=0)
        loc = resp.headers.get("location", "")
        if not loc.startswith(LIVE + "/api/arena/website-signin?"):
            log is not None and log.append("other")
            await route.fulfill(response=resp)
            return
        log is not None and log.append("guest" if "guest=1" in loc else "code")
        await route.fulfill(status=200, content_type="text/html", headers={"Cache-Control": "no-store"}, body=_hop(base + loc[len(LIVE):]))

    async def never_live(route):  # a test must never send the website's answer to the live app
        log is not None and log.append("LIVE-BLOCKED")
        await route.abort()

    await ctx.route(base + "/api/arena/website-connect**", ours)
    await ctx.route(SITE + "/api/rapid-fire/connect**", theirs)
    await ctx.route(LIVE + "/**", never_live)


BROWSER = {"Origin": SITE, "Sec-Fetch-Site": "same-origin"}  # as the website's own sign-in page sends them


async def website_sign_in(ctx, phone, pin):
    """A TEST student signs in on jeelive.ai itself in this browser (the website's own sign-in, as its page makes it:
    a browser sign-in replaces the one this browser had, website auth.py end_previous)."""
    r = await ctx.request.post(SITE + "/api/auth/phone", data={"phone": phone, "pin": pin}, headers=BROWSER)
    assert r.ok, f"the website sign-in answered {r.status}"


async def website_sign_out(ctx):
    """The student signs out on jeelive.ai in this browser."""
    r = await ctx.request.post(SITE + "/api/auth/logout", headers=BROWSER)
    assert r.ok, f"the website sign-out answered {r.status}"


async def website_leave(ctx):
    """End of a test: whatever TEST sign-in this browser made on jeelive.ai ends (nothing to end is fine too)."""
    try:
        await ctx.request.post(SITE + "/api/auth/logout", headers=BROWSER)
    except Exception:
        pass


async def arena_student(ctx, page, base, phone, pin, path="/api/arena", landing="rapid-fire-home", timeout=60000):
    """Signs a TEST student in on the website, then opens the arena: the one bounce brings them in as themselves."""
    await website_sign_in(ctx, phone, pin)
    await allow_bounce(ctx, base)
    await page.goto(base + path)
    await page.wait_for_selector(f'[data-testid="{landing}"]', timeout=timeout)
