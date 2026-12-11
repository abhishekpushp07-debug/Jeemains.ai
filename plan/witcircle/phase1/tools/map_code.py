#!/usr/bin/env python3
"""Phase 1 of the Witcircle plan: today's app read from its own code. Read-only: nothing in the app, its server or its
database changes.

    cd /app/plan/witcircle/phase1 && python3 tools/map_code.py

  A_screens.md        every screen and owner page: route, who sees it, whether it assumes JEE, whether it uses a class
  B_brand_words.md    every JEELIVE / JEELIVE.AI on screens, share texts, PDFs, notifications, web pages, store settings
  C_jee_fixed.md      every place the exam is fixed to JEE: texts on screen, server texts, code values
  D_class.md          every place a class (11, 12, dropper, year) is already used
  E_data_sources.md   where each screen's data comes from: jeelive.ai (through /api/jl), this app's server, the phone
  F_colours.md        every colour of the theme and where it is used; every colour written outside the theme
  L_routes.md         every server route and who calls it
  P_shares.md         every share (texts, cards, PDFs) and the words near it
  Q_owner_pages.md    every owner page, owner action and app switch
  U_website_doors.md  every door the app and this server use on jeelive.ai
Texts are read by the TypeScript compiler (handoff/partner_book/ts_strings.js, used as it is) and Python's own parser."""
import ast
import inspect  # noqa: F401  (used inside the route reader's subprocess text)
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = Path("/app")
FE, BE = ROOT / "frontend", ROOT / "backend"
TS = ROOT / "handoff" / "partner_book" / "ts_strings.js"
NOW = datetime.now(timezone(timedelta(hours=5, minutes=30)))
STAMP = f"{NOW:%d %b %Y}"

# The same rule as handoff/partner_book/inventory.py's visible() (copied: the partner book stays frozen).
STYLE_PROPS = {"testID", "nativeID", "style", "key", "accessibilityRole", "role", "name", "icon", "color", "tint", "pointerEvents", "resizeMode", "keyboardType",
               "autoCapitalize", "autoComplete", "returnKeyType", "textContentType", "contentFit", "fontFamily", "fontWeight", "href", "pathname", "mode",
               "behavior", "method", "inputMode", "enterKeyHint", "ellipsizeMode", "textBreakStrategy", "type", "kind", "tone", "variant", "id", "screen", "source",
               "router.push()", "push()", "replace()", "navigate()", "getItem()", "setItem()", "removeItem()", "addEventListener()", "removeEventListener()",
               "querySelector()", "getElementById()", "createElement()", "setAttribute()", "require()", "useLocalSearchParams()", "rf()", "api()", "get()",
               "post()", "put()", "del()", "startsWith()", "endsWith()", "includes()", "split()", "join()", "match()", "test()", "padStart()",
               "toLocaleString()", "toLocaleDateString()", "toLocaleTimeString()", "Intl.NumberFormat()", "DateTimeFormat()", "warn()", "log()", "error()",
               "Error()", "track()", "event()", "haptic()", "play()", "sound()", "storageKey()", "kept()", "uuid()", "fetch()", "encodeURIComponent()"}


def visible(kind, ctx, text):
    t = text.strip()
    if not t or not re.search(r"[A-Za-z\u0900-\u097F]", t) or ctx in STYLE_PROPS:
        return False
    if kind == "jsx":
        return True
    if re.fullmatch(r"[a-z0-9_.:/@#?=&%*+\-\[\]]+", t) or t.startswith(("/", "@/", "#", "rgba(", "rgb(", "http", "data:", "M ", "M0", "translate")):
        return False
    if re.fullmatch(r"[A-Z][A-Za-z]+(-[A-Z][A-Za-z]+)+|[A-Z][a-z]+_\d+[A-Za-z]*|[A-Z_]{2,}[0-9_]*", t) and " " not in t:
        return t.isupper() and len(t) <= 14
    return bool(re.search(r"[A-Z ]|[\u0900-\u097F]|[^\x00-\x7f]", t))


