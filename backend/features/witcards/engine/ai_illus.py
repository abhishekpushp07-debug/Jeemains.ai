"""Owner (iteration 104, owner-topup-200, item 3): the AI illustration rung - between web (b) and card face (c), "AI only when
everything else failed". PILOT: 30 cards across Biology / Chemistry / Physics, hard cap $2 (ai-illus), then STOP for review.

Per card: (1) a cheap classifier keeps only cards where a picture truly adds understanding (process / structure / organism /
apparatus / phenomenon); (2) the web lane first (>= 8, visual-repass bucket) - a web hit is used and no AI image is made;
(3) one consistent premium LABEL-FREE style, no text in the image; (4) a vision judge: concept >= 8, clarity >= 8, no text, and
where the named parts are; (5) our code adds the labels as an overlay with leader lines, judged again (a wrong label = no labels);
(6) unique app-wide (content hash + a perceptual hash vs every other AI figure). Applied with the old figure kept, then locked.
Head-to-head: the first H cards get both models; the better pass rate (then mean score) takes the rest."""
import base64
import io
import json
import re
import sys
import time

from . import figlock
from . import figures as F
from .core import CapReached, Run, _run, db

STYLE = ("Premium scientific illustration for a study app: clean modern 3D-rendered look with soft studio lighting, smooth matte "
         "surfaces, gentle gradients, a calm muted palette (deep teal, warm coral, soft ivory, slate), plain light ivory background, "
         "one clear subject centred with generous margins, accurate textbook anatomy / geometry, landscape 3:2. ABSOLUTELY NO text, "
         "letters, numbers, labels, arrows with words, captions, watermarks or logos anywhere in the image.")
MODELS = {"nano-banana": ("gemini", "gemini-3.1-flash-image-preview", 0.04), "gpt-image-1.5": ("openai", "gpt-image-1.5", 0.08)}
VISION = ("gemini", "gemini-3.1-pro-preview")
SUBJECTS = {"bio": "neet-bio-", "chem": "jee-chem-", "phy": "jee-phy-"}
OUT = "/app/memory/product/phase62/ai_illus_pilot.json"
H = 6  # head-to-head cards (both models)
DEAD: set = set()
# root (iteration 104): never on the AI rung - graphs, waveforms, molecular / crystal structures (kit or web handles those)
NO_AI = re.compile(r"graph|plot|curve|waveform|wave ?form|ECG|spectr|oscillo|molecul|structure of (an? )?(ion|compound|acid|molecule)|"
                   r"crystal|lattice|unit cell|bond angle|hybridi|orbital|VSEPR|Lewis|resonance|isomer|mechanism|reaction scheme", re.I)


def _json(s):
    m = re.search(r"\{.*\}", s or "", re.S)
    try:
        return json.loads(m.group(0)) if m else {}
    except Exception:  # noqa: BLE001
        return {}


def candidates(run, per: int = 14) -> list:
    W = db()["witcards"]
    out = []
    for subj, pre in SUBJECTS.items():
        pool = list(W.find({"chapter_id": {"$regex": "^" + pre}, "hidden": {"$ne": True}, "figure.family": "cardface",
                            "figure_locked": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "chapter_id": 1}).limit(400))
        pool.sort(key=lambda c: c["id"])
        keep = []
        for j in range(0, len(pool), 15):
            part = pool[j:j + 15]
            lst = "\n".join(f"{k}) {c['title']} - {c.get('gist', '')}" for k, c in enumerate(part))
            r = _json(run.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                             "For each revision card decide whether a LABEL-FREE illustration would truly add understanding: only a "
                             "process, a structure, an organism, an apparatus or a physical / chemical phenomenon that can be drawn "
                             "accurately without any text. NOT for definitions, numbers, rules, equations, lists or abstract ideas, and NEVER for graphs, "
                             "plots, waveforms, spectra, molecular / crystal / lattice structures or reaction schemes (kit or web draws those).\n"
                             + lst + '\nReply {"cards":[{"i":0,"adds":true,"kind":"structure","draw":"exactly what to draw, <= 30 words",'
                             '"parts":["2-4 parts to label, the card\'s own terms"]}]} - list only cards with adds = true.', est=0.003,
                             params={"max_tokens": 12000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))
            for x in r.get("cards") or []:
                try:
                    c = part[int(x["i"])]
                except Exception:  # noqa: BLE001
                    continue
                if x.get("adds") and x.get("draw") and x.get("kind") in ("process", "structure", "organism", "apparatus", "phenomenon") \
                        and not NO_AI.search(f"{c['title']} {c.get('gist', '')} {x['draw']}"):
                    keep.append({**c, "subj": subj, "kind": x["kind"], "draw": str(x["draw"])[:240], "parts": [str(p)[:28] for p in (x.get("parts") or [])][:4]})
            if len(keep) >= per:
                break
        out += keep[:per]
    return out


