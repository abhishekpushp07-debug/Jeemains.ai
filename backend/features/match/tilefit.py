"""Phase 90 (REQ-9019, REQ-9019a-c): Match tile-fit gate - the same measure as the app's own layout (src/match/tilefit.ts):
Geist advance widths read from the app's src/keyfact/widths.ts (the key-fact faces' metrics), a greedy wrap at spaces, a word
wider than the line broken with a hyphen, sizes 15 -> 12 px, at most 4 lines inside a portrait 1:1.5 tile of a 5x5 board at 340 and 430 wide (never below 12 px: shorten or reject)."""
import re
from functools import lru_cache

WIDTHS_TS = "/app/frontend/src/keyfact/widths.ts"
G = {"border": 2.5, "hpad": 1.5, "cols": 5, "margin": 4, "board_pad": 4, "gap": 4, "text_pad": 4, "ratio": 1.5, "badge": 12, "sizes": [15, 14, 13, 12], "line": 1.25, "max_lines": 4}  # 5x5, near edge to edge
SCREENS = (340, 430)


@lru_cache(maxsize=1)
def _table():
    s = open(WIDTHS_TS, encoding="utf-8").read()
    chars = re.search(r'export const CHARS = "((?:[^"\\]|\\.)*)";', s).group(1).encode().decode("unicode_escape").encode("latin-1").decode("utf-8")
    w600 = [int(x) for x in re.search(r"export const W600 = \[([^\]]*)\]", s).group(1).split(",")]
    return {c: w600[i] for i, c in enumerate(chars)}


SQUEEZE = 0.72  # root 21 Dec (iteration_117): the Tile may squeeze one word horizontally to 72% before it needs a break
SHY = "\u00ad"  # soft hyphen: invisible, a break point that shows "-" (root 21 Dec; the Tile honours it)


def em(ch: str) -> float:
    if ch == SHY:
        return 0.0
    v = _table().get(ch)
    if v is None:
        return 0.75
    return (-v / 1000) * 1.15 if v < 0 else v / 1000


def width(s: str, size: float) -> float:
    return sum(em(c) for c in s) * size


def geometry(screen: int) -> dict:
    tile = (screen - 2 * G["margin"] - 2 * G["board_pad"] - (G["cols"] - 1) * G["gap"]) / G["cols"]
    return {"tile_w": tile, "tile_h": tile * G["ratio"], "text_w": tile - 2 * G["hpad"] - 2 * G["border"], "text_h": tile * G["ratio"] - 2 * G["text_pad"] - G["badge"]}


def wrap(text: str, size: float, max_w: float, hyphens: bool = True):
    """Greedy wrap at spaces. root 21 Dec: a word breaks ONLY at its soft hyphens (dictionary syllable points from
    soft_hyphenate; the break shows "-") or after a real "-", filling the current line first - like the native text layout.
    Never an arbitrary cut. hyphens=False: whole words only."""
    out, cur = [], ""
    for word in (text or "").split():
        sep = " " if cur else ""
        if width(cur + sep + word, size) <= max_w:
            cur += sep + word
            continue
        if width(word, size) * SQUEEZE <= max_w and (width(word, size) <= max_w or SHY not in word):
            if cur:  # a word that fits its own line (squeezed if need be) never breaks
                out.append(cur)
            cur = word
            continue
        if not (hyphens and re.search(f"[{SHY}/,·−×-]", word)):
            return None
        parts = [p for p in re.split(f"{SHY}|(?<=[-/,·−×])", word) if p]  # "/" in a formula is a break point too (no hyphen shown)
        line = cur + sep
        for k, part in enumerate(parts):
            tail = "" if k == len(parts) - 1 or part.endswith(("-", "/", ",", "·", "−", "×")) else "-"
            if width(line + part + tail, size) <= max_w:
                line += part
                continue
            if line.strip():
                out.append(line.rstrip() + ("-" if line[-1:] not in (" ", "-") else ""))
            if width(part + tail, size) * SQUEEZE > max_w:
                return None
            line = part
        cur = line
    if cur:
        out.append(cur)
    return out


def layout(text: str, screen: int):
    g = geometry(screen)
    for hy in (False, True):  # whole words at any size first; a hyphen break only when nothing else fits
        for size in G["sizes"]:
            ls = wrap(text, size, g["text_w"], hy)
            if ls is not None and len(ls) <= G["max_lines"] and len(ls) * size * G["line"] <= g["text_h"]:
                return {"size": size, "lines": ls}
    return None


