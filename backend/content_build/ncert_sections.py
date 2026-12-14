"""Pocket p helper: read a rationalised NCERT chapter PDF and return its title and numbered section headings.

Build time only. Uses poppler's `pdftotext`. The chapter's body headings are printed in capitals
("1.2 THE INTERNATIONAL SYSTEM OF UNITS"), which is the most reliable signal; wrapped headings are joined.
"""
import re
import subprocess

HEAD = re.compile(r"^\s*(\d{1,2})\.(\d{1,2})\s+(.+?)\s*$")
SMALL = {"and", "of", "the", "in", "on", "a", "an", "to", "for", "by", "with", "its", "their", "from", "as", "or", "at", "into", "vs"}
KEEP_UP = {"DNA", "RNA", "ATP", "NADP", "NADPH", "AC", "LC", "LCR", "SHM", "EMF", "IUPAC", "VSEPR", "PCR", "ECG", "AIDS", "HIV", "STD", "STI",
           "MTP", "IVF", "ZIFT", "GIFT", "ART", "BT", "GM", "SI", "I", "II", "III", "IV", "V", "C3", "C4", "TCA", "ETS", "MOT", "LCAO",
           "CFT", "VBT", "SN1", "SN2", "ABA", "IAA", "GA", "RBC", "WBC", "CNS", "PNS", "LED", "PN", "AM", "FM", "HCN", "IR", "UV", "LPG",
           "CNG", "BOD", "GDP", "PCR", "RNAI", "ELISA", "SCID", "ADA", "LH", "FSH", "GNRH", "HCG", "HPL", "ADH", "ANF", "RAAS", "CO2", "O2"}


def text_of(pdf: str) -> str:
    return subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True, check=False).stdout


def is_caps(s: str) -> bool:
    letters = [c for c in s if c.isalpha()]
    return len(letters) >= 3 and sum(c.isupper() for c in letters) / len(letters) > 0.85


