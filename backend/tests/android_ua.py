"""TEST-ONLY helper: make one Playwright page an Android phone for the website (navigator.userAgent), before its first visit.
Since 5 Dec 2026 Rapid Fire opens the browser Rapid Fire on laptops, desktops, iPhones and iPads; the walks that check the
Google Play contract use this so they keep checking it on Android, where it is unchanged."""
ANDROID_UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36'


async def as_android(page):
    cdp = await page.context.new_cdp_session(page)
    await cdp.send('Emulation.setUserAgentOverride', {'userAgent': ANDROID_UA})
    # the preview's PostHog script (public/index.html, not app code) asks /flags only on Android and gets 401: answer it here
    await page.route('https://us.i.posthog.com/**', lambda r: r.fulfill(status=200, body='{}', content_type='application/json'))
