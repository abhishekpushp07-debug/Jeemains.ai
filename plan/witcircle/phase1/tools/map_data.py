#!/usr/bin/env python3
"""Phase 1 of the Witcircle plan: today's app read from its data and its running server. Read-only: it counts, groups
and reads; it never writes to the database, the website or a phone.

    cd /app/plan/witcircle/phase1 && python3 tools/map_data.py

  M_builds.md          the app builds still in use
  N_stories.md         every story, its slides and links
  O_notifications.md   every notification type and text
  R_ceo.md             the CEO dashboard's routes and fields (field names only, never values)
  S_quiz_split.md      Quiz today: what is kept for each exam, what is shared
  T_neet_bank.md       the saved NEET material: cards per subject and chapter, diagrams, state
  X_partner_off.md     the separate partner app's parts: switched off and frozen"""
import asyncio
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
BE, FE = Path("/app/backend"), Path("/app/frontend")
sys.path.insert(0, str(BE))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(BE / ".env")
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

LOCAL = "http://localhost:8001"
STAMP = f"{datetime.now(timezone(timedelta(hours=5, minutes=30))):%d %b %Y}"
TS = Path("/app/handoff/partner_book/ts_strings.js")


def get(path, headers=None):
    req = urllib.request.Request(LOCAL + path, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
            return r.status, json.loads(body) if body[:1] in (b"{", b"[") else None
    except urllib.error.HTTPError as e:
        return e.code, None


def keys(v, prefix="", out=None):
    """Field names of an answer, lists folded to their first element (`[]`)."""
    out = out if out is not None else []
    if isinstance(v, dict):
        for k, x in v.items():
            name = f"{prefix}.{k}" if prefix else k
            if name not in out:
                out.append(name)
            keys(x, name, out)
    elif isinstance(v, list) and v:
        keys(v[0], prefix + "[]", out)
    return out


def code(t):
    t = str(t).replace("\n", " ⏎ ").replace("|", "/")
    return f"`` {t} ``" if "`" in t else f"`{t}`"


def texts(files):
    run = subprocess.run(["node", str(TS)], input=json.dumps([str(f) for f in files]), capture_output=True, text=True, check=True)
    return json.loads(run.stdout)


async def main():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]

    # ---------- M: builds ----------
    apps = Counter()
    async for d in db.push_devices.find({}, {"app": 1, "platform": 1, "on": 1}):
        apps[(d.get("platform"), d.get("app"), bool(d.get("on")))] += 1
    m = [f"# M. The app builds still in use ({STAMP})", "",
         "**App Health keeps no build numbers.** Its page (`/api/owner/health`) counts server routes, response times, jobs and the website's answers, "
         "not which build asked (`backend/health_stats.py`). The app's analytics (`src/jlTracker.ts`, the website's JLive Command) send the platform "
         "and the screen, not the build either. So today the only record of builds is the phones that turned notifications on "
         "(`push_devices.app`, written by `backend/push_devices.py`), on this preview:", "",
         "| Platform | Build (as the phone says) | Notifications on | Phones |", "| --- | --- | :-: | ---: |"]
    m += [f"| {p} | `{a}` | {'✓' if on else ''} | {n} |" for (p, a, on), n in sorted(apps.items(), key=lambda x: str(x))]
    m += ["", "**What a build sends today:** no build number on its calls. The only marks are `X-JL-Surface` (`ios`, `android` or `web`, "
          "`src/api/client.ts`; the server passes it on for sign-up, test start and submit) and the app version in the notification sign-up "
          "(`src/push/push.ts`, from `app.json` `version`, today `1.0.0`). So Phase 2 gives every Witcircle build its own mark on every call, and a call "
          "without it is an old JEELIVE build.", "",
          "Production has its own database: the same count there needs the owner's live data (Phase 2, pocket P, adds a build count to App Health). "
          "Until then every build in use is a JEELIVE build, and Phase 2 treats every build without the Witcircle mark as old.", ""]
    (HERE / "M_builds.md").write_text("\n".join(m))

    # ---------- N: stories ----------
    status, row = get("/api/app/stories")
    n = [f"# N. Every story, its slides and links ({STAMP})", "",
         f"Home's Stories row as this server answers it today (`GET /api/app/stories`, status {status}), then the app's own story parts "
         "(`frontend/src/stories/`): the slides' words and the screens their buttons open.", ""]
    if isinstance(row, dict):
        n += ["## The row's fields", "", ", ".join(code(k) for k in keys(row)[:120]), ""]
        items = next((v for k, v in row.items() if isinstance(v, list) and v and isinstance(v[0], dict)), [])
        if items:
            cols = [c for c in ("id", "title", "name", "state", "status", "order", "kind", "date", "edition", "live") if any(c in i for i in items)]
            n += [f"## Stories in the row: {len(items)}", "", "| " + " | ".join(cols) + " |", "|" + " --- |" * len(cols)]
            n += ["| " + " | ".join(str(i.get(c, "")).replace("|", "/") for c in cols) + " |" for i in items] + [""]
    files = sorted((FE / "src" / "stories").glob("*.ts*")) + [FE / "app" / "stories" / "[id].tsx"]
    tx = texts(files)
    for f in files:
        src = f.read_text()
        links = sorted(set(re.findall(r"['\"`](/(?:\(tabs\)/)?[a-z][\w\-/\[\]]*)['\"`]", src)))
        shown = [(l, ctx, t) for l, kind, ctx, t in tx[str(f)]["texts"] if kind == "jsx" or (re.search(r"[A-Z ]", t) and " " in t and not t.startswith(("/", "@")))]
        n += [f"## `{f.relative_to(FE)}` ({len(shown)} texts, {len(links)} links)", ""]
        if links:
            n += ["Links: " + ", ".join(code(x) for x in links), ""]
        n += [f"- L{l}{' · ' + c if c else ''}: {code(t[:220])}" for l, c, t in shown] + [""]
    taps = Counter()
    async for d in db.story_taps.find({}, {"story": 1, "button": 1, "n": 1}):
        taps[(d.get("story"), d.get("button"))] += int(d.get("n") or 0)
    n += ["## Taps counted so far (story, button: taps)", ""] + [f"- `{s}` · `{b}`: {c}" for (s, b), c in sorted(taps.items(), key=str)] + [""]
    (HERE / "N_stories.md").write_text("\n".join(n))

    # ---------- O: notifications ----------
    o = [f"# O. Every notification type and text ({STAMP})", "",
         "## Push notifications", "",
         "Only the owner sends them, from `/api/owner/notify` (`backend/push_panel.py`, delivered by `backend/push_send.py` through the owner's Firebase "
         "and Apple keys). The app itself schedules none (no `scheduleNotificationAsync` anywhere in `frontend`). Kinds in the code: `test` (to one "
         "number), `all` (every phone that turned them on), `exam` (the phones of one exam's students). The words are the owner's own, typed each time.", "",
         "Sent so far on this preview (kind, audience, title, body):", ""]
    async for d in db.push_sends.find({}, {"kind": 1, "audience": 1, "title": 1, "body": 1, "at": 1}).sort("at", 1):
        o.append(f"- `{d.get('kind')}` · {d.get('audience')} · {code(d.get('title'))} · {code(d.get('body'))}")
    push_files = sorted((FE / "src" / "push").glob("*.ts*"))
    ptx = texts(push_files) if push_files else {}
    o += ["", "## The app's own words about notifications (`frontend/src/push/`)", ""]
    for f in push_files:
        shown = [(l, t) for l, kind, ctx, t in ptx[str(f)]["texts"] if kind == "jsx" or (re.search(r"[A-Z]", t) and " " in t and not t.startswith(("/", "@")))]
        o += [f"### `{f.relative_to(FE)}`", ""] + [f"- L{l}: {code(t[:220])}" for l, t in shown] + [""]
    app = json.loads((FE / "app.json").read_text())["expo"]
    plug = [p for p in app.get("plugins", []) if (p[0] if isinstance(p, list) else p) == "expo-notifications"]
    o += ["## Store settings for notifications (`frontend/app.json`)", "", f"- expo-notifications plugin: {code(json.dumps(plug))}",
          f"- Android notification colour/icon: {code(json.dumps(app.get('notification') or app.get('android', {}).get('notification') or 'not set'))}", ""]
    kinds = Counter()
    async for d in db.rf_notices.find({}, {"kind": 1}):
        kinds[d.get("kind")] += 1
    o += ["## In-app notices (inside the arena, not push)", "", "`rf_notices` by kind: " + (", ".join(f"`{k}` {c}" for k, c in kinds.items()) or "none"),
          "Challenges waiting (`rf_challenges`) show as the red dot on the Quiz key and the Home banner (`src/rapid/ChallengeBanner.tsx`).", ""]
    (HERE / "O_notifications.md").write_text("\n".join(o))

    # ---------- R: CEO dashboard ----------
    tok = os.environ.get("CEO_API_TOKEN", "").strip()
    hdr = {"Authorization": f"Bearer {tok}"} if tok else {}
    r = [f"# R. The CEO dashboard's numbers and fields ({STAMP})", "",
         "Every CEO route, read once on this preview with the CEO key (read-only routes: `backend/ceo_api.py`, `ceo_rf_v2.py`, `contacts_ceo.py`, "
         "`rf_numbers.py`). Only the field names are written here, never a value. Phase 33 adds the student type to these without changing a field.", ""]
    for path in ("/api/ceo/overview", "/api/ceo/users", "/api/ceo/rapid/daily", "/api/ceo/economy/daily", "/api/ceo/mission", "/api/ceo/mission/links",
                 "/api/ceo/dream", "/api/ceo/signups", "/api/ceo/signups/daily", "/api/ceo/stories/daily", "/api/ceo/v2/rapid-fire/summary",
                 "/api/ceo/v2/rapid-fire/compare", "/api/ceo/contacts", "/api/ceo/contacts/list", "/api/ceo/rapid/guests"):
        st, body = get(path, hdr)
        r += [f"## `{path}` (status {st})", "", ", ".join(code(k) for k in keys(body)) if body is not None else "(no JSON answer)", ""]
    (HERE / "R_ceo.md").write_text("\n".join(r))

    # ---------- S: Quiz split ----------
    s = [f"# S. Quiz today: what is kept for each exam, what is shared ({STAMP})", "",
         "`backend/exam_groups.py` draws the line: `Exam = JEE | NEET`; JEE subjects Physics, Chemistry, Mathematics (+ English, Logical Reasoning for "
         "BITSAT); NEET subjects Physics, Chemistry, Biology. NEET is an archive today (the NEET doors answer 410; `card_bank.py`: \"NEET is a "
         "preserved archive, not an actively synced/live bank\"). A record without an exam is JEE, except Biology, which was always NEET.", "",
         "## Records that carry an exam (counted by exam on this preview)", "", "| Collection | JEE | NEET | No exam | Other |", "| --- | ---: | ---: | ---: | ---: |"]
    for name in sorted(await db.list_collection_names()):
        if not name.startswith(("rf_", "story_")) or not await db[name].find_one({"exam": {"$exists": True}}, {"_id": 1}):
            continue
        by = Counter()
        async for g in db[name].aggregate([{"$group": {"_id": "$exam", "n": {"$sum": 1}}}]):
            by[g["_id"]] = g["n"]
        other = sum(v for k, v in by.items() if k not in ("JEE", "NEET", None))
        s.append(f"| `{name}` | {by.get('JEE', 0):,} | {by.get('NEET', 0):,} | {by.get(None, 0):,} | {other:,} |")
    split = Counter()
    async for d in db.rf_profiles.find({}, {"exam_stats": 1}):
        split.update((d.get("exam_stats") or {}).keys())
    s += ["", f"Player profiles (`rf_profiles.exam_stats`): JEE stats in {split.get('JEE', 0):,} profiles, NEET stats in {split.get('NEET', 0):,}. "
          "Each exam has its own XP, wins and right cards.", "",
          "## Kept for each exam today", "", "- XP, wins, right cards (`rf_profiles.exam_stats`); sprints, matches, cups, challenges, daily rounds, "
          "learning events (each record carries its `exam`, table above); the card bank and its chapters (`rf_cards.exam`).", "",
          "## Shared by both exams today (one per player)", "", "- Coins, diamonds, items owned and worn, avatar, streak and freezes, badges, the "
          "friend code (`rf_profiles` fields without an exam); friends (`rf_friends`), gangs (`rf_gangs`, no exam field), squads, the feed (`rf_feed`).", ""]
    (HERE / "S_quiz_split.md").write_text("\n".join(s))

    # ---------- T: NEET bank ----------
    t = [f"# T. The saved NEET material ({STAMP})", ""]
    total = Counter()
    async for g in db.rf_cards.aggregate([{"$group": {"_id": {"e": "$exam", "r": "$retired"}, "n": {"$sum": 1}}}]):
        total[(g["_id"].get("e"), bool(g["_id"].get("r")))] = g["n"]
    t += ["## Cards in the bank (`rf_cards`, this preview)", "", "| Exam | Active | Retired |", "| --- | ---: | ---: |"]
    t += [f"| {e} | {total.get((e, False), 0):,} | {total.get((e, True), 0):,} |" for e in sorted({k[0] for k in total}, key=str)] + [""]
    rows = []
    async for g in db.rf_cards.aggregate([{"$match": {"exam": "NEET"}}, {"$group": {
            "_id": {"s": "$subject", "c": "$chapter"}, "n": {"$sum": 1}, "retired": {"$sum": {"$cond": ["$retired", 1, 0]}},
            "diagrams": {"$sum": {"$cond": [{"$gt": ["$diagram", None]}, 1, 0]}}, "status": {"$addToSet": "$review_status"}}}]):
        rows.append((g["_id"].get("s"), g["_id"].get("c"), g["n"], g["retired"], g["diagrams"], sorted(str(x) for x in g["status"])))
    rows.sort(key=lambda x: (str(x[0]), str(x[1])))
    subj = Counter()
    for sub, _, cnt, *_ in rows:
        subj[sub] += cnt
    t += [f"## NEET cards by subject: {sum(subj.values()):,} in {len(rows)} chapters", "", "| Subject | Cards |", "| --- | ---: |"]
    t += [f"| {k} | {v:,} |" for k, v in sorted(subj.items(), key=str)] + ["", "## NEET cards by chapter", "",
          "| Subject | Chapter | Cards | Retired | With a diagram | Review state |", "| --- | --- | ---: | ---: | ---: | --- |"]
    t += [f"| {a} | {b} | {c:,} | {d:,} | {e:,} | {', '.join(f)} |" for a, b, c, d, e, f in rows]
    disk = sorted((BE / "rapidfire" / "cards").glob("biology__*.json"))
    t += ["", f"## Files on disk: `backend/rapidfire/cards/` has {len(disk)} Biology chapter files "
          f"({sum(p.stat().st_size for p in disk) / 1e6:.1f} MB); the NEET Physics and Chemistry cards share the JEE chapter files where the "
          "syllabus is the same (their `exam` field says which). Nothing here is shown to students today: the NEET doors answer 410.", ""]
    (HERE / "T_neet_bank.md").write_text("\n".join(t))

    # ---------- X: partner app off ----------
    feed = await db.partner_settings.find_one({"_id": "feed"}, {"on": 1}) or {"on": False}
    share = await db.partner_settings.find_one({"_id": "share"}, {"inbound_on": 1, "outbound_on": 1}) or {}
    st, _ = get("/api/partner/v1/feed/versions")
    x = [f"# X. The separate partner app's parts: off and frozen ({STAMP})", "",
         f"- Live data feed: switch `{'on' if feed.get('on') else 'off'}`; `GET /api/partner/v1/feed/versions` answers **{st}** (503 = off).",
         f"- Shared students, in: `{'on' if share.get('inbound_on') else 'off'}`; out: `{'on' if share.get('outbound_on') else 'off'}`.",
         "- Frozen: `backend/partner_feed.py`, `partner_share.py`, `partner_panel.py`, `partner_package.py` and `handoff/` are not edited by any "
         "Witcircle pocket. Their tests stay in the regression run (pocket J).", ""]
    (HERE / "X_partner_off.md").write_text("\n".join(x))
    print(json.dumps({"builds": sum(apps.values()), "stories_status": status, "neet_cards": sum(subj.values()), "neet_chapters": len(rows),
                      "feed_status": st, "feed_on": bool(feed.get("on")), "share": [bool(share.get("inbound_on")), bool(share.get("outbound_on"))]}))


asyncio.run(main())
