"""TEST-ONLY tool (NeetLive Phase 31, pocket V): the owner's Hinglish labels are unchanged. Every Hinglish string (string literal or JSX
text with a Hinglish word, no word-map word in it) in the pre-Phase-31 copy (/root/p2/p31_base: frontend/src + backend/tejas, taken before
any Phase 31 edit) must still be in the tree as often as before. Prints the diff; pass = 0. Run: python3 scripts/neetlive/hinglish_diff_p31.py"""
import re, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from word_ledger_p31 import BAN, AI  # noqa: E402

BASE, NOW = Path('/root/p2/p31_base'), Path('/app')
HING = re.compile(r"\b(hai|hain|karo|kijiye|dekho|dekh|nahi|aur|mein|ke|ki|ka|jald|apna|apne|sawaal|kitne|likho|chuniye|dabao|bana|bani|"
                  r"abhi|sirf|yahan|wapas|pehle|baad|liye|aapka|aapke|tum|kaise|kyun|theek|lagao|bachao|chalo|shuru)\b", re.I)
PIECE = re.compile(r"`(?:[^`\\]|\\.)*`|'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|>([^<>{}\n]{6,})<")


def labels(root, sub):
    c = Counter()
    for ext in ('*.js', '*.py', '*.json'):
        for f in (root / sub).rglob(ext):
            for m in PIECE.finditer(f.read_text(errors='ignore')):
                t = (m.group(1) or m.group(0)[1:-1]).strip()
                if len(t) >= 6 and any(h.group(0) != h.group(0).upper() for h in HING.finditer(t)) and not BAN.search(t) and not AI.search(t) and '${' not in t:
                    c[t] += 1
    return c


# Labels the owner / root removed on purpose (each with its decision); they are reported, never counted as a diff.
AUTHORIZED = {
    "Yahan sirf naam aur students ko dikhana (Live) badalta hai.": 'Phase 55 root decision: the date editor replaces Phase 30\'s refusal of date edits',
}
AUTHORIZED_PREFIX = {"{cfg['title']} ki dates site settings se aati hain": 'Phase 55 root decision: the date editor replaces Phase 30\'s refusal of date edits'}


def main():
    lost = []
    for sub_b, sub_n in (('src', 'frontend/src'), ('tejas', 'backend/tejas')):
        b, n = labels(BASE, sub_b), labels(NOW, sub_n)
        lost += [(sub_n, t, b[t], n.get(t, 0)) for t in b if n.get(t, 0) < b[t]]
        print(sub_n, 'labels before', len(b), 'kept', sum(1 for t in b if n.get(t, 0) >= b[t]))
    ok = [x for x in lost if x[1] in AUTHORIZED or any(x[1].startswith(k) for k in AUTHORIZED_PREFIX)]
    for sub, t, was, now in ok:
        print('AUTHORIZED', sub, was, '->', now, '|', t[:80], '|', AUTHORIZED.get(t) or next(v for k, v in AUTHORIZED_PREFIX.items() if t.startswith(k)))
    lost = [x for x in lost if x not in ok]
    for sub, t, was, now in lost:
        print('CHANGED', sub, was, '->', now, '|', t[:120])
    print('HINGLISH DIFF', len(lost))
    return len(lost)


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
