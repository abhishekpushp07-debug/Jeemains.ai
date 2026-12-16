"""Phase 31 (REQ-801/802): reading the owner's ChatGPT files (college.v1) and checking them, with plain-words reasons.
parse_text: JSON, or JSON inside markdown code blocks, one or several colleges per block / file; harmless ChatGPT habits
(smart quotes, trailing commas) are cleaned. check_college: normalises values ("₹1,20,000", "12 LPA", "Not found") without
ever guessing, and returns per-section results: a section with any problem is not published; the others are."""
import datetime as dt
import json
import re

SECTIONS = ["about", "rankings", "admission", "fees", "cutoffs", "courses", "placements", "campus_life", "scholarships", "special"]
TYPES = ["IIT", "NIT", "IIIT", "GFTI", "State Govt", "Private", "Deemed", "BITS", "Central University", "Institute of National Importance"]
RANKINGS = ["NIRF", "India Today", "QS World"]
NOT_FOUND = re.compile(r"^\s*(not found|not available|n/?a|unknown|not disclosed|-+)\s*\.?\s*$", re.I)
SHOWN = "Not available"  # how a "Not found" value is stored and shown
NOT_RANKED = "Not ranked"  # a ranking the owner's file explicitly marks "Not ranked" (the app shows it as such)
PLACEHOLDER = re.compile(r"lorem|ipsum|\btbd\b|\btba\b|to be (decided|updated|added)|as an ai|language model|i (cannot|can't|am unable to) (browse|access)|"
                         r"\[insert|\binsert (here|link)|placeholder|xxx|\?\?\?|example\.(com|org)|your[- ]college", re.I)
SUMMARY_MAX, POINT_MAX, POINTS = 280, 220, (3, 8)


# ---------- reading files ----------
def _clean(s: str) -> str:
    s = s.lstrip("\ufeff").replace("\u201c", '"').replace("\u201d", '"').replace("\u201e", '"').replace("\u2018", "'").replace("\u2019", "'")
    s = s.replace("\u00a0", " ")
    return re.sub(r",(\s*[}\]])", r"\1", s)  # trailing commas


def parse_text(text: str) -> tuple:
    """-> (colleges: list of dicts, problems: list of plain reasons). Code blocks first; else the whole file."""
    blocks = re.findall(r"```[a-zA-Z0-9]*\s*\n(.*?)```", text, re.S) or [text]
    out, problems = [], []
    for i, b in enumerate(blocks, 1):
        b = _clean(b).strip()
        if not b:
            continue
        dec, pos, n = json.JSONDecoder(), 0, 0
        while pos < len(b):  # several objects one after another in one block are fine too
            while pos < len(b) and b[pos] in " \t\r\n,":
                pos += 1
            if pos >= len(b):
                break
            try:
                obj, pos = dec.raw_decode(b, pos)
            except json.JSONDecodeError as e:
                problems.append(f"Block {i}: ye JSON padh nahi paaye (line {e.lineno}, {e.msg}). Pura block dobara copy karo.")
                break
            for o in obj if isinstance(obj, list) else [obj]:
                if isinstance(o, dict):
                    out.append(o)
                    n += 1
                else:
                    problems.append(f"Block {i}: ek college ek {{...}} object hona chahiye.")
    if not out and not problems:
        problems.append("File mein koi college nahi mila.")
    return out, problems


# ---------- values ----------
class Bad(Exception):
    pass


def is_nf(v) -> bool:
    return v is None or (isinstance(v, str) and bool(NOT_FOUND.match(v)))


def money(v, field: str, hi: int):
    """₹1,20,000 / Rs 120000 / INR 1.2 lakh -> 120000. A range, "approx", per-semester or anything unclear is refused."""
    if is_nf(v):
        return SHOWN
    if isinstance(v, bool):
        raise Bad(f"{field}: number chahiye, true/false nahi.")
    if isinstance(v, (int, float)):
        n = v
    else:
        s = str(v).strip().lower()
        if re.search(r"\d\s*(-|–|to)\s*\d|approx|around|~|per sem|/sem|semester|month|usd|\$", s):
            raise Bad(f"{field}: '{v}' saaf ek saal ka rupaye ka number nahi (range / approx / semester). Ek pakka number likho ya \"Not found\".")
        m = re.fullmatch(r"(?:₹|rs\.?|inr)?\s*([\d,]+(?:\.\d+)?)\s*(lakh|lakhs|lac|l)?\s*(?:per year|/year|/yr|p\.a\.|a year)?", s)
        if not m:
            raise Bad(f"{field}: '{v}' rupaye ka number nahi samjha. Jaise 120000 ya \"₹1,20,000\" likho.")
        digits = m.group(1).replace(",", "")
        n = float(digits) * (100000 if m.group(2) else 1)
    if n != int(n):
        n = round(n)
    n = int(n)
    if not 0 <= n <= hi:
        raise Bad(f"{field}: ₹{n:,} sahi range mein nahi (0 se ₹{hi:,}).")
    return n


