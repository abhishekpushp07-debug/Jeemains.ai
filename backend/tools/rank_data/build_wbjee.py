"""Builds backend/rank_data/wbjee_2026.json.gz for the Rank tab's WBJEE tools (B.E./B.Tech seats of WBJEE counselling).

Official sources (wbjeeb.nic.in -> admissions.nic.in/wbjeeb, Opening & Closing Rank reports):
  * WBJEEB 2026 counselling OR/CR, rounds 1-3: every institute, program, seat type (WBJEE / JEE(Main) seats), quota
    (Home State / All India) and category, opening and closing rank. WBJEE seats close on the WBJEE GMR,
    JEE(Main) seats on the JEE Main CRL.
  * WBJEEB 2025 counselling OR/CR, final round (the trend).
Marks -> GMR is not published by WBJEEB; the three public analyses below are kept side by side (like COMEDK).

Usage:  python build_wbjee.py fetch <raw_dir>
        python build_wbjee.py build <raw_dir>
"""
import gzip, html, json, re, sys
from pathlib import Path

from build_rank_data import branch_group, norm

BASE = "https://admissions.nic.in/wbjeeb/Applicant/report/orcrreport.aspx?enc="
ENC = {2026: "yVQCIiq12npg+pcvNJRdc0HDRnuJ9gFOaCInZL4j9NW30CHtS0gho2BQTEcrr6Wa",
       2025: "Nm7QwHILXclJQSv2YVS+7ud0s9OnRxxLItScoKR31F4qbKNJ7YB3loiJ7DTFho11"}
OUT = Path(__file__).resolve().parents[2] / "rank_data" / "wbjee_2026.json.gz"
CAT = {"Open": ("OPEN", 0), "Open (PwD)": ("OPEN", 1), "SC": ("SC", 0), "SC (PwD)": ("SC", 1), "ST": ("ST", 0), "ST (PwD)": ("ST", 1),
       "ST(PwD)": ("ST", 1), "OBC": ("OBC", 0), "OBC (PwD)": ("OBC", 1), "EWS": ("EWS", 0), "EWS (PwD)": ("EWS", 1), "Tuition Fee Waiver": ("TFW", 0)}
GOVT = ["jadavpur university", "university of calcutta", "university of kalyani", "burdwan university", "maulana abul kalam azad university",
        "kaji nazrul university", "aliah university", "bidhan chandra krishi", "uttar banga krishi", "animal & fishery", "ghani khan choudhury",
        "rcc institute of information technology", "darjeeling hill institute", "gover", "govt"]
CITY = {"jadavpur university": "Kolkata", "alipurduar": "Alipurduar", "brainware": "Barasat", "darjeeling hill": "Kalimpong",
        "uttar banga krishi": "Cooch Behar", "kingston college": "Barasat", "maulana abul kalam azad": "Kolkata", "seacom": "Bolpur",
        "swami vivekananda university": "Barrackpore", "techno bengal": "Durgapur", "techno institute of engineering": "Kolkata",
        "neotia": "Diamond Harbour", "university of calcutta": "Kolkata", "techno international batanagar": "Batanagar",
        "animal & fishery": "Kolkata", "burdwan university": "Bardhaman"}
# Marks (out of 200) -> GMR, as each analysis publishes it (band edges taken as points).
CURVES = [
    {"label": "CollegeDost: WBJEE 2026 marks vs rank", "url": "https://collegedost.in/blog/wbjee/wbjee-marks-vs-rank-2026/",
     "points": [[200, 1], [185, 50], [170, 150], [150, 400], [130, 1000], [110, 2500], [90, 6000], [70, 12000], [50, 25000], [40, 40000]]},
    {"label": "CollegeDost: 2025 marks vs rank (trend table)", "url": "https://collegedost.in/blog/wbjee/wbjee-marks-vs-rank-2026/",
     "points": [[200, 1], [185, 1], [170, 70], [150, 300], [130, 700], [110, 1700], [90, 4500], [70, 8500], [50, 14000], [40, 25000]]},
    {"label": "CollegeDekho: expected WBJEE 2026 rank", "url": "https://www.collegedekho.com/articles/wbjee-marks-vs-ranks/",
     "points": [[200, 1], [191, 60], [180, 150], [130, 500], [100, 2000], [90, 4000], [80, 8000], [70, 15000], [60, 25000], [50, 50000]]},
]
TFW = re.compile(r'\s*(\(TFW\)|-\s*TFW)\s*$', re.I)


def fetch(raw):
    import requests
    raw.mkdir(parents=True, exist_ok=True)
    for year, enc in ENC.items():
        h = requests.get(BASE + enc, headers={"User-Agent": "Mozilla/5.0"}, timeout=180).text
        (raw / f"wbjee_{year}.html").write_text(h, encoding="utf-8")
        print(year, len(rows_of(h)), "rows")


