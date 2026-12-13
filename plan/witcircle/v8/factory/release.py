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
import re
import sys
from datetime import date
from pathlib import Path

import httpx
import pymupdf
from PIL import Image, ImageChops

import common as C
sys.path.insert(0, str(Path(__file__).resolve().parent / "pictures"))
from run import clean_title, spaced, tidy  # noqa: E402
import figures as G
from pipeline import FIG_OUT

BATCHES = {"pilot-1": "Pilot: 4 chapters", "bio-pictures-1": "Biology pictures (open licence: Wikimedia Commons)",
           "bio-text-1": "Biology: every other chapter (NCERT Exemplar, NEET past papers)",
           "pc-pictures-1": "Physics and Chemistry pictures (open licence: Wikimedia Commons)"}

OUT = C.BACKEND / "wc_cards_sourced.json"
STORAGE_URL = ((C.ENV.get("INTEGRATION_PROXY_URL") or os.environ.get("INTEGRATION_PROXY_URL") or "").strip()
               or "https://integrations.emergentagent.com").rstrip("/") + "/objstore/api/v1/storage"
MAX_W = 900
SOURCES = {"ncert-exemplar": "NCERT Exemplar (official, with the book's answer key)",
           "ncert-figure": "NCERT textbook figures (the book's own labels are the answers)",
           "neet-pyq-examside": "NEET past papers, text via questions.examside.com (key checked by two models)",
           "wikimedia-commons": "Wikimedia Commons pictures (public domain, CC0, CC BY, CC BY-SA; author and licence on every card)"}


def webp(png: bytes, marks=None, trim=False) -> tuple:
    """(webp bytes, width, height, marks scaled to the saved size)."""
    im = Image.open(io.BytesIO(png))
    if im.mode in ("RGBA", "LA", "PA") or (im.mode == "P" and "transparency" in im.info):  # a clear background on white (iteration 226)
        im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im.convert("RGBA"))
    im = im.convert("RGB")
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


def inside(options) -> bool:
    """One option's words all inside a longer option: a label read in pieces, or a hint."""
    ws = [str(o).lower().split() for o in options]
    return any(i != j and len(a) < len(b) and all(w in b for w in a) for i, a in enumerate(ws) for j, b in enumerate(ws))


