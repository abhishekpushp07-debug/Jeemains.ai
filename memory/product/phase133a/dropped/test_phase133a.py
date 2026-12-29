# Phase 133a: web route split (granular chunking) + web-only root shims. Static checks, no browser.
import json
import re
import subprocess
from pathlib import Path

FE = Path("/app/frontend")


def test_router_picks_layout_tsx_on_android_and_ios_and_the_web_copy_only_on_web():
    out = subprocess.run(["node", "scripts/p133a-routecheck.cjs"], cwd=FE, capture_output=True, text=True, timeout=60).stdout
    got = dict(line.split(" ", 1) for line in out.strip().splitlines())
    assert got["android"].startswith("./_layout.tsx ") and got["ios"].startswith("./_layout.tsx "), out
    assert got["web"].startswith("./_layout.web.tsx "), out


def _same_but(native: str, web: str, native_lines: list, web_marker: str):
    a, b = (FE / native).read_text(), (FE / web).read_text()
    for ln in native_lines:
        assert ln in a, ln
        a = a.replace(ln, "")
    b = "\n".join(l for l in b.split("\n") if web_marker not in l and not l.startswith("// P133a") and not l.startswith("// keyboard events"))
    norm = lambda s: re.sub(r"\n+", "\n", s).strip()
    return norm(a), norm(b)


def test_layout_web_is_the_native_layout_apart_from_the_root_imports():
    a, b = _same_but("app/_layout.tsx", "app/_layout.web.tsx",
                     ['import { GestureHandlerRootView } from "react-native-gesture-handler";\n',
                      'import { KeyboardProvider } from "react-native-keyboard-controller";\n'], '"@/src/boot/roots.web"')
    assert a == b


def test_account_ui_web_is_the_native_file_apart_from_the_scroll_import():
    a, b = (FE / "src/account/ui.tsx").read_text(), (FE / "src/account/ui.web.tsx").read_text()
    a = a.replace('import { KeyboardAwareScrollView } from "react-native-keyboard-controller";\n', "")
    for ln in ["// P133a: web copy of src/account/ui.tsx (tests/test_phase133a.py keeps them identical apart from this import). The web has no\n",
               "// keyboard events, so the keyboard-aware scroll is a plain ScrollView there; keyboard-controller stays off Home's path.\n",
               'import { ScrollView, type ScrollViewProps } from "react-native";\n',
               "const KeyboardAwareScrollView = ScrollView as unknown as React.ComponentType<ScrollViewProps & { bottomOffset?: number }>;\n"]:
        assert ln in b, ln
        b = b.replace(ln, "")
    assert re.sub(r"\n+", "\n", a).strip() == re.sub(r"\n+", "\n", b).strip()


def test_app_json_only_adds_web_granular_chunking():
    exp = json.loads((FE / "app.json").read_text())["expo"]
    assert exp["experiments"] == {"typedRoutes": True, "chunking": {"mode": "granular"}}
    assert dict(exp["plugins"][0][1]) == {"asyncRoutes": {"default": False, "web": "production"}}


def test_web_roots_use_the_libraries_own_contexts():
    s = (FE / "src/boot/roots.web.tsx").read_text()
    assert 'from "react-native-gesture-handler/src/GestureHandlerRootViewContext"' in s
    assert 'from "react-native-keyboard-controller/src/context"' in s
    assert (FE / "node_modules/react-native-gesture-handler/src/GestureHandlerRootViewContext.ts").exists()
    assert (FE / "node_modules/react-native-keyboard-controller/src/context.ts").exists()
