"""Delhi state quota (85 %) 2025: MCC runs it as "Delhi University Quota" (DU colleges) and "IP University Quota" (GGSIPU
colleges), plus the CW DU / CW IP variants. The rows come from our official data/colleges/neet/mcc_2025.json (read from the
MCC round PDFs with their table reader). 20/20 spot-check: a second, independent reader (poppler layout text) re-reads the
same official MCC round PDFs (fetched again from the URLs recorded in mcc_2025.json, sha256 logged) and must find each
sampled cell's closing AIR on its recorded page, for the same institute, course, quota and category, and no higher AIR for
that cell anywhere in the round. Personal fields are never read into the output.

    cd /app/backend && nice python3 /app/memory/product/phase112/dl_build.py   # needs /tmp/sq/dl/<round>.pdf + .txt
"""
import gzip
import hashlib
import json
import random
import re
import sys
from collections import defaultdict

sys.path.insert(0, "/app/backend")
MCC = json.load(open("/app/backend/data/colleges/neet/mcc_2025.json"))
DL = {"Delhi University Quota": "DU", "IP University Quota": "IP",
      "Delhi NCR Children/Widows of Personnel of the Armed Forces (CW) DU Quota": "CW DU",
      "Delhi NCR Children/Widows of Personnel of the Armed Forces (CW) IP Quota": "CW IP"}
QNAME = {"DU": "Delhi University Quota", "IP": "IP University Quota", "CW DU": "CW DU Quota", "CW IP": "CW IP Quota"}
ROW = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\S.*?)(?:\s{2,}|(?<=University Quota)\s)(\S.*?)\s{2,}(MBBS|BDS|B\.Sc\. Nursing|B\.Sc Nursing)\s+(\S+(?: PwD)?)\s+(\S+(?: PwD)?)\s+(\S.*)$")
DIR = "/tmp/sq/dl"
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())

rows = [r for r in MCC["rows"] if r[2] in DL]
inst = {i["id"]: i for i in MCC["institutes"]}
src = {r["key"]: r["source"] for r in MCC["rounds"]}
shas = {k: hashlib.sha256(open(f"{DIR}/{k}.pdf", "rb").read()).hexdigest() for k in src}


def blocks(key):
    """(page, rank, quota text, institute+wrap text, course, allotted cat, candidate cat, remarks) per candidate row."""
    out, cur = [], None
    for pno, page in enumerate(open(f"{DIR}/{key}.txt", encoding="utf-8", errors="ignore").read().split("\f"), 1):
        for ln in page.splitlines():
            # P130: "Delhi University" / "IP University" printed one space before the institute, "Quota" on the wrap line
            m = ROW.match(re.sub(r"^(\s*\d+\s+\d+\s+)(Delhi University|IP University)(?: Quota)?\s+(?=\S)", r"\1\2 Quota   ", ln))
            if m:
                cur = {"page": pno, "rank": int(m.group(2)), "q": m.group(3), "i": m.group(4), "course": m.group(5).replace("B.Sc. Nursing", "B.Sc Nursing"),
                       "acat": m.group(6), "ccat": m.group(7), "rem": m.group(8), "wrap": ""}
                out.append(cur)
            elif cur is not None and ln.strip():
                cur["wrap"] += " " + ln.strip()
    return out


TAIL = re.compile(r"^\s*(?:(\d+)\s+)?(\d+)\s+(.*?)\s*\b(MBBS|BDS|B\.Sc\. Nursing|B\.Sc Nursing)\s+(Open|OBC|SC|ST|EWS)(?:\s+(PwD))?\s+"
                  r"(\S+)(?:\s+(PwD))?\s+(?:\d+\s+)?(Allotted|Upgraded|Fresh Allotted|Not Upgraded|No Upgradation|Reported)\b.*$")
QPAT = re.compile(r"(Delhi University|IP University|Delhi NCR|Open Seat|All India|Deemed/Paid|Central|Muslim|Jain|Employees|Aligarh|B\.Sc|Banaras|Jamia|Foreign|NRI|Internal|Non-Resident)")


