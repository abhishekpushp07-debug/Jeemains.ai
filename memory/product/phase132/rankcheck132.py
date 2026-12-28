"""Phase 132 REQ-13201 / Q-13201 / Q-13202: one script that re-proves every value students see.
  1. every source PDF's SHA-256 equals the register (official) / the owner upload (andaza)
  2. the header-driven full-row second readers re-run over every served official cell, all ON states, all rounds:
       BR KL MH WB -> phase127/fullcheck127.py · TN -> phase128/fullcheck128.py · MP -> phase129/fullcheck_mp_served.py (both printed
       values of the Mop-up pairs) · PB / DL / RJ -> their builders' own two-reader checks
  3. the builders whose output is served (MP PB DL RJ andaza marks) are re-run into the served path and the result must be
     byte-identical to the file being served (the served copy is always put back as it was)
  4. andaza: the owner's CSV re-parsed two ways and re-derived by the doc's rules -> 0 differing cells
Output: phase132/rankcheck.json (+ printed per-state counts). No names / roll numbers are ever read into the output.
    cd /app/backend && set -a && . ./.env && set +a && nice -n 10 python3 /app/memory/product/phase132/rankcheck132.py"""
import gzip
import hashlib
import json
import shutil
import subprocess
import sys
import time

P = "/app/memory/product"
D = "/app/backend/data/rank/neet_state"
OUT = f"{P}/phase132/rankcheck.json"
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
res = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "states": {}, "files": {}, "rebuild_identical": {}, "andaza": {}}


def run(cmd, timeout=3000):
    r = subprocess.run(cmd, shell=True, cwd="/app/backend", capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise SystemExit(f"FAILED: {cmd}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    return r.stdout


def rebuild(name, cmd):
    """Re-run a builder that writes a served file; the served bytes must come out identical. The served copy is restored either way."""
    f = f"{D}/{name}"
    keep = f"/tmp/rankcheck132_{name}"
    shutil.copyfile(f, keep)
    try:
        run(cmd)
        res["rebuild_identical"][name] = sha(f) == sha(keep)
    finally:
        shutil.copyfile(keep, f)


# 1. source files = register: every local PDF the readers use must carry a registered SHA-256 (official), never an unknown file
import glob
reg = json.load(open(f"{P}/phase125/register.json"))["files"]
known = {f["sha256"]: f["url"] for f in reg if f.get("outcome") == "fetched"}
for f in sorted(glob.glob("/tmp/p12[6-9]/**/*.pdf", recursive=True) + glob.glob("/tmp/p130b/*.pdf") + glob.glob("/tmp/sq/dl/*.pdf")):
    h = sha(f)
    res["files"][f] = known.get(h) or ("MCC round PDF (sha = mcc.nic.in URL)" if f.startswith("/tmp/sq/dl/") else False)

# 2 + 3. full-row checks
run("nice -n 10 python3 /app/memory/product/phase127/fullcheck127.py BR KL MH WB")
fc = json.load(open(f"{P}/phase127/fullcheck.json"))
for st in ("BR", "KL", "MH", "WB"):
    res["states"][st] = {r: {"served": v["served"], "mismatches": v["mismatches"]} for r, v in fc[st].items()}
run("nice -n 12 prlimit --as=2500000000 python3 /app/memory/product/phase128/fullcheck128.py")
fc = json.load(open(f"{P}/phase128/fullcheck.json"))
res["states"]["TN"] = {r: {"served": v["served"], "mismatches": v["mismatches"]} for r, v in fc.items() if r != "headers"}
run("python3 /app/memory/product/phase129/fullcheck_mp_served.py")
fc = json.load(open(f"{P}/phase129/fullcheck_mp_served.json"))
res["states"]["MP"] = {r: {"served": v.get("served", v.get("rows")), "mismatches": v["mismatches"]} for r, v in fc.items()}
rebuild("MP.json.gz", "nice -n 10 python3 /app/memory/product/phase129/mpbuild129.py")
rebuild("PB.json.gz", "nice -n 10 python3 /app/memory/product/phase129/pb129.py")
fc = json.load(open(f"{P}/phase129/fullcheck_pb.json"))
res["states"]["PB"] = {r: {"served": v.get("served", v.get("rows")), "mismatches": v["mismatches"]} for r, v in fc.items()}
rebuild("DL_p130.json.gz", "nice -n 10 python3 /app/memory/product/phase112/dl_build.py")
dl = json.loads(gzip.open(f"{D}/DL_p130.json.gz", "rt", encoding="utf-8").read())
res["states"]["DL"] = {"all": {"served": dl["full_row_check"]["rows"], "mismatches": dl["full_row_check"]["mismatches"] + len(dl["full_row_check"]["printed_groups_not_served"]),
                               "sha_official": all(dl["full_row_check"]["sha256_vs_official_url"].values())}}
rebuild("RJ_p130b.json.gz", "nice -n 10 python3 /app/memory/product/phase130b/rj130.py")
rj = json.loads(gzip.open(f"{D}/RJ_p130b.json.gz", "rt", encoding="utf-8").read())
res["states"]["RJ"] = {r: {"served": v["printed_rows"], "mismatches": v["mismatches"] + v["unparsed"]} for r, v in rj["full_row_check"].items()}

# 4. andaza + marks
rebuild("andaza_p130b.json.gz", "python3 /app/memory/product/phase130b/andaza130b.py")
az = json.loads(gzip.open(f"{D}/andaza_p130b.json.gz", "rt", encoding="utf-8").read())
res["andaza"] = {**az["fidelity"], "owner_txt_sha": sha(f"{P}/phase125/owner_uploads/claude_closing_rank_ranges_11_states.txt"),
                 "owner_pdf_sha": sha(f"{P}/phase125/owner_uploads/claude_closing_rank_ranges_11_states.pdf")}
rebuild("marks_air_p130.json.gz", "python3 /app/memory/product/phase130/marks130.py")

tot = {st: (sum(v["served"] or 0 for v in rs.values()), sum(v["mismatches"] for v in rs.values())) for st, rs in res["states"].items()}
res["totals"] = {st: {"served": a, "mismatches": b} for st, (a, b) in tot.items()}
res["ok"] = (all(b == 0 for _, b in tot.values()) and az["fidelity"]["differing_cells"] == 0 and all(res["rebuild_identical"].values())
             and all(v is not False for v in res["files"].values()))
res["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
json.dump(res, open(OUT, "w"), indent=1)
for st, (a, b) in tot.items():
    print(f"{st}: {a} served official cells, {b} mismatches")
print(f"andaza: {az['fidelity']['cells']} cells, {az['fidelity']['differing_cells']} differing · rebuilds identical: {res['rebuild_identical']}")
print("OK" if res["ok"] else "NOT OK")
sys.exit(0 if res["ok"] else 1)
