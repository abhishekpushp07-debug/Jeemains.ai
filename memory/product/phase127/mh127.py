"""Phase 127 (REQ-12701/12703/12704/12707): Maharashtra every proven 2025 round, from State CET Cell's official provisional
selection lists (linked from its NEET-UG 2025 portal). The parse is P111's header-driven mh_parse.py (pdfplumber word
positions from each page's own header). Closing = the last (highest) AIR allotted per college + seat type in that round's list.
CAP Rounds 2-3 and Stray Round 1 list every seat holder (retained seats too); the later Govt./BDS strays list only that round's allotments.
R1 stays byte-equal (REQ-12704): its rows are copied from MH.json.gz unchanged. Output: MH_p127.json.gz (a NEW file, served
only once the P127 flag is on).
    cd /app/backend && python3 /app/memory/product/phase127/mh127.py
"""
import gzip
import json
import re

D = "/tmp/p127"
DATA = "/app/backend/data/rank/neet_state"
REG = {f["url"]: f for f in json.load(open("/app/memory/product/phase125/register.json"))["files"] if f["state"] == "MH" and f.get("stored")}
S3 = "https://statecetcell.s3.ap-south-1.amazonaws.com/Notifications_UG25/"
PORTAL = "https://medicalug2025.mahacet.org/NEET-UG-2025/login"
ROUNDS = [  # key, label, url, parsed file, printed title, printed date
    ("R2", "CAP Round 2", S3 + "SellList+R2-MBBS-BDS.pdf", "parsed_MH_2577090363b8-SellList_R2-MBBS-BDS.json", "PROVISIONAL SELECTION LIST ONLY FOR MBBS/BDS COURSES-CAP ROUND 2", "24/09/2025"),
    ("R3", "CAP Round 3", S3 + "SellList+3-MBBS-BDS.pdf.pdf", "parsed_MH_fe327e403564-SellList_3-MBBS-BDS.json", "PROVISIONAL SELECTION LIST ONLY FOR MBBS/BDS COURSES-CAP ROUND 3", "30/10/2025"),
    ("S1", "Stray Round 1", S3 + "SellList+R4-MBBS-BDS.pdf", "parsed_MH_e9ff169a1884-SellList_R4-MBBS-BDS.json", "PROVISIONAL SELECTION LIST ONLY FOR MBBS/BDS COURSES-STRAY CAP ROUND 1", "15/11/2025"),
    ("S2", "Stray Round 2 (Govt.)", S3 + "SellList+R5-MBBS-BDS.pdf", "parsed_MH_81f3e1989f56-SellList_R5-MBBS-BDS.json", "PROVISIONAL SELECTION LIST ONLY FOR MBBS/BDS COURSES IN GOVT./CORP/GOVT.AIDED INSTITUTES-STRAY CAP ROUND 2", "17/11/2025"),
    ("S3", "Stray Round 3 (Govt.)", "https://medicalug2025.mahacet.org/NEET-UG-2025/instructions-downloadFile/SelectionList%20R6-Web.pdf", "parsed_MH_7abf83276496-SelectionList_20R6-Web.json",
     "PROVISIONAL SELECTION LIST ONLY FOR MBBS/BDS COURSES IN GOVT./CORP/GOVT.AIDED INSTITUTES-STRAY CAP ROUND 3", "19/11/2025"),
    ("BS1", "BDS Special Stray 1", S3 + "SelectionList+R7.pdf", "parsed_MH_1c19d5cc5d0f-SelectionList_R7.json", "PROVISIONAL SELECTION LIST ONLY FOR BDS COURSES IN GOVT./CORP/GOVT.AIDED INSTITUTES-SPECIAL STRAY CAP ROUND 1", "26/12/2025"),
    ("BS2", "BDS Special Stray 2", S3 + "SellList+R8-BDS_ISS2.pdf", "parsed_MH_a416f8fc1a13-SellList_R8-BDS_ISS2.json", "PROVISIONAL SELECTION LIST ONLY FOR BDS COURSES IN GOVT./CORP/GOVT.AIDED INSTITUTES-SPECIAL STRAY CAP ROUND 2", "05/01/2026"),
    ("BS3", "BDS Special Stray 3", S3 + "SellList+R9-BDS_ISS3.pdf", "parsed_MH_8927efde3e1c-SellList_R9-BDS_ISS3.json", "PROVISIONAL SELECTION LIST ONLY FOR BDS COURSES IN GOVT./CORP/GOVT.AIDED INSTITUTES-SPECIAL STRAY CAP ROUND 3", "08/01/2026"),
]
MARK = re.compile(r"\s*\((EMD|EMR)\)")  # as P111: earmarking donor / receiver markers, not a seat type


