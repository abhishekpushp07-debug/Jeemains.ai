"""Root (iteration 105): AI illustration PILOT 2 - 30 cards, hard cap $4 (ai-illus), then STOP for an independent review.
Scope: Biology organisms / structures / processes, lab apparatus, real-world phenomena and machines ONLY (never geometry-dependent
physics, graphs, waveforms, molecular / crystal structures). Web >= 8 first. The ADVERSARIAL judge (Claude Sonnet 5.5 vision, a
different family from the Nano Banana generator; calibrated: rejects 8/8 of the review's failures) accepts only 0 errors AND
accuracy >= 8, on the plain art and again on the labelled art. One regeneration per card, told the judge's errors.
Labels (hard gates): the art FILLS the canvas (no inset); labels baked at 56 px on 1620 x 1080 (>= 36 px at 1080 wide); every box
inside the canvas; leader dots >= 60 px apart; the card's subject must be one of the labelled parts, else no labels.
Applied as kind='ai', credit 'Illustration: AI-generated for Wit Cards', figure_prev stored (and checked), plain art kept (art_key)."""
import io
import json
import re
from datetime import datetime, timezone

from . import ai_illus as A
from . import figlock
from . import figures as F
from .core import CapReached, FIG_PREFIX, Run, db, get_blob

OUT = "/app/memory/product/phase62/ai_illus_pilot2.json"
CREDIT = "Illustration: AI-generated for Wit Cards"
SCOPE_NO = re.compile(A.NO_AI.pattern + r"|orbit|trajector|centre of mass|center of mass|\bCM\b|vector|ray diagram|projectile|torque|"
                      r"moment of inertia|lens|mirror|circuit|field line", re.I)
REDO = ["wc-phy11-w-v3-071", "wc-phy12-ei-v3-068", "wc-phy11-w-v3-063"]  # kept by the review, but their labels sat on an inset panel
RELABEL = {"wc-chem11-ocsbpat-v3-067": None}  # kept art; add the test names as labels
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W0, H0, FS = 1620, 1080, 56


def candidates(run, per: int = 16, static: bool = False) -> list:
    W = db()["witcards"]
    pools = {"bio": ("^neet-bio-", "a Biology organism, structure or process"), "lab": ("^jee-(chem|phy)-", "a lab apparatus / set-up"),
             "phen": ("^jee-phy-", "a real-world phenomenon or machine")}
    out, seen = [], set()
    for tag, (rx, what) in pools.items():
        pool = sorted(W.find({"chapter_id": {"$regex": rx}, "hidden": {"$ne": True}, "figure.family": "cardface", "figure_locked": {"$ne": True},
                              "ai_rejected": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "chapter_id": 1}).limit(500), key=lambda c: c["id"])
        pool = [c for c in pool if not SCOPE_NO.search(f"{c['title']} {c.get('gist', '')}")]
        keep = []
        for j in range(0, len(pool), 15):
            part = pool[j:j + 15]
            lst = "\n".join(f"{k}) {c['title']} - {c.get('gist', '')}" for k, c in enumerate(part))
            r = A._json(run.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                               (f"For each revision card: is it about a STATIC subject - what an organism, organ, tissue, apparatus or machine "
                                "LOOKS like is the whole card (no process, no sequence, no temperature / condition, no comparison of look-alike "
                                "cells)? Only then would a label-free illustration of it help. " if static else "") +
                               f"For each revision card: would a label-free illustration of {what} truly add understanding, drawable "
                               "accurately by an artist? Never for geometry-dependent physics (centre-of-mass placement, orbits, trajectories, "
                               "vectors, rays), graphs, waveforms, molecular / crystal structures, definitions, numbers or rules.\n" + lst +
                               '\nReply {"cards":[{"i":0,"draw":"exactly what to draw, every element the card needs, <= 40 words",'
                               '"subject":"the ONE part the card is about","parts":["subject first, then <= 2 more parts to label"]}]} - only cards that qualify.',
                               est=0.003, params={"max_tokens": 12000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))
            for x in r.get("cards") or []:
                try:
                    c = part[int(x["i"])]
                except Exception:  # noqa: BLE001
                    continue
                if c["id"] in seen or not x.get("draw") or SCOPE_NO.search(str(x.get("draw"))):
                    continue
                parts = [str(p)[:26] for p in (x.get("parts") or [])][:3]
                keep.append({**c, "subj": tag, "draw": str(x["draw"])[:300], "subject": str(x.get("subject") or (parts[:1] or [""])[0])[:26], "parts": parts})
                seen.add(c["id"])
            if len(keep) >= per:
                break
        out += keep[:per]
    return out


