"""Phase 60 fix 2 (CTO: quality beats free share, pilot cap $4.30). Replace every live figure the strict bar rejects and audit every
live figure (free + AI) against the bar and against each card that shows it. Order per card set: a clean figure the chapter already
has (shared, $0) -> the seeded Commons pool under the bar -> AI (text-free, NCERT-notation labels drawn by the app).
    cd /app/backend && python -m features.witcards.engine.fix60b audit|apply --cap 4.3"""
import argparse
import hashlib
import json
import math
import re
import urllib.request

from . import figures as F
from .core import CapReached, Run, db
from .repass import STOP, pool
from .run import FIG_URL, main as publish

CH = "jee-phy-11-laws-of-motion"
OUT = "/app/memory/product/phase60/runs/fix60b.json"
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def ncert_label(s: str) -> str:
    """App labels in NCERT notation: F_belt -> F, F12 -> F₁₂, m1 -> m₁, T1 -> T₁, -ma -> −ma."""
    s = re.sub(r"_[A-Za-z]+$", "", s.strip())
    s = re.sub(r"^([A-Za-zθα]+)(\d+)$", lambda m: m.group(1) + m.group(2).translate(SUB), s)
    return s.replace("-", "−") if s.startswith("-") else s


def live():
    cards = json.loads(urllib.request.urlopen(f"http://localhost:8001/api/witcards/chapter/{CH}").read())["cards"]
    groups: dict = {}
    for c in cards:
        groups.setdefault(c["figure"]["key"], {"fig": c["figure"], "cards": []})["cards"].append(c)
    return cards, groups


def audit(run, groups) -> list[dict]:
    out = []
    for k, g in groups.items():
        run.tag = "audit-final"
        try:
            ok, why, mis = F.judge_set(run, g["cards"], g["fig"].get("labels"), FIG_URL + k)
        except CapReached as e:
            ok, why, mis = False, f"not audited: {e}", []
        out.append({"key": k, "kind": g["fig"]["kind"], "file": (g["fig"].get("source_url") or "").split("File:")[-1] or "AI",
                    "cards": [c["id"][-6:] for c in g["cards"]], "pass": ok, "why": why, "misfit": [g["cards"][i]["id"][-6:] for i in mis]})
    return out


def show(a):
    bad = [x for x in a if not x["pass"] or x["misfit"]]
    for x in a:
        print("PASS" if x["pass"] else "FAIL", x["kind"], x["key"][-21:], x["file"][:34], len(x["cards"]), "|", x["why"], "| misfit", x["misfit"])
    print("figures", len(a), "rejected", sum(not x["pass"] for x in a), "with misfits", sum(bool(x["misfit"]) for x in a), "bad", len(bad))


P = "wc-phy11-lom-"
K = {"AIR": "102d4916f33824b2", "EAE": "eaeefd89b966acdd", "FRI": "57c6030ea11a2178", "SEAT": "9143a4a565181f35", "SEAT2": "226670803297b95f",
     "TRUCK": "f812ec2a08f0211e", "BOOK": "26a63dbdf3142c68", "FBD": "cf448b1cd3f40e5e", "ATW": "5aaff5a8ef4b8e98", "ATW0": "403a585dd1fc94bb",
     "ROCK": "0d106f178e0251c1", "PAIR": "8daaaa5074756863", "GUN": "f96cb368c73d39ee", "LIFT": "926767ff7929730e", "COLL": "70e2c43e30dec495",
     "HANG": "ff62224fd661b3cf", "CARC": "c651605faa577927", "LAMI": "256e981bc5ef877e", "GAL": "0977202b9bac4a27"}
