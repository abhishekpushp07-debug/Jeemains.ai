"""Witcircle v6 Part 3 (NEET Quiz complete): cups, Cup Night, challenges, leagues, gang war, numbers by exam.

    python3 plan/witcircle/v6/part3/apply_part3.py            (dry run: every edit must find its old text once)
    python3 plan/witcircle/v6/part3/apply_part3.py --apply
"""
import sys
from pathlib import Path

B, F = Path("/app/backend"), Path("/app/frontend")

EDITS = {
    B / "cups.py": [
        ("from exam_groups import resolve_exam\n", "from exam_groups import Exam, require_active_exam, resolve_exam\n"),
        ("from social import blocked_uids, card, find_player\n", "from social import blocked_uids, card, find_player\nimport witcircle\n"),
        ('NIGHT_PICKS = [{"subject": s, "chapter": None} for s in ("Physics", "Chemistry", "Mathematics")]\n',
         'NIGHT_PICKS = [{"subject": s, "chapter": None} for s in ("Physics", "Chemistry", "Mathematics")]\n'
         '# Witcircle v6 part 3: NEET has its own Cup Night, an hour after JEE\'s (9 pm IST), on PCB; RF_CUP_NIGHT_NEET_AT moves it for QA only.\n'
         'NEET_NIGHT_HOUR, NEET_NIGHT_MINUTE = (int(x) for x in os.environ.get("RF_CUP_NIGHT_NEET_AT", "21:00").split(":"))\n'
         'NIGHT_PICKS_BY = {"JEE": NIGHT_PICKS, "NEET": [{"subject": s, "chapter": None} for s in ("Physics", "Chemistry", "Botany", "Zoology")]}\n'
         'NIGHT_LABEL = {"JEE": "PCM Mixed", "NEET": "PCB Mixed"}\n'),
        ('''def night_of(ts: float):
    """Today's Cup Night (IST date) and the moment it starts."""
    d = datetime.fromtimestamp(ts, IST)
    return d.strftime("%Y-%m-%d"), d.replace(hour=NIGHT_HOUR, minute=NIGHT_MINUTE, second=0, microsecond=0).timestamp()
''', '''def night_of(ts: float, exam: str = "JEE"):
    """Today's Cup Night of this exam: its key and the moment it starts. JEE's key is the IST date, as always; NEET's
    night is its own ("NEET-" + the date: its own seats, cups and champions)."""
    d = datetime.fromtimestamp(ts, IST)
    hour, minute = (NEET_NIGHT_HOUR, NEET_NIGHT_MINUTE) if exam == "NEET" else (NIGHT_HOUR, NIGHT_MINUTE)
    day = d.strftime("%Y-%m-%d")
    return (f"NEET-{day}" if exam == "NEET" else day), d.replace(hour=hour, minute=minute, second=0, microsecond=0).timestamp()


def exam_of_night(key: str) -> str:
    return "NEET" if key.startswith("NEET-") else "JEE"
'''),
        ('    gang_id: Optional[str] = Field(default=None, max_length=16)\n\n\nclass CupWatch(BaseModel):',
         '    gang_id: Optional[str] = Field(default=None, max_length=16)\n    exam: Optional[Exam] = None  # the arena\'s exam (Witcircle v6 part 3); an older app is JEE\n\n\nclass CupWatch(BaseModel):'),
        ('    async def mine(x_rf_user: Optional[str] = Header(None)):\n        """Your last 10 cups, newest first."""\n        uid = rf_user(x_rf_user)\n'
         '        docs = await db.rf_cups.find({"players.uid": uid, "status": {"$in": ["open", "live", "finished"]}}',
         '    async def mine(exam: Optional[Exam] = None, x_rf_user: Optional[str] = Header(None)):\n        """Your last 10 cups of this exam, newest first."""\n'
         '        uid, exam = rf_user(x_rf_user), require_active_exam(exam)\n'
         '        docs = await db.rf_cups.find({"players.uid": uid, "exam": exam, "status": {"$in": ["open", "live", "finished"]}}'),
        ('''        picks = normalise(NIGHT_PICKS)
        exam, scope = resolve_exam("JEE", picks[0]["subject"]), scope_fields(picks)
''', '''        picks = normalise(NIGHT_PICKS_BY[exam_of_night(day)])
        exam, scope = exam_of_night(day), scope_fields(picks)  # set by the night itself (the draw may run outside a request)
'''),
        ('''    async def night_now():
        now = time.time()
        day, start = night_of(now)
''', '''    async def night_now(exam="JEE"):
        now = time.time()
        day, start = night_of(now, exam)
'''),
        ('                task = drawing[day] = asyncio.create_task(night_tick())\n', '                task = drawing[day] = asyncio.create_task(night_tick(exam))\n'),
        ('''    async def night_tick():
        """Called every few seconds by every server: the 7:55 pm reminder, then the 8 pm draw (one server does it), even if nobody has the app open."""
        now = time.time()
        day, start = night_of(now)
''', '''    async def night_tick(exam=None):
        """Called every few seconds by every server: the 7:55 pm reminder, then the 8 pm draw (one server does it), even if nobody has the app open.
        Without an exam: JEE's night, then NEET's while the owner has NEET on and safe mode off (outside a request this acts as a
        Witcircle build for NEET, like jobs.sweep)."""
        if exam is None:
            await night_tick("JEE")
            sw = await witcircle.switches(db)
            if sw.get("neet") and not sw.get("safe"):
                token = witcircle._marked.set(True)
                try:
                    await night_tick("NEET")
                finally:
                    witcircle._marked.reset(token)
            return
        now = time.time()
        day, start = night_of(now, exam)
'''),
        ('                                  "night": {"day": day, "start_ts": start, "time_label": ist_time(start)}})\n',
         '                                  "night": {"day": day, "start_ts": start, "time_label": ist_time(start), "exam": exam}})\n'),
        ('''    async def night(x_rf_user: Optional[str] = Header(None)):
        """Tonight's Cup Night: the countdown, who has joined (your friends first), and after 8 pm the cups with their champions."""
        uid = rf_user(x_rf_user)
        n, now, day, start = await night_now()
''', '''    async def night(exam: Optional[Exam] = None, x_rf_user: Optional[str] = Header(None)):
        """Tonight's Cup Night of this exam: the countdown, who has joined (your friends first), and after the start the cups with their champions."""
        uid, exam = rf_user(x_rf_user), require_active_exam(exam)
        n, now, day, start = await night_now(exam)
'''),
        ('                "label": "PCM Mixed", "cards": CUP_CARDS, "seats": NIGHT_SEATS}\n', '                "label": NIGHT_LABEL[exam], "exam": exam, "cards": CUP_CARDS, "seats": NIGHT_SEATS}\n'),
        ('''        """In the last 15 minutes before Cup Night, a player with a seat stays free for it."""
        now = time.time()
        day, start = night_of(now)
        n = await night_doc(day, start)
        start = n.get("start_ts", start)
        if n.get("status") == "open" and 0 < start - now <= NIGHT_GUARD and await db.rf_night_seats.find_one({"_id": seat_key(day, uid)}, {"_id": 1}):
            raise HTTPException(409, f"Cup Night starts at {ist_time(start)} and your seat is waiting. Leave Cup Night first to play another cup now.")
''', '''        """In the last 15 minutes before a Cup Night (JEE's or NEET's), a player with a seat stays free for it."""
        now = time.time()
        for exam in ("JEE", "NEET"):
            day, start = night_of(now, exam)
            n = await night_doc(day, start)
            start = n.get("start_ts", start)
            if n.get("status") == "open" and 0 < start - now <= NIGHT_GUARD and await db.rf_night_seats.find_one({"_id": seat_key(day, uid)}, {"_id": 1}):
                raise HTTPException(409, f"Cup Night starts at {ist_time(start)} and your seat is waiting. Leave Cup Night first to play another cup now.")
'''),
        ('''    async def night_join(x_rf_user: Optional[str] = Header(None)):
        uid = rf_user(x_rf_user)
        now = time.time()
        day, start = night_of(now)
''', '''    async def night_join(exam: Optional[Exam] = None, x_rf_user: Optional[str] = Header(None)):
        uid, exam = rf_user(x_rf_user), require_active_exam(exam)
        now = time.time()
        day, start = night_of(now, exam)
'''),
        ('''        nights.pop(day, None)
        counts.pop(day, None)
        return await night(x_rf_user)
''', '''        nights.pop(day, None)
        counts.pop(day, None)
        return await night(exam=exam, x_rf_user=x_rf_user)
'''),
        ('''    async def night_leave(x_rf_user: Optional[str] = Header(None)):
        uid = rf_user(x_rf_user)
        day, start = night_of(time.time())
''', '''    async def night_leave(exam: Optional[Exam] = None, x_rf_user: Optional[str] = Header(None)):
        uid, exam = rf_user(x_rf_user), require_active_exam(exam)
        day, start = night_of(time.time(), exam)
'''),
        ('''        await db.rf_notices.update_many({"uid": uid, "kind": "cup_night", "done": False}, {"$set": {"done": True}})  # no seat, no reminder
        return await night(x_rf_user)
''', '''        await db.rf_notices.update_many({"uid": uid, "kind": "cup_night", "done": False, "night.day": day}, {"$set": {"done": True}})  # no seat, no reminder
        return await night(exam=exam, x_rf_user=x_rf_user)
'''),
        ('''    async def champions(x_rf_user: Optional[str] = Header(None)):
        """Champions Wall: the last Cup Night's champions (real players only), shown until the next night's doors open."""
        uid = rf_user(x_rf_user)
        now = time.time()
        day, start = night_of(now)
        start = await night_start(day, start)
        if now >= start:  # tonight's cups, as their champions are crowned
            show, until = day, night_of(now + 86400)[1] - DOORS_SECONDS
        elif now < start - DOORS_SECONDS:  # last night's, until tonight's doors open
            show, until = night_of(now - 86400)[0], start - DOORS_SECONDS
''', '''    async def champions(exam: Optional[Exam] = None, x_rf_user: Optional[str] = Header(None)):
        """Champions Wall: the last Cup Night's champions of this exam (real players only), shown until the next night's doors open."""
        uid, exam = rf_user(x_rf_user), require_active_exam(exam)
        now = time.time()
        day, start = night_of(now, exam)
        start = await night_start(day, start)
        if now >= start:  # tonight's cups, as their champions are crowned
            show, until = day, night_of(now + 86400, exam)[1] - DOORS_SECONDS
        elif now < start - DOORS_SECONDS:  # last night's, until tonight's doors open
            show, until = night_of(now - 86400, exam)[0], start - DOORS_SECONDS
'''),
        ('        exam, scope, me = resolve_exam("JEE", picks[0]["subject"]), scope_fields(picks), await seat(uid)\n',
         '        exam, scope, me = resolve_exam(data.exam or "JEE", picks[0]["subject"]), scope_fields(picks), await seat(uid)\n'),
        ('{"kind": "open", "status": "open", "size": size, "scope_key": scope["scope_key"],', '{"kind": "open", "status": "open", "size": size, "exam": exam, "scope_key": scope["scope_key"],'),
        ('''    async def join(cid: str, x_rf_user: Optional[str] = Header(None)):
        uid = rf_user(x_rf_user)
        c = await fresh(cid)
        if not c or (c["kind"] == "private" and uid not in c["invites"] and uid != c["host_uid"]):
            raise HTTPException(404, "This cup is for invited friends.")
''', '''    async def join(cid: str, exam: Optional[Exam] = None, x_rf_user: Optional[str] = Header(None)):
        uid = rf_user(x_rf_user)
        c = await fresh(cid)
        if not c or (c["kind"] == "private" and uid not in c["invites"] and uid != c["host_uid"]):
            raise HTTPException(404, "This cup is for invited friends.")
        if c.get("exam", "JEE") != (exam or "JEE"):  # NEET against NEET, JEE against JEE (an older app is JEE)
            raise HTTPException(409, f"This is a {c.get('exam')} cup. Switch your exam to {c.get('exam')} to join.")
'''),
    ],
    B / "rooms.py": [
        ("from exam_groups import resolve_exam\n", "from exam_groups import Exam, resolve_exam\n"),
        ('    subject: Literal["Physics", "Chemistry", "Mathematics", "English", "Logical Reasoning"] = "Physics"\n',
         '    subject: Literal["Physics", "Chemistry", "Mathematics", "English", "Logical Reasoning", "Botany", "Zoology"] = "Physics"\n'),
        ('    link: bool = False\n\n\n', '    link: bool = False\n    exam: Optional[Exam] = None  # the arena\'s exam (Witcircle v6 part 3); an older app is JEE\n\n\n'),
        ('        vs, team_of, revenge = None, {}, False\n', '        vs, team_of, revenge = None, {}, False\n        wanted = data.exam or "JEE"\n'),
        ('"subject": 1, "chapter": 1, "picks": 1, "winner": 1})\n            if not duel:\n                raise HTTPException(404, "Match not found.")\n',
         '"subject": 1, "chapter": 1, "picks": 1, "winner": 1, "exam": 1})\n            if not duel:\n                raise HTTPException(404, "Match not found.")\n'
         '            wanted = duel.get("exam") or "JEE"  # a rematch is in the match\'s own exam\n'),
        ('        exam = resolve_exam("JEE", picks[0]["subject"])\n', '        exam = resolve_exam(wanted, picks[0]["subject"])\n'),
        ('''    async def accept(cid: str, x_rf_user: Optional[str] = Header(None)):
        return await join(cid, rf_user(x_rf_user))
''', '''    async def accept(cid: str, exam: Optional[Exam] = None, x_rf_user: Optional[str] = Header(None)):
        uid = rf_user(x_rf_user)
        c = await db.rf_challenges.find_one({"id": cid}, {"_id": 0, "exam": 1})
        if c and c.get("exam", "JEE") != (exam or "JEE"):  # NEET against NEET, JEE against JEE (an older app is JEE)
            raise HTTPException(409, f"This is a {c.get('exam')} challenge. Switch your exam to {c.get('exam')} to join.")
        return await join(cid, uid)
'''),
    ],
    B / "gamify.py": [
        ('        inc[f"exam_stats.{exam}.cards_correct"] = correct\n',
         '        inc[f"exam_stats.{exam}.cards_correct"] = correct\n'
         '        inc[f"league_weeks.{exam}.{week}.xp"] = xp  # Witcircle v6 part 3: the Friends League week of each exam\n'
         '        inc[f"league_weeks.{exam}.{week}.wins"] = 1 if won else 0\n'),
    ],
    B / "leagues.py": [
        ("from typing import Optional\n", "from typing import Optional\n"),
        ("from gamify import crown_of, ist_week, level_of, week_ends_in\n", "from exam_groups import Exam, require_active_exam\nfrom gamify import crown_of, ist_week, level_of, week_ends_in\n"),
        ('''    return {**EMPTY, "week": key}


''', '''    return {**EMPTY, "week": key}


def exam_week(p: dict, exam: str, key: str) -> dict:
    """A player's totals for one league week in one exam (Witcircle v6 part 3: leagues kept per exam). A week played
    before that has only the shared week, which was all JEE then."""
    weeks = p.get("league_weeks") or {}
    if any(key in (weeks.get(e) or {}) for e in weeks):
        return {**EMPTY, **((weeks.get(exam) or {}).get(key) or {}), "week": key}
    return week_stats(p, key) if exam == "JEE" else {**EMPTY, "week": key}


def claim_key(exam: str, week: str) -> str:
    return f"f:{week}" if exam == "JEE" else f"f:{exam}:{week}"


'''),
        ('''    def weekly(profs, uid, key):
        return table(profs, uid, lambda p: (week_stats(p, key)["xp"], week_stats(p, key)["wins"]))

    def friend_result(profs, uid, key):
        """Last week's final table (players who scored), my row, and my prize: top 3 of a league with at least 3 active players."""
        rows = [x for x in weekly(profs, uid, key) if x["xp"] > 0]
''', '''    def weekly(profs, uid, key, exam):
        return table(profs, uid, lambda p: (exam_week(p, exam, key)["xp"], exam_week(p, exam, key)["wins"]))

    def friend_result(profs, uid, key, exam):
        """Last week's final table (players who scored), my row, and my prize: top 3 of a league with at least 3 active players."""
        rows = [x for x in weekly(profs, uid, key, exam) if x["xp"] > 0]
'''),
        ('''    async def friends_league(x_rf_user: Optional[str] = Header(None)):
        uid = rf_user(x_rf_user)
        profs = await circle(uid)
        last = last_week()
        rows, mine, prize = friend_result(profs, uid, last)
        claimed = f"f:{last}" in (next(p for p in profs if p["uid"] == uid).get("league_claims") or [])
        return {"week": ist_week(), "ends_in": week_ends_in(), "friends": len(profs) - 1, "items": weekly(profs, uid, ist_week())[:100],
                "all_time": table(profs, uid, lambda p: (p.get("xp", 0), p.get("wins", 0)))[:100], "prizes": FRIEND_PRIZES,
''', '''    async def friends_league(exam: Optional[Exam] = None, x_rf_user: Optional[str] = Header(None)):
        """Me and my friends in this exam's league (JEE and NEET each have their own; coins are the same wallet)."""
        uid, exam = rf_user(x_rf_user), require_active_exam(exam)
        profs = await circle(uid)
        last = last_week()
        rows, mine, prize = friend_result(profs, uid, last, exam)
        claimed = claim_key(exam, last) in (next(p for p in profs if p["uid"] == uid).get("league_claims") or [])
        stat = lambda p, k: ((p.get("exam_stats") or {}).get(exam) or {}).get(k, 0)  # noqa: E731
        return {"week": ist_week(), "ends_in": week_ends_in(), "friends": len(profs) - 1, "exam": exam, "items": weekly(profs, uid, ist_week(), exam)[:100],
                "all_time": table(profs, uid, lambda p: (stat(p, "xp"), stat(p, "wins")))[:100], "prizes": FRIEND_PRIZES,
'''),
        ('''    async def claim_friends(x_rf_user: Optional[str] = Header(None)):
        uid = rf_user(x_rf_user)
        last = last_week()
        _, _, prize = friend_result(await circle(uid), uid, last)
''', '''    async def claim_friends(exam: Optional[Exam] = None, x_rf_user: Optional[str] = Header(None)):
        uid, exam = rf_user(x_rf_user), require_active_exam(exam)
        last = last_week()
        _, _, prize = friend_result(await circle(uid), uid, last, exam)
'''),
        ('''        p = await db.rf_profiles.find_one_and_update({"uid": uid, "league_claims": {"$ne": f"f:{last}"}}, {"$inc": {"coins": prize}, "$addToSet": {"league_claims": f"f:{last}"}}, return_document=True)''',
         '''        key = claim_key(exam, last)
        p = await db.rf_profiles.find_one_and_update({"uid": uid, "league_claims": {"$ne": key}}, {"$inc": {"coins": prize}, "$addToSet": {"league_claims": key}}, return_document=True)'''),
        ('        track_wallet(uid, {"coins": prize}, "league_prize", key=f"league:{last}")\n',
         '        track_wallet(uid, {"coins": prize}, "league_prize", key=f"league:{last}" if exam == "JEE" else f"league:{exam}:{last}")\n'),
        ('''    async def read_standings(_):
        """Every Gang War player's total, in board order: (top rows, everyone's (-score, -wins) in order, totals by player).
        One pass over the battles every 20 s serves everybody, whatever their rank (with a big crowd it runs in the background)."""
        rows = await (await db.rf_duels.aggregate([*totals, order], allowDiskUse=True)).to_list(None)
        return rows[:BOARD_SIZE], [(-x["score"], -x["wins"]) for x in rows], {x["_id"]: x for x in rows}

    standings = SharedPass(read_standings, keep=20, size=1)
    r.warm_standings = lambda: standings.get("all")  # the first pass runs right after a server starts
''', '''    async def read_standings(exam):
        """Every Gang War player's total in this exam's battles, in board order: (top rows, everyone's (-score, -wins) in
        order, totals by player). One pass over the battles every 20 s serves everybody, whatever their rank."""
        rows = await (await db.rf_duels.aggregate([{"$match": {**totals[0]["$match"], "exam": exam}}, *totals[1:], order], allowDiskUse=True)).to_list(None)
        return rows[:BOARD_SIZE], [(-x["score"], -x["wins"]) for x in rows], {x["_id"]: x for x in rows}

    standings = SharedPass(read_standings, keep=20, size=2)  # one board per exam (Witcircle v6 part 3)
    r.warm_standings = lambda: standings.get("JEE")  # the first pass runs right after a server starts
'''),
        ('''    async def gang_war_board(x_rf_user: Optional[str] = Header(None)):
        """Everyone who played Gang vs Gang, ranked by the points they scored for their gang. Top 100, all time."""
        uid = rf_user(x_rf_user)
        rows, keys, mine_of = await standings.get("all")
''', '''    async def gang_war_board(exam: Optional[Exam] = None, x_rf_user: Optional[str] = Header(None)):
        """Everyone who played Gang vs Gang in this exam, ranked by the points they scored for their gang. Top 100, all time."""
        uid, exam = rf_user(x_rf_user), require_active_exam(exam)
        rows, keys, mine_of = await standings.get(exam)
'''),
    ],
    B / "rf_numbers.py": [
        ('    student_players = await per_day({**paid, "uid": who}, "$uid")\n',
         '    student_players = await per_day({**paid, "uid": who}, "$uid")\n'
         '    by_exam = {e: await per_day({**paid, "exam": e}, "$uid") for e in ("JEE", "NEET")}  # Witcircle v6 part 3: players by exam (guests and students)\n'),
        ('             "student_players": student_players.get(d, 0)} for d in days]\n',
         '             "student_players": student_players.get(d, 0), "jee_players": by_exam["JEE"].get(d, 0), "neet_players": by_exam["NEET"].get(d, 0)} for d in days]\n'),
        ('["Date","New guests","Guests played","Guest matches","Students played"]', '["Date","New guests","Guests played","Guest matches","Students played","JEE players","NEET players"]'),
        ('[r.date,r.new_guests,r.guest_players,r.guest_matches,r.student_players]', '[r.date,r.new_guests,r.guest_players,r.guest_matches,r.student_players,r.jee_players,r.neet_players]'),
        ("                   the CEO dashboard's /rapid/daily)\n",
         "                   the CEO dashboard's /rapid/daily); jee_players / neet_players: everyone (guests and students) who\n"
         "                   finished a paid match of that exam that day (Witcircle v6 part 3)\n"),
    ],
    F / "src/rapid/social.ts": [
        ('import { branded } from "@/src/witcircle/brand";\n', 'import { branded } from "@/src/witcircle/brand";\nimport { WC_EXAM } from "@/src/witcircle/shown";\n'),
        ('  rf<any>("/challenges", uid, { method: "POST", body: { count: getCardCount(), ...body } });', '  rf<any>("/challenges", uid, { method: "POST", body: { count: getCardCount(), exam: WC_EXAM, ...body } });'),
        ('useCached<CupNight>(uid ? `u.${uid}.rfnight` : null, () => rf<CupNight>("/cups/night", uid!)', 'useCached<CupNight>(uid ? `u.${uid}.rfnight.${WC_EXAM}` : null, () => rf<CupNight>(`/cups/night?exam=${WC_EXAM}`, uid!)'),
        ('(uid ? `u.${uid}.rfchamps` : null, () => rf("/cups/champions", uid!), false);', '(uid ? `u.${uid}.rfchamps.${WC_EXAM}` : null, () => rf(`/cups/champions?exam=${WC_EXAM}`, uid!), false);'),
    ],
    F / "app/rapid/cup/night.tsx": [
        ('import { NightCup, countdown,', 'import { WC_EXAM } from "@/src/witcircle/shown";\nimport { NightCup, countdown,'),
        ("rf(`/cups/night/${what}`, uid, { method: \"POST\", body: {} })", "rf(`/cups/night/${what}?exam=${WC_EXAM}`, uid, { method: \"POST\", body: {} })"),
    ],
    F / "app/rapid/cup/index.tsx": [
        ('useCached<any>(uid ? `u.${uid}.rfcups` : null, () => rf("/cups", uid), false);', 'useCached<any>(uid ? `u.${uid}.rfcups.${WC_EXAM}` : null, () => rf(`/cups?exam=${WC_EXAM}`, uid), false);'),
        ('rf("/cups", uid, { method: "POST", body: { kind, size, picks, ', 'rf("/cups", uid, { method: "POST", body: { kind, size, picks, exam: WC_EXAM, '),
        ("rf(`/cups/${c.id}/join`, uid, { method: \"POST\", body: {} })", "rf(`/cups/${c.id}/join?exam=${WC_EXAM}`, uid, { method: \"POST\", body: {} })"),
    ],
    F / "app/rapid/room/[cid].tsx": [
        ('import { encodePicks } from "@/src/rapid/scope";\n', 'import { encodePicks } from "@/src/rapid/scope";\nimport { WC_EXAM } from "@/src/witcircle/shown";\n'),
        ("rf(`/challenges/${cid}/${what}`, uid, { method: \"POST\", body: {} })", "rf(`/challenges/${cid}/${what}${what === \"accept\" ? `?exam=${WC_EXAM}` : \"\"}`, uid, { method: \"POST\", body: {} })"),
    ],
    F / "src/rapid/ChallengeBanner.tsx": [
        ('import { clock, go, inboxAge, refreshInbox, shortSubject, useInbox } from "./social";\n', 'import { clock, go, inboxAge, refreshInbox, shortSubject, useInbox } from "./social";\nimport { WC_EXAM } from "@/src/witcircle/shown";\n'),
        ("rf<any>(`/challenges/${c.id}/${what}`, user.id, { method: \"POST\", body: {} })", "rf<any>(`/challenges/${c.id}/${what}${what === \"accept\" ? `?exam=${WC_EXAM}` : \"\"}`, user.id, { method: \"POST\", body: {} })"),
    ],
    F / "src/rapid/Leagues.tsx": [
        ('import { Crown as CrownT, go, setArenaTab } from "./social";\n', 'import { Crown as CrownT, go, setArenaTab } from "./social";\nimport { WC_EXAM } from "@/src/witcircle/shown";\n'),
        ('useCached<any>(uid ? `u.${uid}.rfleague.friends` : null, () => rf("/league/friends", uid), false);', 'useCached<any>(uid ? `u.${uid}.rfleague.friends.${WC_EXAM}` : null, () => rf(`/league/friends?exam=${WC_EXAM}`, uid), false);'),
        ('rf<any>("/league/friends/claim", uid, { method: "POST", body: {} })', 'rf<any>(`/league/friends/claim?exam=${WC_EXAM}`, uid, { method: "POST", body: {} })'),
        ('useCached<any>(uid ? `u.${uid}.rfleague.gangwar` : null, () => rf("/league/gangwar", uid), false);', 'useCached<any>(uid ? `u.${uid}.rfleague.gangwar.${WC_EXAM}` : null, () => rf(`/league/gangwar?exam=${WC_EXAM}`, uid), false);'),
    ],
}


def main(apply: bool):
    out = {}
    for path, edits in EDITS.items():
        t = path.read_text()
        for old, new in edits:
            assert t.count(old) == 1, f"{path.name}: found {t.count(old)}x: {old[:90]!r}"
            t = t.replace(old, new)
        out[path] = t
    if not apply:
        print("dry run ok:", ", ".join(p.name for p in out))
        return
    for p, t in out.items():
        p.write_text(t)
    print("applied", len(out), "files")


if __name__ == "__main__":
    main("--apply" in sys.argv)
