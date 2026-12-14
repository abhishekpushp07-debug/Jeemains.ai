"""TEST-ONLY (NeetLive Phase 16, REQ-169 / JRN-148): app-theme.css must be imported after every older sheet that declares the same
:root tokens (App.css, exam-light.css, vibrant-ui.css ...), because the Phase 15 "kept: never shown" JeeLive layer values rely on it.
Also: no sheet loaded later (App.js after app-theme, or imported by a component) may declare one of those tokens on a bare :root block."""
import re
from pathlib import Path

SRC = Path('/app/frontend/src')
ROOTSEL = re.compile(r'^(:root(\.dark|\.light|\.exam-light|\.dark:not\(\.exam-light\))?)(\s*,\s*:root(\.dark|\.light|\.exam-light|\.dark:not\(\.exam-light\))?)*$')


def root_tokens(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S); out = set()
    for sel, body in re.findall(r'([^{}]+)\{([^{}]*)\}', css):
        if ROOTSEL.match(sel.strip()):
            out |= set(re.findall(r'(--[\w-]+)\s*:', body))
    return out


def app_imports(text):
    return [m for m in re.findall(r'''^import\s+['"]\./([\w.-]+\.css)['"]''', text, re.M)]


def order_problems(imports, tokens_of):
    if 'app-theme.css' not in imports:
        return ['app-theme.css is not imported']
    i = imports.index('app-theme.css'); mine = tokens_of('app-theme.css'); bad = []
    for n in imports[i + 1:]:
        clash = tokens_of(n) & mine
        if clash:
            bad.append(f'{n} is imported after app-theme.css and sets {sorted(clash)[:5]} on :root')
    for n in ('App.css', 'exam-light.css', 'vibrant-ui.css'):
        if n in imports and imports.index(n) > i:
            bad.append(f'{n} must be imported before app-theme.css')
    return bad


def tokens_of(name):
    return root_tokens((SRC / name).read_text())


def test_app_theme_is_imported_after_the_older_sheets():
    imports = app_imports((SRC / 'App.js').read_text())
    assert order_problems(imports, tokens_of) == []


def test_the_guard_catches_a_wrong_order():  # red check: move app-theme.css before vibrant-ui.css and the guard must fail
    imports = app_imports((SRC / 'App.js').read_text()); imports.remove('app-theme.css')
    imports.insert(imports.index('vibrant-ui.css'), 'app-theme.css')
    assert any('vibrant-ui.css' in p for p in order_problems(imports, tokens_of))


def test_no_lazily_imported_sheet_resets_the_theme_tokens():
    mine = tokens_of('app-theme.css'); app = set(app_imports((SRC / 'App.js').read_text())); bad = []
    for js in list(SRC.rglob('*.js')):
        for name in re.findall(r'''import\s+['"](?:\./|\.\./)+([\w./-]+\.css)['"]''', js.read_text(errors='ignore')):
            base = Path(name).name
            if base in app or not (SRC / base).exists():
                continue
            clash = root_tokens((SRC / base).read_text()) & mine
            if clash:
                bad.append((str(js.relative_to(SRC)), base, sorted(clash)[:5]))
    assert bad == []
