"""Witcircle v6 Part 2: applies the staged changes (plan/witcircle/v6/part2/staging) to the app.

    python3 plan/witcircle/v6/part2/apply_part2.py            (dry run: every edit must find its old text)
    python3 plan/witcircle/v6/part2/apply_part2.py --apply

Run only while no regression is running (the backend reloads on every change)."""
import json
import shutil
import sys
from datetime import date
from pathlib import Path

APP = Path("/app")
HERE = Path(__file__).resolve().parent
B, F = APP / "backend", APP / "frontend"

CLASS_OF = {
    **{c: "11" for c in ("Units & Measurements", "Kinematics", "Laws of Motion", "Work Energy Power", "Circular Motion", "Centre of Mass & Collisions",
                         "Rotational Motion", "Gravitation", "Elasticity", "Fluid Mechanics", "Thermal Properties", "Thermodynamics", "Kinetic Theory",
                         "Oscillations", "Waves")},
    **{c: "12" for c in ("Electrostatics", "Capacitance", "Current Electricity", "Magnetic Effects of Current", "Magnetism & Matter",
                         "Electromagnetic Induction", "Alternating Current", "Electromagnetic Waves", "Ray Optics", "Wave Optics", "Dual Nature", "Atoms",
                         "Nuclei", "Semiconductors")},
    **{c: "11" for c in ("Mole Concept", "Atomic Structure", "Periodic Properties", "Chemical Bonding", "Chemical Thermodynamics", "Chemical Equilibrium",
                         "Ionic Equilibrium", "Redox Reactions", "General Organic Chemistry", "Hydrocarbons", "Purification & Characterisation")},
    **{c: "12" for c in ("Solutions", "Electrochemistry", "Chemical Kinetics", "d & f Block", "Coordination Compounds", "Haloalkanes & Haloarenes",
                         "Alcohols Phenols & Ethers", "Aldehydes Ketones & Carboxylic Acids", "Amines")},
    "p-Block": "11 & 12", "Practical Chemistry": "11 & 12", "Biomolecules": "11 · 12",
    **{c: "11" for c in ("The Living World", "Biological Classification", "Plant Kingdom", "Animal Kingdom", "Morphology of Flowering Plants",
                         "Anatomy of Flowering Plants", "Structural Organisation in Animals", "Cell: The Unit of Life", "Cell Cycle and Cell Division",
                         "Photosynthesis in Higher Plants", "Respiration in Plants", "Plant Growth and Development", "Breathing and Exchange of Gases",
                         "Body Fluids and Circulation", "Excretory Products and their Elimination", "Locomotion and Movement",
                         "Neural Control and Coordination", "Chemical Coordination and Integration")},
    **{c: "12" for c in ("Sexual Reproduction in Flowering Plants", "Human Reproduction", "Reproductive Health", "Principles of Inheritance and Variation",
                         "Molecular Basis of Inheritance", "Evolution", "Human Health and Disease", "Microbes in Human Welfare",
                         "Biotechnology: Principles and Processes", "Biotechnology and its Applications", "Organisms and Populations", "Ecosystem",
                         "Biodiversity and Conservation")},
}
# "Biomolecules" is both NEET Chemistry (NCERT Class 12) and NEET Biology (NCERT Class 11): by subject.
CLASS_BY_SUBJECT = {("Chemistry", "Biomolecules"): "12", ("Biology", "Biomolecules"): "11"}