@lru_cache(maxsize=2)
def _dic(lang: str = "en_US"):
    import pyphen  # backend-only (root 21 Dec)
    return pyphen.Pyphen(lang=lang)


def _break_points(w: str, max_w: float) -> str:
    """At most ONE soft hyphen - the most balanced en_US (else en_GB) syllable point - and two only if a piece still cannot fit
    a 340 tile at 12px even squeezed to 72%."""
    size = min(G["sizes"])
    ok = lambda piece: width(piece, size) * SQUEEZE <= max_w  # noqa: E731
    pts = sorted(set(_dic().positions(w)) | set(_dic("en_GB").positions(w)))
    if not pts:
        return w
    one = sorted(pts, key=lambda p: max(width(w[:p] + "-", size), width(w[p:], size)))
    if ok(w[:one[0]] + "-") and ok(w[one[0]:]):
        return w[:one[0]] + SHY + w[one[0]:]
    two = sorted(((a, b) for a in pts for b in pts if a < b),
                 key=lambda ab: max(width(w[:ab[0]] + "-", size), width(w[ab[0]:ab[1]] + "-", size), width(w[ab[1]:], size)))
    if two:
        a, b = two[0]
        return w[:a] + SHY + w[a:b] + SHY + w[b:]
    return w[:one[0]] + SHY + w[one[0]:]


def soft_hyphenate(text: str) -> str:
    """root 21 Dec (iteration_117): a soft hyphen ONLY in a word that cannot fit a 340 tile at 12px even squeezed to 72%, at the
    most balanced syllable point (two only if needed). Every other word is left whole. Idempotent (existing U+00AD are re-derived)."""
    max_w = geometry(min(SCREENS))["text_w"]
    out = []
    for word in text.replace(SHY, "").split(" "):
        if width(word, min(G["sizes"])) * SQUEEZE > max_w:
            runs = list(re.finditer(r"[A-Za-z]{5,}", word))
            if runs:
                m = max(runs, key=lambda m: len(m.group(0)))
                word = word[:m.start()] + _break_points(m.group(0), max_w) + word[m.end():]
        out.append(word)
    return " ".join(out)


def long_words(text: str) -> list:
    """Words wider than a 340 tile at 12px with no soft hyphen (lint: long_word)."""
    max_w = geometry(min(SCREENS))["text_w"]
    return [w for w in text.split() if SHY not in w and width(w, min(G["sizes"])) * SQUEEZE > max_w]


def fits(text: str) -> bool:
    return all(layout(text, w) is not None for w in SCREENS)


# ---------------------------------------------------------------------------------------------------------------- phase 94b circle anchors
# root 21 Dec (v4.2): anchors are drawn as perfect circles when the text fits one at >= 12 px at 340 (else a rounded square with a
# ring badge). A Python port of src/match/ui/tileText.ts (shapeOf("circle"), fitTileText, fitsAt12) - the same chords, cap row, bold
# width factor, breaks and condensing - so the content gate and the app agree. A SOFT preference: a misfit is rewritten when it can be,
# never dropped for it (the square still holds it at 12 px).
C_LINE, C_SIZES, C_SAFE, C_M, C_MV, C_BOLD = 1.18, (15, 14, 13, 12), 1, 2.5, 1.5, 1.06
_HARD, _SOFT = re.compile(r"(?<=[-–—−])"), re.compile(r"(?<=[-–—−\u00ad])")


def _cem(ch: str) -> float:
    if ch == "\u20d7":
        return 0.0  # the vector arrow is drawn above its letter
    if ch == SHY:
        ch = "-"
    v = _table().get(ch)
    if v is None:
        return 0.75
    return (-v / 1000) * 1.15 if v < 0 else v / 1000


def _tw(s: str, size: float, ls: float = 0) -> float:
    return sum(_cem(c) for c in s) * size + ls * len(s)


def _jsround(x: float) -> int:
    import math
    return math.floor(x + 0.5)


def circle_shape(s: float) -> dict:
    cap = max(3, s * 0.05) + max(9, _jsround(s * 0.12)) + 0.5
    return {"s": s, "cap": cap, "max": 3}