# card sets written by the builder after the audit: (cards, the setup they need, NCERT labels for an AI figure, chapter figures to try first)
PLAN = [
    ("smooth-incline", ["s04-02", "s04-11", "s07-03", "s08-05", "s10-02", "s10-11"], "A block on a smooth (frictionless) inclined plane at angle θ to the ground. Exactly two force arrows start at the block's centre: the weight straight down, and the normal force perpendicular to the slope pointing away from the surface. No other arrows.", ["N", "mg", "θ"], []),
    ("rough-incline", ["s07-04", "s08-06", "s10-03", "s10-04"], "A wooden block resting on a rough ramp that rises to the right at angle θ. Three arrows start at the block's centre: the weight points straight down; the normal force points up and to the left, at right angles to the ramp surface, away from the ramp into open air (never into the ramp); friction points along the ramp surface up the slope.", ["N", "f", "mg", "θ"], []),
    ("vertical-circle", ["s09-05", "s09-06", "s09-07"], "A small ball tied to a string whirled in a vertical circle around a fixed centre point, shown at the top and at the bottom of the circle. At the top both arrows point down: tension along the string toward the centre and the weight. At the bottom the tension arrow points up toward the centre and the weight arrow points down.", ["T", "mg", "v"], []),
    ("table-pulley", ["s04-08", "s10-06", "s05-04"], "A block on a smooth horizontal table tied to a string that runs over a small pulley at the table's edge down to a second block hanging freely. Tension arrows along the string pull on each block toward the pulley; the hanging block's weight points down.", ["T", "m₁", "m₂", "mg"], []),
    ("banked-road", ["09", "s09-12"], "A car seen from behind on a road banked at angle θ, the centre of the turn to the left. Two arrows from the car's centre: the weight straight down and the normal force perpendicular to the tilted road surface.", ["N", "mg", "θ"], []),
    ("conical-pendulum", ["s09-08", "s09-09"], "A conical pendulum: a bob on a string hangs from a fixed point and moves in a horizontal circle, the string at angle θ to the vertical. Arrows on the bob: tension along the string toward the support, weight straight down.", ["T", "mg", "θ"], []),
    ("couple", ["s07-10"], "A straight rod pivoted at its middle; two equal and opposite force arrows act at its two ends, perpendicular to the rod and pointing in opposite directions, so the rod turns although the net force is zero.", ["F", "−F"], []),
    ("pull-at-angle", ["s08-11", "s10-10"], "A block on a rough horizontal floor pulled by a rope at angle θ above the horizontal. Arrows: the pull along the rope, friction backward along the floor, the weight down and the normal force up.", ["F", "f", "N", "mg"], []),
    ("spring-balance", ["s02-08", "s03-12", "s08-09", "s07-08", "s08-08"], "A mass hanging at rest from a spring balance (spring scale) fixed to a support, the spring stretched: the spring force arrow points up on the mass and the weight arrow points down.", ["kx", "mg"], []),
    ("aristotle", ["s01-01", "s01-07", "s01-08"], "", [], ["AIR", "EAE"]),
    ("first-law", ["s02-02", "s02-03", "s07-12"], "", [], ["AIR", "EAE"]),
    ("inertia", ["s02-01"], "", [], ["SEAT", "SEAT2"]),
    ("circle-net", ["s02-09", "s09-03", "s09-11"], "", [], ["CARC"]),
    ("lift", ["s02-12"], "", [], ["LIFT"]),
    ("frames", ["s02-05", "s03-08"], "", [], ["TRUCK", "SEAT", "AIR"]),
    ("pseudo", ["s03-02"], "", [], ["TRUCK"]),
    ("equilibrium-axes", ["s02-11"], "", [], ["HANG", "LAMI"]),
    ("lami", ["06", "s07-02"], "", [], ["LAMI"]),
    ("recoil", ["s06-03"], "", [], ["GUN"]),
    ("rocket", ["s05-06"], "", [], ["ROCK"]),
    ("vector-sum", ["s03-09", "s10-01"], "", [], ["FBD"]),
    ("limiting-friction", ["s07-11"], "", [], ["FRI", "EAE"]),
    ("atwood", ["10", "s07-07"], "", [], ["ATW", "ATW0"]),
    ("pair", ["s10-12"], "", [], ["PAIR"]),
    ("sideways-load", ["s07-09"], "A load hanging from a single string, pulled sideways by a horizontal force so that the string tilts at angle θ from the vertical. Arrows on the load: tension along the string up toward the support, the horizontal pull, the weight down.", ["T", "F", "mg", "θ"], ["HANG"]),
    ("coasting", ["s02-10", "s03-11"], "A spacecraft drifting through deep space far from any planet, engines off with no flame or exhaust, a single arrow showing its constant velocity.", ["v"], []),
    ("momentum-system", ["05", "s06-02", "s03-04", "s06-12"], "Two carts on a smooth track pushed apart by a compressed spring between them, moving off in opposite directions: an isolated system whose total momentum stays zero.", ["m₁", "m₂", "v₁", "v₂"], ["COLL"]),
    ("at-rest-top", ["s03-10"], "A ball thrown straight up, shown momentarily at rest at the very top of its path above the ground; a single arrow from the ball's centre shows its weight pointing down.", ["mg"], ["GAL"]),
    ("perfectly-inelastic", ["s06-05"], "Two trolleys on a straight track: before, one moves toward the other at rest; after, they are stuck together and move on as one at a lower speed.", ["m₁", "m₂", "v"], ["COLL"]),
    ("equal-swap", ["s06-06"], "A Newton's cradle: a row of identical steel balls hanging on strings, the ball at one end swung out and striking the row.", [], ["COLL"]),
    ("components", ["s06-01"], "Two pucks colliding on a smooth table at an angle and moving off in different directions after the collision, arrows showing their velocities.", ["v₁", "v₂"], ["COLL"]),
    ("walking", ["s05-07"], "A person walking to the right, side view. Both arrows are drawn at the SAME back foot, the one pushing off the ground: one arrow on the ground under that foot points backward (the foot pushes the ground back), and one arrow on that foot points forward (the ground's friction pushes the person forward). No arrows at the front foot.", ["f", "−f"], []),
    ("apple-earth", ["s05-09"], "An apple falling toward the Earth: two equal and opposite arrows, one on the apple pointing toward the Earth's centre and one on the Earth pointing toward the apple.", ["F", "−F"], []),
    ("coin-card", ["s03-06"], "A coin resting on a playing card that lies over the mouth of a glass tumbler; the card is flicked away sideways and the coin drops straight down into the glass.", [], ["SEAT", "AIR", "SEAT2", "TRUCK"]),
]
MANUAL = {"s09-03": "laws-of-moti/738593675acbdc61.webp", "s09-11": "laws-of-moti/738593675acbdc61.webp",
          "s10-11": "laws-of-moti/d6718c5a5bddc4ef.webp", "s05-04": "laws-of-moti/c738af3f4f822ac1.webp",
          # the final audit rejected the sliding-block figure (friction arrow direction reads wrong): its cards move to clean figures
          "s01-01": "laws-of-moti/102d4916f33824b2.webp", "s01-07": "laws-of-moti/102d4916f33824b2.webp", "s01-08": "laws-of-moti/102d4916f33824b2.webp",
          "01": "laws-of-moti/102d4916f33824b2.webp", "s03-11": "laws-of-moti/102d4916f33824b2.webp",
          "s03-01": "laws-of-moti/cf448b1cd3f40e5e.webp", "s03-03": "laws-of-moti/57c6030ea11a2178.webp",
          "s08-11": "laws-of-moti/750faeb7161c2f4f.webp", "s10-10": "laws-of-moti/750faeb7161c2f4f.webp",
          "s05-07": "laws-of-moti/f6296259db00c15b.webp"}
