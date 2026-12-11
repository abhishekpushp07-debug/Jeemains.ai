"""Witcircle part 4 (NEET in the Quiz): every edit to an existing file, applied in one go once no check is running
(the backend restarts on any change under /app/backend, and Metro sends any change to the open preview).

    python3 plan/witcircle/part4/staging/apply_part4.py --check    only checks that each old text is there exactly once
    python3 plan/witcircle/part4/staging/apply_part4.py            applies them, then copies the new files in

Each step names a file, the exact text that is there today and what replaces it. Nothing runs unless every old text is
found exactly once, so a half-applied part cannot happen."""
import re
import shutil
import sys
from pathlib import Path

B, F, STAGE = Path("/app/backend"), Path("/app/frontend"), Path(__file__).parent
NEW_FILES = [(STAGE / "backend/wc_neet.py", B / "wc_neet.py"), (STAGE / "backend/test_wc_neet.py", B / "tests/test_wc_neet.py")]

EDITS = [
    # ---- witcircle.py: the build mark of the call being answered, for the NEET gates
    (B / "witcircle.py", "import re\nimport time\nfrom datetime import datetime, timezone\n",
     "import re\nimport time\nfrom contextvars import ContextVar\nfrom datetime import datetime, timezone\n"),
    (B / "witcircle.py", "class TypeIn(BaseModel):\n", '''# Part 4: whether the call being answered came from a Witcircle build, noted once per call by Mark (server.py), so the
# exam gates (exam_groups.require_active_exam) can open NEET without a read of their own.
_marked: ContextVar[bool] = ContextVar("wc_marked", default=False)


class Mark:
    """Pure ASGI: notes this call's build mark, and reads the owner's switches again once they are 30 s old."""

    def __init__(self, app, db):
        self.app, self.db = app, db

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        build = next((v for k, v in scope.get("headers") or () if k == b"x-wc-build"), b"").decode("latin-1")
        marked = bool(BUILD_RX.match(build))
        if marked:
            try:
                await switches(self.db)
            except Exception:  # noqa: BLE001  not readable now: NEET stays as last read (closed if never read)
                pass
        token = _marked.set(marked)
        try:
            await self.app(scope, receive, send)
        finally:
            _marked.reset(token)


def neet_now() -> bool:
    """NEET is open for the call being answered: a Witcircle build's call, NEET on and safe mode off (as last read)."""
    s = _cache["value"]
    return bool(_marked.get() and s and s["neet"] and not s["safe"])


class TypeIn(BaseModel):
'''),
    # ---- exam_groups.py: the one gate every NEET door goes through
    (B / "exam_groups.py", "from fastapi import HTTPException\n", "from fastapi import HTTPException\n\nfrom witcircle import neet_now\n"),
    (B / "exam_groups.py", 'ACTIVE_EXAMS = ("JEE",)\n',
     'ACTIVE_EXAMS = ("JEE",)\n# Witcircle part 4: NEET opens for a Witcircle build while the owner has NEET on and safe mode off (witcircle.neet_now).\n'
     '# Botany and Zoology are NEET\'s two halves of Biology, as students see and pick them (wc_neet.py).\nNEET_PARTS = ("Botany", "Zoology")\n'),
    (B / "exam_groups.py", "    if exam not in ACTIVE_EXAMS:\n", '    if exam not in ACTIVE_EXAMS and not (exam == "NEET" and neet_now()):\n'),
    (B / "exam_groups.py", "    if subject not in SUBJECTS[exam]:\n", '    if subject not in SUBJECTS[exam] and not (exam == "NEET" and subject in NEET_PARTS):\n'),
    # ---- scope.py: NEET's subjects can be picked and named
    (B / "scope.py", 'ORDER = ("Physics", "Chemistry", "Mathematics", "English", "Logical Reasoning")\n',
     'ORDER = ("Physics", "Chemistry", "Mathematics", "English", "Logical Reasoning", "Biology", "Botany", "Zoology")\n'),
    (B / "scope.py", '"Logical Reasoning": "Reasoning"}\n', '"Logical Reasoning": "Reasoning",\n         "Biology": "Biology", "Botany": "Botany", "Zoology": "Zoology"}\n'),
    (B / "scope.py", 'Subject = Literal["Physics", "Chemistry", "Mathematics", "English", "Logical Reasoning"]\n',
     'Subject = Literal["Physics", "Chemistry", "Mathematics", "English", "Logical Reasoning", "Biology", "Botany", "Zoology"]\n'),
    (B / "scope.py", '        return "PCM Mixed" if whole == ["Physics", "Chemistry", "Maths"] else "Mixed " + " + ".join(whole)\n',
     '        if whole == ["Physics", "Chemistry", "Botany", "Zoology"]:  # NEET\'s four\n            return "PCB Mixed"\n'
     '        return "PCM Mixed" if whole == ["Physics", "Chemistry", "Maths"] else "Mixed " + " + ".join(whole)\n'),
    # ---- rapid_deck.py: sprints and matches: Botany/Zoology are Biology's cards; NEET keeps to approved chapters
    (B / "rapid_deck.py", "from scope import CLASSIC_PICKS\n", "from scope import CLASSIC_PICKS\nimport wc_neet\n"),
    (B / "rapid_deck.py", "    async def load():\n        groups = {}\n        async for c in db.rf_cards.find({'exam': exam, 'subject': subject, 'retired': {'$ne': True}},\n",
     "    real = wc_neet.real_subject(subject)  # Witcircle part 4: Botany and Zoology are Biology's cards\n\n"
     "    async def load():\n        groups = {}\n        async for c in db.rf_cards.find({'exam': exam, 'subject': real, 'retired': {'$ne': True}},\n"),
    (B / "rapid_deck.py", "    return (await metadata_cache.get_or_load(f'{db.name}:pool:{exam}:{subject}', load, ttl=120))[0]\n",
     "    pool = (await metadata_cache.get_or_load(f'{db.name}:pool:{exam}:{real}', load, ttl=120))[0]\n"
     "    on = await wc_neet.open_chapters(db, exam, subject)  # None for JEE: every chapter, as always\n"
     "    return pool if on is None else {ch: rows for ch, rows in pool.items() if ch in on}\n"),
    (B / "rapid_deck.py", "            await metadata_cache.invalidate_prefix(f'{db.name}:pool:{exam}:{s}')\n",
     "            await metadata_cache.invalidate_prefix(f'{db.name}:pool:{exam}:{wc_neet.real_subject(s)}')\n"),
    (B / "rapid_deck.py", "'subject': {'$in': subjects},\n", "'subject': {'$in': list(dict.fromkeys(wc_neet.real_subject(s) for s in subjects))},\n"),
    # ---- rf_bank.py: the phone's offline copy keeps NEET to approved chapters, in NCERT order
    (B / "rf_bank.py", "from exam_groups import SUBJECTS, Exam, require_active_exam\n", "from exam_groups import SUBJECTS, Exam, require_active_exam\nimport wc_neet\n"),
    (B / "rf_bank.py", "        for subject in SUBJECTS[exam]:\n            cards = []\n",
     "        for subject in SUBJECTS[exam]:\n            on = await wc_neet.open_chapters(db, exam, subject)  # None for JEE; NEET: the approved chapters only\n            cards = []\n"),
    (B / "rf_bank.py", "                    continue  # the same cards a sprint leaves out (rapid_deck.selection_pool)\n",
     "                    continue  # the same cards a sprint leaves out (rapid_deck.selection_pool)\n                if on is not None and c[\"chapter\"] not in on:\n                    continue\n"),
    (B / "rf_bank.py", "made[subject] = await asyncio.to_thread(pack, exam, subject, cards, order.get(subject, []))",
     'made[subject] = await asyncio.to_thread(pack, exam, subject, cards, (wc_neet.ORDER if exam == "NEET" else order).get(subject, []))'),
    # ---- card_bank.py: NEET's catalog
    (B / "card_bank.py", "from exam_groups import ACTIVE_EXAMS, SUBJECTS, Exam, require_active_exam\n",
     "from exam_groups import ACTIVE_EXAMS, SUBJECTS, Exam, require_active_exam\nimport wc_neet\n"),
    (B / "card_bank.py", '            order = {subject: chapters for subject, chapters in json.loads((ROOT_DIR / "rapidfire" / "chapters.json").read_text()).items() if subject in SUBJECTS[exam]}\n',
     '            if exam == "NEET":  # Witcircle part 4: Physics, Chemistry, Botany, Zoology, the approved chapters only (wc_neet.py)\n'
     '                return await wc_neet.catalog(db, rows)\n'
     '            order = {subject: chapters for subject, chapters in json.loads((ROOT_DIR / "rapidfire" / "chapters.json").read_text()).items() if subject in SUBJECTS[exam]}\n'),
    # ---- daily.py: NEET's All India Rapid: 11 Physics, 11 Chemistry, 12 Botany, 11 Zoology
    (B / "daily.py", "from exam_groups import Exam, require_active_exam\n", "from exam_groups import Exam, require_active_exam\nimport wc_neet\n"),
    (B / "daily.py", '    return {"i": i, "subject": card["subject"], "chapter": card["chapter"], "prompt": card["prompt"], "options": card["options"]}\n',
     '    part = wc_neet.part_of(card["subject"], card["chapter"]) if card.get("exam") == "NEET" else None  # Botany or Zoology\n'
     '    return {"i": i, "subject": card["subject"], "chapter": card["chapter"], "prompt": card["prompt"], "options": card["options"], **({"part": part} if part else {})}\n'),
    (B / "daily.py", '        lanes, prompts = [], set()\n        for subject in SUBJECTS:\n            rows = await db.rf_cards.find({"exam": exam, "subject": subject, "retired": {"$ne": True}, "diagram": None},\n',
     '        lanes, prompts = [], set()\n'
     '        # JEE: 15 Physics, 15 Chemistry, 15 Maths. NEET (Witcircle part 4): 11 · 11 · 12 Botany · 11 Zoology, approved chapters only.\n'
     '        plan = [(s, None, PER_SUBJECT) for s in SUBJECTS] if exam != "NEET" else await wc_neet.daily_lanes(db)\n'
     '        for subject, only, per in plan:\n'
     '            rows = await db.rf_cards.find({"exam": exam, "subject": subject, "retired": {"$ne": True}, "diagram": None, **({} if only is None else {"chapter": {"$in": only}})},\n'),
    (B / "daily.py", "            while len(picked) < PER_SUBJECT and any(by_chapter.values()):\n                for ch in chapters:\n                    while by_chapter[ch] and len(picked) < PER_SUBJECT:\n",
     "            while len(picked) < per and any(by_chapter.values()):\n                for ch in chapters:\n                    while by_chapter[ch] and len(picked) < per:\n"),
    (B / "daily.py", "        ids = [lane[k] for k in range(PER_SUBJECT) for lane in lanes if k < len(lane)]",
     "        ids = [lane[k] for k in range(max((len(lane) for lane in lanes), default=0)) for lane in lanes if k < len(lane)]"),
    # ---- server.py
    (B / "server.py", "import witcircle\n", "import witcircle\nimport wc_neet\n"),
    (B / "server.py", "app.include_router(api)\n",
     "api.include_router(wc_neet.make_router(db))  # Witcircle part 4: the owner approves NEET's chapters one by one (/api/owner/witcircle/neet/chapters)\napp.include_router(api)\n"),
    (B / "server.py", "app.add_middleware(health_stats.RouteStats)\n",
     "app.add_middleware(health_stats.RouteStats)\napp.add_middleware(witcircle.Mark, db=db)  # Witcircle part 4: each call's build mark, for the NEET gates (exam_groups.py)\n"),
    (B / "server.py", "    await witcircle.ensure_indexes(db)\n", "    await witcircle.ensure_indexes(db)\n    await wc_neet.ensure_indexes(db)\n"),
    # ---- the app: the Quiz screen plays NEET's cards when the app shows NEET
    (F / "app/rapid/session.tsx", '(p.exam && p.exam !== "JEE") || p.subject === "Biology" || p.diagrams === "1" ? "This practice',
     '(p.exam && p.exam !== WC_EXAM) || (p.subject === "Biology" && WC_EXAM !== "NEET") || p.diagrams === "1" ? "This practice'),
    (F / "app/rapid/session.tsx", '    if ((p.exam && p.exam !== "JEE") || p.subject === "Biology" || p.diagrams === "1") {\n',
     '    if ((p.exam && p.exam !== WC_EXAM) || (p.subject === "Biology" && WC_EXAM !== "NEET") || p.diagrams === "1") {\n'),
    (F / "src/offline/bank.ts", 'const EXAM = "JEE", KEY = "kept.bank.JEE.v1"', "const EXAM = WC_EXAM, KEY = `kept.bank.${WC_EXAM}.v1`"),
]

