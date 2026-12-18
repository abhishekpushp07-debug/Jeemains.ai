"""Owner's Excel of the pictures that must show a credit (CC BY / CC BY-SA), from the latest neetlive handover zip.

Sheet "Owners": one row per picture author, with blank columns for the owner to track each author's written permission.
Sheet "Pictures": one row per picture, with its Wikimedia page and the Quiz cards that use it. Read-only.

    cd /app && python neetlive/tools/picture_credits.py
"""
import collections
import json
import zipfile
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

NEETLIVE = Path(__file__).resolve().parents[1]
ZIP = NEETLIVE / "exports" / "NEETLIVE_Data_Handover.zip"
OUT = NEETLIVE / "exports" / "Picture_Credits.xlsx"
P = "NEETLIVE_Data_Handover/"
HEAD = Font(bold=True, color="FFFFFF")
FILL = PatternFill("solid", fgColor="7A1F2B")
ASK = PatternFill("solid", fgColor="FFF4CC")


def author_of(credit):
    parts = [s.strip() for s in (credit or "").split("·")]
    return " · ".join(parts[:-2]) if len(parts) >= 3 else (credit or "Unknown")


def sheet(ws, header, rows, widths, fill_from=None):
    ws.append(header)
    for i, cell in enumerate(ws[1], 1):
        cell.font, cell.fill = HEAD, (ASK if fill_from and i >= fill_from else FILL)
        if fill_from and i >= fill_from:
            cell.font = Font(bold=True)
    for r in rows:
        ws.append(r)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if isinstance(cell.value, str) and cell.value.startswith("https://"):
                cell.hyperlink, cell.font = cell.value, Font(color="1F4EB4", underline="single")
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions


def main():
    z = zipfile.ZipFile(ZIP)
    pics = [p for p in json.loads(z.read(P + "pictures.json"))["pictures"] if p["credit_needed"]]
    use = collections.defaultdict(list)
    for name in z.namelist():
        if "/cards/" in name:
            for c in json.loads(z.read(name)):
                pid = ((c.get("diagram") or {}).get("picture") or {}).get("id")
                if pid:
                    use[pid].append(c)

    by_author = collections.defaultdict(list)
    rows = []
    for p in sorted(pics, key=lambda p: (author_of(p["credit"]).lower(), p["id"])):
        who, cards = author_of(p["credit"]), use.get(p["id"], [])
        by_author[who].append(p)
        chapters = sorted({f'{c["subject"]}: {c["chapter"]}' for c in cards})
        rows.append([who, p["licence"], p.get("title") or "", p.get("page") or "", len(cards), "; ".join(chapters), p["id"]])

    owners = []
    for who, ps in sorted(by_author.items(), key=lambda kv: (-len(kv[1]), kv[0].lower())):
        cards = sum(len(use.get(p["id"], [])) for p in ps)
        lic = ", ".join(f"{k} ({n})" for k, n in collections.Counter(p["licence"] for p in ps).most_common())
        owners.append([who, len(ps), cards, lic, ps[0].get("page") or "", "", "", "", ""])

    wb = Workbook()
    ws = wb.active
    ws.title = "Owners"
    sheet(ws, ["Picture owner (author)", "Pictures", "Quiz cards using them", "Licence", "Wikimedia page (owner's name and contact are here)",
               "Permission without credit? (Yes/No)", "Date", "Amount paid (Rs)", "Proof (email / letter link)"],
          owners, [34, 10, 12, 28, 60, 18, 12, 14, 30], fill_from=6)
    sheet(wb.create_sheet("Pictures"), ["Picture owner (author)", "Licence", "Picture title", "Wikimedia page", "Quiz cards using it",
                                        "Chapters", "Picture id"], rows, [30, 14, 34, 60, 10, 50, 22])
    note = wb.create_sheet("Read me")
    for line in [
        "Ye un pictures ki list hai jin par credit dikhana zaroori hai (licence CC BY ya CC BY-SA).",
        f"Kul pictures: {len(pics)}. Kul owners: {len(owners)}. Owners sheet mein har owner ek baar hai, sabse zyada pictures wale upar.",
        "Har picture ka licence uske owner (author) ka diya hua hai. Credit hataane ki permission sirf wahi owner de sakta hai.",
        "Owner ka naam aur contact Wikimedia page par 'Author' ke paas milta hai (aksar unka User page ya talk page).",
        "Permission likhit mein lijiye (email ya letter) aur peele columns bhariye. Jab tak permission na mile, credit dikhta rahega.",
        "Jis owner se permission mil jaaye, app team ko Owners sheet bhejiye: un pictures ka credit tab hataya jaayega.",
        "Public domain aur CC0 wali 287 pictures aur NCERT ki 14 pictures is list mein nahi hain: unka credit zaroori nahi.",
    ]:
        note.append([line])
    note.column_dimensions["A"].width = 120
    wb.save(OUT)
    print(json.dumps({"file": str(OUT), "pictures": len(pics), "owners": len(owners), "cards": sum(r[4] for r in rows),
                      "top": [(o[0], o[1]) for o in owners[:8]]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
