"""Root (iteration 90) content gates, all code ($0):
- tag fit: a card's NCERT section tag must be the section whose text holds the card's idea. Each card's terms (title + gist) are
  scored against every parsed NCERT section (idf-weighted); a tag scoring under 50 % of the best section is a misfit and the card is
  re-tagged to the best section (w-v3-060 'string tension' tagged 14.7 Beats; o-v3-011 'coupled oscillators' tagged 13.2).
- duplicate fields: two cards in one chapter whose trap / insight / shortcut / example are the same (after normalising) - the later
  card's field is a duplicate (sbc-v3-013 / 015 identical traps)."""
import math
import re
from collections import Counter

STOP = set("""the and for that with this from into over under than then they their there these those which while where when what
about after also because been being both each more most other such only some same very will would could should between through
during without within among against along across using used uses card cards idea ideas value values given equal equals called""".split())
DUP_FIELDS = ("trap", "insight", "shortcut", "example", "gist")


def terms(s: str) -> list[str]:
    return [w[:7] for w in re.findall(r"[a-zα-ω]{4,}", (s or "").lower()) if w not in STOP]  # 7-letter stems: tension / tensions


def section_scores(card: dict, secs: dict[str, str]) -> dict[str, float]:
    docs = {k: set(terms(v)) for k, v in secs.items()}
    n = len(docs) or 1
    df = Counter(t for d in docs.values() for t in d)
    want = Counter(terms(card.get("title", "")) * 2 + terms(card.get("gist", "")))
    return {k: sum(c * math.log((n + 1) / (df[t] + 0.5)) for t, c in want.items() if t in d) for k, d in docs.items()}


def tag_num(card: dict) -> str | None:
    m = re.search(r"\b(\d{1,2}\.\d{1,2})\b", str(card.get("ncert") or ""))
    return m.group(1) if m else None


def tag_misfit(card: dict, secs: dict[str, str]) -> str | None:
    """The better section number when the card's tag is a misfit, else None."""
    cur = tag_num(card)
    sc = section_scores(card, secs)
    if not sc or cur not in sc:
        return None
    best = max(sc, key=sc.get)
    return best if best != cur and sc[best] > 0 and sc[cur] < 0.5 * sc[best] else None


def norm(s) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(s or "").lower().replace("litre", "liter")).strip()


def duplicate_fields(cards: list[dict]) -> list[tuple[str, str, str]]:
    """(later card id or title, field, earlier card id or title) for every repeated field value in one chapter."""
    seen, out = {}, []
    for c in cards:
        for f in DUP_FIELDS:
            v = norm(c.get(f))
            if len(v) < 25:
                continue
            ts = set(terms(v))
            hit = seen.get((f, v)) or next((who for (ff, tv), who in seen.items() if ff == f and isinstance(tv, frozenset) and len(ts) >= 6
                                                and len(ts & tv) / len(ts | tv) >= 0.75), None)
            if hit:  # same words in another card's same field (litre / liter, '4 °C' dropped: still the same trap)
                out.append((c.get("id") or c.get("title"), f, hit))
            else:
                seen[(f, frozenset(ts))] = seen[(f, v)] = c.get("id") or c.get("title")
    return out


def llm_tagcheck(run, cards: list[dict], secs: dict[str, str], est: float = 0.015) -> dict[int, str | None]:
    """The verify step's tag check (root, iteration 90): the chapter's NCERT text by section and every card's idea go to one cheap
    model call; for each card it names the section whose TEXT states the idea, or null when no section does. {index: section|None}."""
    from . import gold as G
    book = "\n\n".join(f"=== {k} ===\n{v}" for k, v in sorted(secs.items(), key=lambda kv: [int(x) for x in re.findall(r"\d+", kv[0])]))
    ideas = "\n".join(f"{i}) [{tag_num(c)}] {c.get('title')}: {c.get('gist')}" for i, c in enumerate(cards))
    r = G._json(run.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                       "NCERT chapter text, by section:\n" + book + "\n\nRevision cards, each '[tagged section] title: gist':\n" + ideas +
                       "\n\nFor each card, give the section number whose text actually states or derives the card's idea (the tag if it "
                       "does), or - when no section of this chapter's text contains the idea. Reply "
                       '{"s": "0:14.4 1:14.2 2:- ..."} - every card index, in order, space separated.', est=est, params={"max_tokens": 16000}))
    got = dict(re.findall(r"(\d+):(\d+\.\d+|-)", str((r or {}).get("s") or "")))
    return {i: (got[str(i)] if got.get(str(i)) in secs else None) for i in range(len(cards)) if str(i) in got}


def canon_names(chapter: str) -> dict[str, str]:
    """Section number -> NCERT heading, from the chapter index (subtopics carry their NCERT section); x.1 is the Introduction."""
    from ..importer import chapter_index
    m = chapter_index().get(chapter) or {}
    out = {str(s["section"]): s["name"] for s in m.get("subtopics") or [] if s.get("section")}
    num = str((m.get("ncert") or {}).get("chapter") or "")
    if num and f"{num}.1" not in out:
        out[f"{num}.1"] = "Introduction"
    return out


def _sim(a: str, b: str) -> float:
    x, y = set(terms(a)), set(terms(b))
    return len(x & y) / max(1, len(x | y)) if x and y else float(norm(a) == norm(b))


def tag_name_fix(card: dict, names: dict[str, str]) -> str | None:
    """Root (iteration 90, the Waves tags ran one section low: '14.6 Beats' for 14.7): a tag whose heading is another section's
    heading gets that section's number. Returns the corrected tag, else None."""
    t = str(card.get("ncert") or "")
    m = re.search(r"\b(\d{1,2}\.\d{1,2})\s+(.+)$", t)
    if not m or not names:
        return None
    num, head = m.group(1), m.group(2)
    best = max(names, key=lambda k: _sim(head, names[k]))
    if best != num and _sim(head, names[best]) >= 0.6 and _sim(head, names[best]) > _sim(head, names.get(num, "")):
        return t[:m.start(1)] + best + " " + names[best]
    return None


def retag(run, cards: list[dict], secs: dict[str, str], tags: dict[str, str]) -> list:
    """Verify-step tag gate: code scores every card against every section; only the suspects (tag under 50 % of the best section)
    go to the model with the chapter text, which names the section that states the idea. A suspect it confirms keeps its tag."""
    sus = [c for c in cards if tag_misfit(c, secs)]
    if not sus:
        return []
    got = llm_tagcheck(run, sus, secs, est=0.02)
    out = []
    for i, c in enumerate(sus):
        s = got.get(i)
        if s and s != tag_num(c) and s in tags:
            out.append([c.get("title"), tag_num(c), s])
            c["ncert"] = tags[s]
    return out