def web_first(run, c) -> dict | None:
    from . import webimg as WI
    subj = WI.subject_of(c["chapter_id"])
    try:
        x = WI.find(run, subj, f"{c['title']}. {c.get('gist') or ''}", WI.queries(c["title"], "", str(c.get("core") or "")[:200], "", subj))
    except CapReached:
        raise
    except Exception:  # noqa: BLE001
        return None
    return x


async def _openai(prompt):
    from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration
    import os
    g = OpenAIImageGeneration(api_key=os.environ["EMERGENT_LLM_KEY"])
    imgs = await g.generate_images(prompt=prompt, model="gpt-image-1.5", number_of_images=1)
    return imgs[0] if imgs else None


async def _gemini(prompt):
    import os
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    chat = (LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id=f"wc-ai-{time.time_ns()}", system_message="You draw premium label-free educational illustrations.")
            .with_model("gemini", "gemini-3.1-flash-image-preview").with_params(modalities=["image", "text"]))
    _, imgs = await chat.send_message_multimodal_response(UserMessage(text=prompt))
    return base64.b64decode(imgs[0]["data"]) if imgs else None


def generate(run, model: str, c) -> bytes | None:
    prov, name, usd = MODELS[model]
    prompt = f"{STYLE}\n\nSubject: {c['draw']} (for the revision card '{c['title']}': {c.get('gist', '')})"
    run.guard("image", usd)
    try:
        raw = _run(_openai(prompt) if prov == "openai" else _gemini(prompt))
    except Exception as e:  # noqa: BLE001
        print("GEN-FAIL", model, str(e)[:160], flush=True)
        run._release()
        if "400" in str(e) or "not allowed" in str(e) or "not found" in str(e).lower():
            DEAD.add(model)  # the proxy does not serve it for this account: no head-to-head with a model that cannot run
        return None
    run.book("image", name, 0, 0, usd, f"ai-illus {c['id']}")
    return raw


def _b64(raw, w=768):
    from PIL import Image
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    im.thumbnail((w, w))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=85)
    return base64.b64encode(b.getvalue()).decode()