async def main():
    d = C.db()
    items = await d.wc_factory_items.find({"batch": {"$in": list(BATCHES)}, "status": "ready"}).sort("_id", 1).to_list(None)
    pictures, cards, blobs = {}, [], {}

    def ncert(credit):  # NCERT's figures are not open licence: the card says whose they are
        return credit + " · © NCERT" if credit.startswith("NCERT") and "©" not in credit else credit

    def add_picture(pid, data, w, h, title, credit, stored=None):
        credit = ncert(credit)
        if stored:  # reused from object storage (source): its bytes are there already, at the same address
            pictures[pid] = {"id": pid, "path": stored["path"], "sha": stored["sha"], "w": w, "h": h, "type": "image/webp",
                             "title": title, "credit": credit}
            return pictures[pid]
        sha = hashlib.sha256(data).hexdigest()[:16]
        pictures[pid] = {"id": pid, "path": f"witcircle/cards/{pid}-{sha}.webp", "sha": sha, "w": w, "h": h, "type": "image/webp",
                         "title": title, "credit": credit}
        blobs[pid] = data
        return pictures[pid]

    async def source(pid, marks=None, orig_w=None):
        """(webp bytes, w, h, marks scaled, stored): the figure's cached image made a WebP; or, when the image cache is
        gone (/tmp wiped on 13 Dec 2026), the picture already in object storage, the same bytes at the same address,
        its letters scaled from the figure's size to the stored one (bytes None, stored its record)."""
        f = FIG_OUT / f"{pid}.png"
        if f.exists():
            data, w, h, m = webp(f.read_bytes(), marks)
            return data, w, h, m, None
        rec = await d.wc_pictures.find_one({"_id": pid})
        if not rec or not await d.wc_factory_uploads.find_one({"_id": rec["path"]}):
            raise FileNotFoundError(f"{f}: not cached and never stored")
        if marks and not orig_w:
            fig = await d.wc_factory_figures.find_one({"_id": pid}, {"w": 1}) or await d.wc_factory_figures_pc.find_one({"_id": pid}, {"w": 1})
            orig_w = (fig or {}).get("w")
            if not orig_w:
                raise FileNotFoundError(f"{f}: not cached, and the figure's size to place its letters is unknown")
        w, h = int(rec["w"]), int(rec["h"])
        k = w / orig_w if marks else 1
        return None, w, h, [{**m, "x": round(m["x"] * k), "y": round(m["y"] * k)} for m in marks or []], rec

    def deg(t):
        """A degree sign the source's print lost: "about 25o C" -> "about 25 °C" (iteration 228)."""
        return re.sub(r"(\d)\s?o\s?C\b", r"\1 °C", t) if isinstance(t, str) else t

    same = crowded = 0
    for it in items:
        if len({str(o).strip() for o in it["options"]}) < len(it["options"]):  # exact: "TtRr" and "TtRR" differ
            same += 1  # two options the same: never released (the item keeps its record)
            continue
        if it.get("picture") and (it["picture"].get("target") or "target" not in it["picture"]) and inside(it["options"]):
            same += 1  # a lettered part whose name sits inside another option ("Activation" beside "Activation energy …")
            continue
        # an NCERT figure's card (its letter in `ref`, no `target`): its options are the figure's printed labels, so they
        # read as the other picture cards' do ("Cloacal Aperture" -> "Cloacal aperture", iteration 233)
        fig_names = bool(it.get("picture")) and "target" not in it["picture"]
        if fig_names and len({tidy(str(o)).lower() for o in it["options"]}) < len(it["options"]):
            same += 1
            continue
        card = {"id": it["card_id"], "batch": it["batch"], "subject": it["subject"], "chapter": it["chapter"], "topic": it.get("topic") or it["chapter"],
                "prompt": deg(it["stem"]), "options": [deg(tidy(o) if fig_names else o) for o in it["options"]], "answer": it["key"], "explain": deg(it.get("explain") or ""),
                "year": it.get("year"), "sample": bool(it.get("sample")),
                "source": {"id": it["source"], "tier": it["tier"], "credit": it["credit"], **({"url": it["url"]} if it.get("url") else {})},
                "provenance": f"Witcircle card factory V8 · {it['_id']}", "twins": (it["steps"].get("dedupe") or {}).get("old_twins") or []}
        if it.get("picture"):  # an NCERT figure with Witcircle's letters over the covered labels
            p = it["picture"]
            data, w, h, marks, stored = await source(p["id"], p["marks"], p.get("w"))
            letter = p["target"] if "target" in p else it["ref"].rsplit(" ", 1)[-1]
            # no letter hides another (run.spaced; iteration 231: 23 NCERT figures crowded): the asked letter first, and
            # a card whose asked letter (or a letter option) would be left off is not released (the item keeps its record)
            had = {m["letter"] for m in marks}
            marks = spaced(marks, {letter} if letter else set(), w, h)
            # asked: the target letter, or on a "Which letter marks ...?" card its letter options (a photo card's
            # options are names, and it has no letters at all)
            asked = {letter} if letter else {str(o) for o in it["options"]} & had
            if not asked <= {m["letter"] for m in marks}:
                crowded += 1
                continue
            pic = pictures.get(p["id"]) or add_picture(p["id"], data, w, h, p["title"], p["credit"], stored)
            card["diagram"] = {"kind": "picture", "target": letter, "title": p["title"], "note": f"Name the part marked {letter}." if letter else "",
                               "picture": {**{k: pic[k] for k in ("id", "sha", "w", "h")}, "marks": marks}, "credit": pic["credit"]}
        elif it.get("figure") and (it["steps"].get("clean") or {}).get("needs") == "picture":  # the question's own printed figure, only when the question needs it
            pid = it["card_id"] + "-q"
            data, w, h, _ = webp(exemplar_png(it["figure"]), trim=True)
            pic = add_picture(pid, data, w, h, it["credit"], it["credit"])
            card["diagram"] = {"kind": "picture", "target": "", "title": "Figure for this question", "note": "",
                               "picture": {**{k: pic[k] for k in ("id", "sha", "w", "h")}, "marks": []}, "credit": pic["credit"]}
        if it.get("reveal"):
            r = it["reveal"]
            pic = pictures.get(r["id"])
            if pic is None:
                data, w, h, _, stored = await source(r["id"])
                pic = add_picture(r["id"], data, w, h, r["title"], r["credit"], stored)
            card["reveal"] = {k: pic[k] for k in ("id", "sha", "w", "h", "title", "credit")}
        cards.append(card)

    attach = []  # V8: pictures shown with existing text cards (pictures/attach.py)
    # only pairs that passed the check (ok: true); a pair that failed keeps its record but is never shown
    for a in await d.wc_factory_attach.find({"batch": {"$in": list(BATCHES)}, "ok": True}).sort("_id", 1).to_list(None):
        f = (await d.wc_factory_figures.find_one({"_id": a["picture"], "status": "ready"})
             or await d.wc_factory_figures_pc.find_one({"_id": a["picture"], "status": "ready"}))  # Physics and Chemistry (pictures_pc/)
        if not f:
            continue
        pic = pictures.get(f["_id"])
        if pic is None:
            # no letter hides another (run.spaced), as on the figure's own cards
            shown = spaced(f["marks"], set(f.get("kept") or []), f["w"], f["h"]) if f.get("marks") else []
            marks = [{"letter": m["letter"], "x": m["x"], "y": m["y"]} for m in shown]
            data, w, h, marks, stored = await source(f["_id"], marks, f["w"])
            # a context photo: what it shows ("Islets of Langerhans"), not its group's working name "Context" (iteration 226)
            title = f["answer"][:1].upper() + f["answer"][1:] if f.get("context_only") else f.get("group") or clean_title(f["title"])
            pic = add_picture(f["_id"], data, w, h, title, f["credit"], stored)
            pic["marks"] = marks
        sourced = next((c for c in cards if c["id"] == a["_id"]), None)
        if sourced is None and a["_id"].startswith("wcf-"):
            continue  # a factory card this release does not carry (waiting or held): its picture is not sent either
        card = sourced or await d.rf_cards.find_one({"id": a["_id"]}, {"_id": 0, "options": 1, "chapter": 1})
        if not card or sourced and sourced.get("diagram") or card.get("chapter") != f["chapter"]:
            continue  # a picture moved to another chapter since it was paired is not shown with this card
        # the picture's title is shown only when it names none of the card's options (it must not give the answer)
        opts = [re.sub(r"[^a-z0-9]+", " ", o.lower()).strip() for o in card.get("options") or []]
        t = re.sub(r"[^a-z0-9]+", " ", pic["title"].lower()).strip()
        title = pic["title"] if not any(o and (o in t or t in o) for o in opts) else ""
        # no letters on a context picture: they mean nothing for a text question and clash with its A-D options (iteration 233)
        diagram = {"kind": "picture", "target": "", "title": title, "note": "", "credit": pic["credit"], "context": True,
                   "batch": a["batch"], "picture": {**{k: pic[k] for k in ("id", "sha", "w", "h")}, "marks": []}}
        # old and factory cards alike: the server shows it while its batch is approved and its source on (apply_attach)
        attach.append({"card": a["_id"], "batch": a["batch"], "source": "wikimedia-commons", "diagram": diagram})

    key = os.environ.get("EMERGENT_LLM_KEY")
    async with httpx.AsyncClient(timeout=60) as c:
        r = await c.post(f"{STORAGE_URL}/init", json={"emergent_key": key})
        r.raise_for_status()
        storage = r.json()["storage_key"]
        for pid, pic in pictures.items():
            if pid not in blobs or await d.wc_factory_uploads.find_one({"_id": pic["path"]}):
                continue  # reused from storage, or uploaded before: the same bytes (the path carries their hash)
            r = await c.put(f"{STORAGE_URL}/objects/{pic['path']}", headers={"X-Storage-Key": storage, "Content-Type": "image/webp"}, content=blobs[pid])
            r.raise_for_status()
            await d.wc_factory_uploads.insert_one({"_id": pic["path"], "size": len(blobs[pid]), "picture": pid})
    body = {"made": date.today().isoformat(), "batches": [{"id": b, "title": t, "made": date.today().isoformat()} for b, t in BATCHES.items()],
            "sources": [{"id": k, "name": v} for k, v in SOURCES.items()], "pictures": sorted(pictures.values(), key=lambda p: p["id"]),
            "cards": cards, "attach": attach}
    OUT.write_text(json.dumps(body, ensure_ascii=False, separators=(",", ":")) + "\n")  # compact: the server reads it at start
    print("left out: two options the same, or a part's name inside another option", same)
    print("left out: the asked letter too close to another on the picture", crowded)
    print("cards", len(cards), "pictures", len(pictures), "bytes", sum(len(b) for b in blobs.values()), "->", OUT)


if __name__ == "__main__":
    asyncio.run(main())
