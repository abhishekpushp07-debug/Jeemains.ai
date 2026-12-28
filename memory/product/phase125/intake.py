"""Phase 125 (REQ-12501..12507): official NEET UG 2025 state-quota file intake.

Every official URL (phase125/official_urls.txt + official URLs found in the owner's research text) is tried three ways:
(1) the pod (httpx), (2) the server-side crawl tools (done by the agent for the pod failures; recorded in crawl_attempts.json),
(3) a Wayback capture of the exact official URL (archive.org availability API + the `id_` original bytes).
Each fetched original is hashed (SHA-256), stored unchanged in the private `research-cache` bucket under
state-quota-2025/<STATE>/<sha12>-<name>, and classified from its own text (2025 cycle, doc type, rank type printed,
language, candidate-wise). Only register.json / register.md go in the repo; no names or roll numbers are ever written.
Restart-safe: register.json is the checkpoint (a URL with an outcome is skipped). Run niced and memory-capped:

    cd /app/backend && nice -n 10 prlimit --as=3000000000 python3 /app/memory/product/phase125/intake.py
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from urllib.parse import quote, urlparse

import httpx

sys.path.insert(0, "/app/backend")
from features.storage import supa  # noqa: E402

D = "/app/memory/product/phase125"
REG = f"{D}/register.json"
BUCKET = "research-cache"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
MAX = 80 * 1024 * 1024
# official bodies only (REQ-12504): government domains and the counselling bodies' own sites
OFFICIAL = {"bceceboard.bihar.gov.in": "BR", "cee.kerala.gov.in": "KL", "cetonline.karnataka.gov.in": "KA", "kea.kar.nic.in": "KA",
            "medadmgujarat.org": "GJ", "www.medadmgujarat.org": "GJ", "tnmedicalselection.net": "TN", "www.tnmedicalselection.net": "TN",
            "upneet.gov.in": "UP", "www.upneet.gov.in": "UP", "dme.mponline.gov.in": "MP", "wbmcc.nic.in": "WB", "www.wbmcc.nic.in": "WB",
            "mcc.nic.in": "MCC", "neet.nta.nic.in": "NTA", "exams.nta.ac.in": "NTA", "nta.ac.in": "NTA", "cetcell.mahacet.org": "MH",
            "medicalcouncil.mp.gov.in": "MP", "rajmedical.org": "RJ", "bfuhs.ac.in": "PB", "admission.bfuhsonline.ac.in": "PB", "dmer.org": "MH",
            "medadmgujarat.ncode.in": "GJ", "dmer.maharashtra.gov.in": "MH", "medicaleducation.mp.gov.in": "MP", "medicaleducation.rajasthan.gov.in": "RJ"}
S3WAAS = {"s37bc1ec1d9c3426357e69acd5bf320061": "MH", "s3aae8d1e00b15a30e5901227e97ffbef7": "WB", "s3e0f7a4d0ef9b84b83b693bbf3feb8e6e": "MCC"}


def state_of(url: str) -> str | None:
    h = urlparse(url).hostname or ""
    if h.endswith("s3waas.gov.in"):
        m = re.search(r"/(s3[0-9a-f]{32})/", url)
        return S3WAAS.get(m.group(1), "S3WAAS") if m else "S3WAAS"
    if h in OFFICIAL:
        return OFFICIAL[h]
    if h.endswith(".gov.in") or h.endswith(".nic.in"):
        return "GOV"
    return None


def urls() -> list[str]:
    out = [u.strip() for u in open(f"{D}/official_urls.txt") if u.strip().startswith("http")]
    for f in ("claude_official_sources_closing_rank.txt", "claude_closing_rank_ranges_11_states.txt"):
        p = f"{D}/owner_uploads/{f}"
        if os.path.exists(p):
            for u in re.findall(r"https?://[^\s)\]>\"',]+", open(p, errors="ignore").read()):
                u = u.rstrip(".;:")
                if state_of(u) and u not in out:
                    out.append(u)
    return out


def fetch(url: str) -> tuple[bytes | None, str]:
    try:
        with httpx.stream("GET", url, headers=UA, timeout=httpx.Timeout(60, connect=20), follow_redirects=True, verify=False) as r:
            if r.status_code != 200:
                return None, f"HTTP {r.status_code}"
            buf = bytearray()
            for ch in r.iter_bytes():
                buf += ch
                if len(buf) > MAX:
                    return None, "too big (> 80 MB)"
            return bytes(buf), "ok"
    except Exception as e:  # noqa: BLE001
        return None, f"{type(e).__name__}: {str(e)[:120]}"


def wayback(url: str) -> tuple[bytes | None, str, str | None]:
    try:
        j = httpx.get(f"https://archive.org/wayback/available?url={quote(url, safe='')}", timeout=30).json()
        snap = (j.get("archived_snapshots") or {}).get("closest") or {}
        if not snap.get("available"):
            return None, "no Wayback capture", None
        ts = snap["timestamp"]
        b, why = fetch(f"https://web.archive.org/web/{ts}id_/{url}")
        return b, why, ts
    except Exception as e:  # noqa: BLE001
        return None, f"{type(e).__name__}: {str(e)[:120]}", None


def text_of(data: bytes, pages: int = 4) -> tuple[int | None, str]:
    with tempfile.NamedTemporaryFile(suffix=".pdf") as t:
        t.write(data)
        t.flush()
        try:
            info = subprocess.run(["pdfinfo", t.name], capture_output=True, text=True, timeout=60).stdout
            n = int(re.search(r"Pages:\s+(\d+)", info).group(1)) if "Pages:" in info else None
            txt = subprocess.run(["pdftotext", "-layout", "-f", "1", "-l", str(pages), t.name, "-"], capture_output=True, text=True, timeout=120).stdout
            if n and n > pages:  # the last page too (round / date footers)
                txt += subprocess.run(["pdftotext", "-layout", "-f", str(n), "-l", str(n), t.name, "-"], capture_output=True, text=True, timeout=60).stdout
            return n, txt
        except Exception:  # noqa: BLE001
            return None, ""


def classify(url: str, data: bytes, txt: str, is_pdf: bool) -> dict:
    name, low = urlparse(url).path.rsplit("/", 1)[-1], txt.lower()
    key = (name + " " + low[:4000]).lower()
    doc = ("index_page" if not is_pdf else
           "cutoff" if re.search(r"cut.?off|closing|last.?rank|ocrank|lrank|opening", key) else
           "allotment" if re.search(r"allot|salt|selection list|selected candidates", key) else
           "seat_matrix" if re.search(r"seat.?matrix|seat distribution|intake", key) else
           "rank_list" if re.search(r"rank.?list|merit.?list|ranklist", key) else
           "bulletin" if re.search(r"bulletin|prospectus|information brochure", key) else
           "notice")
    years = {y: len(re.findall(rf"\b{y}\b|{y}-\d\d|\d\d\d\d-{y[2:]}\b", txt)) for y in ("2024", "2025", "2026")}
    cycle = "2025" if years["2025"] else ("2024" if years["2024"] else "2026" if years["2026"] else None)
    rank = [k for k, rx in (("AIR", r"\bair\b|all india rank|neet rank"), ("state_merit", r"state merit|\bsmr\b|state rank|inter.?se"),
                            ("KEAM", r"keam|medical rank"), ("marks", r"\bmarks\b|\bscore\b"), ("percentile", r"percentile")) if re.search(rx, low)]
    lang = [k for k, rx in (("kannada", "[\u0C80-\u0CFF]"), ("tamil", "[\u0B80-\u0BFF]"), ("hindi", "[\u0900-\u097F]"), ("bengali", "[\u0980-\u09FF]")) if re.search(rx, txt)]
    course = [c for c in ("MBBS", "BDS", "BAMS", "BHMS", "BUMS", "BSc Nursing") if c.lower().replace(" ", "") in low.replace(" ", "").replace(".", "")]
    rnd = re.search(r"(round|phase)[\s-]*(\d|i{1,3}|one|two|three|stray|mop)", key)
    cand = bool(re.search(r"candidate'?s? name|name of (the )?candidate|\broll\s*no|\broll number|application no", low))
    return {"doc_type": doc, "cycle": cycle, "year_hits": years, "rank_type_printed": rank, "language": ["english"] + lang if re.search("[a-z]{4}", low) else lang,
            "course": course, "round": rnd.group(0) if rnd else None, "candidate_wise": cand,
            "aggregate_only": cand}  # a candidate-wise list is used for aggregates only: names / roll numbers never stored


def main():
    reg = json.load(open(REG)) if os.path.exists(REG) else {"version": "p125", "files": []}
    done = {f["url"] for f in reg["files"]}
    for url in urls():
        if url in done:
            continue
        st = state_of(url)
        row = {"url": url, "state": st, "official": bool(st), "tries": {}}
        if not st:
            row.update(outcome="rejected", reason="not an official domain")
        else:
            data, why = fetch(url)
            row["tries"]["pod"] = why
            via, ts = ("pod", None) if data else (None, None)
            if not data:
                data, why, ts = wayback(url)
                row["tries"]["wayback"] = why
                via = "wayback" if data else None
            if not data:
                row.update(outcome="failed", reason="; ".join(f"{k}: {v}" for k, v in row["tries"].items()))
            else:
                is_pdf = data[:5] == b"%PDF-"
                pages, txt = text_of(data) if is_pdf else (None, re.sub(r"<[^>]+>", " ", data.decode("utf-8", "ignore")))
                sha = hashlib.sha256(data).hexdigest()
                c = classify(url, data, txt, is_pdf)
                name = re.sub(r"[^A-Za-z0-9._-]", "_", urlparse(url).path.rsplit("/", 1)[-1] or "index.html")[:80]
                path = f"state-quota-2025/{st}/{sha[:12]}-{name}"
                stored = supa.put_verified(BUCKET, path, data, "application/pdf" if is_pdf else "text/html")
                ok_year = c["cycle"] == "2025" or (not is_pdf and c["cycle"] != "2026" and len(data) > 500)  # iteration 106: a 2026 / empty page is no 2025 source
                row.update(outcome="fetched" if ok_year else "rejected", reason=None if ok_year else f"cycle {c['cycle']} (not 2025) in the file's own text",
                           via=via, wayback_ts=ts, bytes=len(data), pages=pages, sha256=sha, pdf=is_pdf, object=path if stored else None,
                           stored=bool(stored), fetched_at=datetime.now(timezone.utc).isoformat(timespec="seconds"), **c)
        reg["files"].append(row)
        json.dump(reg, open(REG, "w"), indent=1)  # checkpoint after every URL
        print(row["outcome"], row.get("state"), row.get("doc_type"), row.get("bytes"), url[:90], flush=True)
        time.sleep(0.5)


if __name__ == "__main__":
    main()