def rows_of(h):
    m = re.search(r'<table[^>]*id="[^"]*ORCRGridView"[^>]*>(.*?)</table>', h, re.S)
    out = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', m.group(1) if m else "", re.S):
        c = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip() for x in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
        if len(c) >= 10:
            out.append(c)
    return out


def rank(v):
    v = (v or "").replace(",", "").strip()
    return int(float(v)) if re.fullmatch(r'\d+(\.0+)?', v) else None


def nice(s):
    s = norm(s)
    return s.title().replace(" And ", " and ").replace(" Of ", " of ").replace("(Ai)", "(AI)") if s.isupper() else s


def seat_of(row):
    """-> (institute name, program name, kind W/J, quota HS/AI, cat, pwd) or None for B.Arch / unknown rows."""
    stream, prog, seat_type, quota, cat = row[4], norm(row[3]), row[5], row[6], CAT.get(row[7])
    if "arch" in stream.lower() and "B.E" not in stream or re.search(r'architect', prog, re.I) or not cat:
        return None
    kind = "J" if seat_type.startswith("JEE") else "W"
    return norm(row[2]), nice(TFW.sub("", prog)), kind, "HS" if quota.startswith("Home") else "AI", cat[0], cat[1]


def meta(name):
    low = name.lower()
    city = next((c for k, c in CITY.items() if k in low), None) or (nice(name.split(",")[-1]) if "," in name else "West Bengal")
    return {"name": nice(name), "short": nice(name.split(",")[0]), "city": city,
            "state": "West Bengal", "kind": "Govt" if any(g in low for g in GOVT) else "Private"}


def build(raw):
    insts, inst_ix, progs, prog_ix, seats = [], {}, [], {}, {}
    rounds = sorted({r[1] for r in rows_of((raw / "wbjee_2026.html").read_text(encoding="utf-8"))}, key=lambda s: int(re.sub(r'\D', '', s) or 0))
    for row in rows_of((raw / "wbjee_2026.html").read_text(encoding="utf-8")):
        s = seat_of(row)
        if not s:
            continue
        if s[0] not in inst_ix:
            inst_ix[s[0]] = len(insts)
            insts.append(meta(s[0]))
        key = (inst_ix[s[0]], s[1].lower())
        if key not in prog_ix:
            prog_ix[key] = len(progs)
            progs.append({"inst": key[0], "name": s[1], "degree": "", "group": branch_group(s[1])})
        cells = seats.setdefault((prog_ix[key], s[2], s[3], s[4], s[5]), [[None, None] for _ in rounds])
        cells[rounds.index(row[1])] = [rank(row[8]), rank(row[9])]
    prev_rows = rows_of((raw / "wbjee_2025.html").read_text(encoding="utf-8"))
    last = max((r[1] for r in prev_rows), key=lambda s: int(re.sub(r'\D', '', s) or 0))
    y25 = {}
    for row in prev_rows:
        s = seat_of(row)
        if s and row[1] == last and s[0] in inst_ix:
            prog = prog_ix.get((inst_ix[s[0]], s[1].lower()))
            if prog is not None and rank(row[9]):
                y25[(prog, s[2], s[3], s[4], s[5])] = rank(row[9])
    rows = [[*k, cells, y25.get(k)] for k, cells in seats.items() if any(c[1] for c in cells)]
    data = {
        "exam": "wb", "name": "WBJEE", "year": 2026, "max_marks": 200, "rounds": [f"R{re.sub(r'[^0-9]', '', r)}" for r in rounds],
        "trend_label": f"WBJEE 2025 {last.replace('Round ', 'R')}", "institutes": insts, "programs": progs, "seats": rows,
        "last_gmr": max(c[1] for r in rows if r[1] == "W" for c in r[5] if c[1]), "curves": CURVES,
        "sources": [{"label": "WBJEEB 2026 counselling opening & closing ranks, Round 1-3", "url": BASE + ENC[2026]},
                    {"label": "WBJEEB 2025 counselling, final round (trend)", "url": BASE + ENC[2025]}] + [{"label": c["label"], "url": c["url"]} for c in CURVES],
    }
    with gzip.open(OUT, "wt", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))
    print(f"rounds {data['rounds']}, institutes {len(insts)} (govt {sum(i['kind'] == 'Govt' for i in insts)}), programs {len(progs)}, seats {len(rows)}, "
          f"with 2025 trend {sum(1 for r in rows if r[-1])}, last GMR {data['last_gmr']}")


if __name__ == "__main__":
    step, raw = sys.argv[1], Path(sys.argv[2])
    fetch(raw) if step == "fetch" else build(raw)
