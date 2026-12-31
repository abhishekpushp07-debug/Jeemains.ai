"""Phase 48: the photo vision check is the one paid AI call; tests never make it (they stub it where they test it)."""
import os
import re

import pymongo
import pytest

_RealMongoClient = pymongo.MongoClient


class _SharedMongoClient(_RealMongoClient):
    """P116 triage: the same (url, options) gives the same client for the whole run, and close() is a no-op. Many tests open a
    MongoClient inside a test or helper and never close it; in a full run that exhausted the local ports
    ("[Errno 99] Cannot assign requested address") and failed unrelated tests late in the suite."""
    _cache: dict = {}

    def __new__(cls, *a, **k):
        key = repr((a, sorted(k.items())))
        inst = cls._cache.get(key)
        if inst is None:
            inst = super().__new__(cls)
            inst._wc_ready = False
            cls._cache[key] = inst
        return inst

    def __init__(self, *a, **k):
        if getattr(self, "_wc_ready", False):
            return
        super().__init__(*a, **k)
        self._wc_ready = True

    def close(self):
        pass


pymongo.MongoClient = _SharedMongoClient


@pytest.fixture(autouse=True)
def _no_vision(monkeypatch):
    try:
        from features.colleges import pocket
        monkeypatch.setattr(pocket, "VISION", False)
    except Exception:
        pass
    yield


# Root (iteration 93): no test may write to the LIVE witcards collection. Every pymongo write method on <DB_NAME>.witcards
# raises inside the test process; tests that import cards use the isolated <DB_NAME>_pytest database instead.
_WRITES = ("insert_one", "insert_many", "update_one", "update_many", "replace_one", "delete_one", "delete_many",
           "bulk_write", "find_one_and_update", "find_one_and_replace", "find_one_and_delete", "drop")


from features.witcards.importer import LiveWitcardsWrite  # noqa: E402


@pytest.fixture(autouse=True, scope="session")
def _guard_live_witcards():
    from pymongo.collection import Collection
    from core.config import DB_NAME
    orig = {m: getattr(Collection, m) for m in _WRITES}

    def wrap(name, fn):
        def guarded(self, *a, **k):
            if self.database.name == DB_NAME and self.name == "witcards":
                raise LiveWitcardsWrite(f"tests may not {name} on the live {DB_NAME}.witcards collection")
            return fn(self, *a, **k)
        return guarded
    for m, fn in orig.items():
        setattr(Collection, m, wrap(m, fn))
    yield
    for m, fn in orig.items():
        setattr(Collection, m, fn)


_LIMITS_DB = []


def _limits_db():
    """P116 triage: ONE client for the whole run. A new MongoClient per test (1,800+ of them, never closed) ran the box out of
    local ports in a full run ("[Errno 99] Cannot assign requested address") and failed unrelated tests late in the suite."""
    if not _LIMITS_DB:
        from dotenv import dotenv_values
        from pymongo import MongoClient as _MC
        env = {**dotenv_values("/app/backend/.env"), **os.environ}
        url = env["MONGO_URL"]
        # the budget resets below are for the preview's local Mongo only - never a remote (production) database
        assert re.match(r"mongodb://(localhost|127\.0\.0\.1)(:\d+)?(/|$)", url), "tests reset rate-limit budgets: local Mongo only"
        _LIMITS_DB.append(_MC(url)[env["DB_NAME"]])
    return _LIMITS_DB[0]


@pytest.fixture(autouse=True, scope="session")
def _fresh_network_budgets():
    """P116 triage (environment): the whole suite runs from one address, so every per-network budget (guests a day, social
    actions, PIN resets, new accounts) carried over from the LAST run and failed old tests at random. Each run now starts with
    them empty; inside a run the tests that check a cap build it themselves. Per-number and per-player limits are untouched."""
    if os.environ.get("PYTEST_XDIST_WORKER", "gw0") == "gw0":  # once per run, not once per parallel worker
        _limits_db()["auth_limits"].delete_many({"key": {"$regex": "^(ip|create_ip|guest_ip|social_ip|reset_ip):"}})
    yield


@pytest.fixture(autouse=True)
def _reset_auth_ip_limits():
    """Root (iteration 98): every test starts with a fresh per-IP sign-in budget. The whole suite signs in from one IP, so the
    production per-IP limit (unchanged) would otherwise answer 429 late in the run. Per-phone PIN lockouts are untouched; the tests
    that check them build their own state inside the test."""
    _limits_db()["auth_limits"].delete_many({"key": {"$regex": "^(ip|create_ip):"}})  # P117: create_ip is per network too
    yield


