#!/usr/bin/env python3
"""The code pack for the new app's team: JEELIVE's code for Rank, Rapid Fire and Stories, and nothing else.

It follows the imports from the three features' screens and server modules and stops at JEELIVE's own pieces, the
"seams" (sign-in, the website, analytics, the owner's sign-in), which the new team writes for its own app. Every packed
file is marked TAKE or CHANGE (FILES.md), every seam lists the names the pack uses from it (SEAMS.md), and every packed
file is checked for keys, sign-in details and phone numbers: the build stops if one is found.

Writes /app/handoff/JEELIVE_Partner_Code.zip.
    cd /app/handoff/partner_book && python3 code_pack.py"""
import ast
import hashlib
import json
import re
import sys
import zipfile
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FE, BE = ROOT / "frontend", ROOT / "backend"
NAME = "JEELIVE_Partner_Code"
ZIP = ROOT / "handoff" / f"{NAME}.zip"
IST = timezone(timedelta(hours=5, minutes=30))
NOW = datetime.now(IST)
TODAY = f"{NOW.day} {NOW:%b %Y}"

# Where the three features start.
FE_ENTRIES = ["app/(tabs)/rapid.tsx", "app/(tabs)/rank.tsx", "app/stories/[id].tsx", "app/rapid", "src/rapid", "src/rank", "src/stories"]
BE_ENTRIES = ["card_bank", "sprints", "daily", "duels", "social", "rooms", "gangs", "leagues", "cups", "squads", "gamify", "revision",
              "rf_bank", "rf_guest", "rapid_deck", "shop", "scope", "dream", "stories", "arena_web", "rank_predictor"]
BE_DATA = ["rank_data", "rapidfire/chapters.json"]  # read by the packed modules; also in the data package and the feed

