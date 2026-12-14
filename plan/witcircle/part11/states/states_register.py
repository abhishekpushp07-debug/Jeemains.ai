"""Phase 1.2 pocket 1 (and 1.3 pockets 2, 15-17): the 36 register, every state and UT with who counsels its own seats.

For each: the counselling authority, its official website (checked to answer on 13 Dec 2026, or confirmed by the
authority's own notices where the site does not answer from this server), whether it has medical colleges of its own,
and whether it also gets Central Pool seats from the Health Ministry (MoHFW letters of 31 Jul 2025 and Aug 2026, kept).

Coverage notes (wc_college_notes, counted by the "36 covered" gate only with an official source):
  - Ladakh and Lakshadweep: no medical college; Central Pool seats, nominated by the UT (kind "no-data").
  - Delhi: its 85% seats are MCC's Delhi University and IP University quotas, already in MCC's build (kind "in-mcc").
Written to wc_college_authorities; a changed row keeps its old values in `before`. Nothing is deleted.
"""
import datetime as dt
import hashlib
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
from docs import CACHE, STORAGE, db, storage_key  # noqa: E402
from rules import put  # noqa: E402

POOL_2026 = {"name": "MoHFW: Central Pool MBBS & BDS seats, allocation for 2026-27 (No. U.14014/16/2022-ME-II Part (2), Aug 2026), copy on Arunachal DHTE's site",
             "url": "https://apdhte.nic.in/JEE/JEE_26/Seats/MBBS_GOI.pdf"}
POOL_2025 = {"name": "MoHFW: Central Pool MBBS & BDS seats, allocation for 2025-26 (No. U.14014/16/2022-ME-II, 31 Jul 2025)",
             "url": "https://www.mohfw-dohfw.gov.in/static/uploads/2025/10/753e447aab92793321b6e04523e54549.pdf"}
POOL = {"Arunachal Pradesh", "Tripura", "Meghalaya", "Ladakh", "Nagaland", "Sikkim", "Lakshadweep", "Andaman and Nicobar Islands", "Mizoram"}

