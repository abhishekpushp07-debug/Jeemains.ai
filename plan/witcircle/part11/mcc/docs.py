"""Pocket 1.1.2: a safe copy of every MCC UG result used for closing ranks (2024-2026).

The documents are chosen by hand from register.json (pocket 1.1.1): for each round MCC ran, its final result, or where
MCC published only a provisional result and revisions, the latest revision (labelled so). Each PDF is downloaded, kept
in object storage under its SHA-256 and listed in Mongo `wc_college_docs` with its link, title, size, round and the
date it was taken. A document already kept (same link and fingerprint) is left alone; nothing is ever removed.
A local copy stays in /tmp/wc_mcc/docs for reading (taken again from storage or MCC if /tmp is wiped).
"""
import datetime as dt
import hashlib
import os
import sys
from pathlib import Path

import requests
from dotenv import dotenv_values
from pymongo import MongoClient

ENV = dotenv_values("/app/backend/.env")
CDN = "https://cdnbbsr.s3waas.gov.in/s3e0f7a4d0ef9b84b83b693bbf3feb8e6e/uploads/"
CACHE = Path("/tmp/wc_mcc/docs")
H = {"User-Agent": "Mozilla/5.0 (Witcircle college data)"}
STORAGE = (ENV.get("INTEGRATION_PROXY_URL") or os.environ.get("INTEGRATION_PROXY_URL") or "https://integrations.emergentagent.com").rstrip("/") + "/objstore/api/v1/storage"

# (year, round code, round name as MCC calls it, version, path under uploads/)
DOCS = [
    (2024, "R1", "Round 1", "final", "2024/08/2024082536.pdf"),
    (2024, "R2", "Round 2", "final", "2024/09/2024092017.pdf"),
    (2024, "R3", "Round 3", "final", "2024/10/FinalAllotmentStatusUG_R3_111024_Com_compressed.pdf"),
    (2024, "STRAY", "Stray Vacancy Round", "final", "2024/10/2024103043.pdf"),
    (2024, "SPECIAL_STRAY", "Special Stray Vacancy Round", "final", "2024/11/2024112362.pdf"),
    (2024, "SPECIAL_STRAY_2", "Special Stray Vacancy Round II", "final", "2024/12/2024121323.pdf"),
    (2024, "SPECIAL_STRAY_3", "Special Stray Round III", "result", "2024/12/2024122566.pdf"),
    (2025, "R1", "Round 1", "final", "2025/08/20250813289226788.pdf"),
    (2025, "R2", "Round 2", "final", "2025/09/202509182057444522.pdf"),
    (2025, "R3", "Round 3", "final", "2025/10/202510231856675154.pdf"),
    (2025, "STRAY", "Stray Vacancy Round", "final", "2025/11/2025111596488171.pdf"),
    (2025, "SPECIAL_STRAY", "Special Stray Round", "final", "2025/12/202512231822103663.pdf"),
    (2025, "R5", "Round 5 (BDS / B.Sc Nursing)", "final", "2026/01/202601031185987538.pdf"),
    (2026, "R1", "Round 1", "revised provisional II (24.08.2026), the latest MCC published", "2026/08/20260824777992744.pdf"),
    (2026, "R2", "Round 2", "revised provisional (12.09.2026), the latest MCC published", "2026/09/20260912719380471.pdf"),
    (2026, "R3", "Round 3", "final", "2026/10/202610011801857474.pdf"),
    (2026, "STRAY", "Stray Vacancy Round", "final", "2026/10/202610201457709919.pdf"),
    (2026, "SPECIAL_STRAY_R5", "Special Stray Round (MBBS) and Round 5 (BDS / B.Sc Nursing)", "final", "2026/11/20261106180438958.pdf"),
    (2026, "R6", "Round 6 (BDS / B.Sc Nursing)", "final", "2026/11/202611201307325403.pdf"),
]

