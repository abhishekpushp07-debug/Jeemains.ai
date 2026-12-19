"""Root (iteration 100): decimal- and bracket-safe sentence handling. The numgate 'Check:' remover used `Check:[^.]*\\.?`, which stops
at the first '.' - inside '1.44' - and left '44 + 0.02 = 1.46 cm.' behind ('0.0003' -> '. 0003'). Every sentence cut goes through here."""
import re


def sentence_end(t: str, i: int) -> int:
    """Index just past the sentence that starts at i: the first '.', '!' or '?' at bracket depth 0 that is not a decimal point
    ('1.44', '.5') nor an abbreviation dot ('e.g.', 'i.e.'); len(t) when the text ends first."""
    depth = 0
    n = len(t)
    k = i
    while k < n:
        ch = t[k]
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth = max(0, depth - 1)
        elif ch in ".!?" and depth == 0:
            nxt = t[k + 1] if k + 1 < n else ""
            prv = t[k - 1] if k else ""
            decimal = ch == "." and nxt.isdigit()
            abbrev = ch == "." and (re.match(r"(?:e\.g|i\.e|etc|vs|approx|cf|viz|Fig|Eq|No)$", t[max(0, k - 6):k], re.I) or (prv.isalpha() and nxt.isalpha()))
            if not decimal and not abbrev:
                return k + 1
        k += 1
    return n


def strip_from(t: str, marker: str) -> str:
    """Removes every '<marker> ... <end of that sentence>' (decimal / bracket safe)."""
    out = t
    while True:
        m = re.search(r"\s*" + re.escape(marker), out)
        if not m:
            return re.sub(r"\s{2,}", " ", out).strip()
        out = out[:m.start()] + " " + out[sentence_end(out, m.end()):]


def sentences(t: str) -> list:
    """Splits into sentences without breaking a decimal or a bracketed aside."""
    out, i = [], 0
    while i < len(t):
        j = sentence_end(t, i)
        s = t[i:j].strip()
        if s:
            out.append(s)
        i = j
    return out