def lpa(v, field: str, hi: float):
    if is_nf(v):
        return SHOWN
    if isinstance(v, bool):
        raise Bad(f"{field}: number chahiye.")
    if isinstance(v, (int, float)):
        n = float(v)
    else:
        s = str(v).strip().lower()
        m = re.fullmatch(r"(?:₹|rs\.?|inr)?\s*(\d+(?:\.\d+)?)\s*(lpa|lakh|lakhs|lakh per annum|l)?", s)
        if not m or re.search(r"\d\s*(-|–|to)\s*\d", s):
            raise Bad(f"{field}: '{v}' samajh nahi aaya. Jaise 12.5 ya \"12.5 LPA\" likho.")
        n = float(m.group(1))
    if not 0 < n <= hi:
        raise Bad(f"{field}: {n} LPA sahi range mein nahi (0 se {hi}).")
    return round(n, 2)


def whole(v, field: str, lo: int, hi: int, band=False):
    """An integer (rank, %); a ranking may also be a band like "101-150"."""
    if is_nf(v):
        return SHOWN
    if isinstance(v, bool):
        raise Bad(f"{field}: number chahiye.")
    s = str(v).strip().lstrip("#").replace(",", "")
    if band:
        m = re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)", s)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if not lo <= a < b <= hi:
                raise Bad(f"{field}: band '{v}' theek nahi.")
            return f"{a}-{b}"
    s = s.rstrip("%").strip()
    if not re.fullmatch(r"\d+(\.0+)?", s):
        raise Bad(f"{field}: '{v}' poora number nahi.")
    n = int(float(s))
    if not lo <= n <= hi:
        raise Bad(f"{field}: {n} sahi range mein nahi ({lo} se {hi}).")
    return n


def year(v, field: str):
    this = dt.date.today().year
    if isinstance(v, bool) or not re.fullmatch(r"\d{4}", str(v).strip()):
        raise Bad(f"{field}: saal (jaise 2025) chahiye, '{v}' mila.")
    y = int(str(v).strip())
    if not 2015 <= y <= this + 1:
        raise Bad(f"{field}: saal {y} theek nahi (2015 se {this + 1}).")
    return y


def text(v, field: str, hi: int, required=True):
    if is_nf(v):
        if required:
            return SHOWN
        return SHOWN
    if not isinstance(v, str):
        raise Bad(f"{field}: text chahiye.")
    s = re.sub(r"\s+", " ", v).strip()
    if not s:
        raise Bad(f"{field}: khaali hai.")
    if len(s) > hi:
        raise Bad(f"{field}: {len(s)} letters, zyada se zyada {hi}. Chhota karo.")
    if PLACEHOLDER.search(s):
        raise Bad(f"{field}: '{s[:60]}' asli jaankari nahi lagti (placeholder / AI ka text). Hatao ya \"Not found\" likho.")
    return s


def points(v, field: str, need=True):
    if is_nf(v):
        return SHOWN
    if not isinstance(v, list):
        raise Bad(f"{field}: list [ ... ] chahiye.")
    out = [text(p, f"{field} #{i + 1}", POINT_MAX) for i, p in enumerate(v)]
    if any(p == SHOWN for p in out) and len(out) > 1:
        raise Bad(f"{field}: khaali ya \"Not found\" point list ke beech mein hai. Use hatao.")
    low = [p.lower() for p in out]
    if len(set(low)) != len(low):
        raise Bad(f"{field}: ek hi point do baar hai.")
    if need and not POINTS[0] <= len(out) <= POINTS[1]:
        raise Bad(f"{field}: {len(out)} points, {POINTS[0]} se {POINTS[1]} chahiye.")
    return out