@pytest.fixture(autouse=True, scope="session")
def _test_people_leave_old_test_gangs():
    """P116 triage (environment): the gang tests (phase 16/16 review/18) make new gangs with the TEST accounts every run and
    left them behind, so after a few runs those accounts hit the 10-gang cap ("You're already in 10 gangs") and the tests broke.
    Each run starts with the TEST people out of every gang except the seeded ones (G7E570…). Leaving keeps the gang records."""
    import requests as _rq
    if os.environ.get("PYTEST_XDIST_WORKER"):  # the TEST-people modules run in the sequential pass only
        yield
        return
    try:
        from features.accounts.test_accounts import T
    except Exception:  # no TEST accounts file on this machine: nothing to tidy
        yield
        return
    # the TEST numbers' PIN-reset budget (3 a day) is spent by the reset tests every run: each run starts with it fresh
    _limits_db()["auth_limits"].delete_many({"key": {"$in": [f"reset:{T.phone(n)}" for n in range(1, 7)]}})
    base, heads = "http://localhost:8001/api", {}
    for n in range(1, 7):
        try:
            r = _rq.post(f"{base}/account/signin", json={"phone": T.phone(n), "pin": T.pin(n)}, timeout=15)
            h = heads[n] = {"Authorization": "Bearer " + r.json()["token"]}
            for g in _rq.get(f"{base}/rf/gangs", headers=h, timeout=15).json().get("items", []):
                if not g["id"].startswith("G7E570"):
                    _rq.post(f"{base}/rf/gangs/{g['id']}/leave", headers=h, timeout=15)
        except Exception:
            continue
    # ... and the TEST people are friends again, none blocking another (the seed state; unfriend/block tests change it)
    codes = {n: _rq.get(f"{base}/rf/friends/code", headers=h, timeout=15).json().get("code") for n, h in heads.items()}
    pids = {n: _rq.get(f"{base}/rf/friends/code/{c}", headers=heads[n], timeout=15).json().get("pid") for n, c in codes.items() if c}
    for n, h in heads.items():  # only the missing links, so the per-player social budget isn't spent every run
        have = {f.get("pid") for f in (_rq.get(f"{base}/rf/friends", headers=h, timeout=15).json().get("items") or [])}
        for k in heads:
            if k != n and pids.get(k) and pids[k] not in have:
                _rq.delete(f"{base}/rf/blocks/{pids[k]}", headers=h, timeout=15)
                _rq.post(f"{base}/rf/friends", headers=h, json={"code": codes[k]}, timeout=15)
    yield


# P116 triage (environment): these modules move the server's ONE global QA clock (scripts/qa_clock). In a parallel run that
# would shift "today" under every other worker's tests, so under xdist they are skipped; the sequential pass runs them.
CLOCK_MODULES = {"test_match_phase97c.py", "test_phase18.py", "test_phase18_public.py", "test_phase19.py", "test_phase21.py",
                 "test_phase25_night_guard.py"}


# ... and these share the six TEST people's gangs/friends or the one All India round of the day, which a parallel worker
# changes under them (phase 16 gang war 4 == 5, phase 19 spot "outcome" missing in the first parallel run).
# All modules that sign in the six TEST accounts are in this set: in parallel they spend each other's per-player budgets.
SHARED_STATE_MODULES = {"test_p117_t1_public.py",  # checks the public ingress itself (https headers, wss)
                        "test_phase16.py", "test_phase16_review.py", "test_phase19_spot_t1.py", "test_phase71_security.py",
                        "test_phase71_idfix_pinreset.py", "test_phase15_public.py",
                        "test_iter11_quick.py", "test_iter28_gang_filter.py", "test_iter43_gang_recent.py", "test_iter78_owned_figs_aliases.py", "test_phase15.py", "test_phase18.py", "test_phase18_public.py", "test_phase20.py", "test_phase23.py", "test_phase23_public_api.py", "test_phase3.py", "test_phase4.py"}


