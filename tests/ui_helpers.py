"""Shared UI-check steps. Phase 19 added a once-a-day "TODAY'S BIG MATCH" pop-up on the Arena (by design), so any check that
opens the Arena (/quiz) must close it first: rf-battles-history (rf-start-sprint-lom is retired: stale selector; see p45-regression-chapter-rf), p15-quickmatch-guest-bot-leave."""


async def dismiss_daily_popup(page, wait_ms: int = 4000) -> bool:
    """Taps EXIT on the daily pop-up if it shows within wait_ms; returns True if it was closed. Safe to call when it never shows."""
    try:
        await page.get_by_test_id("daily-popup-exit").wait_for(state="visible", timeout=wait_ms)
    except Exception:
        return False
    await page.get_by_test_id("daily-popup-exit").click()
    await page.get_by_test_id("daily-popup").wait_for(state="hidden", timeout=4000)
    return True


async def open_arena(page, base_url: str) -> None:
    """Open the Arena and close the daily pop-up: the first step of the old Arena checks."""
    await page.goto(base_url.rstrip("/") + "/quiz")
    await page.get_by_test_id("arena-bar").wait_for(timeout=60000)
    await dismiss_daily_popup(page)
