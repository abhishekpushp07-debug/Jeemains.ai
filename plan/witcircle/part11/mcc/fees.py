"""Pockets 1.1.14 and 1.1.15: fees and bonds, only as MCC's own portal gives them (2026), never from elsewhere.

MCC's "View Institute Profile" page (mcc.admissions.nic.in) lists every college it counsels with its college fee,
hostel fee and bond status. Its information bulletin (2026, pages 9 and 52) says this information is provided by the
colleges and MCC takes no responsibility for it. So, per college and year:
  - a fee MCC marks "Not Available" is kept as "not published" (nothing is filled in from elsewhere);
  - a bond document the college uploaded there is downloaded, fingerprinted and kept (storage + wc_college_docs, kind
    "bond"); its amounts are read later, twice, like every other number, and until then the tools show the document.
Written to wc_college_money (one record per college and year; a changed document keeps the old one in `before`).
"""
import datetime as dt
import hashlib
import re
import sys
import time
from html import unescape
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent))
from docs import CACHE, STORAGE, db, storage_key  # noqa: E402

BASE = "https://mcc.admissions.nic.in"
PAGE = BASE + "/Applicant/Report/ViewInstituteProfileDynamic.aspx?enc=b3y6S6rqn323+Rrps4aJmWq6uDzwcVyR2D994Iqx3miWKIwOHdAUl7I6zs1LI/bNHBuognKMJMYf4wgTJSa4VQ=="
P = "ctl00$ContentPlaceHolder1$"
YEAR = 2026
BULLETIN = {"name": "MCC Information Bulletin, NEET UG Counselling 2026", "pages": "9, 52",
            "url": "https://cdnbbsr.s3waas.gov.in/s3e0f7a4d0ef9b84b83b693bbf3feb8e6e/uploads/2026/08/20260801170630.pdf"}
NOTE = "MCC: fee, stipend and bond details are given by the colleges; MCC takes no responsibility for them."


def hidden(h: str) -> dict:
    return {m.group(1): unescape(m.group(2)) for m in re.finditer(r'<input type="hidden" name="([^"]+)" id="[^"]*" value="([^"]*)"', h)}


def listing(s: requests.Session) -> list:
    h = s.get(PAGE, timeout=60).text
    for target, extra in (("ddlInstType", {}), ("ddlInstitutes", {P + "ddlInstitutes": "All"})):
        f = hidden(h)
        f.update({"__EVENTTARGET": P + target, P + "ddlInstType": "All", **extra})
        h = s.post(PAGE, data=f, timeout=120).text
    f = hidden(h)
    f.update({"__EVENTTARGET": "", P + "ddlInstType": "All", P + "ddlInstitutes": "All", P + "ddlprogram": "All", P + "btnsubmit": "Submit"})
    h = s.post(PAGE, data=f, timeout=180).text
    out = []
    for r in re.findall(r"<tr[^>]*>([\s\S]*?)</tr>", h):
        code = re.search(r'_lblInstId">(\d+)<', r)
        if not code:
            continue
        status = {k: (re.search(k + r'"[^>]*>([^<]*)<', r) or [None, None])[1] for k in ("lblCF", "lblCS", "lblHF")}
        out.append({"code": code.group(1), "board": re.search(r'hdboardid" value="(\d+)"', r).group(1),
                    "name": unescape(re.search(r'_lblInstDescription">([^<]*)<', r).group(1)).strip(),
                    "bond": "lnkviewBond" in r, "college_fee": status["lblCF"], "fee_status": status["lblCS"], "hostel_fee": status["lblHF"]})
    return out


def shown(v):
    return "not published" if (v or "").strip().lower() in ("", "not available") else v.strip()


def main():
    d = db()
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data; official sources only)"
    rows = listing(s)
    print(len(rows), "colleges on MCC's portal,", sum(r["bond"] for r in rows), "with a bond document")
    key, now, taken = None, dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), 0
    for r in rows:
        bond = None
        if r["bond"]:
            url = f"{BASE}/Applicant/Handler/ViewInstituteProfileDynamic.ashx?boardId={r['board']}&InstituteId={r['code']}&Type=BM"
            got = s.get(url, timeout=120)
            kind = (got.headers.get("content-type") or "").split(";")[0]
            if got.ok and got.content and "html" not in kind:
                data, _id = got.content, f"mcc_{YEAR}_BOND_{r['code']}"
                sha = hashlib.sha256(data).hexdigest()
                have = d.wc_college_docs.find_one({"_id": _id})
                if not have or have["sha"] != sha:
                    ext = "pdf" if data[:4] == b"%PDF" else (kind.split("/")[-1] or "bin")
                    CACHE.mkdir(parents=True, exist_ok=True)
                    (CACHE / f"{sha}.{ext}").write_bytes(data)
                    key = key or storage_key()
                    path = f"witcircle/college/mcc/{YEAR}/bond/{sha}.{ext}"
                    up = requests.put(f"{STORAGE}/objects/{path}", headers={"X-Storage-Key": key, "Content-Type": kind or "application/octet-stream"}, data=data, timeout=300)
                    up.raise_for_status()
                    upd = {"$set": {"authority": "MCC", "kind": "bond", "year": YEAR, "college": r["code"], "url": url, "sha": sha, "bytes": len(data),
                                    "type": kind, "path": up.json().get("path", path), "taken_at": now}}
                    if have:
                        upd["$push"] = {"before": {k: have.get(k) for k in ("url", "sha", "bytes", "taken_at", "path")}}
                    d.wc_college_docs.update_one({"_id": _id}, upd, upsert=True)
                    taken += 1
                bond = {"doc": _id, "url": url, "type": kind}
            time.sleep(0.4)  # one request at a time, gently
        rec = {"code": r["code"], "year": YEAR, "authority": "MCC", "portal_name": r["name"], "college_fee": shown(r["college_fee"]),
               "fee_status": shown(r["fee_status"]), "hostel_fee": shown(r["hostel_fee"]), "bond": bond or "not published",
               "source": {"name": "MCC portal: View Institute Profile, NEET UG 2026", "url": PAGE}, "note": NOTE, "bulletin": BULLETIN, "seen_at": now}
        _id = f"MCC:{YEAR}:{r['code']}"
        have = d.wc_college_money.find_one({"_id": _id})
        upd = {"$set": rec}
        changed = {k: have[k] for k in ("college_fee", "hostel_fee", "bond") if have and have.get(k) != rec[k]}
        if changed:
            upd["$push"] = {"before": {**changed, "seen_at": have.get("seen_at")}}
        d.wc_college_money.update_one({"_id": _id}, upd, upsert=True)
    print("money records", d.wc_college_money.count_documents({"year": YEAR}), "bond documents newly kept", taken,
          "fees published", d.wc_college_money.count_documents({"year": YEAR, "college_fee": {"$ne": "not published"}}))


if __name__ == "__main__":
    main()