def locate(run, raw, c) -> list:
    r = A._json(run.ai("vision", *A.VISION, "You locate parts in figures. Reply with JSON only.",
                       f"Card: {c['title']}. Give the CENTRE of each of these parts if it is clearly visible: {json.dumps(c['parts'])}. "
                       'Reply {"parts":[{"name":"...","x":0-1 from left,"y":0-1 from top}]} - omit a part you are not sure of.',
                       images=[A._b64(raw, 1024)], est=0.01, params={"max_tokens": 3000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))
    return [p for p in (r.get("parts") or []) if isinstance(p, dict) and 0.02 <= float(p.get("x", -1)) <= 0.98 and 0.02 <= float(p.get("y", -1)) <= 0.98]


def fill(raw):
    from PIL import Image
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    s = max(W0 / im.width, H0 / im.height)
    im = im.resize((int(im.width * s + 0.5), int(im.height * s + 0.5)))
    l, t = (im.width - W0) // 2, (im.height - H0) // 2
    return im.crop((l, t, l + W0, t + H0))


def label(raw, parts, subject) -> tuple[bytes | None, list]:
    """Baked labels under the hard gates; None when the subject would not be labelled."""
    from PIL import ImageDraw, ImageFont
    im = fill(raw)
    d = ImageDraw.Draw(im, "RGBA")
    f = ImageFont.truetype(FONT, FS)
    dots, boxes, kept = [], [], []
    for p in parts:
        x, y = float(p["x"]) * W0, float(p["y"]) * H0
        if any(((x - a) ** 2 + (y - b) ** 2) ** 0.5 < 60 for a, b in dots):
            continue
        tw = d.textlength(p["name"], font=f)
        bw, bh = tw + 44, FS + 30
        for dy in ((-150, 150) if y > H0 * 0.35 else (150, -150)):
            bx = min(max(16, x - bw / 2), W0 - 16 - bw)
            by = min(max(16, y + dy - bh / 2), H0 - 16 - bh)
            r = (bx, by, bx + bw, by + bh)
            if not any(r[0] < o[2] and o[0] < r[2] and r[1] < o[3] and o[1] < r[3] for o in boxes) and not (r[0] <= x <= r[2] and r[1] <= y <= r[3]):
                break
        else:
            continue
        dots.append((x, y)); boxes.append(r); kept.append(p["name"])
        ex, ey = min(max(x, r[0]), r[2]), (r[3] if y > r[3] else r[1])
        d.line([(x, y), (ex, ey)], fill=(36, 50, 63, 255), width=5)
        d.rounded_rectangle(r, radius=18, fill=(255, 255, 255, 235), outline=(36, 50, 63, 255), width=3)
        d.text((r[0] + 22, r[1] + 12), p["name"], font=f, fill=(36, 50, 63, 255))
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(224, 122, 95, 255), outline=(255, 255, 255, 255), width=4)
    if not kept or subject.lower() not in [k.lower() for k in kept]:
        return None, kept
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue(), kept