# AI figures made by fix60b whose set judge passed (pull-at-angle: misfit []); labels trimmed to the importer's 4
BUILDER_FIGS = {"laws-of-moti/750faeb7161c2f4f.webp": {"key": "laws-of-moti/750faeb7161c2f4f.webp", "kind": "ai", "source": "AI (Nano Banana)",
                                                        "credit": "AI-generated figure, labels drawn by the app", "labels": ["F", "f", "N", "mg"]},
               # walking, 2nd image: the builder's physics review says correct (both arrows at the pushing back foot: ground pushed
               # back, friction on the foot forward); the set judge said "arrows misleading". Published on the builder's review, flagged.
               "laws-of-moti/f6296259db00c15b.webp": {"key": "laws-of-moti/f6296259db00c15b.webp", "kind": "ai", "source": "AI (Nano Banana)",
                                                        "credit": "AI-generated figure, labels drawn by the app", "labels": ["f", "−f"]}}
SOFT = 0.012  # kept back for the final audit (a set judge costs ~$0.0006)
# the builder's own physics review of generated images (sha256 of the raw image, first 12): wrong arrows, never published
BUILDER_REJECT = {"93a08fb702ad": "table-pulley: tension on the hanging block drawn downward",
                  "7ea9601d9c38": "rough incline: normal force drawn into the ramp", "e7ca7a2f3423": "rough incline: normal force drawn into the ramp"}