# state: (authority, official website, has medical colleges of its own)
REGISTER = {
    "Andhra Pradesh": ("Dr. NTR University of Health Sciences (NTRUHS)", "https://drntr.uhsap.in/", True),
    "Arunachal Pradesh": ("Directorate of Higher & Technical Education (DHTE), Arunachal Pradesh", "https://apdhte.nic.in/", True),
    "Assam": ("Directorate of Medical Education (DME), Assam", "https://dme.assam.gov.in/", True),
    "Bihar": ("Bihar Combined Entrance Competitive Examination Board (BCECEB)", "https://bceceboard.bihar.gov.in/", True),
    "Chhattisgarh": ("Commissionerate / Directorate of Medical Education, Chhattisgarh", "https://cgdme.in/", True),
    "Goa": ("Directorate of Technical Education (DTE), Goa", "https://dte.goa.gov.in/", True),
    "Gujarat": ("Admission Committee for Professional Medical Educational Courses (ACPMEC)", "https://www.medadmgujarat.org/", True),
    "Haryana": ("Pt. B.D. Sharma University of Health Sciences (UHSR), Rohtak", "https://uhsrugcounselling.com/", True),
    "Himachal Pradesh": ("Atal Medical and Research University (AMRU)", "https://amruhp.ac.in/", True),
    "Jharkhand": ("Jharkhand Combined Entrance Competitive Examination Board (JCECEB)", "https://jceceb.jharkhand.gov.in/", True),
    "Karnataka": ("Karnataka Examinations Authority (KEA)", "https://cetonline.karnataka.gov.in/kea/", True),
    "Kerala": ("Commissioner for Entrance Examinations (CEE), Kerala", "https://cee.kerala.gov.in/", True),
    "Madhya Pradesh": ("Directorate of Medical Education (DME), Madhya Pradesh", "https://dme.mponline.gov.in/", True),
    "Maharashtra": ("State Common Entrance Test Cell, Maharashtra", "https://cetcell.mahacet.org/", True),
    "Manipur": ("Directorate of Health Services / Directorate of Technical Education, Manipur", "https://manipurhealthdirectorate.mn.gov.in/", True),
    "Meghalaya": ("Department of Health & Family Welfare, Meghalaya", "https://meghealth.gov.in/", True),
    "Mizoram": ("Directorate of Higher & Technical Education (DHTE), Mizoram", "https://dhte.mizoram.gov.in/", True),
    "Nagaland": ("Directorate of Technical Education (DTE), Nagaland", "https://dte.nagaland.gov.in/", True),
    "Odisha": ("Odisha Joint Entrance Examination (OJEE)", "https://ojee.nic.in/", True),
    "Punjab": ("Baba Farid University of Health Sciences (BFUHS), Faridkot", "https://bfuhs.ac.in/", True),
    "Rajasthan": ("Rajasthan NEET UG Medical & Dental Admission / Counselling Board", "https://rajugneet2025.com/", True),
    "Sikkim": ("Directorate of Technical Education / Health Department, Sikkim (state quota portal)", "https://statequota.sikkim.gov.in/", True),
    "Tamil Nadu": ("Selection Committee, Directorate of Medical Education, Tamil Nadu", "https://tnmedicalselection.net/", True),
    "Telangana": ("Kaloji Narayana Rao University of Health Sciences (KNRUHS)", "https://www.knruhs.telangana.gov.in/", True),
    "Tripura": ("Tripura Medical Counselling Committee (TRMCC), DME Tripura", "https://trmcc.admissions.nic.in/", True),
    "Uttar Pradesh": ("Directorate General of Medical Education & Training (DGME), Uttar Pradesh", "https://upneet.gov.in/", True),
    "Uttarakhand": ("H.N.B. Uttarakhand Medical Education University (HNBUMU)", "https://hnbumu.ac.in/", True),
    "West Bengal": ("West Bengal Medical Counselling Committee (WBMCC)", "https://wbmcc.nic.in/", True),
    "Andaman and Nicobar Islands": ("Department of Higher Education, A&N Islands (ANIIMS UT quota)", "https://collegeadmission.andaman.gov.in/", True),
    "Chandigarh": ("Government Medical College & Hospital, Sector 32 (UT Chandigarh pool)", "https://gmch.gov.in/", True),
    "Dadra and Nagar Haveli and Daman and Diu": ("NAMO Medical Education & Research Institute, Silvassa (UT quota)", "https://namomeriadmission.in/", True),
    "Delhi": ("Medical Counselling Committee (MCC): Delhi University and IP University 85% quotas", "https://mcc.nic.in/", True),
    "Jammu and Kashmir": ("J&K Board of Professional Entrance Examinations (JKBOPEE)", "https://www.jkbopee.gov.in/", True),
    "Ladakh": ("Health & Medical Education Department, UT Ladakh (Central Pool nominations)", "https://ladakh.gov.in/", False),
    "Lakshadweep": ("Directorate of Education, Lakshadweep (Central Pool nominations)", "https://lakshadweep.gov.in/", False),
    "Puducherry": ("Centralised Admission Committee (CENTAC), Puducherry", "https://www.centacpuducherry.in/", True),
}