OWN_STORIES = "JEELIVE's own content, opened by one of JEELIVE's nine feature stories. Not needed: your Stories are fixed content (Part 9)."
DREAM_MOCKS = "JEELIVE's own mock tests, where Dream college reads mock scores. Not needed: in the new app the Dream list is its own (Part 3)."
# JEELIVE's own pieces the features touch: not in the pack. "yours": write your own; "not needed": drop the import.
FE_SEAMS = {
    "src/auth.tsx": ("yours", "Sign-in and the student's session: your own accounts, and the shared-students door of Part 6."),
    "src/api/client.ts": ("yours", "The client for your own server. JEELIVE's also carries the jeelive.ai website session, its paper "
                                   "downloads and its app switches; yours needs only the names below."),
    "src/jlTracker.ts": ("yours", "Analytics events for JEELIVE's owner dashboard. Yours, or functions that do nothing."),
    "src/featureTrack.ts": ("yours", "Which feature a student opened (analytics). Yours, or a function that does nothing."),
    "src/searchTrack.ts": ("yours", "What students search for (analytics). Yours, or a hook that does nothing."),
    "src/mission/stats.ts": ("yours", "The student's personal share link (JEELIVE's Mission tab). Your own share link, or your app's store link."),
    "app/catalogue.tsx": ("not needed", OWN_STORIES),
    "src/api/examCatalog.ts": ("not needed", OWN_STORIES),
    "src/api/pyq.ts": ("not needed", OWN_STORIES),
    "src/score200/data.ts": ("not needed", OWN_STORIES),
    "src/score200/tracks.ts": ("not needed", OWN_STORIES),
    "src/mytests/kinds.ts": ("not needed", DREAM_MOCKS),
    "src/testpass/data.ts": ("not needed", DREAM_MOCKS),
}
FE_CHANGE = {
    "src/stories/config.ts": "JEELIVE's nine story ids, their order and names, and the owner's row (GET /api/app/stories). Yours: your own "
                             "ids and your row (Part 9.2, 9.7).",
    "src/stories/parts.ts": "The slides of JEELIVE's feature stories, made from JEELIVE's papers and mocks. Yours: your fixed items (Part 9.3, 9.4).",
    "src/stories/slides.ts": "How JEELIVE puts a story's slides together for the day and the student. Yours: the fixed items in their "
                             "order (Part 9.4, 9.5).",
    "src/stories/edition.ts": "JEELIVE's daily edition (which slides show today). Your Stories never change by the day (Part 9): drop it.",
    "src/stories/examDate.ts": "The exam date on JEELIVE's coming-soon stories. Your coming-soon story has no date (Part 9.6).",
    "src/stories/rankSlide.ts": "The Rank-tool slide that ends JEELIVE's stories (picture s04). Your stories end as Part 9.3 says.",
    "src/dream/store.ts": "Reads mock scores from JEELIVE's own tests (not in the pack) and keeps the list with a JEELIVE account. "
                          "In the new app the Dream list is its own (Part 3).",
    "src/arenaMode.ts": "The browser arena's address on JEELIVE's server (/api/arena). Yours (Part 1.4).",
    "src/rapid/GetTheApp.tsx": "The browser's \"get the app\" texts point to JEELIVE's app. Point them to yours.",
}
BE_SEAMS = {
    "rf_access": ("yours", "Who is playing. JEELIVE's guard (`install_access_guard`) writes the player's id into the X-RF-User header from "
                           "a verified jeelive.ai session, and `rf_user(header)` gives it to every module (server_wiring.txt). Yours comes "
                           "from your own sign-in, and guests as in Part 2.1."),
    "jl_track": ("yours", "Events for JEELIVE's owner dashboard. Yours, or functions that do nothing."),
    "owner_panel": ("yours", "The owner's sign-in for owner pages (Stories' owner page, Part 9.7)."),
    "mission_links": ("yours", "Only its `BOTS` pattern: link-preview robots, which are not counted as visits. Copy it from below."),
    "health_stats": ("yours", "Only `job()`: a background job's line on JEELIVE's App Health page. Yours, or a function that does nothing."),
    "workspace": ("yours", "Only `own()`: is this the owner's preview server (made-up samples show only there). Yours."),
}
BE_CHANGE = {
    "card_bank": "Reads the cards from backend/rapidfire/cards/*.json, which are not in the pack: they are in the data package and the "
                 "feed (Part 5). Fill that folder from the package, or let your feed client write rf_cards.",
    "stories": "JEELIVE's nine feature stories and its owner page. Yours: your row and your content (Part 9.4, 9.7).",
    "arena_web": "Serves JEELIVE's web build from backend/arena_web/ (not in the pack). Serve your own web build (Part 1.4).",
}
# Never in the pack, whatever imports them: a guard against a change in JEELIVE's code pulling one in.
NEVER_FE = ("src/auth", "src/api/", "src/push/", "src/contacts/", "src/mission/", "src/jlTracker", "src/score200/", "src/testpass/",
            "src/mytests/", "app/catalogue", "src/offline/papers", "src/drafts", "assets/images/jeelive-",
            # JEELIVE's paper downloads (src/assets/loadingMetrics.ts, a timing helper on the phone, is not one of them)
            "src/assets/assetGrants", "src/assets/PrivateAssetQueue", "src/assets/paperPack", "src/assets/paperAssets",
            "src/assets/imageDownload", "src/assets/deviceCache/", "src/assets/pieces", "src/assets/base64", "src/assets/imageDimensions")
NEVER_BE = {"jl_proxy", "jl_transport", "rf_website", "website_shield", "account_deletion", "contacts", "contacts_ceo", "ceo_api",
            "ceo_rf_v2", "student_numbers", "review_accounts", "push_devices", "push_send", "push_panel", "partner_feed", "partner_share",
            "partner_panel", "partner_package", "matched", "choice", "high_chance", "score200", "shift_papers", "question_tags",
            "owner_panel", "owner_downloads", "login_guard", "pin_reset", "legal_pages", "app_switches", "rf_access", "jl_track"}

SPEC = re.compile(r"""(?:import\s+(?:[^'";]*?\s+from\s+)?|export\s+[^'";]*?\s+from\s+|require\(\s*|import\(\s*)['"]([^'"]+)['"]""")
NAMED = re.compile(r"""import\s+(?:type\s+)?([^;]*?)\s+from\s+['"]([^'"]+)['"]""", re.S)
EXTS = ["", ".tsx", ".ts", ".js", ".jsx", ".json", "/index.tsx", "/index.ts", "/index.js"]
CODE = (".ts", ".tsx", ".js", ".jsx")


