"""Owner (19 Dec): per-chapter Biology targets toward 6,000 live cards. Share = NCERT length (pages, rationalised NCERT; refined
to the section text length once a chapter's text is extracted) x NEET weight (dense physiology / genetics / plant physiology /
reproduction / biotech / ecology x1.3; Living World and Biological Classification x0.7; the rest x1.0), scaled to 6,000."""
TOTAL = 6000
DENSE, LIGHT = 1.3, 0.7
PAGES = {  # chapter id -> (NCERT pages, weight)
    "neet-bio-11-the-living-world": (12, LIGHT), "neet-bio-11-biological-classification": (14, LIGHT),
    "neet-bio-11-plant-kingdom": (16, 1.0), "neet-bio-11-animal-kingdom": (20, 1.0),
    "neet-bio-11-morphology-of-flowering-plants": (16, 1.0), "neet-bio-11-anatomy-of-flowering-plants": (14, 1.0),
    "neet-bio-11-structural-organisation-in-animals": (12, 1.0), "neet-bio-11-cell-the-unit-of-life": (16, 1.0),
    "neet-bio-11-biomolecules": (18, 1.0), "neet-bio-11-cell-cycle-and-cell-division": (12, 1.0),
    "neet-bio-11-photosynthesis-in-higher-plants": (18, DENSE), "neet-bio-11-respiration-in-plants": (14, DENSE),
    "neet-bio-11-plant-growth-and-development": (12, DENSE), "neet-bio-11-breathing-and-exchange-of-gases": (10, DENSE),
    "neet-bio-11-body-fluids-and-circulation": (14, DENSE), "neet-bio-11-excretory-products-and-their-elimination": (12, DENSE),
    "neet-bio-11-locomotion-and-movement": (14, DENSE), "neet-bio-11-neural-control-and-coordination": (14, DENSE),
    "neet-bio-11-chemical-coordination-and-integration": (14, DENSE),
    "neet-bio-12-sexual-reproduction-in-flowering-plants": (18, DENSE), "neet-bio-12-human-reproduction": (16, DENSE),
    "neet-bio-12-reproductive-health": (10, DENSE), "neet-bio-12-principles-of-inheritance-and-variation": (26, DENSE),
    "neet-bio-12-molecular-basis-of-inheritance": (30, DENSE), "neet-bio-12-evolution": (18, 1.0),
    "neet-bio-12-human-health-and-disease": (18, 1.0), "neet-bio-12-microbes-in-human-welfare": (10, 1.0),
    "neet-bio-12-biotechnology-principles-and-processes": (16, DENSE), "neet-bio-12-biotechnology-and-its-applications": (10, DENSE),
    "neet-bio-12-organisms-and-populations": (18, DENSE), "neet-bio-12-ecosystem": (14, DENSE),
    "neet-bio-12-biodiversity-and-conservation": (10, DENSE),
}


def targets() -> dict:
    w = {k: p * f for k, (p, f) in PAGES.items()}
    s = sum(w.values())
    t = {k: max(75, round(TOTAL * v / s)) for k, v in w.items()}  # never below the breadth size
    k_big = max(t, key=t.get)
    t[k_big] += TOTAL - sum(t.values())  # round to exactly 6,000
    return t


def markdown(live: dict) -> str:
    t = targets()
    rows = ["| Chapter | NCERT pages | weight | target | live | to add |", "|---|---|---|---|---|---|"]
    for k, v in sorted(t.items(), key=lambda kv: -kv[1]):
        p, f = PAGES[k]
        rows.append(f"| {k.replace('neet-bio-', '')} | {p} | {f} | {v} | {live.get(k, 0)} | {max(0, v - live.get(k, 0))} |")
    rows.append(f"| **total** | | | **{sum(t.values())}** | **{sum(live.get(k, 0) for k in t)}** | **{sum(max(0, v - live.get(k, 0)) for k, v in t.items())}** |")
    return "\n".join(["## Biology depth targets (toward 6,000 live cards)", "", __doc__.strip(), ""] + rows + [""])