def tidy(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip(" .:-–")
    s = re.sub(r"\b((?:[A-Z] ){3,}[A-Z])\b", lambda m: m.group(1).replace(" ", ""), s)  # letter-spaced capitals
    words = []
    for i, w in enumerate(s.split(" ")):
        core = re.sub(r"[^A-Za-z0-9]", "", w)
        if core.upper() in KEEP_UP and core.isupper():
            words.append(w)
        elif i and w.lower() in SMALL:
            words.append(w.lower())
        else:
            words.append(w[:1].upper() + w[1:].lower() if w.isupper() else w)
    out = " ".join(words)
    out = out[:1].upper() + out[1:]
    # drop-cap splits from the Biology books: "B Ryophytes", "W Here Does", "Ho W to", "D O Plants", "B Iotechnological a Pplications"
    out = re.sub(r"^([B-HJ-Z]) ([A-Z])([a-z]+)", lambda m: m.group(1) + m.group(2).lower() + m.group(3), out)
    out = re.sub(r"^([A-Z][a-z]?) ([A-Z])(?= )", lambda m: m.group(1) + m.group(2).lower(), out)
    out = re.sub(r"\ba P(plications)\b", r"Ap\1", out)
    return out


BOX_NUM = re.compile(r"^(\d{1,2})\.(\d{1,2})\s{2,}(\S.*)$")
BOX_END = re.compile(r"^(Summary|Points to [Pp]onder|Exercises?|Appendix|Glossary)\b")


def box_sections(pdf: str, chapter_no: int):
    """The contents box printed on the chapter's first pages (left column, mixed case, wrapped lines indented)."""
    out = subprocess.run(["pdftotext", "-layout", "-f", "1", "-l", "2", pdf, "-"], capture_output=True, text=True, check=False).stdout
    found, cur = [], None
    for raw in out.splitlines():
        if not raw.strip():
            continue
        lead = len(raw) - len(raw.lstrip(" "))
        if lead > 10:
            continue  # right-hand body text
        left = re.split(r"\s{3,}", raw.strip())
        first = left[0] if lead <= 1 else None
        if first is not None and BOX_END.match(raw.strip()):
            if found:
                break
            continue
        m = BOX_NUM.match(raw.strip()) if lead <= 1 else None
        if m and int(m.group(1)) == chapter_no:
            title = re.split(r"\s{3,}", m.group(3))[0]
            cur = [f"{m.group(1)}.{m.group(2)}", title]
            found.append(cur)
        elif cur is not None and 2 <= lead <= 10:
            piece = re.split(r"\s{3,}", raw.strip())[0]
            if BOX_END.match(piece):
                break
            cur[1] += " " + piece
    uniq, seen = [], set()
    for num, title in found:
        if num not in seen:
            seen.add(num)
            uniq.append((num, tidy(title)))
    return uniq


def gap_titles(pdf: str, chapter_no: int, missing: set):
    """Headings the two readers missed: "N.M" alone on a line with its title on the next line, before the Summary."""
    lines = [ln.strip() for ln in text_of(pdf).splitlines()]
    out = {}
    for i, ln in enumerate(lines):
        if ln.upper().startswith("SUMMARY"):
            break
        m = re.match(r"^(\d{1,2})\.(\d{1,2})$", ln)
        if m and int(m.group(1)) == chapter_no and int(m.group(2)) in missing and f"{m.group(1)}.{m.group(2)}" not in out:
            nxt = next((x for x in lines[i + 1:i + 4] if x), "")
            if nxt and is_caps(nxt):
                out[f"{m.group(1)}.{m.group(2)}"] = tidy(nxt)
    return out


def sections(pdf: str, chapter_no: int):
    """Box titles first, body capitals and stand-alone numbers fill the gaps. Sorted by section number."""
    merged = dict(caps_sections(pdf, chapter_no))
    merged.update(dict(box_sections(pdf, chapter_no)))
    nums = [int(k.split(".")[1]) for k in merged]
    if nums:
        missing = set(range(1, max(nums) + 1)) - set(nums)
        if missing:
            merged.update(gap_titles(pdf, chapter_no, missing))
    return sorted(merged.items(), key=lambda kv: int(kv[0].split(".")[1]))


def caps_sections(pdf: str, chapter_no: int):
    """[(\"1.2\", \"The International System of Units\"), ...] in order, one per section number."""
    lines = text_of(pdf).splitlines()
    found, seen = [], set()
    i = 0
    while i < len(lines):
        m = HEAD.match(lines[i])
        if m and int(m.group(1)) == chapter_no and is_caps(m.group(3)):
            num = f"{m.group(1)}.{m.group(2)}"
            title = m.group(3)
            j = i + 1
            while j < len(lines) and lines[j].strip() and is_caps(lines[j]) and not HEAD.match(lines[j]) and len(title) < 90:
                title += " " + lines[j].strip()
                j += 1
            if num not in seen and (not found or int(m.group(2)) > int(found[-1][0].split(".")[1])):
                seen.add(num)
                found.append((num, tidy(title)))
            i = j
            continue
        i += 1
    return found


def margin_sections(pdf: str, chapter_no: int):
    """Chemistry and Mathematics books print headings in the left margin ("1.1 Types of" / "Solutions") or as
    mixed-case lines ("1.2 Sets and their Representations"). Reads the body up to the exercises."""
    out = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, check=False).stdout.splitlines()
    found, cur, last = [], None, 0
    for raw in out:
        s = raw.rstrip()
        if re.match(r"^\s*(EXERCISES?|Exercises?)\s*$", s) or re.match(r"^\s*Summary\s*$", s) or re.match(r"^\s*SUMMARY\s*$", s):
            if found:
                break
        lead = len(s) - len(s.lstrip(" "))
        left = re.split(r"\s{3,}", s.strip())[0] if s.strip() else ""
        m = re.match(r"^(\d{1,2})\.(\d{1,2})\s{1,4}([A-Z][^\d].{1,80})$", left) if lead <= 4 else None
        if m and int(m.group(1)) == chapter_no and int(m.group(2)) == last + 1 and not re.search(r"\b(Calculate|What|Which|Explain|Write|Find|Show|Prove|How|Why|If|Draw|Give|State|Define)\b", m.group(3)):
            cur = [f"{m.group(1)}.{m.group(2)}", m.group(3)]
            found.append(cur)
            last += 1
            continue
        if cur is not None and lead <= 4 and left and len(left) < 32 and len(s.strip()) > len(left) + 3 and not re.match(r"^\d", left) and left[:1].isalpha():
            cur[1] += " " + left
            continue
        cur = None
    return [(n, tidy(t)) for n, t in found]