# The app's Rapid Fire calls and their kept copies name the exam: "JEE" becomes the exam this run shows (src/witcircle/shown.ts).
EXAM_FILES = ["app/(tabs)/index.tsx", "app/(tabs)/rapid.tsx", "app/rapid/challenge.tsx", "app/rapid/cup/index.tsx", "app/rapid/daily.tsx",
              "app/rapid/duel.tsx", "app/rapid/session.tsx", "src/offline/rounds.ts", "src/rapid/HeadToHead.tsx", "src/rapid/LobbyTab.tsx",
              "src/rapid/TrophyTab.tsx", "src/rapid/WeakSheet.tsx", "src/rapid/WeakSprint.tsx", "src/rapid/daily.ts", "src/offline/bank.ts"]
IMPORT = 'import { WC_EXAM } from "@/src/witcircle/shown";\n'
TOKEN = re.compile(r"(?<=[=.])JEE(?=[.&`\"]|\b)")


def exam_text(src: str) -> tuple[str, int]:
    n = 0

    def literal(m):
        nonlocal n
        body = m.group(0)
        if not TOKEN.search(body[1:-1]):
            return body
        n += 1
        inner = TOKEN.sub("${WC_EXAM}", body[1:-1])
        return "`" + inner + "`"
    src = re.sub(r'"[^"\n]*"|`[^`\n]*`', literal, src)
    src, k = re.subn(r'\bexam: "JEE"', "exam: WC_EXAM", src)
    return src, n + k