def judge(run, raw, c, labelled=False) -> dict:
    ask = ("Judge this illustration for the revision card below. Score 0-10: concept (does it show THIS card's idea accurately, "
           "textbook-correct?), clarity (clean, readable at phone size, premium). has_text: true if ANY letters, numbers, labels or "
           "watermark appear in the image itself.")
    if labelled:
        ask = ("The labels and leader lines were added by code. Score 0-10: labels (each leader line ends ON the part its label names; "
               "any wrong or ambiguous label = 0), concept, clarity.")
    else:
        ask += (" Also locate these parts if they are visible: " + json.dumps(c["parts"]) +
                ' as "parts": [{"name": ..., "x": 0-1 from left, "y": 0-1 from top}] (omit a part that is not clearly shown).')
    r = _json(run.ai("vision", *VISION, "You review figures for NEET / JEE revision cards. Reply with JSON only.",
                     f"{ask}\nCARD: {c['title']} - {c.get('gist', '')}\n{str(c.get('core', ''))[:500]}\n"
                     'Reply {"concept":n,"clarity":n,' + ('"labels":n' if labelled else '"has_text":bool,"parts":[]') + ',"why":"<= 15 words"}',
                     images=[_b64(raw)], est=0.01, params={"max_tokens": 3000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))
    return r


def compose(raw, parts) -> bytes:
    """Canvas 960 x 640: the illustration on the left 640 x 640 area scaled to fit, labels in the right column with leader lines."""
    import html

    import cairosvg
    from PIL import Image
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    W0, H0 = 960, 640
    s = min(700 / im.width, 600 / im.height)
    w, h = int(im.width * s), int(im.height * s)
    x0, y0 = 20, (H0 - h) // 2
    b = io.BytesIO()
    im.resize((w, h)).save(b, "PNG")
    href = "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
    pts = sorted(parts, key=lambda p: p["y"])
    n = len(pts)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W0}" height="{H0}">',
           f'<rect width="{W0}" height="{H0}" fill="#FAF7F0"/>', f'<image x="{x0}" y="{y0}" width="{w}" height="{h}" xlink:href="{href}"/>']
    for i, p in enumerate(pts):
        px, py = x0 + float(p["x"]) * w, y0 + float(p["y"]) * h
        ly = 90 + i * (460 / max(1, n - 1)) if n > 1 else H0 / 2
        lx = 742
        svg += [f'<polyline points="{px:.0f},{py:.0f} {lx - 14},{ly:.0f} {lx - 4},{ly:.0f}" fill="none" stroke="#24323F" stroke-width="2.2"/>',
                f'<circle cx="{px:.0f}" cy="{py:.0f}" r="5" fill="#E07A5F" stroke="#FFFFFF" stroke-width="2"/>',
                f'<text x="{lx}" y="{ly + 7:.0f}" font-family="Geist, DejaVu Sans" font-size="24" font-weight="600" fill="#24323F">{html.escape(p["name"][:22])}</text>']
    svg.append("</svg>")
    png = cairosvg.svg2png(bytestring="".join(svg).encode(), output_width=W0 * 2, output_height=H0 * 2)
    return png


def ahash(raw) -> int:
    from PIL import Image
    im = Image.open(io.BytesIO(raw)).convert("L").resize((16, 16))
    px = list(im.getdata())
    m = sum(px) / len(px)
    return sum(1 << i for i, v in enumerate(px) if v > m)


def apply(c, key, model, labelled, score):
    W = db()["witcards"]
    old = W.find_one({"id": c["id"]}, {"_id": 0, "figure": 1})["figure"]
    fig = {"key": key, "kind": "free", "family": "photo", "lane": "ai-illus", "source": "AI illustration",
           "credit": f"AI illustration ({model}){' · labels by Wit Cards' if labelled else ''}", "licence": "Generated for Wit Cards",
           "author": "Wit Cards", "model": model, "judge": score}
    W.update_one({"id": c["id"]}, {"$set": {"figure": fig, "figure_prev": old}})
    figlock.lock(c["id"], "iteration 104 ai-illus pilot (owner: AI only when kit + web failed)")


