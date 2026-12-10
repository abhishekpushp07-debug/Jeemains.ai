#!/usr/bin/env python3
"""Reads JEELIVE's own code and data and writes the book's generated parts (generated/*.md) and its data examples
(examples/*.json). Read-only: nothing on any server or in any database is changed.

    cd /app/handoff/partner_book && python3 inventory.py

  generated/A_screens.md   every Rank, Rapid Fire and Stories screen file: its own notes and every text on it, word for word
  generated/B_server.md    every server module of the three features: its notes, its fixed values, its messages
  generated/C_api.md       every route the three features' screens call on JEELIVE's server
  generated/D_data.md      the six datasets: fields, counts, every Rapid Fire table in full, every Rank file's tables
  generated/E_assets.md    every picture, sound and font, with bytes, checksum and the code that uses it
  generated/facts.json     the numbers the hand-written parts quote (checked against the code when the book is built)"""
import ast
import asyncio
import gzip
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BACKEND = ROOT / "backend"
FRONT = ROOT / "frontend"
GEN, EX = HERE / "generated", HERE / "examples"
sys.path.insert(0, str(BACKEND))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(BACKEND / ".env")
import partner_feed as pf  # noqa: E402

RF_SERVER = ["sprints", "scope", "rapid_deck", "card_bank", "rf_bank", "rf_guest", "duels", "rooms", "cups", "jobs", "daily", "gamify", "shop",
             "leagues", "gangs", "squads", "social", "later", "rf_access", "rf_website", "arena_web"]
RANK_SERVER = ["rank_predictor", "rank_tools", "rank_seats", "rank_cutoff", "rank_bitsat", "rank_comedk", "rank_pdf", "dream"]
STORIES_SERVER = ["stories"]
STYLE_PROPS = {"testID", "nativeID", "style", "key", "accessibilityRole", "role", "name", "icon", "color", "tint", "pointerEvents", "resizeMode", "keyboardType",
               "autoCapitalize", "autoComplete", "returnKeyType", "textContentType", "contentFit", "fontFamily", "fontWeight", "href", "pathname", "mode",
               "behavior", "method", "inputMode", "enterKeyHint", "ellipsizeMode", "textBreakStrategy", "type", "kind", "tone", "variant", "id", "screen", "source",
               "router.push()", "push()", "replace()", "navigate()", "getItem()", "setItem()", "removeItem()", "addEventListener()", "removeEventListener()",
               "querySelector()", "getElementById()", "createElement()", "setAttribute()", "require()", "useLocalSearchParams()", "rf()", "api()", "get()",
               "post()", "put()", "del()", "startsWith()", "endsWith()", "includes()", "split()", "join()", "replace()", "match()", "test()", "padStart()",
               "toLocaleString()", "toLocaleDateString()", "toLocaleTimeString()", "Intl.NumberFormat()", "DateTimeFormat()", "warn()", "log()", "error()",
               "Error()", "track()", "event()", "haptic()", "play()", "sound()", "storageKey()", "kept()", "uuid()", "fetch()", "encodeURIComponent()"}


def front_files():
    pats = ["app/(tabs)/rapid.tsx", "app/(tabs)/rank.tsx", "app/rapid/**/*.tsx", "src/rapid/**/*.ts*", "src/rank/**/*.ts*", "src/arena*.ts*",
            "app/stories/*.tsx", "src/stories/**/*.ts*", "src/analysis/Shine.tsx"]
    found = sorted({p for pat in pats for p in FRONT.glob(pat) if p.is_file()})
    return found


def visible(kind, ctx, text):
    """True for a text a student can read (a message, a label, a word on a button); False for code words."""
    t = text.strip()
    if not t or not re.search(r"[A-Za-z\u0900-\u097F]", t) or ctx in STYLE_PROPS:
        return False
    if kind == "jsx":
        return True
    if re.fullmatch(r"[a-z0-9_.:/@#?=&%*+\-\[\]]+", t) or t.startswith(("/", "@/", "#", "rgba(", "rgb(", "http", "data:", "M ", "M0", "translate")):
        return False
    if re.fullmatch(r"[A-Z][A-Za-z]+(-[A-Z][A-Za-z]+)+|[A-Z][a-z]+_\d+[A-Za-z]*|[A-Z_]{2,}[0-9_]*", t) and " " not in t:
        return t.isupper() and len(t) <= 14  # "LIVE", "VS", "NEW": shown; FONT_NAMES and Figtree-Bold are not
    return bool(re.search(r"[A-Z ]|[\u0900-\u097F]|[^\x00-\x7f]", t))


