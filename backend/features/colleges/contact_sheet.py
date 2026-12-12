"""Phase 31b: a contact sheet of every live picture of some colleges (for the by-eye check), from storage.
    cd /app/backend && python -m features.colleges.contact_sheet OUT.jpg iit-bombay nit-trichy r-v-college-of-engineering"""
import asyncio
import io
import sys

from PIL import Image, ImageDraw

from features.colleges import storage
from features.colleges.pictures import IMAGES, SLOTS

TW, TH, PAD, LAB = 300, 200, 8, 30


async def main(out: str, ids: list):
    from core.db import get_db
    db = get_db()
    sheet = Image.new("RGB", (PAD + len(SLOTS) * (TW + PAD), PAD + len(ids) * (TH + LAB + PAD)), (20, 24, 40))
    d = ImageDraw.Draw(sheet)
    for r, cid in enumerate(ids):
        recs = {x["slot"]: x async for x in db[IMAGES].find({"college_id": cid, "live": True})}
        for i, slot in enumerate(SLOTS):
            x, y = PAD + i * (TW + PAD), PAD + r * (TH + LAB + PAD)
            rec = recs.get(slot)
            if rec:
                im = Image.open(io.BytesIO(storage.get(rec["key_thumb"]))).convert("RGB")
                im.thumbnail((TW, TH))
                sheet.paste(im, (x, y))
                d.text((x, y + TH + 2), f"{cid[:14]} {slot} [{rec['kind']}]", fill=(255, 255, 255))
                d.text((x, y + TH + 15), (rec.get("title") or "")[5:52], fill=(190, 200, 220))
    sheet.save(out, quality=80)
    print(out, sheet.size)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2:]))