def links(v, field: str):
    if is_nf(v) or v == []:
        return []
    if not isinstance(v, list):
        v = [v]
    out = []
    for u in v:
        u = u.get("url") if isinstance(u, dict) else u
        if not isinstance(u, str) or not re.fullmatch(r"https?://[^\s/]+\.[^\s]+", u.strip()):
            raise Bad(f"{field}: '{u}' web link nahi (http:// ya https:// se shuru hona chahiye).")
        if PLACEHOLDER.search(u):
            raise Bad(f"{field}: '{u}' asli link nahi lagta.")
        out.append(u.strip())
    return list(dict.fromkeys(out))


def _has_number(d: dict, keys) -> bool:
    return any(isinstance(d.get(k), (int, float)) and not isinstance(d.get(k), bool) for k in keys)


# ---------- sections ----------
def _story(s, name, need_points=True):
    out = {"summary": text(s.get("summary"), f"{name}.summary", SUMMARY_MAX), "points": points(s.get("points"), f"{name}.points", need_points)}
    return out


def _sec(name: str, s: dict) -> dict:
    if not isinstance(s, dict):
        raise Bad(f"{name}: {{ ... }} object chahiye.")
    src = links(s.get("sources"), f"{name}.sources")
    if name in ("about", "admission", "courses", "campus_life", "special"):
        out = _story(s, name)
        if name == "about":
            facts = s.get("facts") or {}
            if not isinstance(facts, dict):
                raise Bad("about.facts: { ... } chahiye.")
            out["facts"] = {}
            for k, v in facts.items():
                key = text(k, "about.facts", 40)
                if key.lower() == "established" and not is_nf(v):
                    if isinstance(v, bool) or not re.fullmatch(r"\d{4}", str(v).strip()) or not 1800 <= int(str(v).strip()) <= dt.date.today().year:
                        raise Bad(f"about.facts.{key}: saal (jaise 1964) chahiye, '{v}' mila.")
                    out["facts"][key] = int(str(v).strip())
                else:
                    out["facts"][key] = text(str(v) if isinstance(v, (int, float)) else v, f"about.facts.{key}", 80)
        if name == "admission":
            ex = s.get("exams") or []
            out["exams"] = [text(e, "admission.exams", 40) for e in ex] if isinstance(ex, list) else points(ex, "admission.exams")
        numbers = name == "about" and any(isinstance(v, int) for v in out.get("facts", {}).values())
    elif name == "scholarships":
        out, numbers = {"points": points(s.get("points"), "scholarships.points")}, False
    elif name == "rankings":
        extra = [k for k in s if k not in RANKINGS + ["sources"]]
        if extra:
            raise Bad(f"rankings: sirf NIRF, India Today aur QS World. '{extra[0]}' hatao.")
        out, numbers = {}, False
        for r in RANKINGS:
            v = s.get(r)
            if v is None or is_nf(v):
                out[r] = {"rank": SHOWN, "year": None}
                continue
            if not isinstance(v, dict):
                raise Bad(f"rankings.{r}: {{\"rank\", \"year\"}} chahiye.")
            if str(v.get("rank", "")).strip().lower() == "not ranked":  # Phase 32: the owner says so explicitly (≠ "Not found")
                rank = NOT_RANKED
                y = None if is_nf(v.get("year")) else year(v.get("year"), f"rankings.{r}.year")
            else:
                rank = whole(v.get("rank"), f"rankings.{r}.rank", 1, 2000, band=True)
                y = None if rank == SHOWN and is_nf(v.get("year")) else year(v.get("year"), f"rankings.{r}.year")
            numbers |= rank != SHOWN
            out[r] = {"rank": rank, "year": y}
    elif name == "fees":
        out = {"tuition_per_year_inr": money(s.get("tuition_per_year_inr"), "fees.tuition_per_year_inr", 5_000_000),
               "hostel_mess_per_year_inr": money(s.get("hostel_mess_per_year_inr"), "fees.hostel_mess_per_year_inr", 1_000_000),
               "one_time_admission_inr": money(s.get("one_time_admission_inr"), "fees.one_time_admission_inr", 2_000_000)}
        numbers = _has_number(out, out)
        out["year"] = year(s.get("year"), "fees.year") if numbers or not is_nf(s.get("year")) else None
    elif name == "placements":
        out = {"median_lpa": lpa(s.get("median_lpa"), "placements.median_lpa", 100), "highest_lpa": lpa(s.get("highest_lpa"), "placements.highest_lpa", 300),
               "percent_placed": whole(s.get("percent_placed"), "placements.percent_placed", 0, 100)}
        if _has_number(out, ["median_lpa", "highest_lpa"]) and isinstance(out["median_lpa"], float) and isinstance(out["highest_lpa"], float) and out["median_lpa"] > out["highest_lpa"]:
            raise Bad("placements: median package highest se zyada nahi ho sakta.")
        rec = s.get("top_recruiters") or []
        out["top_recruiters"] = points(rec, "placements.top_recruiters", need=False) if rec and not is_nf(rec) else []
        numbers = _has_number(out, ["median_lpa", "highest_lpa", "percent_placed"])
        out["year"] = year(s.get("year"), "placements.year") if numbers or not is_nf(s.get("year")) else None
    elif name == "cutoffs":
        out = {"summary": text(s.get("summary"), "cutoffs.summary", SUMMARY_MAX) if s.get("summary") is not None else SHOWN, "rows": []}
        rows = s.get("rows") or []
        if not isinstance(rows, list):
            raise Bad("cutoffs.rows: list chahiye.")
        for i, r in enumerate(rows, 1):
            if not isinstance(r, dict):
                raise Bad(f"cutoffs.rows #{i}: {{ ... }} chahiye.")
            f = f"cutoffs.rows #{i}"
            out["rows"].append({"exam": text(r.get("exam"), f + ".exam", 40), "branch": text(r.get("branch"), f + ".branch", 120),
                                "category": text(r.get("category"), f + ".category", 40), "closing_rank": whole(r.get("closing_rank"), f + ".closing_rank", 1, 2_000_000),
                                "year": year(r.get("year"), f + ".year")})
        numbers = any(isinstance(r["closing_rank"], int) for r in out["rows"])
    else:
        raise Bad(f"'{name}' koi section nahi. Ye 10 hi chalenge: {', '.join(SECTIONS)}.")
    if numbers and not src:
        raise Bad(f"{name}: numbers hain par source link nahi. \"sources\" mein official page ka link do.")
    if not src and not _empty(out):
        raise Bad(f"{name}: source link nahi. Har section ke saath official / bharosemand link do.")
    out["sources"] = src
    return out