NOTES = [
    {"_id": "STATE:Ladakh", "state": "Ladakh", "kind": "no-data", "title": "Ladakh: no medical college of its own",
     "text": "Ladakh has no medical college, so there are no state-quota rounds or closing ranks. Its students get MBBS and BDS seats "
             "from the Health Ministry's Central Pool: for 2026-27, 7 MBBS and 2 BDS seats, given on one NEET merit list by the UT's "
             "Health & Medical Education Department (applications on the Ladakh NIC portal).",
     "source": {"name": "UT Ladakh: H&ME Department issues revised guidelines for Central Pool MBBS/BDS seats (23 Sep 2026)",
                "url": "https://ladakh.gov.in/hme-department-issues-revised-guidelines-for-admission-to-central-pool-mbbs-bds-seats/"},
     "also": [POOL_2026, POOL_2025]},
    {"_id": "STATE:Lakshadweep", "state": "Lakshadweep", "kind": "no-data", "title": "Lakshadweep: no medical college of its own",
     "text": "Lakshadweep has no medical college, so there are no state-quota rounds or closing ranks. Seats reserved for Lakshadweep "
             "(MBBS, BDS, BAMS, BHMS) come from the Central Pool; the Directorate of Education invites applications from NEET-qualified "
             "candidates (2026-27: 8 to 14 Sep 2026).",
     "source": {"name": "Lakshadweep Directorate of Education: applications for MBBS, BDS, BAMS and BHMS seats reserved from Lakshadweep, 2026-27",
                "url": "https://cdn.s3waas.gov.in/s358238e9ae2dd305d79c2ebc8c1883422/uploads/2026/09/17888629356827.pdf"},
     "also": [POOL_2026, POOL_2025]},
    {"_id": "STATE:Delhi", "state": "Delhi", "kind": "in-mcc", "title": "Delhi: its own seats are counselled by MCC",
     "text": "Delhi's 85% seats in Delhi University and IP University colleges are allotted by MCC as the Delhi University (DU) and "
             "IP University (IP) quotas, for Delhi candidates under those universities' rules. Their closing ranks are in MCC's data "
             "and are shown to Delhi students exactly that way.",
     "source": {"name": "MCC Information Bulletin, NEET UG Counselling 2026", "url": "https://cdnbbsr.s3waas.gov.in/s3e0f7a4d0ef9b84b83b693bbf3feb8e6e/uploads/2026/08/20260801170630.pdf",
                "pages": "7"}},
]


def keep(d, _id: str, ref: dict, kind: str, year: int, authority: str = "MoHFW", data: bytes = None):
    """The official PDF itself, kept like MCC's (object storage + fingerprint)."""
    data = data or requests.get(ref["url"], timeout=120, headers={"User-Agent": "Mozilla/5.0 (Witcircle college data)"}).content
    assert data[:4] == b"%PDF", ref["url"]
    sha = hashlib.sha256(data).hexdigest()
    have = d.wc_college_docs.find_one({"_id": _id})
    if have and have["sha"] == sha:
        return
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / f"{sha}.pdf").write_bytes(data)
    path = f"witcircle/college/{'central' if authority == 'MoHFW' else authority.lower().replace(' ', '_')}/{year}/{sha}.pdf"
    up = requests.put(f"{STORAGE}/objects/{path}", headers={"X-Storage-Key": storage_key(), "Content-Type": "application/pdf"}, data=data, timeout=300)
    up.raise_for_status()
    upd = {"$set": {"authority": authority, "kind": kind, "year": year, "name": ref["name"], "url": ref["url"], "sha": sha, "bytes": len(data),
                    "path": up.json().get("path", path), "taken_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    **({"via": ref["via"]} if ref.get("via") else {})}}  # an Internet Archive copy of the official file
    if have:
        upd["$push"] = {"before": {k: have.get(k) for k in ("url", "sha", "bytes", "taken_at", "path")}}
    d.wc_college_docs.update_one({"_id": _id}, upd, upsert=True)


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    assert len(REGISTER) == 36
    keep(d, "mohfw_2026_CENTRAL_POOL", POOL_2026, "central_pool", 2026)
    keep(d, "mohfw_2025_CENTRAL_POOL", POOL_2025, "central_pool", 2025)
    for state, (authority, site, colleges) in REGISTER.items():
        put(d.wc_college_authorities, state, {"state": state, "authority": authority, "site": site, "has_colleges": colleges,
                                              "central_pool": state in POOL, "central_pool_source": [POOL_2026, POOL_2025] if state in POOL else []}, now)
    for n in NOTES:
        put(d.wc_college_notes, n["_id"], {k: v for k, v in n.items() if k != "_id"}, now)
    print("register", d.wc_college_authorities.count_documents({}), "notes", d.wc_college_notes.count_documents({"state": {"$exists": True}}),
          "central pool letters", d.wc_college_docs.count_documents({"kind": "central_pool"}))


if __name__ == "__main__":
    main()