SUPERSEDED = {  # tests of an earlier state the owner/root changed on purpose (each names its replacement)
    "test_phase134b.py::test_round2_order_botany_zoology_then_6_to_8": "Phase 139 Round 4: Botany and Zoology are complete, so chapter_order now leads with the next gaps (p-Block, Physics, Chemistry); tests/test_phase139.py + neet139r4 plan cover the R4 order",
    "test_phase134.py::test_portal_neet_off_and_quarantine_kept": "Phase 139 (iteration_150): root turned NEET Match ON in preview (portal.json NEET + allow_neet); tests/test_phase139.py checks the new state",
    "test_phase134.py::test_neet_content_hidden_off_preview_and_sets_are_neets_own": "Phase 139 (iteration_150): root turned NEET Match ON in preview (portal.json NEET + allow_neet); tests/test_phase139.py checks the new state",
    "test_match_release_r1.py::test_release_files_check_and_hold_only_jee": "Phase 139 (iteration_150): root turned NEET Match ON in preview (portal.json NEET + allow_neet); tests/test_phase139.py checks the new state",
    "test_match_release_r1.py::test_load_is_idempotent_never_deletes_and_keeps_old_packs": "Phase 139 (iteration_150): root turned NEET Match ON in preview (portal.json NEET + allow_neet); tests/test_phase139.py checks the new state",
    "test_phase105_backend.py::test_portal_flags": "Phase 139 (iteration_150): root turned NEET Match ON in preview (portal.json NEET + allow_neet); tests/test_phase139.py checks the new state",
    "test_p134b_neet_match_t1.py::TestBudget::test_ledger_under_cap": "Phase 139 added the buckets neet-match-ncert-check ($5) and neet-match-emergent-r4 ($25); test_phase139 checks the check bucket",
    "test_p134b_neet_match_t1.py::TestRelease::test_published": "Phase 139: the NEET pool moves by reviewed releases (v2 check, iteration_149, round 4); counts follow the release records (test_tscheck_p134_neet_match, test_phase139)",
    "test_p134b_neet_match_t1.py::TestRelease::test_quarantined_kept": "Phase 139: the NEET pool moves by reviewed releases (v2 check, iteration_149, round 4); counts follow the release records (test_tscheck_p134_neet_match, test_phase139)",
    "test_p134b_neet_match_t1.py::TestCoverage::test_coverage_md": "Phase 139: the NEET pool moves by reviewed releases (v2 check, iteration_149, round 4); counts follow the release records (test_tscheck_p134_neet_match, test_phase139)",
    "test_p134b_neet_match_t1.py::TestPortal::test_catalog_and_jee_session": "Phase 139 (iteration_150): root turned NEET Match ON in preview (portal.json NEET + allow_neet); tests/test_phase139.py checks the new state",
    "test_p134b_neet_match_t1.py::TestJee::test_jee_count": "Phase 139: the NEET pool moves by reviewed releases (v2 check, iteration_149, round 4); counts follow the release records (test_tscheck_p134_neet_match, test_phase139)",
    "test_phase134_api.py::test_catalog_portal_flags": "Phase 139 (iteration_150): root turned NEET Match ON in preview (portal.json NEET + allow_neet); tests/test_phase139.py checks the new state",
    "test_phase134_api.py::test_catalog_neet_zero_jee_4088": "Phase 139 (iteration_150): root turned NEET Match ON in preview (portal.json NEET + allow_neet); tests/test_phase139.py checks the new state",
    "test_phase134_api.py::test_portal_json_file": "Phase 139 (iteration_150): root turned NEET Match ON in preview (portal.json NEET + allow_neet); tests/test_phase139.py checks the new state",
    "test_phase104.py::test_preview_portal_is_jee_on_neet_off_and_the_repo_file_is_unchanged": "Phase 139 (iteration_150): root turned NEET Match ON in preview (portal.json NEET + allow_neet); tests/test_phase139.py checks the new state",
}


def pytest_collection_modifyitems(config, items):
    for it in items:
        nid = it.nodeid.split("tests/", 1)[-1].split("[")[0]
        if nid in SUPERSEDED:
            it.add_marker(pytest.mark.skip(reason="superseded: " + SUPERSEDED[nid]))
    if not os.environ.get("PYTEST_XDIST_WORKER"):
        return
    clock = pytest.mark.skip(reason="moves the server-wide QA clock; runs in the sequential pass only (P116)")
    shared = pytest.mark.skip(reason="shares the TEST people / today's All India round with other modules; sequential pass only (P116)")
    for it in items:
        if it.fspath.basename in CLOCK_MODULES:
            it.add_marker(clock)
        elif it.fspath.basename in SHARED_STATE_MODULES:
            it.add_marker(shared)