def main():
    check = "--check" in sys.argv
    bad = []
    texts = {}
    for path, old, new in EDITS:
        texts.setdefault(path, path.read_text())
        found = texts[path].count(old)
        if found != 1:
            bad.append(f"{path.relative_to('/app')}: found {found}x: {old[:70]!r}")
        else:
            texts[path] = texts[path].replace(old, new)
    for name in EXAM_FILES:
        path = F / name
        texts.setdefault(path, path.read_text())
        before = texts[path]
        texts[path], n = exam_text(texts[path])
        if "--diff" in sys.argv:
            import difflib
            for line in difflib.unified_diff(path.read_text().splitlines(), texts[path].splitlines(), lineterm="", n=0):
                if line.startswith(("+", "-")) and not line.startswith(("+++", "---")):
                    print(f"    {line[:190]}")
        if not n and "WC_EXAM" not in before:  # bank.ts: its one JEE text is an edit above
            bad.append(f"{name}: no JEE exam text found")
        elif IMPORT not in texts[path]:
            lines = texts[path].splitlines(keepends=True)
            last = max(i for i, l in enumerate(lines) if l.startswith("import ") or l.startswith("} from "))
            lines.insert(last + 1, IMPORT)
            texts[path] = "".join(lines)
        print(f"  {name}: {n} exam texts")
    for src, _ in NEW_FILES:
        if not src.exists():
            bad.append(f"missing {src}")
    if bad:
        print("NOT APPLIED:\n  " + "\n  ".join(bad))
        sys.exit(1)
    print(f"{len(EDITS)} edits and {len(EXAM_FILES)} app files ready")
    if check:
        return
    for src, dst in NEW_FILES:
        if dst.exists():
            sys.exit(f"{dst} exists already: not overwritten")
    for path, text in texts.items():
        path.write_text(text)
    for src, dst in NEW_FILES:
        shutil.copyfile(src, dst)
    print("APPLIED")


if __name__ == "__main__":
    main()