def _empty(out: dict) -> bool:
    def blank(v):
        return v in (SHOWN, None, [], {}) or (isinstance(v, dict) and all(blank(x) for x in v.values())) or (isinstance(v, list) and all(blank(x) for x in v))
    return all(blank(v) for v in out.values())


def check_college(c: dict) -> dict:
    """-> {"head": normalised head or None, "errors": [file-level reasons], "sections": {name: {"ok", "data" | "reason"}}}"""
    errors, head = [], None
    if c.get("format") != "college.v1":
        errors.append(f"\"format\" \"college.v1\" hona chahiye, '{c.get('format')}' mila.")
    try:
        head = {"name": text(c.get("name"), "name", 160), "short": text(c.get("short_name") or c.get("name"), "short_name", 60),
                "city": text(c.get("city"), "city", 60), "state": text(c.get("state"), "state", 40)}
        if SHOWN in (head["name"], head["city"], head["state"]):
            raise Bad("name, city aur state teeno zaroori hain.")
        t = c.get("type")
        if t not in TYPES:
            raise Bad(f"type '{t}' nahi chalega. Inmein se ek: {', '.join(TYPES)}.")
        head["type"] = t
        u = str(c.get("updated", "")).strip()
        try:
            d = dt.date.fromisoformat(u)
        except ValueError:
            raise Bad(f"updated: tareekh YYYY-MM-DD chahiye, '{u}' mila.")
        if d > dt.date.today():
            raise Bad(f"updated: {u} aage ki tareekh hai.")
        head["updated"] = u
    except Bad as e:
        errors.append(str(e))
        head = None
    secs = c.get("sections")
    results = {}
    if not isinstance(secs, dict):
        errors.append("\"sections\" { ... } nahi mila.")
        secs = {}
    for name, s in secs.items():
        try:
            data = _sec(name, s)
            results[name] = {"ok": not _empty({k: v for k, v in data.items() if k != "sources"}), "data": data,
                             **({} if not _empty({k: v for k, v in data.items() if k != "sources"}) else {"reason": "Sab \"Not found\": section coming soon rahega."})}
        except Bad as e:
            results[name] = {"ok": False, "reason": str(e)}
    return {"head": head, "errors": errors, "sections": results}
