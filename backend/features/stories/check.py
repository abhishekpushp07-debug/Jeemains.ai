"""Phase 34a: the story.v1 checker. One file per Home ring:
{format:"story.v1", exam:"JEE|NEET", subject, class:11|12, slides:[{id, kind:"formula|fact|concept", title, latex?, text,
note?, chapter, source?}]}. Every problem is listed in plain words; nothing is guessed or fixed silently."""
import re

from content_build.copy_content import load_backbone

SUBJECTS = {"JEE": ("Physics", "Chemistry", "Maths"), "NEET": ("Physics", "Chemistry", "Botany", "Zoology")}
BACKBONE_SUBJECT = {"Physics": "Physics", "Chemistry": "Chemistry", "Maths": "Mathematics", "Botany": "Biology", "Zoology": "Biology"}
KINDS = ("formula", "fact", "concept")
TITLE_MAX, TEXT_MAX, NOTE_MAX, SLIDES_MAX = 60, 220, 220, 400
PLACEHOLDER = re.compile(r"lorem|ipsum|\bTODO\b|\bTBD\b|\bxxx\b|as an ai\b|chatgpt|language model|placeholder|insert (here|text)|\[(fact|formula|text|title)\]|\?\?\?", re.I)
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{1,63}$")


class CheckError(Exception):
    def __init__(self, problems):
        super().__init__("; ".join(problems[:5]) + (f" … (+{len(problems) - 5})" if len(problems) > 5 else ""))
        self.problems = problems


def ring_id(exam: str, subject: str, cls: int) -> str:
    return f"{exam.lower()}-{subject.lower()}-{cls}"


def chapters(exam: str, subject: str, cls: int) -> dict:
    """Our syllabus chapters for this ring: name (any case) → chapter id."""
    names = load_backbone().get((exam, BACKBONE_SUBJECT.get(subject, subject)), {})
    return {k.split("|")[0].lower(): v for k, v in names.items() if f"-{cls}-" in v}


def check(d: dict, render=None) -> dict:
    """The checked ring. A problem with the file itself (format, exam, subject, class, no slides) refuses it (CheckError
    listing every problem). A problem with one slide flags only that slide, with a plain reason, and the good slides go
    on: result["flagged"] = [{"slide": n, "id", "problems": [...]}]. `render(latex list) → [None | error]` checks that
    every formula renders (the importer passes the real renderer). No good slide at all → refused."""
    bad = []
    if d.get("format") != "story.v1":
        bad.append('format must be "story.v1"')
    exam, subject, cls = d.get("exam"), d.get("subject"), d.get("class")
    if exam not in SUBJECTS:
        bad.append(f"exam must be JEE or NEET, not {exam!r}")
    elif subject not in SUBJECTS[exam]:
        bad.append(f"subject for {exam} must be one of {', '.join(SUBJECTS[exam])}, not {subject!r}")
    if cls not in (11, 12):
        bad.append(f"class must be 11 or 12, not {cls!r}")
    slides = d.get("slides")
    if not isinstance(slides, list) or not slides:
        bad.append("slides must be a non-empty list")
    elif len(slides) > SLIDES_MAX:
        bad.append(f"at most {SLIDES_MAX} slides per ring")
    if bad:
        raise CheckError(bad)
    chs = chapters(exam, subject, cls)
    seen_id, seen_text, out, flagged = set(), set(), [], []
    for n, s in enumerate(slides, 1):
        p = _slide_problems(s, chs, cls, subject, seen_id, seen_text)
        if p:
            flagged.append({"slide": n, "id": s.get("id") if isinstance(s, dict) else None, "problems": p})
            continue
        ch = s["chapter"]
        out.append({"n": n, **{k: s[k] for k in ("id", "kind", "title", "text")}, "chapter": ch, "chapter_id": chs[ch.lower()],
                    **{k: s[k] for k in ("latex", "note", "source", "card_id", "card_chapter", "asked_in", "beyond_ncert") if s.get(k)}})
    if render:
        latex = [s["latex"] for s in out if s.get("latex")]
        errs = dict(zip(latex, render(latex)))
        for s in [s for s in out if s.get("latex") and errs.get(s["latex"])]:
            out.remove(s)
            flagged.append({"slide": s["n"], "id": s["id"], "problems": [f"formula {s['latex']!r} does not render: {errs[s['latex']]}"]})
    if not out:
        raise CheckError(["no good slide in this file"] + [f"slide {f['slide']} ({f['id']}): {x}" for f in flagged for x in f["problems"]])
    for s in out:
        s.pop("n")
    return {"format": "story.v1", "id": ring_id(exam, subject, cls), "exam": exam, "subject": subject, "class": cls, "slides": out,
            "flagged": sorted(flagged, key=lambda f: f["slide"])}


def _slide_problems(s, chs: dict, cls: int, subject: str, seen_id: set, seen_text: set) -> list:
    if not isinstance(s, dict):
        return ["not an object"]
    bad = []
    extra = set(s) - {"id", "kind", "title", "latex", "text", "note", "chapter", "source", "card_id", "card_chapter", "asked_in", "beyond_ncert"}  # Phase 66: the Wit Card behind a slide
    if extra:
        bad.append(f"unknown fields {sorted(extra)}")
    if not SLUG.match(str(s.get("id", ""))):
        bad.append("id must be lowercase letters, digits and hyphens (2–64)")
    elif s["id"] in seen_id:
        bad.append("duplicate id")
    seen_id.add(s.get("id"))
    if s.get("kind") not in KINDS:
        bad.append("kind must be formula, fact or concept")
    for f, mx, need in (("title", TITLE_MAX, True), ("text", TEXT_MAX, True), ("note", NOTE_MAX, False)):
        v = s.get(f)
        if v is None and not need:
            continue
        if not isinstance(v, str) or not v.strip():
            bad.append(f"{f} is missing")
        elif len(v) > mx:
            bad.append(f"{f} is {len(v)} characters (max {mx})")
        elif PLACEHOLDER.search(v):
            bad.append(f"{f} looks like placeholder or AI text")
    key = re.sub(r"\W+", " ", str(s.get("text", "")).lower()).strip()
    if key and key in seen_text:
        bad.append("same text as an earlier slide")
    seen_text.add(key)
    if s.get("kind") == "formula" and not str(s.get("latex") or "").strip():
        bad.append("a formula slide needs latex")
    if s.get("latex") is not None and (not isinstance(s["latex"], str) or len(s["latex"]) > 400):
        bad.append("latex must be text up to 400 characters")
    ch = str(s.get("chapter", ""))
    if ch.lower() not in chs:
        bad.append(f"chapter {ch!r} is not a class {cls} {subject} chapter in our syllabus")
    src = s.get("source")
    if src is not None and not re.match(r"^https://\S+$", str(src)):
        bad.append("source must be an https link")
    return bad