def seat_of(s):
    return MARK.sub("", s).strip()  # as printed (R1 prints "EWS(W)" too)


if __name__ == "__main__":
    d = json.loads(gzip.open(f"{DATA}/MH.json.gz", "rt", encoding="utf-8").read())
    r1_rows = [list(r) for r in d["rows"]]
    d["rounds"][0].update(title="State CET Cell · " + d["source"]["title"].split(" (NEET")[0], dated=f"printed {d['source']['printed_on'][8:10]}/{d['source']['printed_on'][5:7]}/{d['source']['printed_on'][:4]}",
                        line="Last rank allotted · CAP Round 1 · official selection list")
    d["close_label"] = "Last rank allotted"  # every MH round is the last AIR allotted in an official selection list
    files, val = [], {}
    for key, label, url, pj, title, dated in ROUNDS:
        p = json.load(open(f"{D}/{pj}"))
        assert p["bad_count"] == 0, (key, p["bad"][:3])
        cells = {}
        for c in p["cells"]:
            k = (c["code"], seat_of(c["seat"]))
            x = cells.setdefault(k, {"n": 0, "close": 0, "open": 10 ** 9})
            x["n"] += c["n"]; x["close"] = max(x["close"], c["close"]); x["open"] = min(x["open"], c["open"])
        for (code, seat), x in sorted(cells.items()):
            d["rows"].append([code, "MBBS" if code.startswith("1") else "BDS", "State CAP", seat, key, x["close"], x["open"], x["n"]])
        for code, name in p["colleges"].items():
            d["colleges"].setdefault(code, {"official": re.sub(r"\((No Pref|Ret\.)\)$", "", name).strip(), "id": None, "course": "MBBS" if code.startswith("1") else "BDS", "mcc": None, "mcc_name": None})
        reg = REG[url]
        d["rounds"].append({"key": key, "label": label, "source": url, "title": f"State CET Cell · {title}", "dated": f"printed {dated}",
                            "line": f"Last rank allotted · {label} · official selection list"})
        files.append({"round": key, "title": title, "url": url, "linked_from": PORTAL, "sha256": reg["sha256"], "bytes": reg["bytes"], "pages": reg["pages"], "object": reg["object"]})
        val[key] = {k: p[k] for k in ("rows", "allotted", "not_allotted", "bad_count", "sr_gap_count")}
        print(key, "cells", len(cells), val[key])
    assert d["rows"][:len(r1_rows)] == r1_rows  # REQ-12704: R1 untouched
    # the default is the latest COMPLETE round: Stray Round 1 lists every seat holder; the later Govt. strays (22 / 10 seats) and the
    # BDS-only special strays (6 / 1 / 1) list only their own few allotments, so they stay in the switch but are not the default
    d["final_round"] = "S1"
    d["source"]["more"] = files
    d["rule"] = (d["rule"] + " Rounds 2-3 and the stray rounds: the same, from State CET Cell's selection list of that round (CAP Rounds 2-3 and Stray Round 1 list every "
                 "seat holder incl. retained seats; the Govt. stray rounds 2-3 and the BDS special strays list only that round's allotments). Interpreted from the candidate-wise lists.")
    d["categories"] = sorted({r[3] for r in d["rows"]})
    d["validation_p127"] = val
    with gzip.GzipFile(f"{DATA}/MH_p127.json.gz", "wb", compresslevel=9, mtime=0) as g:
        g.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode())
    print("rows", len(d["rows"]), "colleges", len(d["colleges"]), "categories", len(d["categories"]))