@pytest.fixture(autouse=True)
def _fresh_motor_client_after_a_closed_loop():
    """P116 triage (environment): core.db keeps one Motor client, bound to the event loop of the first in-process test that used
    it. Once that test's asyncio.run() closed its loop, a later in-process test failed with "Event loop is closed" (order-
    dependent: test_phase71_idfix_pinreset::TestRewardHold in a full run). Rebind it whenever an earlier test bound it."""
    import sys as _sys
    m = _sys.modules.get("core.db")
    closed = m is not None and getattr(getattr(m._client, "delegate", None), "_closed", False)  # an app lifespan ran close_client()
    if m is not None and (closed or getattr(m._client, "_io_loop", None) is not None):
        # bound by an earlier test (asyncio.run, or a TestClient/anyio portal loop that may still be open in another
        # thread: "attached to a different loop"); every test starts with an unbound client
        from motor.motor_asyncio import AsyncIOMotorClient
        m._client = AsyncIOMotorClient(m.MONGO_URL, serverSelectionTimeoutMS=2000)  # the old one stays open: modules may hold it
    yield


@pytest.fixture(autouse=True, scope="session")
def _mongod_can_open_enough_files():
    """P116 triage (environment): the preview's mongod starts with a soft limit of 1,024 open files. A full run (many
    connections + every collection and index file) hit it, and WiredTiger aborted mongod mid-suite ("Too many open files",
    fassert 50853, SIGABRT at 04:15 and 05:36 on 27 Dec), failing whatever test ran next. Raise the soft limit of the running
    mongod up to its hard limit; production's managed Mongo is not touched."""
    import shutil
    import subprocess
    if shutil.which("prlimit") and shutil.which("pgrep"):
        pid = subprocess.run(["pgrep", "-x", "mongod"], capture_output=True, text=True).stdout.split()
        for p in pid[:1]:
            subprocess.run(["prlimit", "--pid", p, "--nofile=65536:1048576"], capture_output=True)
    yield


# P116 triage (environment): this box has only 1,024 local ports (32768-33791) and TIME_WAIT lasts 60 s. Module-level
# requests.get/post and httpx.get/post open a NEW connection per call, so a parallel run (or two runs back to back) ran out of
# ports ("[Errno 99] Cannot assign requested address") and failed whatever came next. They now share one keep-alive pool
# per process, with cookies off so no test sees another's cookies. Calls with transport-level options keep the original path.
import http.cookiejar as _cj  # noqa: E402

import httpx as _httpx  # noqa: E402
import requests as _requests  # noqa: E402

_NO_COOKIES = _cj.DefaultCookiePolicy(allowed_domains=[])
_rs = _requests.Session()
_rs.cookies.set_policy(_NO_COOKIES)
_rs.mount("http://", _requests.adapters.HTTPAdapter(pool_connections=8, pool_maxsize=64))
_rs.mount("https://", _requests.adapters.HTTPAdapter(pool_connections=8, pool_maxsize=64))
for _m in ("get", "post", "put", "patch", "delete", "head", "options", "request"):
    setattr(_requests, _m, getattr(_rs, _m))

_hx = _httpx.Client(cookies=_cj.CookieJar(policy=_NO_COOKIES), limits=_httpx.Limits(max_connections=64, max_keepalive_connections=32))
_HX_ONLY_ORIG = {"verify", "cert", "proxy", "proxies", "trust_env", "transport", "http2", "mounts"}


def _hx_call(name):
    orig = getattr(_httpx, name)

    def call(*a, **k):
        if _HX_ONLY_ORIG & set(k):
            return orig(*a, **k)
        k.setdefault("timeout", 5.0)  # httpx's own default for its module functions
        return getattr(_hx, name)(*a, **k)
    return call


for _m in ("get", "post", "put", "patch", "delete", "head", "options", "request"):
    setattr(_httpx, _m, _hx_call(_m))


# P116 triage (environment): in a parallel run, 4 workers' bursts through the public URL trip the edge's bot check
# ("Just a moment...") and its 429s. Under xdist the tests talk to the same server locally (load_dotenv never overrides an
# existing variable); the sequential pass still goes through the public ingress.
if os.environ.get("PYTEST_XDIST_WORKER"):
    os.environ.setdefault("EXPO_PUBLIC_BACKEND_URL", "http://localhost:8001")


@pytest.fixture(autouse=True)
def _pin_pre_p130(request, monkeypatch):
    """P126-P129 suites test their own (pre-P130) contract in-process: P130 is pinned OFF for them (its own contract is tests/test_phase130.py)."""
    if request.module.__name__.rsplit(".", 1)[-1] not in {"test_phase126", "test_phase127", "test_phase128", "test_phase129"}:
        yield
        return
    import features.rank.neet_state as ns
    import features.rank.neet_state_engine as eng
    monkeypatch.setattr(ns, "p130_on", lambda: False)
    for f in (ns.index, ns.state_data, eng.cells):
        f.cache_clear()
    yield
    monkeypatch.undo()
    for f in (ns.index, ns.state_data, eng.cells):
        f.cache_clear()