def pilot(n_total: int = 30, cap: float = 2.0):
    from .approvals import check
    prior = sum(x.get("usd") or 0 for x in db()["wc_spend"].find({"bucket": "ai-illus", "kind": {"$nin": ["reservation", "owner-reservation"]}}, {"usd": 1}))
    cap = round(cap - prior, 4)  # the pilot's $2 is a hard TOTAL across retries
    check("ai-illus-pilot-c", "ai-illus", cap)
    check("visual-repass-aipilot-web", "visual-repass", 0.60)
    run = Run("ai-illus-pilot-c", cap, bucket="ai-illus")  # -b: the first run stopped on the canary (classifier reply truncated)
    web = Run("visual-repass-aipilot-web", 0.60, bucket="visual-repass")
    import os
    prev = json.load(open(OUT)) if os.path.exists(OUT) else {}
    tried = {r["id"] for r in prev.get("results", [])}
    cands = [c for c in candidates(run, per=30) if c["id"] not in tried]  # pass 2: never re-pay a card already attempted
    print("AI-CANDIDATES", {s: sum(1 for c in cands if c["subj"] == s) for s in SUBJECTS}, flush=True)
    from .core import FIG_PREFIX, get_blob
    hashes = [ahash(get_blob(FIG_PREFIX + x["figure"]["key"])) for x in db()["witcards"].find({"figure.lane": "ai-illus"}, {"figure.key": 1})]
    res, h2h, winner = [], {m: [] for m in MODELS}, None
    order = sorted(cands, key=lambda c: (cands.index(c) % 14, c["subj"]))  # round-robin across subjects
    done = 0
    try:
        for c in order:
            if done >= n_total:
                break
            x = web_first(web, c)
            if x:
                raw = web.fetch(x["big"], binary=True) or web.fetch(x["small"], binary=True)
                if raw:
                    k, _ = F.store(c["chapter_id"].split("-", 3)[-1][:12], raw)
                    db()["witcards"].update_one({"id": c["id"]}, {"$set": {"figure_prev": db()["witcards"].find_one({"id": c["id"]})["figure"], "figure": {
                        "key": k, "kind": "free", "source": x["source"], "credit": f"{x['author']} · {x['licence']}", "licence": x["licence"],
                        "author": x["author"], "source_url": x["page"], "family": "photo", "lane": "webimg"}}})
                    figlock.lock(c["id"], "iteration 104 visual: web >= 8 found before AI")
                    res.append({"id": c["id"], "subj": c["subj"], "result": "web", "title": c["title"]})
                    print("AI-WEB", c["id"], flush=True)
                    continue
            if winner is None and DEAD and len(DEAD) == len(MODELS) - 1:
                winner = next(m for m in MODELS if m not in DEAD)
                print("AI-H2H only", winner, "is served (", sorted(DEAD), "rejected by the proxy)", flush=True)
            models = [m for m in MODELS if m not in DEAD] if winner is None else [winner]
            best = None
            for m in models:
                raw = generate(run, m, c)
                if not raw:
                    h2h[m].append(0) if winner is None else None
                    continue
                j = judge(run, raw, c)
                ok = (j.get("concept", 0) >= 8 and j.get("clarity", 0) >= 8 and not j.get("has_text", True))
                if winner is None:
                    h2h[m].append((j.get("concept", 0) + j.get("clarity", 0)) / 2 if ok else 0)
                hv = ahash(raw)
                if ok and all(bin(hv ^ o).count("1") > 20 for o in hashes) and (best is None or j["concept"] + j["clarity"] > best[2]["concept"] + best[2]["clarity"]):
                    best = (m, raw, j, hv)
            if winner is None and min(len(h2h[m]) for m in MODELS if m not in DEAD) >= H:
                rate = {m: (sum(1 for v in s if v) , sum(s) / max(1, len(s))) for m, s in h2h.items()}
                winner = max(rate, key=lambda m: rate[m])
                print("AI-H2H", json.dumps(rate), "winner", winner, flush=True)
            if not best:
                res.append({"id": c["id"], "subj": c["subj"], "result": "rejected", "title": c["title"], "judge": j if "j" in dir() else None})
                continue
            m, raw, j, hv = best
            parts = [p for p in (j.get("parts") or []) if isinstance(p, dict) and 0 <= float(p.get("x", -1)) <= 1 and 0 <= float(p.get("y", -1)) <= 1][:4]
            labelled = False
            final = raw
            if len(parts) >= 2:
                comp = compose(raw, parts)
                jl = judge(run, comp, c, labelled=True)
                if jl.get("labels", 0) >= 8 and jl.get("concept", 0) >= 8:
                    final, labelled = comp, True
            k, _ = F.store(c["chapter_id"].split("-", 3)[-1][:12], final)
            if db()["witcards"].find_one({"figure.key": k}):
                res.append({"id": c["id"], "subj": c["subj"], "result": "duplicate", "title": c["title"]})
                continue
            apply(c, k, m, labelled, {"concept": j.get("concept"), "clarity": j.get("clarity")})
            hashes.append(hv)
            done += 1
            res.append({"id": c["id"], "subj": c["subj"], "result": "ai", "model": m, "labelled": labelled, "score": [j.get("concept"), j.get("clarity")], "title": c["title"]})
            print("AI-OK", c["id"], m, "labelled" if labelled else "plain", j.get("concept"), j.get("clarity"), flush=True)
    except CapReached as e:
        print("AI-CAP", str(e)[:120], flush=True)
    out = {"ai_cards": done, "web_cards": sum(1 for r in res if r["result"] == "web"), "rejected": sum(1 for r in res if r["result"] == "rejected"),
           "h2h": h2h, "winner": winner, "spent_ai": round(run.spent(), 4), "spent_web": round(web.spent(), 4), "results": res}
    if prev:
        out["results"] = prev.get("results", []) + res
        out["passes"] = prev.get("passes", 1) + 1
    json.dump(out, open(OUT, "w"), indent=1)
    return out


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview("ai-illus pilot")
    if sys.argv[1:2] == ["pilot"]:
        r = pilot()
        print("AI-PILOT", json.dumps({k: v for k, v in r.items() if k != "results"}))


