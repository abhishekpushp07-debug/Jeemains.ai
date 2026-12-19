"""Root (iteration 99, decision c): lab-manual source mode. JEE Main units with no textbook chapter (Experimental Skills, Principles
Related to Practical Chemistry) are grounded in the official NCERT Laboratory Manuals - only the experiments the JEE Main syllabus
lists. Each syllabus subtopic gets the manual experiment (or activity) whose AIM matches it; its text becomes that section.
Cards are labelled 'NCERT <subject> Lab Manual (Class XI/XII), Exp <n>'."""
import json
import re
import sys
from pathlib import Path

from .core import db

DIR = Path("/app/backend/.runlogs/labman")
HEAD = re.compile(r"^\s*(E\s?XPERIMENT|A\s?CTIVITY)\*?\s+(\d+(?:\.\d+)?)\*?\s*$", re.M | re.I)  # 'E XPERIMENT 1' (small caps)
STOP = {"the", "of", "a", "an", "and", "in", "to", "by", "its", "for", "using", "with", "from", "vs", "on", "at", "or", "is", "be", "as"}
FILES = {"physics": ["kelm1", "lelm3"], "chemistry": ["kelm2", "lelm1"]}
CLASS = {"kelm": "XI", "lelm": "XII"}


def _w(t: str) -> set:
    return {w for w in re.findall(r"[a-z][a-z-]{2,}", t.lower()) if w not in STOP}


def experiments(subject: str) -> list:
    """Every experiment / activity block of the subject's manuals: {file, cls, kind, n, aim, text}."""
    out = []
    for pre in FILES[subject]:
        for f in sorted(DIR.glob(pre + "*.txt")):
            t = f.read_text(errors="ignore")
            hs = [m for m in HEAD.finditer(t)]
            seen = {}
            for i, m in enumerate(hs):
                key = (m.group(1).upper().replace(" ", ""), m.group(2))
                end = hs[i + 1].start() if i + 1 < len(hs) else len(t)
                if i == 0:  # a file opens with its first experiment's aim / apparatus before the first page-header heading
                    seen.setdefault(key, []).append(t[:m.start()])
                seen.setdefault(key, []).append(t[m.end():end])  # page headers repeat the heading: the blocks join
            for (kind, n), parts in seen.items():
                body = "\n".join(parts)
                m2 = re.search(r"^\s*AIM\b(.*)$", body, re.M | re.I)
                lines = []
                if m2:
                    for ln in ([m2.group(1)] + body[m2.end():].splitlines()):
                        ln = ln.strip()
                        if not ln or re.search(r"UNIT NAME|LABORATORY MANUAL|^\d+$|^EXPERIMENT|^ACTIVITY", ln, re.I):
                            if lines and not ln:
                                break
                            continue
                        if re.match(r"(APPARATUS|PRINCIPLE|THEORY|MATERIAL)", ln, re.I):
                            break
                        lines.append(ln)
                aim = re.match(r"(.+)", " ".join(lines)[:300]) if lines else None
                out.append({"file": f.stem, "cls": CLASS[pre[:4]], "kind": kind.title(), "n": n,
                            "aim": re.sub(r"\s+", " ", aim.group(1)).strip() if aim else re.sub(r"\s+", " ", body[:200]).strip(),
                            "text": re.sub(r"[ \t]+", " ", body)})
    return out


def match(subject: str, subtopics: list) -> dict:
    """subtopic id -> the experiment whose AIM best matches its name (word overlap, AIM weighted over the body)."""
    exps = experiments(subject)
    res = {}
    for s in subtopics:
        w = _w(s["name"])
        best = max(exps, key=lambda e: (len(w & _w(e["aim"])) * 3 + len(w & _w(e["text"][:2500])), e["kind"] == "Experiment"), default=None)
        if best:
            res[s["id"]] = {k: best[k] for k in ("file", "cls", "kind", "n", "aim")} | {"score": len(w & _w(best["aim"]))}
    return res


def label(e: dict, subject: str) -> str:
    """'NCERT Physics Lab Manual (Class XI), Exp 1' / '... (Class XII), Exp 9, 10, 11' / '... Exp 12 + Activity 11'."""
    xs = e.get("exps") or [e]

    def part(ys):
        out = []
        for kind in ("Experiment", "Activity"):
            ns = [x["n"] for x in ys if x["kind"] == kind]
            if ns:
                out.append(f"{'Exp' if kind == 'Experiment' else 'Activity'} {', '.join(ns)}")
        return " + ".join(out)
    classes = list(dict.fromkeys(x["cls"] for x in xs))
    if len(classes) == 1:
        return f"NCERT {subject.title()} Lab Manual (Class {classes[0]}), {part(xs)}"
    return f"NCERT {subject.title()} Lab Manual, " + " + ".join(f"Class {c} {part([x for x in xs if x['cls'] == c])}" for c in classes)


def lab_sections(chapter: str, lab: dict) -> dict:
    """The lane's NCERT sections for a lab chapter: '1.<k>' -> '<subtopic name>\n<experiment text(s)>' (k = subtopic order)."""
    exps = {(e["file"], e["kind"], e["n"]): e for e in experiments(lab["subject"])}
    out = {}
    for k, (sid, e) in enumerate(sorted(lab["map"].items()), 1):
        texts = [exps[(x["file"], x["kind"], x["n"])]["text"] for x in e["exps"] if (x["file"], x["kind"], x["n"]) in exps]
        if texts:
            out[f"1.{k}"] = f"{e['name']}\n" + "\n\n".join(t[:12000 // len(texts)] for t in texts)
    return out


def relabel(chapter: str) -> int:
    """$0, after import: every card of the chapter carries its experiment's Lab Manual label and source line."""
    from ..importer import chapter_index
    lab = (chapter_index()[chapter].get("ncert") or {}).get("lab")
    W, n = db()["witcards"], 0
    for c in W.find({"chapter_id": chapter}, {"id": 1, "subtopic_id": 1}):
        e = lab["map"].get(c["subtopic_id"].rsplit("-", 1)[1])
        if e:
            lb = label(e, lab["subject"])
            W.update_one({"id": c["id"]}, {"$set": {"ncert": lb, "source_line": lb, "source_kind": "ncert-lab-manual"}})
            n += 1
    return n


if __name__ == "__main__":
    if sys.argv[1] == "match":  # python -m ...labman match <chapter> <subject>
        from ..importer import chapter_index
        ch, subj = sys.argv[2], sys.argv[3]
        m = match(subj, chapter_index()[ch]["subtopics"])
        for sid, e in m.items():
            print(sid.rsplit("-", 1)[1], e["file"], e["kind"], e["n"], e["score"], "|", e["aim"][:90])
    elif sys.argv[1] == "relabel":
        print("relabelled", relabel(sys.argv[2]))