def blocks2(key):
    """P130 second reader for every round: the LAST allotment group of each row (course, allotted category, candidate category,
    remarks are read from the row's right edge, which is the same in every MCC round layout); the final quota is the last quota
    word printed before that course; the institute is the text after it. Category PwD may print on the wrap line."""
    out, cur = [], None
    for pno, page in enumerate(open(f"{DIR}/{key}.txt", encoding="utf-8", errors="ignore").read().split("\f"), 1):
        for ln in page.splitlines():
            m = TAIL.match(ln)
            if m:
                cells = [(m.end(2) + c.start(), c.group()) for c in re.finditer(r"\S+(?: \S+)*", ln[m.end(2):m.start(4)])]  # after [SNo +] Rank
                lx, last = cells[-1] if cells else (0, "")
                px, prev = cells[-2] if len(cells) > 1 else (lx, "")
                g = re.match(r"^((?:Delhi|IP) University(?: Quota)?)\s*(\S.*)$", last)
                if g:
                    q, inst, qx, ix = g.group(1), g.group(2), lx, None
                else:
                    q, inst, qx, ix = prev, last, px, lx
                cur = {"page": pno, "rank": int(m.group(2)), "q": q, "i": inst, "qx": qx, "ix": ix,
                       "course": m.group(4).replace("B.Sc. Nursing", "B.Sc Nursing"), "acat": m.group(5) + (" PwD" if m.group(6) else ""),
                       "ccat": m.group(7) + (" PwD" if m.group(8) else ""), "rem": m.group(9), "wrap": "", "head": ln[:m.start(4)]}
                out.append(cur)
            elif cur is not None and ln.strip():
                cur["wrap"] += " " + ln.strip()
                if cur["ix"]:  # the quota column continues on the wrap lines between the quota and institute x positions
                    cur["q"] += " " + " ".join(w.group() for w in re.finditer(r"\S+", ln) if cur["qx"] - 6 <= w.start() < cur["ix"] - 1)
    return out


def quota_of(b):
    t = b["q"] + " " + b["wrap"]
    if b["q"].startswith("Delhi University"):
        return "DU"
    if b["q"].startswith("IP University"):
        return "IP"
    if b["q"].startswith("Delhi NCR") and "Children" in t:
        return "CW DU" if re.search(r"\bDU\s+Quota", t) else "CW IP" if re.search(r"\bIP\s+Quota", t) else None
    return None


second = {}
for key in src:
    for b in blocks(key):
        q = quota_of(b)
        if not q or not b["rem"].startswith(("Allotted", "Upgraded", "Fresh Allotted")):
            continue
        cat = b["acat"].replace(" PwD", "") + ("-PwD" if "PwD" in b["acat"] + b["ccat"] or re.search(r"\bPwD\s+PwD\b", b["wrap"]) else "")  # P130: PwD may print on the wrap line
        second.setdefault((key, q, b["course"], cat), []).append(b)

rnd = random.Random(11220)
sample = rnd.sample(rows, 20)
pages = {k: open(f"{DIR}/{k}.txt", encoding="utf-8", errors="ignore").read().split("\f") for k in src}
START = re.compile(r"^\s*(\d+)\s+(?:(\d+)\s)?")  # R1/R2: S.No + AIR; R3 prints the AIR first
QWORDS = {"DU": ["Delhi", "University"], "IP": ["IP", "University"], "CW DU": ["Children", "DU"], "CW IP": ["Children", "IP"]}


def page_blocks(key, page):
    out = []
    for ln in pages[key][page - 1].splitlines():
        m = START.match(ln)
        if m:
            out.append([int(m.group(2) or m.group(1)), ln])
        elif out and ln.strip():
            out[-1][1] += " " + ln.strip()
    return out