BRAND = re.compile(r"jee ?live|jlive", re.I)
JEE = re.compile(r"\bJEE\b|\bPCM\b|\bMaths?\b|Mathematics|\bIITs?\b|\bNITs?\b|JoSAA|BITSAT|COMEDK|WBJEE|\bNTA\b|\b202[6-9]\b|\bAdvanced\b|\bAdv\b")
JEE_VALUE = re.compile(r"(?i)jee([-_ ](main|mains|advanced|adv))?([-_ ]?20\d\d)?|pcm")
CLASS = re.compile(r"classLevel|class_level|classKey|classOf|ClassLevel|class_levels|Class 1[12]|Class-1[12]|\b1[12]th\b|[Dd]ropper|CLASS_|classTab|class_tab|"
                   r"class11|class12|targetYear|target_year|examYear|exam_year|\bclass:\s|\"class\"|klass")
SHARED = ("src/auth.tsx", "src/api/client.ts", "src/components/", "src/theme.ts", "src/jlTracker.ts", "src/featureTrack.ts", "src/searchTrack.ts", "src/motion",
          "src/navigation", "src/arenaMode.ts", "src/arenaGate.tsx", "src/guestMode.ts", "src/analysis/smooth", "src/push/", "src/utils/", "src/websiteDesign",
          "src/sound", "src/haptics")
SITE_CALLS = {"api", "apiRaw", "apiBytes", "post", "put", "del"}
PHONE = re.compile(r"utils/storage|async-storage|file-system|secure-store|storage-base|deviceCache")
IMP = re.compile(r"""(?:import\s+(?:[^'";]*?\s+from\s+)?|export\s+[^'";]*?\s+from\s+|require\(\s*|import\(\s*)['"]([^'"]+)['"]""")
CLIENT_IMPORT = re.compile(r"""import\s*(?:type\s*)?\{([^}]*)\}\s*from\s*['"](?:@/src/api/client|(?:\.\.?/)+(?:src/)?api/client)['"]""", re.S)


def rel(p: Path) -> str:
    return p.relative_to(FE).as_posix()


def code_files():
    pats = ("app/**/*.tsx", "app/**/*.ts", "src/**/*.ts", "src/**/*.tsx")
    return sorted({p.resolve() for pat in pats for p in FE.glob(pat) if p.is_file() and not p.name.endswith(".d.ts")})


def read_texts(files):
    run = subprocess.run(["node", str(TS)], input=json.dumps([str(f) for f in files]), capture_output=True, text=True, check=True)
    return {Path(k): v for k, v in json.loads(run.stdout).items()}


def resolve(spec: str, frm: Path):
    if spec.startswith("@/"):
        base = FE / spec[2:]
    elif spec.startswith("."):
        base = frm.parent / spec
    else:
        return None
    for cand in (base, *(base.with_name(base.name + e) for e in (".tsx", ".ts", ".js", ".json")), *(base / ("index" + e) for e in (".tsx", ".ts", ".js"))):
        if cand.is_file():
            return cand.resolve()
    return None


def closure(start: Path, srcs: dict):
    """The screen's own files: its imports, followed until a shared piece (the theme, buttons, sign-in, the API client)."""
    seen, todo = set(), [start]
    while todo:
        f = todo.pop()
        if f in seen or f.suffix not in (".ts", ".tsx"):
            continue
        seen.add(f)
        for spec in IMP.findall(srcs.get(f, "")):
            t = resolve(spec, f)
            if t and t not in seen and not (rel(t).startswith(SHARED) and t != start) and "/app/" not in "/" + rel(t)[:4]:
                todo.append(t)
    return seen


def calls(src: str):
    """jeelive.ai paths, this server's paths, and whether the phone's storage is used, in one file."""
    names = {}
    for group in CLIENT_IMPORT.findall(src):
        for part in group.split(","):
            bits = part.strip().split(" as ")
            if bits[0].strip():
                names[(bits[-1] if len(bits) > 1 else bits[0]).strip()] = bits[0].strip()
    site, own = set(), set()
    for local, real in names.items():
        if real in SITE_CALLS or real == "rf":
            for m in re.finditer(r"\b%s\s*(?:<[^>()]*>)?\(\s*([`'\"])((?:(?!\1).)*)\1" % re.escape(local), src):
                path = re.sub(r"\$\{[^}]*\}", "{…}", m.group(2))
                if path.startswith("/"):
                    (own.add("/api/rf" + path) if real == "rf" else site.add(path))
    for m in re.finditer(r"\$\{(BACKEND|RF_BASE)\}(/[^`'\"\s]*)", src):
        path = re.sub(r"\$\{[^}]*\}", "{…}", m.group(2))
        own.add(("/api/rf" if m.group(1) == "RF_BASE" else "") + path)
    return site, own, bool(PHONE.search(src))


