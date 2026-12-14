"""Pockets 1.1.16 and 1.1.17: who may take each MCC seat, and the colleges MCC lists but does not allot.

Quotas (words.py) go to wc_college_quotas with their plain words, who may take them and the tool group, each traced to
MCC's information bulletin. Notes go to wc_college_notes: AFMC Pune (MCC only registers; AFMC itself selects) and the
fee/bond rule. A record changed later keeps its old text in `before`. Nothing is deleted.
"""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from fees import BULLETIN  # noqa: E402
from words import QUOTAS  # noqa: E402

NOTES = [
    {"_id": "MCC:AFMC", "title": "Armed Forces Medical College, Pune",
     "text": "MCC only registers candidates for AFMC. The list of registered candidates is sent to AFMC, which selects on its own. "
             "AFMC's seats are not in MCC's allotment lists, so they have no closing rank here.",
     "source": {**BULLETIN, "pages": "43 (Chapter 12)"}},
    {"_id": "MCC:FEES", "title": "Fees, stipend and bond",
     "text": "MCC says the fee, stipend and bond details are given by the colleges and MCC takes no responsibility for them. "
             "Witcircle shows a fee only where MCC's portal publishes it, with its year; otherwise 'not published'.",
     "source": BULLETIN},
]


def put(col, _id, rec, now):
    have = col.find_one({"_id": _id})
    upd = {"$set": {**rec, "seen_at": now}}
    changed = {k: have[k] for k in rec if have and k in have and have[k] != rec[k]}
    if changed:
        upd["$push"] = {"before": {**changed, "seen_at": have.get("seen_at")}}
    col.update_one({"_id": _id}, upd, upsert=True)


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    for words, (code, plain, open_to, kind) in QUOTAS.items():
        put(d.wc_college_quotas, f"MCC:{code}", {"authority": "MCC", "code": code, "plain": plain, "open_to": open_to, "kind": kind,
                                                 "mcc_words": words, "source": BULLETIN}, now)
    for n in NOTES:
        put(d.wc_college_notes, n["_id"], {k: v for k, v in n.items() if k != "_id"} | {"authority": "MCC"}, now)
    print("quotas", d.wc_college_quotas.count_documents({"authority": "MCC"}), "notes", d.wc_college_notes.count_documents({"authority": "MCC"}))


if __name__ == "__main__":
    main()
