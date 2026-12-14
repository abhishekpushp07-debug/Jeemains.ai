"""Pocket p check: every subtopic's NCERT section number must exist in its chapter PDF, and the heading's first
meaningful word must appear within a few lines of that number. Prints the misses; exit 1 if any.

Run:  python -m content_build.verify_subtopics
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

from content_build.ncert_sections import text_of

DATA = Path(__file__).resolve().parent.parent / "data" / "syllabus"
NCERT = Path("/tmp/ncert")
STOP = {"the", "of", "and", "a", "an", "in", "on", "to", "for", "by", "its", "their", "some", "what", "is", "do", "we", "why", "how", "are"}


def norm(s):
    s = unicodedata.normalize("NFKD", s).lower()
    return re.sub(r"[^a-z0-9]+", "", s)


def main():
    misses, checked = [], 0
    cache = {}
    for exam in ("jee", "neet"):
        doc = json.loads((DATA / f"{exam}.json").read_text())
        for subj in doc["subjects"]:
            for grp in subj.get("groups") or [subj]:
                for cl in grp["classes"]:
                    for ch in cl["chapters"]:
                        if not ch["ncert"]:
                            continue
                        code = ch["ncert"]["pdf"]
                        if code not in cache:
                            raw = text_of(str(NCERT / f"{code}.pdf"))
                            cache[code] = (raw.splitlines(), norm(raw))
                        lines, flat = cache[code]
                        for t in ch["subtopics"]:
                            checked += 1
                            num = t["section"]
                            word = next((w for w in re.findall(r"[A-Za-zÀ-ÿ]+", t["name"]) if w.lower() not in STOP and len(w) > 2), t["name"])
                            hit = False
                            for i, ln in enumerate(lines):
                                if re.match(rf"^\s*{re.escape(num)}(\s|$)", ln):
                                    window = norm(" ".join(lines[i:i + 6]))
                                    if norm(word) in window:
                                        hit = True
                                        break
                            if not hit and norm(t["name"]) not in flat:
                                misses.append(f"{ch['id']} {num} {t['name']}")
    for m in sorted(set(misses)):
        print("MISS", m)
    print(f"checked {checked} subtopics, {len(set(misses))} not confirmed")
    sys.exit(1 if misses else 0)


if __name__ == "__main__":
    main()
