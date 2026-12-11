"""Step 10, release: a batch's ready cards and their pictures become backend/wc_cards_sourced.json, which the server
reads at every start (backend/wc_factory.py). Each picture is uploaded once to Emergent object storage under
witcircle/cards/ and the app fetches it only when a card needs it (the app stays small). The cards of a batch the owner
has not approved stay held in the app; the owner approves the pilot in the control room (Card factory).

    cd /app/plan/witcircle/v8/factory && python3 release.py
"""
import asyncio
import hashlib
import io
import json
import os
from datetime import date

import httpx
import pymupdf
from PIL import Image, ImageChops

import common as C
import figures as G
from pipeline import BATCH, FIG_OUT

OUT = C.BACKEND / "wc_cards_sourced.json"
STORAGE_URL = ((C.ENV.get("INTEGRATION_PROXY_URL") or os.environ.get("INTEGRATION_PROXY_URL") or "").strip()
               or "https://integrations.emergentagent.com").rstrip("/") + "/objstore/api/v1/storage"
MAX_W = 900
SOURCES = {"ncert-exemplar": "NCERT Exemplar (official, with the book's answer key)",
           "ncert-figure": "NCERT textbook figures (the book's own labels are the answers)",
           "neet-pyq-examside": "NEET past papers, text via questions.examside.com (key checked by two models)"}


def webp(png: bytes, marks=None, trim=False) -> tuple:
    """(webp bytes, width, height, marks scaled to the saved size)."""
    im = Image.open(io.BytesIO(png)).convert("RGB")
    if trim:  # a question's figure: the white page around it goes
        box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
        if box:
            im = im.crop((max(box[0] - 12, 0), max(box[1] - 12, 0), min(box[2] + 12, im.width), min(box[3] + 12, im.height)))
    k = min(1.0, MAX_W / im.width)
    if k < 1:
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    out = io.BytesIO()
    im.save(out, "WEBP", quality=82, method=6)
    return out.getvalue(), im.width, im.height, [{**m, "x": round(m["x"] * k), "y": round(m["y"] * k)} for m in marks or []]


def exemplar_png(fig: dict) -> bytes:
    doc = pymupdf.open(fig["pdf"])
    page = doc[fig["page"]]
    for x in G._watermarks(page):
        page.delete_image(x)
    return page.get_pixmap(clip=pymupdf.Rect(36, fig["y0"], page.rect.width - 36, fig["y1"]), dpi=170).tobytes("png")


async def main():
    d = C.db()
    items = await d.wc_factory_items.find({"batch": BATCH, "status": "ready"}).sort("_id", 1).to_list(None)
    pictures, cards, blobs = {}, [], {}

    def add_picture(pid, data, w, h, title, credit):
        sha = hashlib.sha256(data).hexdigest()[:16]
        pictures[pid] = {"id": pid, "path": f"witcircle/cards/{pid}-{sha}.webp", "sha": sha, "w": w, "h": h, "type": "image/webp",
                         "title": title, "credit": credit}
        blobs[pid] = data
        return pictures[pid]

    for it in items:
        card = {"id": it["card_id"], "batch": BATCH, "subject": it["subject"], "chapter": it["chapter"], "topic": it.get("topic") or it["chapter"],
                "prompt": it["stem"], "options": it["options"], "answer": it["key"], "explain": it.get("explain") or "",
                "year": it.get("year"), "sample": bool(it.get("sample")),
                "source": {"id": it["source"], "tier": it["tier"], "credit": it["credit"], **({"url": it["url"]} if it.get("url") else {})},
                "provenance": f"Witcircle card factory V8 · {it['_id']}", "twins": (it["steps"].get("dedupe") or {}).get("old_twins") or []}
        if it.get("picture"):  # an NCERT figure with Witcircle's letters over the covered labels
            p = it["picture"]
            data, w, h, marks = webp((FIG_OUT / f"{p['id']}.png").read_bytes(), p["marks"])
            pic = pictures.get(p["id"]) or add_picture(p["id"], data, w, h, p["title"], p["credit"])
            letter = it["ref"].rsplit(" ", 1)[-1]
            card["diagram"] = {"kind": "picture", "target": letter, "title": p["title"], "note": f"Name the part marked {letter}.",
                               "picture": {**{k: pic[k] for k in ("id", "sha", "w", "h")}, "marks": marks}, "credit": p["credit"]}
        elif it.get("figure") and (it["steps"].get("clean") or {}).get("needs") == "picture":  # the question's own printed figure, only when the question needs it
            pid = it["card_id"] + "-q"
            data, w, h, _ = webp(exemplar_png(it["figure"]), trim=True)
            pic = add_picture(pid, data, w, h, it["credit"], it["credit"])
            card["diagram"] = {"kind": "picture", "target": "", "title": "Figure for this question", "note": "",
                               "picture": {**{k: pic[k] for k in ("id", "sha", "w", "h")}, "marks": []}, "credit": it["credit"]}
        if it.get("reveal"):
            r = it["reveal"]
            pic = pictures.get(r["id"])
            if pic is None:
                data, w, h, _ = webp((FIG_OUT / f"{r['id']}.png").read_bytes())
                pic = add_picture(r["id"], data, w, h, r["title"], r["credit"])
            card["reveal"] = {k: pic[k] for k in ("id", "sha", "w", "h", "title", "credit")}
        cards.append(card)

    key = os.environ.get("EMERGENT_LLM_KEY")
    async with httpx.AsyncClient(timeout=60) as c:
        r = await c.post(f"{STORAGE_URL}/init", json={"emergent_key": key})
        r.raise_for_status()
        storage = r.json()["storage_key"]
        for pid, pic in pictures.items():
            if await d.wc_factory_uploads.find_one({"_id": pic["path"]}):
                continue  # uploaded before: the same bytes (the path carries their hash)
            r = await c.put(f"{STORAGE_URL}/objects/{pic['path']}", headers={"X-Storage-Key": storage, "Content-Type": "image/webp"}, content=blobs[pid])
            r.raise_for_status()
            await d.wc_factory_uploads.insert_one({"_id": pic["path"], "size": len(blobs[pid]), "picture": pid})
    body = {"made": date.today().isoformat(), "batches": [{"id": BATCH, "title": "Pilot: 4 chapters", "made": date.today().isoformat()}],
            "sources": [{"id": k, "name": v} for k, v in SOURCES.items()], "pictures": sorted(pictures.values(), key=lambda p: p["id"]),
            "cards": cards}
    OUT.write_text(json.dumps(body, ensure_ascii=False, indent=1) + "\n")
    print("cards", len(cards), "pictures", len(pictures), "bytes", sum(len(b) for b in blobs.values()), "->", OUT)


if __name__ == "__main__":
    asyncio.run(main())