def _png(im) -> bytes:
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def apply(c, key, art_key, labelled, adv):
    W = db()["witcards"]
    old = W.find_one({"id": c["id"]}, {"_id": 0, "figure": 1})["figure"]
    prev = old if old.get("lane") != "ai-illus" else (W.find_one({"id": c["id"]}, {"figure_prev": 1}).get("figure_prev") or old)
    fig = {"key": key, "kind": "ai", "family": "illustration", "lane": "ai-illus", "credit": CREDIT, "source": "AI illustration",
           "licence": "Generated for Wit Cards", "model": "gemini-3.1-flash-image-preview", "art_key": art_key, "labels_baked": labelled,
           "judge": {"model": A.ADV[1], "accuracy": adv["accuracy"], "errors": 0}}
    W.update_one({"id": c["id"]}, {"$set": {"figure": fig, "figure_prev": prev},
                                   "$push": {"figure_history": {"at": datetime.now(timezone.utc).isoformat(), "event": "iteration 105 ai-illus pilot 2", "prev_key": prev.get("key")}}})
    assert (W.find_one({"id": c["id"]}, {"figure_prev": 1}).get("figure_prev") or {}).get("key"), "figure_prev must be stored"
    figlock.lock(c["id"], "iteration 105 ai-illus pilot 2 (adversarial judge: 0 errors, accuracy >= 8)")


def one(run, c, raw=None, tries=2) -> dict:
    errs = []
    for t in range(tries):
        if raw is None or t:
            cc = dict(c, draw=c["draw"] + (" AVOID: " + "; ".join(errs)[:400] if errs else ""))
            raw = A.generate(run, "nano-banana", cc)
            if not raw:
                continue
        art = _png(fill(raw))
        adv = A.adversarial(run, art, c)
        if not adv["ok"]:
            errs = [str(e)[:120] for e in adv["errors"]][:4] or [f"accuracy {adv['accuracy']}"]
            continue
        parts = locate(run, art, c)
        lab, kept = label(raw, parts, c["subject"]) if len(parts) >= 1 else (None, [])
        final, labelled = art, False
        if lab:
            adv2 = A.adversarial(run, lab, c, labels=True)
            if adv2["ok"]:
                final, labelled, adv = lab, True, adv2
        return {"ok": True, "art": art, "final": final, "labelled": labelled, "labels": kept if labelled else [], "adv": adv, "tries": t + 1}
    return {"ok": False, "errors": errs, "tries": tries}