def fe_resolve(src: Path, spec: str):
    """A file of the app (relative to frontend/), or None for a package."""
    if spec.startswith("@/"):
        base = FE / spec[2:]
    elif spec.startswith("."):
        base = src.parent / spec
    else:
        return None
    for e in EXTS:
        p = Path(str(base) + e)
        if p.is_file():
            return p.resolve().relative_to(FE).as_posix()
    raise SystemExit(f"cannot resolve {spec!r} in {src}")


def frontend():
    todo = []
    for e in FE_ENTRIES:
        p = FE / e
        todo += [f for f in sorted(p.rglob("*")) if f.is_file()] if p.is_dir() else [p]
    files, pkgs, uses = set(), set(), defaultdict(lambda: defaultdict(set))
    todo = [p.resolve().relative_to(FE).as_posix() for p in todo]
    while todo:
        f = todo.pop()
        if f in files or f in FE_SEAMS:
            continue
        files.add(f)
        if not f.endswith(CODE):
            continue
        src = FE / f
        text = src.read_text()
        for spec in SPEC.findall(text):
            target = fe_resolve(src, spec)
            if target is None:
                pkgs.add("/".join(spec.split("/")[:2]) if spec.startswith("@") else spec.split("/")[0])
            else:
                todo.append(target)
        for names, spec in NAMED.findall(text):
            target = fe_resolve(src, spec)
            if target in FE_SEAMS:
                for n in re.findall(r"[A-Za-z_$][\w$]*(?:\s+as\s+[\w$]+)?", names.replace("{", " ").replace("}", " ")):
                    n = n.split(" as ")[0].strip()
                    if n != "type":
                        uses[target][n].add(f)
    for f in files:
        assert not f.startswith(NEVER_FE), f"JEELIVE-only file pulled in: {f}"
    for seam, (kind, _) in FE_SEAMS.items():
        if kind == "not needed":
            for n, by in uses[seam].items():
                assert by <= set(FE_CHANGE), f"{sorted(by)} use {seam} ({n}) but are not marked CHANGE"
    return files, pkgs, uses


def module_imports(m: str):
    """(local module, names) pairs that module m imports."""
    src = (BE / f"{m}.py").read_text()
    out = []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
            out.append((n.module.split(".")[0], [a.name for a in n.names]))
        elif isinstance(n, ast.Import):
            for a in n.names:
                top = a.name.split(".")[0]
                out.append((top, sorted(set(re.findall(rf"\b{top}\.(\w+)", src)))))
    return out


def backend():
    local = {p.stem for p in BE.glob("*.py")}
    mods, third, uses, todo = set(), set(), defaultdict(lambda: defaultdict(set)), list(BE_ENTRIES)
    while todo:
        m = todo.pop()
        if m in mods or m in BE_SEAMS:
            continue
        mods.add(m)
        for top, names in module_imports(m):
            if top in BE_SEAMS:
                for n in names:
                    uses[top][n].add(m)
            elif top in local:
                todo.append(top)
            elif top not in sys.stdlib_module_names:
                third.add(top)
    assert not mods & NEVER_BE, f"JEELIVE-only modules pulled in: {sorted(mods & NEVER_BE)}"
    return mods, third, uses


def secrets_check(packed: dict):
    """Stop the build if any packed file holds a key, a sign-in detail or a phone number of an account."""
    creds = (ROOT / "memory" / "test_credentials.md").read_text()
    phones = set(re.findall(r"(?<!\d)[6-9]\d{9}(?!\d)", creds)) - {"9876543210"}
    emails = set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", creds))
    pats = {
        "an account's phone number": re.compile("|".join(sorted(phones))) if phones else None,
        "an account's email": re.compile("|".join(re.escape(e) for e in sorted(emails))) if emails else None,
        "an API key": re.compile(r"\b(sk-[A-Za-z0-9_\-]{20,}|sk-ant-[A-Za-z0-9_\-]{20,}|(sk|rk)_(live|test)_[A-Za-z0-9]{10,}|AIza[0-9A-Za-z_\-]{30,})"),
        "a partner key": re.compile(r"\bjls_[A-Za-z0-9_]{20,}"),
        "a private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
        "a database address with a password": re.compile(r"mongodb(\+srv)?://[^\s\"'/:@]+:[^\s\"'@]+@"),
        "a key in the code": re.compile(r"""\b[A-Z_]*(KEY|SECRET|TOKEN|PASSWORD)\s*=\s*['"](?![A-Za-z0-9]{1,24}(?:\.[A-Za-z0-9]{1,24}){1,5}['"])[^'"\s]{12,}['"]"""),  # not a storage name such as "stories.seen.v2"
        "a bearer token": re.compile(r"Bearer\s+[A-Za-z0-9._\-]{24,}"),
    }
    found = []
    for path, raw in packed.items():
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue  # pictures, sounds, fonts, gzip
        found += [f"{path}: {what}" for what, p in pats.items() if p and p.search(text)]
    if found:
        raise SystemExit("code pack NOT written, found:\n  " + "\n  ".join(found))
    return len(phones), len(emails)