def route_of(r: str):
    p = r[len("app/"):].rsplit(".", 1)[0]
    segs = p.split("/")
    parts = [s for s in segs if not (s.startswith("(") and s.endswith(")"))]
    if parts and parts[-1] == "index":
        parts = parts[:-1]
    return "/" + "/".join(parts), segs


def quoted(path: Path, name: str):
    m = re.search(name + r"\s*=\s*\[(.*?)\];", path.read_text(), re.S)
    return re.findall(r"['\"]([^'\"]+)['\"]", m.group(1)) if m else []


def code(t: str) -> str:
    t = t.replace("\n", " ⏎ ").replace("|", "/")
    return f"`` {t} ``" if "`" in t else f"`{t}`"


def server_texts():
    """Every string the server's own code writes (not its notes, not its log lines), per module, with its line."""
    out = {}
    for f in sorted(BE.glob("*.py")):
        src = f.read_text()
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        docs = {id(n.body[0].value) for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
        logs = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and re.search(r"(logger|logging|log)\.\w+$|^print$", ast.unparse(n.func)):
                logs.update(id(x) for x in ast.walk(n))
        rows = []
        for n in ast.walk(tree):
            if id(n) in docs or id(n) in logs:
                continue
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                rows.append((n.lineno, n.value))
            elif isinstance(n, ast.JoinedStr):
                rows.append((n.lineno, ast.unparse(n)[2:-1]))
        out[f.stem] = (sorted(set(rows)), src)
    return out


def kind_of(stem, src):
    if stem.startswith("push"):
        return "notification"
    if "pdf" in stem:
        return "PDF"
    if "mail" in stem:
        return "email"
    if "og:" in src or "twitter:" in src:
        return "web page / link preview"
    if "<html" in src.lower() or "HTMLResponse" in src:
        return "web page"
    return "server text"


ROUTES_SCRIPT = r"""
import inspect, json, server
rows = []
for r in server.app.routes:
    e = getattr(r, 'endpoint', None)
    if e is None: continue
    try: s = inspect.getsource(e)
    except Exception: s = ''
    rows.append([sorted(getattr(r, 'methods', None) or ['WS']), r.path, getattr(e, '__module__', ''), e.__name__,
                 (e.__doc__ or '').strip().split('\n')[0], 'HTMLResponse' in s or '<!doctype' in s.lower() or 'page(' in s])
print(json.dumps(rows))
"""


def routes():
    run = subprocess.run([sys.executable, "-c", ROUTES_SCRIPT], cwd=BE, capture_output=True, text=True, timeout=180)
    return json.loads(run.stdout.strip().splitlines()[-1])


def caller(path, module, used):
    if path.startswith("/api/owner") or module in ("owner_panel", "health_panel", "push_panel", "partner_panel", "owner_downloads"):
        return "owner (owner sign-in)"
    if path.startswith("/api/ceo"):
        return "CEO dashboard (CEO key)"
    if path.startswith("/api/partner"):
        return "partner app (switched off)"
    if path.startswith("/api/preview"):
        return "owner's preview only"
    if path.startswith("/api/jl"):
        return "app: every build (relay to jeelive.ai)"
    if path.startswith(("/api/rf/web", "/api/arena", "/api/rf/website")) or module in ("arena_web", "rf_website"):
        return "browser arena (jeelive.ai's Rapid Fire)"
    if used:
        return "app: every build"
    if module in ("legal_pages", "branding", "marketing", "mission_links") or path in ("/health", "/api/health/load"):
        return "public web, link previews, health checks"
    return "not found in today's app code (server-side, a link, or a test)"


def main():
    files = code_files()
    texts = read_texts(files)
    srcs = {f: f.read_text() for f in files}
    shown = {f: [(l, ctx, t) for l, k, ctx, t in texts[f]["texts"] if visible(k, ctx, t)] for f in files}
    per_file_calls = {f: calls(srcs[f]) for f in files}
    stexts = server_texts()
    stats = {}

    # ---------- routes (L) first: the screens' table uses which of this server's routes the app calls ----------
    rows = routes()
    own_used = set().union(*(c[1] for c in per_file_calls.values()))
    norm = {re.sub(r"\{…\}", "X", p.split("?")[0]) for p in own_used}

    def used(path):
        rx = re.compile("^" + re.sub(r"\\\{[^}]+\\\}", "[^/]+", re.escape(path)) + "$")
        return any(rx.match(p) for p in norm)

    groups = defaultdict(list)
    for methods, path, module, name, doc, html in rows:
        who = caller(path, module, used(path))
        groups[who].append((path, " ".join(m for m in methods if m != "HEAD"), module, name, doc, html))
    lines = [f"# L. Every server route and who calls it ({STAMP})", "",
             f"Read from the running server itself (`server.app.routes`): {len(rows)} routes. \"App: every build\" means today's app code calls it; "
             "no Witcircle build exists yet, so the builds in use (pocket M) are JEELIVE builds calling these routes or fewer (an older build may not call the newest ones). "
             "The website (jeelive.ai) does not call this server: the app reaches the website through `/api/jl/*` (pocket U).", ""]
    for who in sorted(groups):
        items = sorted(groups[who])
        lines += [f"## {who}: {len(items)}", "", "| Method | Path | Module | What it does (its own note) |", "| --- | --- | --- | --- |"]
        lines += [f"| {m} | `{p}` | `{mod}` | {(d or n).replace('|', '/')} |" for p, m, mod, n, d, _ in items] + [""]
    (HERE / "L_routes.md").write_text("\n".join(lines))
    stats["routes"] = len(rows)
    owner_pages = sorted((p, mod, d or f"`{n}`") for methods, p, mod, n, d, html in rows if p.startswith("/api/owner") and "GET" in methods and html)

    # ---------- screens (A) and data sources (E) ----------
    public = quoted(FE / "app" / "_layout.tsx", "PUBLIC_ROUTES")
    guest_routes, student_parts = quoted(FE / "src" / "guestMode.ts", "GUEST_ROUTES"), quoted(FE / "src" / "guestMode.ts", "STUDENT_PARTS")
    arena_routes = quoted(FE / "src" / "arenaMode.ts", "ARENA_ROUTES")
    screens = [f for f in files if rel(f).startswith("app/") and f.suffix == ".tsx"]
    a = [f"# A. Every screen ({STAMP})", "",
         f"{len(screens)} files under `frontend/app` (expo-router: the file is the route) and {len(owner_pages)} owner pages served by this server. "
         "Who sees it follows the app's own lists: `PUBLIC_ROUTES` in `app/_layout.tsx` (open signed out), `GUEST_ROUTES` / `STUDENT_PARTS` in "
         "`src/guestMode.ts` (a Quiz guest), `ARENA_ROUTES` in `src/arenaMode.ts` (the browser arena). Everything else needs a signed-in student.",
         "\"JEE words\" counts the texts on the screen and in its own parts (not the shared buttons and theme) that name JEE, PCM, Maths, an IIT/NIT, "
         "a JEE-side exam or a year (pocket C lists them). \"Class\" says whether its code already uses a class (pocket D).", "",
         "| Route | File | Signed out | Quiz guest | Browser arena | JEE words | Class | Data from |", "| --- | --- | :-: | :-: | :-: | ---: | :-: | --- |"]
    e = [f"# E. Where each screen's data comes from ({STAMP})", "",
         "Read from the calls in each screen's own files (followed through its imports, stopping at shared pieces). jeelive.ai = `api()`/`post()`/... in "
         "`src/api/client.ts`, which go to this server's `/api/jl/*` and on to the website with the student's own session. This server = `rf()` "
         "(`/api/rf/*`) and `${BACKEND}/api/...`. Phone = the screen's files use the phone's storage (`src/utils/storage`, AsyncStorage, files, SecureStore). "
         "`{…}` is a value filled in (an id).", ""]
    for f in screens:
        r = rel(f)
        if f.name in ("_layout.tsx", "+html.tsx"):
            continue
        path, segs = route_of(r)
        first = segs[0]
        second = segs[1] if len(segs) > 1 else ""
        signed_out = first in public
        guest = (first == "(tabs)" and second.startswith("rapid")) or (first in guest_routes and not (first == "rapid" and second in student_parts))
        arena = (first == "(tabs)" and second.startswith("rapid")) or first in arena_routes
        mine = closure(f, srcs)
        jee = [(rel(g), l, t) for g in sorted(mine) for l, _, t in shown[g] if JEE.search(t)]
        cls = any(CLASS.search(srcs[g]) for g in mine)
        site, own, phone = set(), set(), False
        for g in mine:
            s1, s2, ph = per_file_calls[g]
            site |= s1
            own |= s2
            phone |= ph
        src = ", ".join(x for x, on in (("jeelive.ai", site), ("this server", own), ("phone", phone)) if on) or "none of its own"
        tick = lambda b: "✓" if b else ""  # noqa: E731
        if r == "app/index.tsx":
            path = "/ (start: sends to Home, the Quiz lobby or sign-in)"
        a.append(f"| `{path}` | `{r}` | {tick(signed_out)} | {tick(guest)} | {tick(arena)} | {len(jee)} | {tick(cls)} | {src} |")
        e += [f"## `{path}` (`{r}`)", "", f"- Files of its own: {len(mine)}; phone storage: {'yes' if phone else 'no'}",
              f"- jeelive.ai ({len(site)}): " + (", ".join(code(p) for p in sorted(site)) or "none"),
              f"- This server ({len(own)}): " + (", ".join(code(p) for p in sorted(own)) or "none"), ""]
    a += ["", "## Owner pages (this server's own web pages, owner sign-in)", "", "| Page | Module | Its note |", "| --- | --- | --- |"]
    a += [f"| `{p}` | `{m}` | {d} |" for p, m, d in owner_pages] + [""]
    (HERE / "A_screens.md").write_text("\n".join(a))
    (HERE / "E_data_sources.md").write_text("\n".join(e))
    stats["screens"] = len(screens) - 2
    stats["owner_pages"] = len(owner_pages)

    # ---------- brand words (B) ----------
    b = [f"# B. Every JEELIVE / JEELIVE.AI ({STAMP})", "",
         "Every text that names the app or the website, word for word, with its file and line. The first sort says whether it names the app (Witcircle "
         "takes this place in Phase 13) or the website jeelive.ai (an address, the website, an account kept there: these keep the website's name). "
         "The sort is by the words only; Phase 13 checks each line.", ""]
    app_rows, site_rows = [], []
    for f in files:
        for l, ctx, t in shown[f]:
            if BRAND.search(t):
                (site_rows if re.search(r"jeelive\.ai|website|site", t, re.I) and not re.search(r"JEELIVE\.AI app|the app", t) else app_rows).append((rel(f), l, ctx, t))
    b += [f"## In the app's code: {len(app_rows) + len(site_rows)} texts", "", f"### Names the app: {len(app_rows)}", ""]
    b += [f"- `{r}` L{l}{' · ' + c if c else ''}: {code(t)}" for r, l, c, t in app_rows]
    b += ["", f"### Names the website: {len(site_rows)}", ""] + [f"- `{r}` L{l}{' · ' + c if c else ''}: {code(t)}" for r, l, c, t in site_rows] + [""]
    srv = [(stem, kind_of(stem, src), l, t) for stem, (rs, src) in stexts.items() for l, t in rs if BRAND.search(t) and " " in t.strip()]
    b += [f"## On this server: {len(srv)} texts (notifications, PDFs, web pages, emails, link previews, messages)", ""]
    for kind in sorted({k for _, k, _, _ in srv}):
        b += [f"### {kind}", ""] + [f"- `backend/{s}.py` L{l}: {code(t[:300])}" for s, k, l, t in srv if k == kind] + [""]
    store = []

    def walk(v, path):
        if isinstance(v, dict):
            for k, x in v.items():
                walk(x, f"{path}.{k}")
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f"{path}[{i}]")
        elif isinstance(v, str) and BRAND.search(v):
            store.append((path, v))
    walk(json.loads((FE / "app.json").read_text()), "app.json")
    legal = FE / "src" / "legal" / "content.json"
    if legal.is_file():
        walk(json.loads(legal.read_text()), "src/legal/content.json")
    b += [f"## Store settings and legal text: {len(store)}", ""] + [f"- `{p}`: {code(v[:300])}" for p, v in store] + [""]
    named = sorted(rel(p) for p in FE.glob("assets/**/*") if p.is_file() and BRAND.search(p.name))
    b += [f"## Picture and sound files named after JEELIVE: {len(named)}", ""] + [f"- `{n}`" for n in named] + [""]
    (HERE / "B_brand_words.md").write_text("\n".join(b))
    stats["brand"] = (len(app_rows), len(site_rows), len(srv), len(store), len(named))

    # ---------- JEE fixed (C) ----------
    c = [f"# C. Every place the exam is fixed to JEE ({STAMP})", "",
         "Three lists: texts a student reads that name JEE, PCM, Maths, an IIT/NIT, a JEE-side exam (BITSAT, COMEDK, WBJEE, JEE Advanced), NTA or a year; "
         "the server's own texts of the same kind; and code values fixed to JEE (`\"JEE\"`, `\"jee_main\"`, `\"PCM\"`...). BITSAT, COMEDK, WBJEE and "
         "JEE Advanced stay on the JEE side (plan); they are listed so Phase 19 sees every one.", ""]
    rows_c = [(rel(f), l, ctx, t) for f in files for l, ctx, t in shown[f] if JEE.search(t)]
    vals = [(rel(f), l, t) for f in files for l, k, ctx, t in texts[f]["texts"] if JEE_VALUE.fullmatch(t.strip())]
    srv_c = [(s, l, t) for s, (rs, _) in stexts.items() for l, t in rs if JEE.search(t) and " " in t.strip() and not s.startswith(("partner", "test"))]
    by = Counter(r for r, *_ in rows_c)
    c += [f"## On screens: {len(rows_c)} texts in {len(by)} files", ""]
    for r in sorted(by):
        c += [f"### `{r}` ({by[r]})", ""] + [f"- L{l}{' · ' + x if x else ''}: {code(t)}" for rr, l, x, t in rows_c if rr == r] + [""]
    c += [f"## On this server: {len(srv_c)} texts", ""] + [f"- `backend/{s}.py` L{l}: {code(t[:240])}" for s, l, t in srv_c] + [""]
    c += [f"## Code values fixed to JEE: {len(vals)}", ""] + [f"- `{r}` L{l}: {code(t)}" for r, l, t in vals] + [""]
    (HERE / "C_jee_fixed.md").write_text("\n".join(c))
    stats["jee"] = (len(rows_c), len(by), len(srv_c), len(vals))

    # ---------- class (D) ----------
    d = [f"# D. Every place a class is already used ({STAMP})", "",
         "Lines of code that use a class (11, 12, dropper), a class list, a target or exam year. App and server. Read from the code with one pattern "
         "(`classLevel`, `class_level`, `Class 11/12`, `11th/12th`, `dropper`, `targetYear`, `exam_year`, ...).", ""]
    n_d = 0
    for f in files:
        hits = [(i + 1, ln.strip()) for i, ln in enumerate(srcs[f].splitlines()) if CLASS.search(ln)]
        if hits:
            n_d += len(hits)
            d += [f"### `{rel(f)}` ({len(hits)})", ""] + [f"- L{i}: {code(t[:180])}" for i, t in hits] + [""]
    for f in sorted(BE.glob("*.py")):
        hits = [(i + 1, ln.strip()) for i, ln in enumerate(f.read_text().splitlines()) if CLASS.search(ln)]
        if hits:
            n_d += len(hits)
            d += [f"### `backend/{f.name}` ({len(hits)})", ""] + [f"- L{i}: {code(t[:180])}" for i, t in hits] + [""]
    (HERE / "D_class.md").write_text("\n".join(d))
    stats["class_lines"] = n_d

    # ---------- colours (F) ----------
    theme = (FE / "src" / "theme.ts").read_text().splitlines()
    block, entries = None, []
    for i, ln in enumerate(theme, 1):
        m = re.match(r"(?:export )?const (\w+)\b[^=]*=\s*[\[{(]", ln)
        if m:
            block = m.group(1)
        for k, v in re.findall(r"(\w+):\s*\"(#[0-9A-Fa-f]{3,8}|rgba?\([^\"]+\))\"", ln):
            entries.append((block, k, v, i))
        m2 = re.match(r"(?:export )?const (\w+)\s*=\s*\[(.*)\]", ln)
        if m2:
            for j, v in enumerate(re.findall(r"\"(#[0-9A-Fa-f]{3,8})\"", m2.group(2))):
                entries.append((m2.group(1), f"[{j}]", v, i))
    alias = {"light": "colors", "dark": "rapid base (dark)"}
    usage = Counter()
    where = defaultdict(set)
    use_rx = re.compile(r"\b(colors|fx|arena|rapidColors|rankColors|storyFx|allIndia|cheer|gemColors|tabEdges|toolEdges|formEdges|chipEdges|learningTones|pastel)\.(\w+)")
    for f in files:
        for obj, key in use_rx.findall(srcs[f]):
            usage[(obj, key)] += 1
            where[(obj, key)].add(rel(f))
    fx_lines = [f"# F. Every colour in the app and where it is used ({STAMP})", "",
                f"The theme (`frontend/src/theme.ts`): {len(entries)} colour values in its named sets. `colors` is the app's own set (the `light` block); "
                "`rapidColors` builds on the dark block for Rapid Fire. Uses are counted where code writes `set.key` (for example `colors.brandPrimary`).", "",
                "| Set | Key | Value | Theme line | Uses | Files (first 4) |", "| --- | --- | --- | ---: | ---: | --- |"]
    for blk, k, v, i in entries:
        obj = alias.get(blk, blk)
        n = usage[(obj, k)]
        fl = sorted(where[(obj, k)])
        fx_lines.append(f"| `{obj}` | `{k}` | `{v}` | {i} | {n} | {', '.join('`' + x + '`' for x in fl[:4])}{' …' if len(fl) > 4 else ''} |")
    lit = []
    for f in files:
        if rel(f) == "src/theme.ts":
            continue
        vals_f = re.findall(r"#[0-9A-Fa-f]{6}(?:[0-9A-Fa-f]{2})?\b|#[0-9A-Fa-f]{3}\b(?![0-9A-Fa-f])|rgba?\([^)]*\)", srcs[f])
        if vals_f:
            lit.append((rel(f), len(vals_f), Counter(vals_f)))
    fx_lines += ["", f"## Colours written outside the theme: {sum(n for _, n, _ in lit)} in {len(lit)} files", "",
                 "Each of these is a value written in a screen or part itself (art, gradients, glows, brand colours of other companies). "
                 "Phase 9 gives each a role (brand, meaning, reward, subject).", "", "| File | Count | Values (most used first) |", "| --- | ---: | --- |"]
    fx_lines += [f"| `{r}` | {n} | {', '.join(f'`{v}`×{c}' if c > 1 else f'`{v}`' for v, c in cnt.most_common(14))}{' …' if len(cnt) > 14 else ''} |"
                 for r, n, cnt in sorted(lit, key=lambda x: -x[1])]
    (HERE / "F_colours.md").write_text("\n".join(fx_lines) + "\n")
    stats["colours"] = (len(entries), sum(n for _, n, _ in lit), len(lit))

    # ---------- shares (P) ----------
    share_rx = re.compile(r"Share\.share\(|Sharing\.shareAsync\(|shareCard\(|shareText\(|shareAppAnywhere\(|shareImage\(|sharePdf\(|shareFile\(|whatsapp", re.I)
    p = [f"# P. Every share text and share card ({STAMP})", "",
         "Every place the app opens the share sheet or WhatsApp, with the words a student sends (the texts within 25 lines of the call, read by the "
         "compiler). Server-made share pictures and link previews are listed after.", ""]
    n_p = 0
    for f in files:
        lines_f = srcs[f].splitlines()
        hits = [i + 1 for i, ln in enumerate(lines_f) if share_rx.search(ln) and not ln.strip().startswith(("import", "//", "*"))]
        if not hits:
            continue
        n_p += len(hits)
        near = sorted({(l, ctx, t) for l, ctx, t in shown[f] if any(abs(l - h) <= 25 for h in hits)})
        p += [f"## `{rel(f)}`", "", "Calls: " + ", ".join(f"L{h} {code(lines_f[h - 1].strip()[:110])}" for h in hits), ""]
        p += [f"- L{l}{' · ' + x if x else ''}: {code(t)}" for l, x, t in near] + [""]
    og = [(s, l, t) for s, (rs, src) in stexts.items() for l, t in rs if ("og:" in src or "share" in s) and len(t) > 12 and " " in t and not s.startswith("test")
          and re.search(r"[A-Za-z]{3}", t) and not re.search(r"SELECT|def |\{\s*$", t)]
    p += [f"## This server's share pictures and link previews: {len(og)} texts", ""] + [f"- `backend/{s}.py` L{l}: {code(t[:240])}" for s, l, t in og] + [""]
    (HERE / "P_shares.md").write_text("\n".join(p))
    stats["shares"] = n_p

    # ---------- owner pages and switches (Q) ----------
    q = [f"# Q. Every owner page and switch ({STAMP})", "", f"## Owner pages: {len(owner_pages)}", "", "| Page | Module | Its note |", "| --- | --- | --- |"]
    q += [f"| `{p_}` | `{m}` | {d_} |" for p_, m, d_ in owner_pages]
    acts = sorted((p_, " ".join(x for x in ms if x != "HEAD"), mod, d_ or n_) for ms, p_, mod, n_, d_, h in rows
                  if p_.startswith("/api/owner") and set(ms) & {"POST", "PUT", "PATCH", "DELETE"})
    q += ["", f"## Owner actions (buttons and switches on those pages): {len(acts)}", "", "| Method | Path | Module | Its note |", "| --- | --- | --- | --- |"]
    q += [f"| {m} | `{p_}` | `{mod}` | {d_.replace('|', '/')} |" for p_, m, mod, d_ in acts]
    sw_src = (BE / "app_switches.py").read_text().splitlines()
    sws = []
    for i, ln in enumerate(sw_src):
        m = re.match(r"([A-Z][A-Z0-9_]+)\s*=\s*(.+)$", ln)
        if m:
            j, note = i - 1, []
            while j >= 0 and sw_src[j].startswith("#"):
                note.insert(0, sw_src[j].lstrip("# ").strip())
                j -= 1
            sws.append((i + 1, m.group(1), m.group(2).strip(), " ".join(note)))
    q += ["", f"## App switches (`backend/app_switches.py`, sent by `GET /api/app/switches`; changed by publishing): {len(sws)}", "",
          "| Line | Switch | Value today | Its note |", "| ---: | --- | --- | --- |"]
    q += [f"| {i} | `{k}` | `{v[:60]}` | {n[:400].replace('|', '/')} |" for i, k, v, n in sws] + [""]
    (HERE / "Q_owner_pages.md").write_text("\n".join(q))
    stats["owner"] = (len(owner_pages), len(acts), len(sws))

    # ---------- website doors (U) ----------
    doors = defaultdict(set)
    for f, (site, _, _) in per_file_calls.items():
        for s in site:
            doors[s.split("?")[0]].add(rel(f))
    back = defaultdict(set)
    for f in sorted(BE.glob("*.py")):
        s = f.read_text()
        for m in re.finditer(r"\{(?:API|CANONICAL_API|api|base)\}(/[A-Za-z0-9_\-/{}.]*)", s):
            back[re.sub(r"\{[^}]*\}", "{…}", m.group(1))].add(f.name)
    u = [f"# U. Every door used on jeelive.ai ({STAMP})", "",
         f"## From the app: {len(doors)} paths", "",
         "The app asks `/api/jl<path>` on this server, which passes it to the website with the student's own session (`backend/jl_proxy.py`). "
         "Paths written in full in the code; a path built from a variable is not listed (its file is in pocket E).", "",
         "| Website path | Files |", "| --- | --- |"]
    u += [f"| `{k}` | {', '.join('`' + x + '`' for x in sorted(v))} |" for k, v in sorted(doors.items())]
    u += ["", f"## From this server: {len(back)} paths", "", "Calls this server makes to the website itself (relay key, `backend/jl_transport.py`).", "",
          "| Website path | Modules |", "| --- | --- |"] + [f"| `{k}` | {', '.join('`' + x + '`' for x in sorted(v))} |" for k, v in sorted(back.items())] + [""]
    (HERE / "U_website_doors.md").write_text("\n".join(u))
    stats["doors"] = (len(doors), len(back))
    (HERE / "tools" / "map_code_stats.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats))


if __name__ == "__main__":
    main()
