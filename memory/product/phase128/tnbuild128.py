"""Phase 128: build data/rank/neet_state/TN.json.gz (a NEW file, served only once the P128 flag turns Tamil Nadu ON) from the
tn128.py checkpoints (aggregates only). Root's TN ruling (28 Dec): the lists print the CANDIDATE's community, not the seat's
category, so a GQ / 7.5 % row is "Last rank allotted to <community> candidates" - never a "<community> cut-off". GQ, 7.5 % and MQ
are separate groups, each with the rank list its GRANK comes from; a typed TN merit rank compares with GQ rows only.
    cd /app/backend && python3 /app/memory/product/phase128/tnbuild128.py"""
import gzip
import json
import sys

sys.path.insert(0, "/app/memory/product/phase128")
from tn128 import CK, FILES, rkey  # noqa: E402

OUT = "/app/backend/data/rank/neet_state/TN.json.gz"
BASE = "https://tnmedicalselection.net/news/"
REG = {f["url"]: f for f in json.load(open("/app/memory/product/phase125/register.json"))["files"] if f["state"] == "TN" and f.get("stored")}
ROUND = {"R1": "Round 1", "R2": "Round 2", "R3": "Round 3", "STRAY": "Stray Round"}
COMM = ["OC", "BC", "BCM", "MBC&DNC", "SC", "SCA", "ST"]  # as printed
GROUPS = [  # key, label, rank label (the rank list GRANK comes from), community-based?
    ("GQ", "Government Quota", "TN merit rank (state)", True),
    ("G75", "7.5 % Govt school reservation", "TN 7.5 % rank", True),
    ("MQ", "Management Quota", "TN Management Quota rank", False),
]


def group_of(fkey, code):
    if fkey.startswith("G75"):
        return "G75", "7.5 % Govt school reservation"
    if fkey.startswith("GQ"):
        return "GQ", "Government Quota" + (" · A1 (ESIC)" if code == "A1" else "")
    return "MQ", "Management Quota" + (" · NRI" if code == "NRI" else "")


names, raw = set(), []
for fkey, quota, label, fn, dated in FILES:
    st = json.load(open(f"{CK}/{fkey}.json"))
    assert st["next"] == st["pages"] and st["skipped"] <= 4, (fkey, st["skipped"])
    rnd = {"Round 1": "R1", "Round 2": "R2", "Round 3": "R3", "Stray Round": "STRAY"}[label]
    for k, (mx, page, mn, n) in st["agg"].items():
        college, course, ctype, code, comm, cat = k.split("\t")
        g, qlabel = group_of(fkey, code)
        if g == "MQ":
            category = cat if cat != "-" else ("NRI" if code == "NRI" else "Management Quota")  # MQ R1/stray print no category for a general MQ seat; R2 prints "Management Quota"
        else:
            category = comm if cat == "-" else cat  # a special GQ category (IRT Ward, CMC 20%) as printed
        names.add(college)
        raw.append((college, course, qlabel, category, rnd, mx, mn, n, g, fkey, page))
codes = {n: f"TN{i + 1:03d}" for i, n in enumerate(sorted(names))}
agg = {}
for college, course, qlabel, category, rnd, mx, mn, n, g, fkey, page in raw:  # an MQ seat type can appear under two printed categories: merge
    k = (codes[college], course, qlabel, category, rnd)
    a = agg.get(k)
    agg[k] = [mx, mn, n] if not a else [max(a[0], mx, key=rkey), min(a[1], mn, key=rkey), a[2] + n]
# a tie rank prints a letter suffix (701A): the row keeps the number (for sorting / fit bands) and printed_ranks keeps the text as printed
rows = [[*k, rkey(v[0])[0], rkey(v[1])[0], v[2]] for k, v in sorted(agg.items())]
printed_ranks = {"|".join(k): [v[0], v[1]] for k, v in sorted(agg.items()) if not (v[0].isdigit() and v[1].isdigit())}
files = {f"{fkey}": {"title": f"Selection Committee, Tamil Nadu · MBBS/BDS ({quota}) · Provisional List of Candidates allotted on {dated}",
                     "url": BASE + fn, "sha256": REG[BASE + fn]["sha256"], "pages": REG[BASE + fn]["pages"], "object": REG[BASE + fn]["object"], "dated": dated}
         for fkey, quota, label, fn, dated in FILES}