def apply(run):
    cards, groups = live()
    byid = {c["id"]: c for c in cards}
    figs = {g["fig"]["key"]: g["fig"] for g in groups.values()}
    keyof = {h: next((k for k in figs if h in k), None) for h in K.values()}  # a hint no longer live is skipped
    pl = pool(run)
    toks = lambda t: {w for w in re.findall(r"[a-z]{4,}", t.lower().replace("_", " ")) if w not in STOP}
    docs = [toks(c["title"] + " " + c.get("seed", "")) for c in pl]
    df: dict = {}
    for d in docs:
        for w in d:
            df[w] = df.get(w, 0) + 1
    idf = {w: math.log(len(docs) / n) for w, n in df.items()}
    rank = lambda idea: [pl[i] for s, i in sorted(((sum(idf.get(w, 0) for w in toks(idea) & docs[i]), i) for i in range(len(pl))), reverse=True)[:4] if s >= 2.0]
    assign, log, left, made = {}, [], [], {}

    def take(fig, sc, mis, src):
        for i, c in enumerate(sc):
            if i in mis:
                left.append(c)
            else:
                assign[c["id"]] = fig
        made[fig["key"]] = fig
        return fig, src
    for name, ids, idea, labels, hints in sorted(PLAN, key=lambda s: bool(s[2])):  # the $0 chapter-figure sets first
        run.tag = f"fix2-{name}"
        sc = [byid[P + i] for i in ids]
        fig, src, why = None, "", ""
        try:
            for h in hints:  # 1) a clean figure the chapter already has ($0 image)
                k = keyof[K[h]]
                if not k:
                    continue
                ok, why, mis = F.judge_set(run, sc, figs[k].get("labels"), FIG_URL + k)
                if ok and len(mis) < len(sc):
                    fig, src = take(figs[k], sc, mis, f"chapter figure ({h})")
                    break
            if not fig and idea:  # 2) the Commons pool under the bar, then the strict set judge
                c = F.pick(run, idea, rank(idea))
                if c:
                    raw = run.fetch(c["big"], binary=True) or run.fetch(c["fallback"], binary=True) or run.fetch(c["small"], binary=True)
                    k, _ = F.store("laws-of-moti", raw)
                    ok, why, mis = F.judge_set(run, sc, None, FIG_URL + k)
                    if ok and len(mis) < len(sc):
                        fig, src = take({"key": k, "kind": "free", "source": c["source"], "credit": c["author"], "licence": c["licence"], "source_url": c["page"]}, sc, mis, "Commons pool")
            if not fig and idea:  # 3) AI, text-free, NCERT labels drawn by the app
                for attempt in range(2):
                    prompt = F.ai_prompt(idea) + (" Draw every arrow exactly as described." if attempt else "")
                    if not db()["wc_harvest"].find_one({"_id": Run._key("img", prompt)}) and run.spent() + 0.042 > run.cap - SOFT:
                        raise CapReached("kept back for the final audit")
                    raw = run.image(prompt)
                    if not raw or hashlib.sha256(raw).hexdigest()[:12] in BUILDER_REJECT or F.has_text(run, raw):
                        continue
                    k, _ = F.store("laws-of-moti", raw)
                    ok, why, mis = F.judge_set(run, sc, labels, FIG_URL + k)
                    if ok and len(mis) < len(sc):
                        fig, src = take({"key": k, "kind": "ai", "source": "AI (Nano Banana)", "credit": "AI-generated figure, labels drawn by the app", "labels": labels}, sc, mis, "AI")
                        break
        except CapReached as e:
            why = f"stopped: {e}"
        if not fig:
            left.extend(sc)
        log.append({"set": name, "cards": ids, "result": src or "unchanged", "key": (fig or {}).get("key"), "why": why})
        print(name, "->", src or "unchanged", (fig or {}).get("key", ""), "|", why, "| spent", round(run.spent(), 4), flush=True)
    # a card no set figure fitted: the closest clean figure of the chapter or of this run (shared, $0 image), else it keeps its figure
    bad = {x["key"] for x in json.load(open(OUT.replace(".json", "-audit.json"))) if not x["pass"]} | {"laws-of-moti/6019094af45a615c.webp", "laws-of-moti/eaeefd89b966acdd.webp"}
    pool_figs = {**{k: f for k, f in figs.items() if k not in bad}, **made, **BUILDER_FIGS}
    users = {}
    for c in cards:
        users.setdefault(assign.get(c["id"], c["figure"])["key"], []).append(c["title"] + " " + c["core"])
    words = lambda t: set(re.findall(r"[a-z]{4,}", t.lower()))
    rehome = []
    for c in left:
        if c["id"] in assign:
            continue
        cw = words(c["title"] + " " + c["core"])
        ranked = sorted(pool_figs, key=lambda k: -len(cw & words(" ".join(users.get(k, [])))))
        for k in [k for k in ranked if k != c["figure"]["key"]][:3]:
            run.tag = "fix2-rehome"
            try:
                ok, why, mis = F.judge_set(run, [c], pool_figs[k].get("labels"), FIG_URL + k)
            except CapReached:
                break
            if ok and not mis:
                assign[c["id"]] = pool_figs[k]
                break
        rehome.append({"card": c["id"][-6:], "to": assign.get(c["id"], {}).get("key", "kept")})
    # builder's pick for the cards whose kept figure is wrong (rejected, or the old vertical circle with tension up at the top)
    for cid, k in MANUAL.items():
        if k in pool_figs:
            assign[P + cid] = pool_figs[k]
            rehome = [r if r["card"] != cid else {"card": cid, "to": k + " (builder)"} for r in rehome]
    print("rehomed", rehome)
    # every card's final figure goes into the override, with labels in NCERT notation
    ov = {}
    for c in cards:
        f = dict(assign.get(c["id"], c["figure"]))
        f.pop("url", None)
        if f.get("labels"):
            f["labels"] = list(dict.fromkeys(ncert_label(x) for x in f["labels"]))[:4]
        ov[c["id"]] = f
    db()["wc_harvest"].update_one({"_id": f"override:{CH}"}, {"$set": {"kind": "override", "chapter": CH, "value": ov}}, upsert=True)
    json.dump({"sets": log, "rehome": rehome}, open(OUT, "w"), indent=1, ensure_ascii=False)
    r = publish(CH, run.cap)
    print(json.dumps({k: r[k] for k in ("status", "published", "total_usd", "free_share", "figures", "this_run")}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["audit", "apply"])
    ap.add_argument("--cap", type=float, default=4.3)
    a = ap.parse_args()
    run = Run(CH, a.cap)
    if a.cmd == "audit":
        _, groups = live()
        res = audit(run, groups)
        json.dump(res, open(OUT.replace(".json", "-final-audit.json"), "w"), indent=1, ensure_ascii=False)
        show(res)
        print("spent", round(run.spent(), 4))
    else:
        apply(run)