def versions():
    pkg = json.loads((FE / "package.json").read_text())
    js = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
    py = {}
    for line in (BE / "requirements.txt").read_text().splitlines():
        if "==" in line:
            k, v = line.split("==", 1)
            py[k.strip().lower().replace("_", "-")] = v.strip()
    return js, py


DIST = {"dotenv": "python-dotenv", "PIL": "pillow", "bson": "pymongo", "fitz": "pymupdf", "jwt": "pyjwt", "yaml": "pyyaml"}


def main():
    fe_files, pkgs, fe_uses = frontend()
    be_mods, third, be_uses = backend()
    packed = {}
    for f in sorted(fe_files):
        packed[f"frontend/{f}"] = (FE / f).read_bytes()
    for m in sorted(be_mods):
        packed[f"backend/{m}.py"] = (BE / f"{m}.py").read_bytes()
    for d in BE_DATA:
        p = BE / d
        for f in sorted(p.rglob("*")) if p.is_dir() else [p]:
            if f.is_file():
                packed[f"backend/{f.relative_to(BE).as_posix()}"] = f.read_bytes()
    n_phones, n_emails = secrets_check(packed)

    def status(path):
        if path.startswith("frontend/"):
            note = FE_CHANGE.get(path.removeprefix("frontend/"))
        else:
            note = BE_CHANGE.get(path.removeprefix("backend/").removesuffix(".py"))
        return ("CHANGE", note) if note else ("TAKE", "")

    code = [p for p in packed if p.endswith(CODE + (".py",))]
    data = defaultdict(list)
    for p in packed:
        if p not in code:
            data[p.rsplit("/", 1)[0]].append(p)
    lines = [f"# Every file in the code pack ({TODAY})", "",
             "**TAKE**: use it as it is. **CHANGE**: use it, and change what the note says. Paths are those of JEELIVE's app; "
             "`@/` in the app's code means the `frontend/` folder.", "",
             "| File | Do | Note |", "| --- | --- | --- |"]
    for p in sorted(code):
        do, note = status(p)
        lines.append(f"| `{p}` | {do} | {note} |")
    lines += ["", "## Pictures, sounds and data (all TAKE)", "", "| Folder | Files |", "| --- | --- |"]
    lines += [f"| `{folder}/` | {len(fs)} |" for folder, fs in sorted(data.items())]
    files_md = "\n".join(lines) + "\n"

    s = [f"# The seams: JEELIVE's own pieces, not in the pack ({TODAY})", "",
         "The pack's code imports these, but they are JEELIVE's own: its sign-in, its jeelive.ai website, its analytics, its owner's "
         "sign-in. Write yours with the same names (\"yours\"), or remove the import (\"not needed\"). Under each: every name the pack "
         "uses, and which files use it.", "", "## The app (frontend/)", ""]
    for seam, (kind, note) in FE_SEAMS.items():
        s += [f"### `frontend/{seam}` ({kind})", "", note, ""]
        s += [f"- `{n}`: {', '.join(f'`{b}`' for b in sorted(by))}" for n, by in sorted(fe_uses[seam].items())] + [""]
    s += ["## The server (backend/)", ""]
    for seam, (kind, note) in BE_SEAMS.items():
        s += [f"### `backend/{seam}.py` ({kind})", "", note, ""]
        s += [f"- `{n}`: {', '.join(f'`{b}.py`' for b in sorted(by))}" for n, by in sorted(be_uses[seam].items())] + [""]
    bots = re.search(r"^BOTS = .*?\)\n", (BE / "mission_links.py").read_text(), re.S | re.M).group(0)
    s += ["`BOTS`, as JEELIVE has it:", "", "```python", "import re", "", bots.rstrip(), "```", ""]
    seams_md = "\n".join(s)

    wanted = set(be_mods) | {"rf_user", "award", "install_access_guard", "make_access_router"}
    wiring = [f"{i:4d}  {line}" for i, line in enumerate((BE / "server.py").read_text().splitlines(), 1)
              if any(re.search(rf"\b{re.escape(w)}\b", line) for w in wanted)
              or re.search(r"\bmake_(gamify|duels|cups|leagues|daily|social|rooms|gangs|squads|revision|rank|dream)\b|arena_web_router", line)]
    wiring_txt = ("JEELIVE's backend/server.py: only the lines that start the pack's modules (line numbers as in JEELIVE).\n"
                  "Every make_router(db, rf_user, ...) gets rf_user, the seam of SEAMS.md that says who is playing.\n\n"
                  + "\n".join(wiring) + "\n")

    js, py = versions()
    js_list = ", ".join(f"`{p}` {js.get(p, '')}".rstrip() for p in sorted(pkgs))
    py_list = ", ".join(f"`{DIST.get(t, t)}` {py.get(DIST.get(t, t).lower(), '')}".rstrip() for t in sorted(third))
    n_fe = sum(p.startswith("frontend/") for p in packed)
    n_be = len(packed) - n_fe
    readme = f"""# JEELIVE's code for Rank, Rapid Fire and Stories (code pack, {TODAY})

For the new app's team, from JEELIVE.AI's owner. Read `MISSION.md` first, then the book (Part 0).

Only the code of the three features is here, and nothing else of JEELIVE:

- `frontend/`: {n_fe} files of JEELIVE's Expo (React Native) app: the screens and parts of Rapid Fire, Rank and Stories, the shared pieces they use (theme, motion, sounds, buttons), and their pictures and sounds. The paths are JEELIVE's; `@/` means the `frontend/` folder (tsconfig `"paths": {{"@/*": ["./*"]}}`).
- `backend/`: {n_be} files of JEELIVE's FastAPI server: the Rapid Fire and Rank modules, Stories' server, and Rank's official 2026 data.
- `FILES.md`: every file, TAKE (as it is) or CHANGE (what to change, and why).
- `SEAMS.md`: the {len(FE_SEAMS) + len(BE_SEAMS)} pieces of JEELIVE that are not here (sign-in, the website, analytics, the owner's sign-in): what each does, and every name the pack uses from it. Write yours, and the pack runs.
- `server_wiring.txt`: the lines of JEELIVE's server.py that start these modules.
- `SHA256SUMS`: the checksum of every file.

**Not here, on purpose:** the cards (in the data package, kept current by the feed: Part 5), the fonts (data package), JEELIVE's name, logo and icons, any key or `.env` file, tests, notes, and every other part of JEELIVE. The texts that name JEELIVE (listed at the start of the book's Appendix A) change to your app's name.

**Packages the pack uses.** The app: {js_list}. The server: {py_list}.

**Checked on {TODAY}:** no file holds a key, a password, a private key, a database password, a bearer token, or the phone number or email of any of JEELIVE's {n_phones + n_emails} test, review or owner sign-ins.
"""
    packed.update({"README.md": readme.encode(), "FILES.md": files_md.encode(), "SEAMS.md": seams_md.encode(),
                   "server_wiring.txt": wiring_txt.encode(), "MISSION.md": (HERE / "MISSION.md").read_bytes()})
    secrets_check({k: v for k, v in packed.items() if k in ("README.md", "FILES.md", "SEAMS.md", "server_wiring.txt", "MISSION.md")})
    sums = "".join(f"{hashlib.sha256(raw).hexdigest()}  {p}\n" for p, raw in sorted(packed.items()))
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for p, raw in sorted(packed.items()):
            z.writestr(f"{NAME}/{p}", raw)
        z.writestr(f"{NAME}/SHA256SUMS", sums)
    changes = sum(status(p)[0] == "CHANGE" for p in code)
    print(f"wrote {ZIP.name} ({ZIP.stat().st_size // 1024} KB): {n_fe} app files, {n_be} server files, {len(code)} code files "
          f"({changes} CHANGE), {len(FE_SEAMS) + len(BE_SEAMS)} seams; checked against {n_phones} phones and {n_emails} emails")


if __name__ == "__main__":
    main()