# Pocket 1.1.13: each year's Round 1 seat matrices (state, college type, college, quota, course, category, seats).
SEATS = [
    (2024, "SM_AIQ_MBBS", "Final seat matrix, All India quota except central universities (MBBS)", "2024/08/2024081616.pdf"),
    (2024, "SM_AIQ_BDS", "Final seat matrix, All India quota except central universities (BDS)", "2024/08/2024081689.pdf"),
    (2024, "SM_AIIMS", "Final seat matrix, AIIMS (MBBS)", "2024/08/2024081631.pdf"),
    (2024, "SM_JIPMER", "Final seat matrix, JIPMER (MBBS)", "2024/08/20240816100.pdf"),
    (2024, "SM_CU_MBBS", "Final seat matrix, central universities (MBBS)", "2024/08/2024081664.pdf"),
    (2024, "SM_CU_BDS", "Final seat matrix, central universities (BDS)", "2024/08/2024081739.pdf"),
    (2024, "SM_DEEMED_MBBS", "Final seat matrix, deemed universities (MBBS)", "2024/08/2024081646.pdf"),
    (2024, "SM_DEEMED_BDS", "Final seat matrix, deemed universities (BDS)", "2024/08/2024081648.pdf"),
    (2024, "SM_ESIC", "Final seat matrix, ESIC insured persons (MBBS and BDS)", "2024/08/2024081718.pdf"),
    (2024, "SM_BSCN", "Final seat matrix, B.Sc Nursing", "2024/08/2024081613.pdf"),
    (2025, "SM_AIQ", "Final seat matrix, All India quota except central universities (MBBS and BDS)", "2025/07/2025080440.pdf"),
    (2025, "SM_AIIMS_BHU_JIPMER", "Final seat matrix, AIIMS / BHU / JIPMER (MBBS and BDS)", "2025/07/2025072378.pdf"),
    (2025, "SM_CU", "Final seat matrix, central universities DU / IP / BHU / Jamia / AMU (MBBS and BDS)", "2025/07/2025072341.pdf"),
    (2025, "SM_DEEMED", "Final seat matrix, deemed universities (MBBS and BDS)", "2025/07/2025072244.pdf"),
    (2025, "SM_ESIC", "Final seat matrix, ESIC insured persons (MBBS and BDS)", "2025/07/2025072276.pdf"),
    (2025, "SM_BSCN", "Final seat matrix, B.Sc Nursing", "2025/07/2025072473.pdf"),
    (2026, "SM_ALL", "Seat matrix, Round 1 (MBBS, BDS and B.Sc Nursing)", "2026/08/202608071226580477.pdf"),
]
# Pocket 1.1.7: MCC's list of admitted candidates up to Round 3 of 2026, the one 2026 list with college codes.
OTHER = [(2026, "JOINED_R3", "Admitted / joined candidates up to Round 3", "2026/10/20261011609899435.pdf", "joined")]


def db():
    return MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]


def storage_key() -> str:
    r = requests.post(f"{STORAGE}/init", json={"emergent_key": ENV.get("EMERGENT_LLM_KEY") or os.environ["EMERGENT_LLM_KEY"]}, timeout=30)
    r.raise_for_status()
    return r.json()["storage_key"]


def fetch(url: str) -> bytes:
    # MCC's CDN serves large files reliably in 4 MB ranges.
    head = requests.get(url, headers={**H, "Range": "bytes=0-0"}, timeout=60)
    total = int(head.headers.get("Content-Range", "/0").split("/")[-1] or 0)
    if not total:
        r = requests.get(url, headers=H, timeout=300)
        r.raise_for_status()
        return r.content
    parts, step = [], 4 << 20
    for start in range(0, total, step):
        r = requests.get(url, headers={**H, "Range": f"bytes={start}-{min(total, start + step) - 1}"}, timeout=300)
        r.raise_for_status()
        parts.append(r.content)
    data = b"".join(parts)
    assert len(data) == total, (url, len(data), total)
    return data


def local(doc: dict) -> Path:
    """The document's bytes on this machine: the cache, else storage, else MCC (same fingerprint either way)."""
    p = CACHE / f"{doc['sha']}.pdf"
    if p.exists():
        return p
    CACHE.mkdir(parents=True, exist_ok=True)
    try:
        r = requests.get(f"{STORAGE}/objects/{doc['path']}", headers={"X-Storage-Key": storage_key()}, timeout=300)
        r.raise_for_status()
        data = r.content
    except Exception:
        data = fetch(doc["url"])
    assert hashlib.sha256(data).hexdigest() == doc["sha"], doc["_id"]
    p.write_bytes(data)
    return p


def main():
    col = db().wc_college_docs
    key = None
    CACHE.mkdir(parents=True, exist_ok=True)
    every = [(*d, "result") for d in DOCS] + [(y, c, n, "final", rel, "seats") for y, c, n, rel in SEATS] + [(y, c, n, "final", rel, k) for y, c, n, rel, k in OTHER]
    for year, code, name, version, rel, kind in every:
        _id = f"mcc_{year}_{code}"
        url = CDN + rel
        have = col.find_one({"_id": _id})
        if have and have["url"] == url and (CACHE / f"{have['sha']}.pdf").exists():
            print("kept", _id, have["bytes"])
            continue
        data = fetch(url)
        sha = hashlib.sha256(data).hexdigest()
        (CACHE / f"{sha}.pdf").write_bytes(data)
        if have and have["url"] == url and have["sha"] == sha:
            print("kept (cache refilled)", _id)
            continue
        if have:  # MCC changed the file under the same round: the old one stays on record
            col.update_one({"_id": _id}, {"$push": {"before": {k: have[k] for k in ("url", "sha", "bytes", "taken_at", "path")}}})
        key = key or storage_key()
        path = f"witcircle/college/mcc/{year}/{sha}.pdf"
        r = requests.put(f"{STORAGE}/objects/{path}", headers={"X-Storage-Key": key, "Content-Type": "application/pdf"}, data=data, timeout=300)
        r.raise_for_status()
        col.update_one({"_id": _id}, {"$set": {
            "authority": "MCC", "kind": kind, "year": year, "round": code, "round_name": name, "version": version, "url": url, "sha": sha,
            "bytes": len(data), "path": r.json().get("path", path), "taken_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        }}, upsert=True)
        print("taken", _id, len(data))
    print(col.count_documents({"authority": "MCC"}), "MCC documents kept")


if __name__ == "__main__":
    sys.exit(main())