checks = []
for r in sample:
    iid, course, quota, cat, key, close, seats, page = r
    q = DL[quota]
    name = re.findall(r"[A-Za-z]{2,}", inst[iid]["name"])[:2]
    base, pwd = cat.replace("-PwD", ""), cat.endswith("-PwD")
    hit = None
    for rank, text in page_blocks(key, page):
        t = norm(text)
        words = set(re.findall(r"[A-Za-z]+", text))
        if rank == close and all(w in words for w in QWORDS[q]) and all(w in words for w in name) and course in words and re.search(rf"\b{re.escape(base)}\b", text) \
                and (("pwd" in t) == pwd) and re.search(r"Allotted|Upgraded", text):
            hit = text[:160]
    checks.append({"cell": [inst[iid]["name"], course, QNAME[q], cat, key], "mcc_close": close, "page": page, "found": bool(hit), "line": hit, "ok": bool(hit)})
ok = sum(c["ok"] for c in checks)

ids = sorted({r[0] for r in rows})
code = {iid: f"D{i + 1:03d}" for i, iid in enumerate(ids)}
rounds = [{"key": r["key"], "label": r["label"], "source": r["source"]} for r in MCC["rounds"] if any(x[4] == r["key"] for x in rows)]
data = {"format": "neet-state.v1", "state": "DL", "year": 2025, "rank_label": "NEET AIR",
        "rule": "MCC runs Delhi's 85 % state quota as Delhi University Quota (DU colleges) and IP University Quota (GGSIPU colleges), plus the "
                "CW DU / CW IP quotas. Closing = the highest NEET AIR allotted in the round for the institute + course + quota + category, as in our "
                "MCC data (PwD candidates are their own '<category>-PwD' row).",
        "rounds": rounds,
        "source": {"title": "MCC NEET-UG Counselling Seats Allotment 2025 (Round 1, 2, 3, Stray, Special stray): DU / IP University / CW quota rows",
                   "url": "https://mcc.nic.in/ug-medical-counselling/", "label": "Official MCC round results (mcc.nic.in)",
                   "files": [{"round": k, "url": src[k], "sha256": shas[k]} for k in src], "fetched_at": "2026-12-27"},
        "domicile": {"text": "DU / IP University quota seats are for candidates eligible under the MCC UG information bulletin's Delhi (DU / GGSIPU) quota rules.",
                     "source": "https://mcc.nic.in/ug-medical-counselling/", "note": "See the MCC NEET-UG 2025 information bulletin for the exact Delhi quota eligibility."},
        "legend": "Quota as MCC prints it (DU / IP University / CW) · category as MCC prints it (Open, OBC, SC, ST, EWS, -PwD)",
        "quotas": [QNAME[q] for q in ("DU", "IP", "CW DU", "CW IP") if any(DL[r[2]] == q for r in rows)],
        "rows": [[code[r[0]], r[1], QNAME[DL[r[2]]], r[3], r[4], r[5], None, r[6]] for r in rows],
        "colleges": {code[i]: {"official": inst[i]["name"], "id": next((cid for cid, m in MCC["colleges"].items() if m == i), None), "course": "", "mcc": i} for i in ids},
        "validation": {"rows": len(rows), "by_quota": {QNAME[DL[q]]: sum(1 for r in rows if r[2] == q) for q in DL}},
        "spot_check": {"cells": 20, "passed": ok, "method": "independent re-read of the official MCC round PDFs with poppler layout text (the data was read with the table reader): each sampled closing AIR is re-found on its recorded page as an allotted row with the same institute, course, quota and category",
                       "checks": checks}}
