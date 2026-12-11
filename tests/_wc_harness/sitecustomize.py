"""Test harness only (tests/regress_all.sh puts this folder first on PYTHONPATH and sets WC_OFF=1): every browser context
the older checks open sees the owner's Witcircle switches all off, so those checks keep checking what they were written
for, today's JEELIVE app (old JEELIVE builds and safe mode give students exactly that). The Witcircle checks
(tests/witcircle_*.py, t1_witcircle_*.py) run without WC_OFF and set the switches they test themselves.

Nothing in the app reads this file; it changes only what a test browser is told by GET /api/app/switches."""
import os

if os.environ.get("WC_OFF") == "1":
    OFF = {"safe": False, "neet": False, "choose": False, "confirm": False, "brand": False}
    PATTERN = "**/api/app/switches*"

    try:
        from playwright.sync_api._generated import Browser as _SyncBrowser

        def _off(route):
            try:
                resp = route.fetch()
                data = resp.json()
                data["witcircle"] = dict(OFF)
                route.fulfill(response=resp, json=data)
            except Exception:  # noqa: BLE001
                route.continue_()

        _sync_ctx, _sync_page = _SyncBrowser.new_context, _SyncBrowser.new_page

        def _new_context(self, *a, **k):
            ctx = _sync_ctx(self, *a, **k)
            ctx.route(PATTERN, _off)
            return ctx

        def _new_page(self, *a, **k):
            page = _sync_page(self, *a, **k)
            page.context.route(PATTERN, _off)
            return page

        _SyncBrowser.new_context, _SyncBrowser.new_page = _new_context, _new_page

        # A check's own catch-all route (added after this one) answers first: when it passes the switches call on
        # (continue_) or answers it with JSON (fulfill), the switches are still turned off here.
        from playwright.sync_api._generated import Route as _SyncRoute
        _s_continue, _s_fulfill = _SyncRoute.continue_, _SyncRoute.fulfill

        def _is_switches(route):
            return "/api/app/switches" in route.request.url and route.request.method == "GET"

        def _continue(self, *a, **k):
            if _is_switches(self) and not a and not k:
                try:
                    resp = self.fetch()
                    data = resp.json()
                    data["witcircle"] = dict(OFF)
                    return _s_fulfill(self, response=resp, json=data)
                except Exception:  # noqa: BLE001
                    pass
            return _s_continue(self, *a, **k)

        def _fulfill(self, *a, **k):
            if _is_switches(self) and isinstance(k.get("json"), dict):
                k["json"] = {**k["json"], "witcircle": dict(OFF)}
            return _s_fulfill(self, *a, **k)

        _SyncRoute.continue_, _SyncRoute.fulfill = _continue, _fulfill
    except Exception:  # noqa: BLE001  (no Playwright here: nothing to do)
        pass

    try:
        from playwright.async_api._generated import Browser as _AsyncBrowser

        async def _aoff(route):
            try:
                resp = await route.fetch()
                data = await resp.json()
                data["witcircle"] = dict(OFF)
                await route.fulfill(response=resp, json=data)
            except Exception:  # noqa: BLE001
                await route.continue_()

        _async_ctx, _async_page = _AsyncBrowser.new_context, _AsyncBrowser.new_page

        async def _anew_context(self, *a, **k):
            ctx = await _async_ctx(self, *a, **k)
            await ctx.route(PATTERN, _aoff)
            return ctx

        async def _anew_page(self, *a, **k):
            page = await _async_page(self, *a, **k)
            await page.context.route(PATTERN, _aoff)
            return page

        _AsyncBrowser.new_context, _AsyncBrowser.new_page = _anew_context, _anew_page

        from playwright.async_api._generated import Route as _AsyncRoute
        _a_continue, _a_fulfill = _AsyncRoute.continue_, _AsyncRoute.fulfill

        def _a_is_switches(route):
            return "/api/app/switches" in route.request.url and route.request.method == "GET"

        async def _acontinue(self, *a, **k):
            if _a_is_switches(self) and not a and not k:
                try:
                    resp = await self.fetch()
                    data = await resp.json()
                    data["witcircle"] = dict(OFF)
                    return await _a_fulfill(self, response=resp, json=data)
                except Exception:  # noqa: BLE001
                    pass
            return await _a_continue(self, *a, **k)

        async def _afulfill(self, *a, **k):
            if _a_is_switches(self) and isinstance(k.get("json"), dict):
                k["json"] = {**k["json"], "witcircle": dict(OFF)}
            return await _a_fulfill(self, *a, **k)

        _AsyncRoute.continue_, _AsyncRoute.fulfill = _acontinue, _afulfill
    except Exception:  # noqa: BLE001
        pass