WC_NEET = [
    ('''HELD = frozenset(c["id"] for c in json.loads((Path(__file__).resolve().parent / "wc_neet_held.json").read_text())["cards"])
''', '''_HELD_FILE = json.loads((Path(__file__).resolve().parent / "wc_neet_held.json").read_text())["cards"]
HELD = frozenset(c["id"] for c in _HELD_FILE)
FILE_REASONS = {c["id"]: [c.get("why", "")] for c in _HELD_FILE}
# Version 6 Part 2: the automatic checks of every NEET card (tools/wc_card_audit.py, development), each with its
# reason. Duplicates, near-duplicates and missing figures are held; a formula's spelling is for review only.
_FINDINGS_FILE = Path(__file__).resolve().parent / "wc_card_findings.json"
FINDINGS = json.loads(_FINDINGS_FILE.read_text())["cards"] if _FINDINGS_FILE.exists() else {}
REVIEW_ONLY = frozenset({"formula"})
FINDING_HOLDS = frozenset(cid for cid, fs in FINDINGS.items() if any(f["check"] not in REVIEW_ONLY for f in fs))
CLASS_OF = __CLASS_OF__
CLASS_BY_SUBJECT = {("Chemistry", "Biomolecules"): "12", ("Biology", "Biomolecules"): "11"}
_held: dict = {"at": 0.0, "value": None}


async def held(db, fresh: bool = False) -> frozenset:
    """Every NEET card held now: the reviewed list, the checks' holds, and the holds kept in wc_card_holds (a card the
    owner released there is out of every list). Read again within 30 seconds on every copy of the server."""
    now = time.monotonic()
    if fresh or _held["value"] is None or now - _held["at"] > CACHE_S:
        out = set(HELD) | set(FINDING_HOLDS)
        async for h in db.wc_card_holds.find({}, {"held": 1}):
            (out.add if h.get("held") else out.discard)(h["_id"])
        _held.update(at=now, value=frozenset(out))
    return _held["value"]


def forget_held():
    _held["value"] = None


def class_of(subject: str, chapter: str) -> str:
    return CLASS_BY_SUBJECT.get((subject, chapter)) or CLASS_OF.get(chapter, "")


def options_of(card: dict) -> list:
    o = card.get("options")
    return list(o) if isinstance(o, list) else []
''', 1),
    ('    not_held = {"id": {"$nin": sorted(HELD)}}\n', '    not_held = {"id": {"$nin": sorted(await held(db))}}\n', 1),
]
OTHER = [
    (B / "card_bank.py", [('            scope = {"exam": exam}\n',
                           '            scope = {"exam": exam, **({"id": {"$nin": sorted(await wc_neet.held(db))}} if exam == "NEET" else {})}  # v6 part 2: honest counts, held cards left out\n', 1)]),
    (B / "daily.py", [('**({"id": {"$nin": sorted(wc_neet.HELD)}} if exam == "NEET" else {})', '**({"id": {"$nin": sorted(await wc_neet.held(db))}} if exam == "NEET" else {})', 1)]),
    (B / "rapid_deck.py", [("    return {ch: [r for r in rows if r[0] not in wc_neet.HELD] for ch, rows in pool.items() if ch in on}  # NEET: held cards stay out\n",
                            "    held = await wc_neet.held(db)\n    return {ch: [r for r in rows if r[0] not in held] for ch, rows in pool.items() if ch in on}  # NEET: held cards stay out\n", 1)]),
    (B / "rf_bank.py", [("            on = await wc_neet.open_chapters(db, exam, subject)  # None for JEE; NEET: the approved chapters only\n",
                         "            on = await wc_neet.open_chapters(db, exam, subject)  # None for JEE; NEET: the approved chapters only\n"
                         "            held = await wc_neet.held(db) if on is not None else frozenset()\n", 1),
                        ('c["id"] in wc_neet.HELD', 'c["id"] in held', 1)]),
    (B / "server.py", [("import wc_control\n", "import wc_control\nimport wc_cards\n", 1),
                       ("api.include_router(wc_control.make_router())", "api.include_router(wc_control.make_router())\napi.include_router(wc_cards.make_router(db, rf_user))  # Witcircle v6 part 2: card reports, holds, fixes, review", 1),
                       ("    await wc_neet.ensure_indexes(db)\n", "    await wc_neet.ensure_indexes(db)\n    await wc_cards.ensure_indexes(db)\n", 1)]),
    (B / "witcircle.py", [('("wc_neet_chapter_log", "chapters"), ("wc_rank_log", "rank")', '("wc_neet_chapter_log", "chapters"), ("wc_rank_log", "rank"), ("wc_card_log", "cards")', 1)]),
    (B / "wc_control.py", [
        ('<section class="card" data-testid="wc-control-company">',
         '<section class="card" data-testid="wc-control-cards"><h2>NEET cards</h2><p class="muted">A held card is in no deck, daily or offline bank until you release it. A fix keeps the old card; nothing is deleted.</p>'
         '<div><button data-testid="wc-cards-held" data-what="held">Held</button> <button data-testid="wc-cards-reported" data-what="reported">Reported</button> '
         '<button data-testid="wc-cards-check" data-what="check">To check</button> <button data-testid="wc-cards-health" data-what="health">Chapter health</button></div><div id="cards"></div></section>\n'
         '<section class="card" data-testid="wc-control-company">', 1),
        ('.chip{', 'li.key{color:#7CF0A8;font-weight:600}.scroll{overflow-x:auto}\n.chip{', 1),
        ('function few(list){', '''let CARDS="held";
async function loadCards(what){CARDS=what;const box=$("cards");box.replaceChildren(el("p",{cls:"muted"},"Loading…"));
 if(what==="health"){const d=await call("witcircle/cards/health");const t=el("table");t.append(el("tr",{},...["Chapter","Class","Cards","Held","Reports",""].map(x=>el("td",{},el("b",{},x)))));
  for(const c of d.chapters)t.append(el("tr",{"data-testid":"wc-health-"+c.subject+"-"+c.chapter},el("td",{},(c.part||c.subject)+" · "+c.chapter),el("td",{},c.class),el("td",{},String(c.cards)),el("td",{},String(c.held)),el("td",{},String(c.reports)),
   el("td",{},el("button",{"data-testid":"wc-sample-"+c.subject+"-"+c.chapter,on:guard(async()=>drawCards((await call("witcircle/cards/sample?subject="+encodeURIComponent(c.subject)+"&chapter="+encodeURIComponent(c.chapter))).cards,"Five cards of "+c.chapter+" to spot-check"))},"Sample"))));
  box.replaceChildren(el("p",{cls:"muted"},d.held+" NEET cards held in all."),el("div",{cls:"scroll"},t));return}
 const d=await call("witcircle/cards/review?what="+what);drawCards(d.cards,d.total+" cards"+(d.total>d.cards.length?" (the first "+d.cards.length+" shown)":""))}
function drawCards(cards,head){const box=$("cards");box.replaceChildren(el("p",{cls:"muted","data-testid":"wc-cards-head"},head));
 for(const c of cards){const opts=el("ol",{type:"A"});(c.options||[]).forEach((o,i)=>opts.append(el("li",{cls:String(i)===String(c.answer)?"key":""},o)));
  const fix=guard(async()=>{const a=prompt("Correct option: A, B, C or D","ABCD"[Number(c.answer)]||"");if(a===null)return;const e=prompt("Explanation",c.explain||"");if(e===null)return;
   const why=prompt("Why this fix? (kept with the old card)","checked against NCERT");if(!why)return;const body={why};const k="ABCD".indexOf(a.trim().toUpperCase());
   if(k>=0&&String(k)!==String(c.answer))body.answer=k;if(e.trim()&&e.trim()!==(c.explain||""))body.explain=e.trim();if(!("answer"in body)&&!("explain"in body))return;
   await call("witcircle/cards/"+c.id+"/fix",{method:"POST",body:JSON.stringify(body)});await loadCards(CARDS);await loadHistory()});
  box.append(el("div",{cls:"card","data-testid":"wc-card-"+c.id},el("div",{cls:"muted"},(c.part||c.subject)+" · "+c.chapter+(c.held?" · held":"")+(c.reports?" · "+c.reports+" reports":"")+(c.versions?" · "+c.versions+" earlier versions kept":"")),
   el("b",{},c.prompt),opts,el("p",{cls:"muted"},"Explanation: "+(c.explain||"")),el("p",{cls:"muted"},"Why: "+(c.reasons.map(r=>r.why).filter(Boolean).join(" · ")||"no reason kept")),
   ...(c.exam==="NEET"?[el("button",{"data-testid":"wc-card-release-"+c.id,on:guard(async()=>{if(!confirm("Release this card to students?"))return;await call("witcircle/cards/"+c.id+"/release",{method:"POST",body:JSON.stringify({why:"checked in the control room"})});await loadCards(CARDS);await loadHistory()})},"Release")," ",
   el("button",{"data-testid":"wc-card-hold-"+c.id,on:guard(async()=>{await call("witcircle/cards/"+c.id+"/hold",{method:"POST",body:JSON.stringify({why:"kept held in the control room"})});await loadCards(CARDS);await loadHistory()})},"Keep held")," ",
   el("button",{"data-testid":"wc-card-fix-"+c.id,on:fix},"Fix key / explanation")]:[el("p",{cls:"muted"},"A JEE card: corrected in its card file.")])))}}
for(const b of document.querySelectorAll("[data-what]"))b.addEventListener("click",guard(()=>loadCards(b.dataset.what)));
function few(list){''', 1),
        (' if(h.what==="chapters")', ' if(h.what==="cards")return "Card "+(c.card||"")+": "+(c.did||"")+(c.why?" ("+c.why+")":"");\n if(h.what==="chapters")', 1),
        ('await loadCompany();await loadHistory()}catch', 'await loadCompany();await loadHistory();await loadCards("held")}catch', 1),
    ]),
    (F / "app/rapid/session.tsx", [
        ('import { WC_EXAM } from "@/src/witcircle/shown";\n', 'import { WC_EXAM } from "@/src/witcircle/shown";\nimport { ReportCard } from "@/src/rapid/ReportCard";\nimport { ncertOf } from "@/src/witcircle/ncert";\n', 1),
        ('                    {card.explain ? <RapidText text={card.explain} size={14} testID="rf-feedback-explanation" /> : null}\n',
         '                    {card.explain ? <RapidText text={card.explain} size={14} testID="rf-feedback-explanation" /> : null}\n'
         '                    {ncertOf(card) ? <T testID="rf-feedback-ncert" size={12} color={colors.muted}>{ncertOf(card)}</T> : null}\n'
         '                    <ReportCard key={card.id} cardId={card.id} uid={uid} />\n', 1),
    ]),
]