data["categories"] = sorted({r[3] for r in data["rows"]})
# P130 REQ-13001 / 13010: the label as written, rounds R1 -> final with the final marked, each round's own MCC document
data.update(view_label="MCC · Delhi quota (DU / GGSIPU) · AIR", final_round=data["rounds"][-1]["key"], close_label="Last rank allotted")
LBL = {"R1": "Round 1", "R2": "Round 2", "R3": "Round 3", "STRAY": "Stray vacancy round", "SPECIAL": "Special stray vacancy round"}
data["rounds"] = [{**r, "label": LBL.get(r["key"], r["label"]), "title": f"MCC NEET-UG 2025 · {LBL.get(r['key'], r['label'])} · seat allotment result"} for r in data["rounds"]]
with gzip.GzipFile("/tmp/sq/dl/DL.json.gz", "wb", compresslevel=9, mtime=0) as g:
    g.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode())
print("rows", len(rows), data["validation"]["by_quota"], "colleges", len(ids), "linked", sum(1 for v in data["colleges"].values() if v["id"]), "spot", f"{ok}/20")
for c in checks:
    if not c["ok"]:
        print("FAIL", c)

# ---- Phase 130 (REQ-13001, Q-13001): full-row check of every Delhi row + the 5 PDFs' sha256 vs the official MCC URLs ----------------
# second reader = poppler layout blocks above (header-driven row regex), grouped by round + quota + course + category; the institute is
# matched by its first 24 normalised letters as printed. Every served closing must equal the highest printed AIR of its institute.
key20 = lambda s: norm(s)[:24]


def quota2(b):
    b["q"] = re.sub(r"\s+", " ", b["q"]).strip()
    t = b["q"] + " " + b["wrap"]
    if b["q"].startswith("Delhi University"):
        return "DU"
    if b["q"].startswith("IP University"):
        return "IP"
    if b["q"].startswith("Delhi NCR") or (b["ix"] and b["q"].startswith("Delhi") and "Children" in b["q"]):
        w = re.findall(r"\(CW\)\s*(DU|IP)\b|\b(DU|IP)\s+Quota", t)
        return ("CW " + (w[-1][0] or w[-1][1])) if w else None
    return None


second = {}
for key in src:
    for b in blocks2(key):
        q = quota2(b)
        if not q or not b["rem"].startswith(("Allotted", "Upgraded", "Fresh Allotted")):
            continue
        if q.startswith("CW"):
            b["i"] = re.sub(r"^Delhi NCR\s*(Children/?\s*)?", "", b["i"])
        cat = b["acat"].replace(" PwD", "") + ("-PwD" if "PwD" in b["acat"] + b["ccat"] or re.search(r"\bPwD\s+PwD\b", b["wrap"]) else "")
        second.setdefault((key, q, b["course"], cat), []).append(b)
full, mis = 0, []
for r in rows:
    iid, course, quota, cat, key, close = r[0], r[1], r[2], r[3], r[4], r[5]
    got = [b["rank"] for b in second.get((key, DL[quota], course, cat), []) if key20(b["i"]) and key20(inst[iid]["name"]).startswith(key20(b["i"])[:18])]
    full += 1
    if not got or max(got) != close:
        mis.append([inst[iid]["name"][:40], course, quota, cat, key, close, max(got) if got else None])
served_groups = defaultdict(set)
for r in rows:
    served_groups[(r[4], DL[r[2]], r[1], r[3])].add(key20(inst[r[0]]["name"]))
unserved = [[*k, b["i"][:30], b["rank"]] for k, bs in second.items() for b in bs
            if not any(n.startswith(key20(b["i"])[:18]) for n in served_groups.get(k, set()))]
official = {ln.split()[0]: ln.split()[2] for ln in open(f"{DIR}/sha_check.txt")}
data["full_row_check"] = {"rows": full, "mismatches": len(mis), "examples": mis[:80], "printed_groups_not_served": unserved[:10],
                          "sha256_vs_official_url": {k: official.get(k) == shas[k] for k in src}}
with gzip.GzipFile("/app/backend/data/rank/neet_state/DL_p130.json.gz", "wb", compresslevel=9, mtime=0) as g:
    g.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode())
print("full-row", full, "mismatches", len(mis), mis[:3], "printed groups not served", len(unserved), unserved[:3], data["full_row_check"]["sha256_vs_official_url"])