def code(t: str) -> str:
    t = t.replace("\n", " ⏎ ")
    fence = "``" if "`" in t else "`"
    pad = " " if t.startswith("`") or t.endswith("`") else ""
    return f"{fence}{pad}{t}{pad}{fence}"


def screens():
    files = front_files()
    run = subprocess.run(["node", str(HERE / "ts_strings.js")], input=json.dumps([str(f) for f in files]), capture_output=True, text=True, check=True)
    data = json.loads(run.stdout)
    out, total = [], 0
    groups = (("The Rapid Fire tab and its routes", ("app/(tabs)/", "app/rapid/")), ("Rapid Fire's parts (src/rapid)", "src/rapid/"), ("Rank's parts (src/rank)", "src/rank/"),
              ("The browser arena's switches", "src/arena"), ("Stories (app/stories, src/stories, and the shine its cards use)", ("app/stories/", "src/stories/", "src/analysis/")))
    for title, prefix in groups:
        out += [f"## {title}", ""]
        for f in files:
            rel = f.relative_to(FRONT).as_posix()
            if not rel.startswith(prefix):
                continue
            d = data[str(f)]
            seen, rows = set(), []
            for line, kind, ctx, text in d["texts"]:
                if visible(kind, ctx, text) and text not in seen:
                    seen.add(text)
                    rows.append((line, ctx, text))
            total += len(rows)
            out += [f"### `{rel}`", "", f"{d['lines']} lines · {len(rows)} texts on screen", ""]
            for note in d["header"]:
                out += ["> " + line if line else ">" for line in note.splitlines()] + [""]
            if rows:
                out += [f"- L{line}{' · ' + ctx if ctx and ctx not in ('', ) else ''}: {code(text)}" for line, ctx, text in rows] + [""]
    head = [f"Every file of the three features' screens: {len(files)} files, {total} texts. Each text is copied by the TypeScript compiler from the code "
            "itself (`ts_strings.js`), so it is word for word, with its line. `${…}` is a value filled in on screen (a name, a number); ⏎ is a line break. "
            "A label after the line number says where the text goes (for example `accessibilityLabel`: read aloud by a screen reader, not printed). "
            "The quoted notes under each file name are the file's own notes, as JEELIVE's developers wrote them.", ""]
    brand = [(f.relative_to(FRONT).as_posix(), line, text) for f in files for line, kind, ctx, text in data[str(f)]["texts"]
             if visible(kind, ctx, text) and re.search(r"jee ?live|jeelive", text, re.I)]
    head += ["## The texts that name JEELIVE (the new app puts its own name here)", "",
             f"{len(brand)} texts. Everything else on these screens stays word for word.", ""]
    head += [f"- `{rel}` L{line}: {code(text)}" for rel, line, text in brand] + [""]
    (GEN / "A_screens.md").write_text("\n".join(head + out))
    return {"SCREEN_FILES": str(len(files)), "SCREEN_TEXTS": str(total), "BRAND_TEXTS": str(len(brand))}


class ServerReader(ast.NodeVisitor):
    def __init__(self):
        self.messages, self.docs = [], set()

    def visit_Call(self, node):
        name = ast.unparse(node.func)
        if re.search(r"(logger|logging|log)\.\w+$|^print$", name):
            return
        self.generic_visit(node)

    def visit_Dict(self, node):
        for v in node.values:
            if v is not None:
                self.visit(v)

    def visit_Compare(self, node):
        return

    def visit_Subscript(self, node):
        self.visit(node.value)

    def visit_Constant(self, node):
        if isinstance(node.value, str) and id(node) not in self.docs:
            self.messages.append((node.lineno, node.value))

    def visit_JoinedStr(self, node):
        self.messages.append((node.lineno, ast.unparse(node)[2:-1]))