def main(apply: bool):
    out = {}
    t = (B / "wc_neet.py").read_text()
    for old, new, n in WC_NEET:
        assert t.count(old) == n, f"wc_neet.py: {old[:70]!r} found {t.count(old)}"
        t = t.replace(old, new.replace("__CLASS_OF__", json.dumps(CLASS_OF, ensure_ascii=False)))
    out[B / "wc_neet.py"] = t
    for path, edits in OTHER:
        t = out.get(path) or path.read_text()
        for old, new, n in edits:
            assert t.count(old) == n, f"{path.name}: {old[:70]!r} found {t.count(old)}"
            t = t.replace(old, new)
        out[path] = t
    audit = json.loads((HERE / "audit.json").read_text())
    findings = {"made": str(date.today()), "by": "tools/wc_card_audit.py (automatic checks, no AI)", "cards": audit}
    if not apply:
        print("dry run ok:", ", ".join(sorted(p.name for p in out)), f"; findings {len(audit)} cards")
        return
    for p, t in out.items():
        p.write_text(t)
    (B / "wc_card_findings.json").write_text(json.dumps(findings, indent=1, ensure_ascii=False) + "\n")
    shutil.copy(HERE / "staging/backend/wc_cards.py", B / "wc_cards.py")
    shutil.copy(HERE / "card_audit.py", B / "tools/wc_card_audit.py")
    shutil.copy(HERE / "staging/frontend/ReportCard.tsx", F / "src/rapid/ReportCard.tsx")
    shutil.copy(HERE / "staging/frontend/ncert.ts", F / "src/witcircle/ncert.ts")
    print("applied", len(out), "files + wc_cards.py, wc_card_findings.json, tools/wc_card_audit.py, ReportCard.tsx, ncert.ts")


if __name__ == "__main__":
    main("--apply" in sys.argv)