# ---------- root (iteration 105): the ADVERSARIAL judge, a different model family from the generator ----------
ADV = ("anthropic", "claude-sonnet-5-5")
ADV_PROMPT = ("You are a strict NEET / JEE examiner reviewing an illustration for the revision card below. List EVERY scientific error, "
              "every missing element the card requires, any misleading geometry or direction, any artifact (extra limbs, melted shapes, "
              "fake text, impossible anatomy / apparatus) and any illegible or wrongly placed label. Be adversarial: if unsure, list it. "
              "Then score accuracy 0-10 (10 = a textbook could print it for THIS card). The art is DELIBERATELY label-free: our code adds "
              "labels later, so a missing label or missing text is NEVER an error on its own - unless code labels are present, then check them.")


def adversarial(run, raw, c, labels: bool = False) -> dict:
    extra = " The labels and leader dots were added by code: check that EACH dot sits ON the part its label names." if labels else ""
    r = _json(run.ai("vision", *ADV, "You review figures for exam revision cards. Reply with JSON only.",
                     f"{ADV_PROMPT}{extra}\nCARD: {c['title']} - {c.get('gist', '')}\n{str(c.get('core', ''))[:600]}\n"
                     'Reply {"errors": ["..."], "accuracy": n}', images=[_b64(raw, 1024)], est=0.02, params={"max_tokens": 2000}))
    errs = [e for e in (r.get("errors") or []) if str(e).strip()]
    return {"errors": errs, "accuracy": r.get("accuracy", 0), "ok": not errs and (r.get("accuracy") or 0) >= 8}


def calibrate() -> dict:
    """The 14 pilot images vs the independent review (iteration 105): must reject >= 6 of its 8 failures."""
    from .approvals import check
    from .core import FIG_PREFIX, get_blob
    check("ai-illus-calib", "ai-illus", 0.50)
    run = Run("ai-illus-calib", 0.50, bucket="ai-illus")
    cal = json.load(open("/app/memory/product/phase62/ai_illus_calib105.json"))
    out = {}
    for cid, v in cal.items():
        j = adversarial(run, get_blob(FIG_PREFIX + v["key"]), v)
        out[cid] = {"review": v["verdict"], "judge_ok": j["ok"], "accuracy": j["accuracy"], "errors": j["errors"][:3]}
        print("CALIB", cid, v["verdict"], "->", "accept" if j["ok"] else "reject", j["accuracy"], "|", "; ".join(map(str, j["errors"][:2]))[:160], flush=True)
    rej_fail = sum(1 for o in out.values() if o["review"] == "fail" and not o["judge_ok"])
    keep_ok = sum(1 for o in out.values() if o["review"] == "keep" and o["judge_ok"])
    res = {"rejects_of_8_failed": rej_fail, "accepts_of_6_kept": keep_ok, "pass": rej_fail >= 6, "spent": round(run.spent(), 4), "cards": out}
    json.dump(res, open("/app/memory/product/phase62/ai_illus_calib105_result.json", "w"), indent=1)
    return res


if __name__ == "__main__" and sys.argv[1:2] == ["calibrate"]:
    r = calibrate()
    print("CALIB-RESULT", json.dumps({k: v for k, v in r.items() if k != "cards"}))