def server_doc(name):
    src = (BACKEND / f"{name}.py").read_text()
    tree = ast.parse(src)
    reader = ServerReader()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr) \
                and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str):
            reader.docs.add(id(n.body[0].value))
    reader.visit(tree)
    consts = []
    for n in tree.body:
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            names = [t.id for t in targets if isinstance(t, ast.Name)] + [e.id for t in targets if isinstance(t, ast.Tuple) for e in t.elts if isinstance(e, ast.Name)]
            names = [x for x in names if re.fullmatch(r"[A-Z][A-Z0-9_]+", x)]
            value = ast.get_source_segment(src, n.value) if n.value is not None else ""
            if names and value and len(value) <= 600 and not re.search(r"os\.environ|getenv|Path\(|logging\.|re\.compile", value):
                consts.append((n.lineno, ", ".join(names), " ".join(value.split())))
    funcs = []
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            d = ast.get_docstring(n)
            if d:
                funcs.append((n.lineno, n.name, d))
    msgs, seen = [], set()
    for line, text in sorted(reader.messages):
        t = text.strip()
        if len(t) >= 4 and " " in t and re.search(r"[A-Za-z]", t) and not re.match(r"^\$|^[a-z_]+\.[a-z_]+ ", t) and t not in seen \
                and not re.search(r"SELECT |\bdef |Bearer |%\(|^\w+:\s*\{", t):
            seen.add(t)
            msgs.append((line, t))
    return ast.get_docstring(tree) or "", consts, sorted(funcs), msgs, len(src.splitlines())


def server():
    out, counts = [], Counter()
    for title, names in (("Rapid Fire on JEELIVE's server", RF_SERVER), ("Rank on JEELIVE's server", RANK_SERVER), ("Stories on JEELIVE's server", STORIES_SERVER)):
        out += [f"## {title}", ""]
        for name in names:
            doc, consts, funcs, msgs, lines = server_doc(name)
            counts["modules"] += 1
            counts["notes"] += len(funcs)
            counts["messages"] += len(msgs)
            out += [f"### `backend/{name}.py`", "", f"{lines} lines · {len(consts)} fixed values · {len(funcs)} notes · {len(msgs)} texts", ""]
            out += ["> " + line if line else ">" for line in doc.splitlines()] + [""]
            if consts:
                out += ["**Fixed values** (as written in the code):", "", "```"] + [f"L{l:<4} {k} = {v}" for l, k, v in consts] + ["```", ""]
            if funcs:
                out += ["**What each part does** (the code's own notes):", ""]
                for l, fn, d in funcs:
                    body = " ".join(d.split())
                    out.append(f"- `{fn}` (L{l}): {body}")
                out.append("")
            if msgs:
                out += ["**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):", ""]
                out += [f"- L{l}: {code(t)}" for l, t in msgs] + [""]
    head = [f"Every server module of the three features: {counts['modules']} modules, {counts['notes']} notes, {counts['messages']} texts. "
            "The notes are the developers' own words in the code (Python docstrings), copied as they are. The fixed values are the numbers and "
            "tables the rules use, copied from the code by its own parser (`ast`): a timer, a reward, a limit is what it says here.", ""]
    (GEN / "B_server.md").write_text("\n".join(head + out))
    return {"SERVER_MODULES": str(counts["modules"]), "SERVER_NOTES": str(counts["notes"])}


def api():
    script = ("import json, server\nscope=set(%r)\nrows=[]\nfor r in server.app.routes:\n m=getattr(r,'endpoint',None)\n mod=getattr(m,'__module__','')\n"
              " if mod in scope:\n  d=(m.__doc__ or '').strip().split('\\n')[0]\n  rows.append([sorted(getattr(r,'methods',None) or ['WS']), r.path, mod, d])\n"
              "print(json.dumps(rows))") % (RF_SERVER + RANK_SERVER + STORIES_SERVER)
    run = subprocess.run([sys.executable, "-c", script], cwd=BACKEND, capture_output=True, text=True, timeout=120)
    rows = json.loads(run.stdout.strip().splitlines()[-1])
    rows = [r for r in rows if r[1].startswith("/api/")]
    out = [f"Every route of the three features on JEELIVE's server, read from the running app itself: {len(rows)} routes. A partner builds its own; "
           "the paths and names are JEELIVE's and may be changed freely in the new app. `WS` is a WebSocket.", "",
           "| Method | Path | Module | What it does (its own note) |", "| --- | --- | --- | --- |"]
    for methods, path, mod, d in sorted(rows, key=lambda r: (r[2], r[1])):
        out.append(f"| {' '.join(m for m in methods if m != 'HEAD')} | `{path}` | `{mod}` | {d.replace('|', '/')} |")
    (GEN / "C_api.md").write_text("\n".join(out) + "\n")
    return {"API_ROUTES": str(len(rows))}