def _avail(s: float, y0: float, y1: float, size: float) -> float:
    k = 0.12 * size
    y0, y1 = y0 + k, y1 - k
    R = s / 2
    dy = max(abs(y0 - R), abs(y1 - R))
    m = R if dy >= R else R - (R * R - dy * dy) ** 0.5 + C_M
    return max(0.0, s - 2 * m)


def _tops(sh: dict, h: float, vec: float) -> list:
    lo, hi = sh["cap"] + vec, sh["s"] - C_MV - h
    if hi < lo - 0.01:
        return []
    return [min(hi, max(lo, (sh["s"] - h) / 2))]


def _cwrap(text: str, size: float, W: list, ls: float, punct: int, force: bool):
    out, cur, maxw = [], "", max(W)
    at = lambda i: W[min(i, len(W) - 1)]  # noqa: E731
    fit = lambda s, w: _tw(s, size, ls) <= w - C_SAFE  # noqa: E731
    for word in [w for w in re.split(r"\s+", text or "") if w]:
        pieces = [word]
        if not fit(word, maxw):
            if punct:
                pieces = [p for p in (_HARD if punct == 1 else _SOFT).split(word) if p]
            if any(not fit(p, maxw) for p in pieces) and not force:
                return None
        for i, pc in enumerate(pieces):
            join = (cur + " " + pc if cur else pc) if i == 0 else cur + pc
            if cur and fit(join, at(len(out))):
                cur = join
            else:
                if cur:
                    out.append(cur)
                cur = pc
    if cur:
        out.append(cur)
    if not force and any(not fit(l, at(i)) for i, l in enumerate(out)):
        return None
    return out


def _clay(sh: dict, src: str, size: float, ls: float, punct: int, force: bool):
    lh, vec, best = size * C_LINE, (0.3 * size if "\u20d7" in src else 0), None
    for n in range(1, sh["max"] + 1):
        for top in _tops(sh, n * lh, vec):
            widths = [_avail(sh["s"], top + i * lh, top + (i + 1) * lh, size) for i in range(n)]
            lines = _cwrap(src, size, [w / C_BOLD for w in widths], ls, punct, force)
            if not lines or len(lines) != n:
                continue
            sq = min([1.0] + [(widths[i] - C_SAFE) / max(1e-9, _tw(l, size, ls) * C_BOLD) for i, l in enumerate(lines)])
            if not force:
                return {"lines": lines, "sq": 1.0}
            if not best or sq > best["sq"]:
                best = {"lines": lines, "sq": sq}
    return best


def circle_fit(text: str, screen: int = 340) -> dict | None:
    """The circle layout at >= 12 px ({size, squeeze, lines}) or None (the app draws a rounded square)."""
    sh = circle_shape(geometry(screen)["tile_w"])
    plain = text.replace(SHY, "")
    for src, punct in ((plain, 0), (plain, 1)):
        for size in C_SIZES:
            for ls in ((0, -0.25, -0.5) if size == 12 else (0,)):
                if _clay(sh, src, size, ls, punct, False):
                    return {"size": size, "squeeze": 1.0, "lines": _clay(sh, src, size, ls, punct, False)["lines"]}
    c = _clay(sh, plain, 12, -0.5, 1, True)
    if c and c["sq"] >= 0.72:
        return {"size": 12, "squeeze": round(c["sq"], 3), "lines": c["lines"]}
    if plain != text:
        for size in C_SIZES:
            for ls in ((0, -0.25, -0.5) if size == 12 else (0,)):
                r = _clay(sh, text, size, ls, 2, False)
                if r:
                    return {"size": size, "squeeze": 1.0, "lines": r["lines"]}
    out = None  # the app's last resort: the least condensed forced layout, 12 px first (kept when squeeze >= 0.8)
    for size in (12, 11.5, 11, 10.5, 10):
        r = _clay(sh, text, size, -0.5, 2, True)
        if r:
            out = {"size": size, "squeeze": round(r["sq"], 3), "lines": r["lines"]}
        if out and out["squeeze"] >= 0.8:
            break
    return out if out and out["size"] >= 12 and out["squeeze"] >= 0.72 else None


def circle_fits(text: str, screen: int = 340) -> bool:
    return circle_fit(text, screen) is not None