SRC = {"GQ": {"R2": "GQ-R2", "R3": "GQ-R3"}, "G75": {"R2": "G75-R2"}, "MQ": {"R1": "MQ-R1", "R2": "MQ-R2", "STRAY": "MQ-S"}}
LINE = {"GQ": "Last rank allotted to {cat} candidates · GQ · {round}", "G75": "Last rank allotted to {cat} candidates · 7.5 % · {round}",
        "MQ": "Last rank allotted · {cat} · MQ · {round}"}
ROUND_SRC = {"R1": "MQ-R1", "R2": "GQ-R2", "R3": "GQ-R3", "STRAY": "MQ-S"}
groups = []
for g, label, rl, community in GROUPS:
    gr = [r for r in rows if r[2].startswith(label)]
    groups.append({"key": g, "label": label, "rank_label": rl, "community_based": community, "typed_rank": g == "GQ", "line": LINE[g],
                   "rounds": sorted({r[4] for r in gr}, key=list(ROUND).index),
                   "categories": [c for c in COMM if any(r[3] == c for r in gr)] + sorted({r[3] for r in gr} - set(COMM)),
                   "quotas": sorted({r[2] for r in gr}),
                   "sources": {rk: {"url": files[fk]["url"], "title": files[fk]["title"], "dated": ""} for rk, fk in SRC[g].items()}})  # the title carries the date
data = {"format": "neet-state.v1", "state": "TN", "year": 2025, "rank_label": "TN merit rank (state)", "close_label": "Last rank allotted",
        "rule": "Last rank allotted: the highest GRANK holding a seat per college + course + quota group + printed community / category in the Selection "
                "Committee's provisional allotment list of that round (interpreted from the candidate-wise list; later lists include retained seats). "
                "GQ / 7.5 % rows are by the candidate's community as printed - TN lists do not print the seat's category, so a row is never a seat-category closing rank. "
                "Each group's GRANK is from its own rank list (GQ, 7.5 % Govt school, Management Quota).",
        "info": "TN list candidate ki community chhaapti hai, seat ki category nahi",
        "rounds": [{"key": k, "label": lb, "title": f"Selection Committee, Tamil Nadu · {lb} · 2025", "source": files[ROUND_SRC[k]]["url"],
                    "dated": "printed " + files[ROUND_SRC[k]]["dated"]} for k, lb in ROUND.items()],
        "final_round": "R3", "quota_groups": groups, "printed_ranks": printed_ranks,
        "source": {"title": "Selection Committee, Tamil Nadu (DME) · MBBS/BDS 2025-26 provisional allotment lists", "url": "https://tnmedicalselection.net/",
                   "label": "Official Selection Committee (tnmedicalselection.net)", "files": list(files.values())},
        "domicile": {"text": "", "source": "https://tnmedicalselection.net/", "note": "Selection Committee's official 2025-26 prospectus"},
        "legend": "OC · BC · BCM · MBC&DNC · SC · SCA · ST = the candidate's community as printed by the Selection Committee",
        "quotas": sorted({r[2] for r in rows}), "rows": rows, "colleges": {c: {"official": n, "id": None, "mcc": None} for n, c in codes.items()},
        "categories": COMM + sorted({r[3] for r in rows} - set(COMM)),
        "validation": {"rows": len(rows), "candidate_rows_read": {fk: json.load(open(f"{CK}/{fk}.json"))["rows"] for fk, *_ in FILES}}}
with gzip.GzipFile(OUT, "wb", compresslevel=9, mtime=0) as gz:
    gz.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode())
print("rows", len(rows), "colleges", len(codes), "groups", [(g["key"], g["rounds"], len(g["categories"])) for g in groups])