def table(rows, cols=None, limit=None):
    cols = cols or list(dict.fromkeys(k for r in rows for k in r))
    cell = lambda v: (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else "" if v is None else str(v)).replace("|", "/").replace("\n", " ")  # noqa: E731
    shown = rows[:limit] if limit else rows
    return "\n".join(["| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"] + ["| " + " | ".join(cell(r.get(c)) for c in cols) + " |" for r in shown])


async def data():
    from motor.motor_asyncio import AsyncIOMotorClient
    client = AsyncIOMotorClient(os.environ["MONGO_URL"])
    db = client[os.environ["DB_NAME"]]
    facts, out = {}, []
    try:
        items = {n: await pf.current_items(db, n) for n in pf.DATASETS}
    finally:
        client.close()
    heads = []
    for n, about in pf.DATASETS.items():
        it = items[n]
        live = sum(1 for v in it.values() if v["state"] == "live")
        heads.append({"dataset": n, "about": about, "version": 1, "items": live, "retired": len(it) - live, "hash": pf.set_hash(it)})
        facts[f"N_{n.upper()}"] = f"{live:,}"
        facts[f"R_{n.upper()}"] = f"{len(it) - live:,}"
        facts[f"MB_{n.upper()}"] = f"{sum(v['size'] for v in it.values()) / 1e6:.1f}"
    cards = [v["data"] for v in items["rf_cards"].values()]
    facts["NEET_CARDS"] = f"{sum(1 for c in cards if c.get('exam') == 'NEET' and not c.get('retired')):,}"
    by = Counter((c.get("exam") or "JEE", c.get("subject") or "?") for c in cards if not c.get("retired"))
    fields = Counter(k for c in cards for k in c)
    kinds = Counter((c.get("diagram") or {}).get("kind") or (c.get("diagram") or {}).get("type") for c in cards if isinstance(c.get("diagram"), dict))
    out += ["## D.1 The six datasets", "", "Counted from JEELIVE's live data when this book was built (the feed's first version will carry exactly these).", "",
            table(heads, ["dataset", "about", "items", "retired"]), "",
            "## D.2 `rf_cards`: the question cards", "", "Live cards by exam and subject:", "",
            table([{"exam": e, "subject": s, "cards": f"{c:,}"} for (e, s), c in sorted(by.items())]), "",
            "Every field a card can carry, and on how many cards it is filled:", "",
            table([{"field": f"`{k}`", "cards": f"{c:,}"} for k, c in sorted(fields.items(), key=lambda x: -x[1])]), ""]
    if kinds:
        out += ["Diagrams drawn by the app from a card's numbers (`diagram`), by kind:", "",
                table([{"kind": f"`{k}`", "cards": c} for k, c in kinds.most_common()]), ""]
    sample = []
    for key in sorted(by):
        c = next(x for x in cards if (x.get("exam") or "JEE", x.get("subject") or "?") == key and not x.get("retired"))
        sample.append(c)
    with_diagram = {}
    for c in cards:
        d = c.get("diagram")
        k = isinstance(d, dict) and (d.get("kind") or d.get("type"))
        if k and k not in with_diagram:
            with_diagram[k] = c
    retired = next((c for c in cards if c.get("retired")), None)
    (EX / "rf_cards_sample.json").write_text(json.dumps(sample + ([retired] if retired else []), ensure_ascii=False, indent=1))
    (EX / "rf_cards_diagrams.json").write_text(json.dumps(list(with_diagram.values()), ensure_ascii=False, indent=1))
    daily = [v["data"] for v in items["rf_daily"].values()]
    one = {}
    for d in sorted(daily, key=lambda d: d.get("day", ""), reverse=True):
        one.setdefault(d.get("exam", "JEE"), d)
    (EX / "rf_daily_sample.json").write_text(json.dumps(list(one.values()), ensure_ascii=False, indent=1, default=str))
    out += ["## D.3 `rf_daily`: All India Rapid", "", f"{len(daily)} days kept. Fields: " + ", ".join(f"`{k}`" for k in sorted({k for d in daily for k in d})) + ".",
            "The newest day of each exam is in `examples/rf_daily_sample.json`.", "",
            "## D.4 `rf_chapters`: the chapter lists", ""]
    for k, v in items["rf_chapters"].items():
        d = v["data"]
        subjects = d.get("subjects") if isinstance(d, dict) else None
        if isinstance(subjects, list):
            names = [(s.get("name") or s.get("subject"), len(s.get("chapters", []))) for s in subjects if isinstance(s, dict)]
            out.append(f"- `{k}`: " + "; ".join(f"{n} {c} chapters" for n, c in names))
        elif isinstance(d, dict):
            out.append(f"- `{k}`: " + "; ".join(f"{s} {len(c) if isinstance(c, (list, dict)) else c}" for s, c in d.items()))
        else:
            out.append(f"- `{k}`: {len(d)} rows")
    out += ["", "## D.5 `rf_rules`: every Rapid Fire table in full", "",
            "Each table exactly as JEELIVE's code holds it (`partner_feed.rules()`); the package carries each as JSON, and lists also as CSV.", ""]
    rules = pf.rules()
    (EX / "rf_rules.json").write_text(json.dumps(rules, ensure_ascii=False, indent=1, default=list))
    for k, v in rules.items():
        out += [f"### `{k}`", ""]
        if isinstance(v, list) and v and all(isinstance(x, dict) for x in v):
            out += [table(v), ""]
        elif isinstance(v, list) and all(isinstance(x, str) for x in v):
            out += [", ".join(v) + f" ({len(v)})", ""]
        else:
            out += ["```json", json.dumps(v, ensure_ascii=False, indent=1, default=list), "```", ""]
    out += ["## D.6 `rank_tables`: the Rank files", "", "Each file exactly as JEELIVE uses it (`.json.gz` is gzip of JSON). The tables inside each, with their columns and rows:", ""]
    index = []
    for k, v in sorted(items["rank_tables"].items()):
        raw = Path(v["path"]).read_bytes()
        if not k.endswith((".json", ".json.gz")):
            out.append(f"- `{k}`: {v['size']:,} bytes (a font for the Rank PDFs)")
            continue
        d = json.loads(gzip.decompress(raw) if k.endswith(".gz") else raw)
        keys = list(d) if isinstance(d, dict) else []
        tabs = []
        if isinstance(d, dict):
            for tk, tv in d.items():
                if isinstance(tv, list) and tv and isinstance(tv[0], dict):
                    tabs.append({"table": tk, "rows": len(tv), "columns": list(dict.fromkeys(c for r in tv[:200] for c in r)), "first_row": tv[0]})
                elif isinstance(tv, dict):
                    tabs.append({"table": tk, "rows": len(tv), "columns": "(a map: key → value)", "first_row": {kk: tv[kk] for kk in list(tv)[:1]}})
                elif isinstance(tv, list):
                    tabs.append({"table": tk, "rows": len(tv), "columns": "(a list)", "first_row": tv[:3]})
                else:
                    tabs.append({"table": tk, "rows": "", "columns": "(a value)", "first_row": tv})
        index.append({"file": k, "bytes": v["size"], "sha256": v["hash"], "top_level_keys": keys, "tables": tabs})
        out += [f"### `{k}` ({v['size']:,} bytes)", "", table([{"table": f"`{t['table']}`", "rows": t["rows"],
                                                                 "columns": ", ".join(t["columns"]) if isinstance(t["columns"], list) else t["columns"]} for t in tabs]), ""]
    (EX / "rank_tables_index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1, default=str)[:2_000_000])
    (GEN / "D_data.md").write_text("\n".join(out) + "\n")
    return facts, items, heads


def assets(items):
    sources = {}
    for f in [*FRONT.glob("app/**/*.tsx"), *FRONT.glob("src/**/*.ts*"), *BACKEND.glob("*.py")]:
        sources[f] = f.read_text(errors="replace")
    rows, kinds = [], Counter()
    for k, v in sorted(items["assets"].items()):
        name = Path(k).name
        stem = name.rsplit(".", 1)[0]
        users = sorted({f.relative_to(ROOT).as_posix().removeprefix("frontend/").removeprefix("backend/") for f, s in sources.items() if name in s or f"/{stem}." in s or f'"{stem}"' in s})
        ext = Path(k).suffix
        kinds[ext] += 1
        rows.append({"file": f"`{k}`", "bytes": f"{v['size']:,}", "sha256 (first 16)": v["hash"][:16], "used in": ", ".join(users[:4]) + (" …" if len(users) > 4 else "") or "(by folder: see Part 6)"})
    head = [f"Every picture, sound and font of Rank, Rapid Fire and Stories: {len(rows)} files (" + ", ".join(f"{c} {e}" for e, c in sorted(kinds.items())) + "). "
            "`app/…` is `frontend/assets/…`; `rf_art/…` is `backend/rf_art/…`. The full checksum of each is in the package's `manifest.json`. "
            "\"Used in\" lists the code that names the file (a file named by its folder, such as an avatar picked by number, shows the folder rule in Part 6).", "",
            table(rows), ""]
    (GEN / "E_assets.md").write_text("\n".join(head))
    return {"ASSET_FILES": str(len(rows)), "ASSET_KINDS": ", ".join(f"{c} {e}" for e, c in sorted(kinds.items()))}


def feed_examples(heads):
    secret = "whsec_example_not_a_real_secret"
    body = pf.canonical({"contract_version": pf.CONTRACT, "event": "data.changed", "delivery_id": "6f1c2a9e-0d6b-4d1e-9a51-3f8e2b7c4d10",
                         "dataset": "rf_cards", "version": 2, "changed_at": "2026-12-10T09:20:00+00:00"})
    sig = pf.signature(secret, 1765358400, body)
    examples = {
        "GET_versions": {"contract_version": pf.CONTRACT, "generated_at_utc": "2026-12-10T09:21:00+00:00", "datasets": heads},
        "GET_changes": {"contract_version": pf.CONTRACT, "generated_at_utc": "2026-12-10T09:22:00+00:00", "dataset": "rank_tables", "since": 1, "version": 2,
                        "items": [{"id": "rank_data/comedk_2026.json", "state": "live", "kind": "file", "hash": "<sha256 of the file>", "size": 412345, "version": 2,
                                   "file": "/api/partner/v1/feed/rank_tables/file?id=rank_data/comedk_2026.json"}],
                        "next_after": None},
        "webhook_POST": {"headers": {"Content-Type": "application/json", "User-Agent": "JEELIVE-Partner-Feed/1", "X-JEELIVE-Delivery": "6f1c2a9e-0d6b-4d1e-9a51-3f8e2b7c4d10",
                                     "X-JEELIVE-Signature": sig},
                         "body_exact_bytes": body.decode(), "signed_with_example_secret": secret,
                         "how_to_check": "HMAC-SHA256(secret, '<t>.' + body bytes) in hex must equal v1; refuse if |now - t| > 300 s"},
        "POST_applied": {"dataset": "rf_cards", "version": 2},
        "POST_failed": {"dataset": "rf_cards", "version": 2, "message": "checksum of rf_cards item jee-phy-0001 did not match"},
    }
    (EX / "feed_examples.json").write_text(json.dumps(examples, ensure_ascii=False, indent=1))
    shared = {
        "verify_request": {"method": "POST", "path": "/api/partner/v1/students/verify",
                           "headers": {"Authorization": "Bearer <the sharing key of this direction>", "X-Request-Id": "<a new id for every request, 8-128 of A-Z a-z 0-9 ->",
                                       "Content-Type": "application/json"},
                           "body": {"phone": "9876543210", "pin": "<the 4 digits the student typed>", "timestamp": 1765358400}},
        "answer_yes": {"contract_version": "jeelive.partner.students.v1", "valid": True, "student": {"name": "Asha Verma", "exam": "JEE Main", "class": "12"}},
        "answer_no": {"contract_version": "jeelive.partner.students.v1", "valid": False},
        "answer_wait_429": {"contract_version": "jeelive.partner.students.v1", "valid": False, "error": "too_many_tries", "retry_after_seconds": 812},
        "other_answers": {"401": "wrong or missing sharing key", "400": "no X-Request-Id, or the timestamp is more than 2 minutes off",
                          "409": "this X-Request-Id was used already", "503": "sharing switched off, or JEELIVE could not check right now (Retry-After)"},
    }
    (EX / "students_examples.json").write_text(json.dumps(shared, ensure_ascii=False, indent=1))


async def main():
    GEN.mkdir(exist_ok=True)
    EX.mkdir(exist_ok=True)
    facts = {}
    facts.update(screens())
    facts.update(server())
    facts.update(api())
    more, items, heads = await data()
    facts.update(more)
    facts.update(assets(items))
    feed_examples(heads)
    (GEN / "facts.json").write_text(json.dumps(facts, indent=1))
    print(json.dumps(facts))


if __name__ == "__main__":
    asyncio.run(main())