def pilot2(n_total: int = 30, cap: float = 4.0, micro: bool = False):
    from .approvals import check
    nm = "ai-illus-micro" if micro else "ai-illus-pilot2"  # root (iteration 106): 10-card micro-pilot, static subjects + plain arrows, $1
    check(nm, "ai-illus", cap)
    check(f"visual-repass-{nm}-web", "visual-repass", 0.30 if micro else 0.60)
    run = Run(nm, cap, bucket="ai-illus")
    web = Run(f"visual-repass-{nm}-web", 0.30 if micro else 0.60, bucket="visual-repass")
    if micro:
        A.STYLE = A.STYLE.replace("arrows with words, ", "") + " Plain arrows WITHOUT any text are allowed where they show a direction."
    W = db()["witcards"]
    hashes = [A.ahash(get_blob(FIG_PREFIX + (x["figure"].get("art_key") or x["figure"]["key"]))) for x in W.find({"figure.lane": "ai-illus"}, {"figure": 1})]
    res, done = [], 0
    try:
        for cid in ([] if micro else RELABEL):  # kept art + the test names as labels
            c = W.find_one({"id": cid}, {"_id": 0})
            c.update(subj="relabel", draw="", subject="lead acetate test", parts=["lead acetate test", "sodium nitroprusside test", "silver nitrate test"])
            raw = get_blob(FIG_PREFIX + c["figure"]["key"])
            o = one(run, c, raw=raw, tries=1)
            if o["ok"]:
                k, _ = F.store(c["chapter_id"].split("-", 3)[-1][:12], o["final"])
                ak, _ = F.store(c["chapter_id"].split("-", 3)[-1][:12], o["art"])
                apply(c, k, ak, o["labelled"], o["adv"])
            res.append({"id": cid, "result": "relabel-ok" if o.get("ok") else "relabel-rejected", "labelled": o.get("labelled"), "errors": o.get("errors")})
            print("AI2", cid, res[-1]["result"], o.get("labelled"), flush=True)
        redo = [dict(W.find_one({"id": i}, {"_id": 0}), subj="redo") for i in REDO]
        for c in redo:
            c["draw"], c["subject"], c["parts"] = c["title"] + ": " + str(c.get("gist", "")), "", []
        cands = ([] if micro else redo) + candidates(run, per=6 if micro else 16, static=micro)
        tried = 0
        print("AI2-CANDIDATES", len(cands), flush=True)
        for c in cands:
            if done >= n_total or (micro and tried >= 10):
                break
            if c["subj"] == "redo" and not c["parts"]:
                r = A._json(run.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                                   f"Card: {c['title']} - {c.get('gist', '')}. Reply {{\"draw\":\"exactly what to draw, every element the card needs, <= 40 words\","
                                   '"subject":"the ONE part the card is about","parts":["subject first, then <= 2 more"]}', est=0.002, params={"max_tokens": 3000}))
                c["draw"], c["subject"], c["parts"] = str(r.get("draw") or c["draw"])[:300], str(r.get("subject") or "")[:26], [str(p)[:26] for p in (r.get("parts") or [])][:3]
            else:
                x = A.web_first(web, c)
                raw = x and (web.fetch(x["big"], binary=True) or web.fetch(x["small"], binary=True))
                if raw:
                    k, _ = F.store(c["chapter_id"].split("-", 3)[-1][:12], raw)
                    W.update_one({"id": c["id"]}, {"$set": {"figure_prev": W.find_one({"id": c["id"]})["figure"], "figure": {
                        "key": k, "kind": "free", "source": x["source"], "credit": f"{x['author']} · {x['licence']}", "licence": x["licence"],
                        "author": x["author"], "source_url": x["page"], "family": "photo", "lane": "webimg"}}})
                    figlock.lock(c["id"], "iteration 105 visual: web >= 8 found before AI")
                    res.append({"id": c["id"], "subj": c["subj"], "result": "web"})
                    continue
            o = one(run, c, tries=1 if micro else 2)
            tried += 1
            if not o["ok"]:
                res.append({"id": c["id"], "subj": c["subj"], "result": "rejected", "errors": o["errors"], "tries": o["tries"]})
                print("AI2-REJ", c["id"], "; ".join(o["errors"])[:150], flush=True)
                if c["subj"] == "redo":  # a kept card that fails the new bar keeps its reviewed figure
                    continue
                W.update_one({"id": c["id"]}, {"$set": {"ai_rejected": True}})
                continue
            hv = A.ahash(o["art"])
            if any(bin(hv ^ h).count("1") <= 20 for h in hashes):
                res.append({"id": c["id"], "subj": c["subj"], "result": "duplicate"})
                continue
            k, _ = F.store(c["chapter_id"].split("-", 3)[-1][:12], o["final"])
            ak, _ = F.store(c["chapter_id"].split("-", 3)[-1][:12], o["art"])
            if W.find_one({"figure.key": k}):
                res.append({"id": c["id"], "subj": c["subj"], "result": "duplicate"})
                continue
            apply(c, k, ak, o["labelled"], o["adv"])
            hashes.append(hv)
            done += 1
            res.append({"id": c["id"], "subj": c["subj"], "result": "ai", "labelled": o["labelled"], "labels": o["labels"], "accuracy": o["adv"]["accuracy"], "tries": o["tries"]})
            print("AI2-OK", c["id"], "labelled" if o["labelled"] else "plain", o["adv"]["accuracy"], "tries", o["tries"], flush=True)
    except CapReached as e:
        print("AI2-CAP", str(e)[:120], flush=True)
    out = {"tried": tried, "ai_cards": done, "web": sum(1 for r in res if r["result"] == "web"), "rejected": sum(1 for r in res if r["result"] == "rejected"),
           "spent_ai": round(run.spent(), 4), "spent_web": round(web.spent(), 4), "results": res}
    json.dump(out, open(OUT.replace(".json", "_micro.json") if micro else OUT, "w"), indent=1)
    return out


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview("ai-illus pilot 2")
    import sys
    r = pilot2(10, 1.00, micro=True) if sys.argv[1:2] == ["micro"] else pilot2()
    print("AI2-PILOT", json.dumps({k: v for k, v in r.items() if k != "results"}))
