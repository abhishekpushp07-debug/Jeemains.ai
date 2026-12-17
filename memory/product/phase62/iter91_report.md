# Iteration 91 fixes + Nuclei 13.6 + Chemistry pre-flight (Dec 2026)

## 1. Exponents (app-wide gate + data)
- `texfix.fix_exponents` / `bad_exponents` (part of `leaks()`): canonical `×10` + superscript digits with at most one leading `⁻`.
  Rejects/fixes `⁻⁺`, U+2010/2011/2012/2013/2212 inside exponents, `10^-6`, `10^(−6)`, `1e-4`, unassigned U+2072/U+2073, `10⁻5`.
  `texfix.sci(x)` is the single number formatter for figures (pH, photons, oil drop).
- Data: 68 cards rewritten; app-wide `bad_exponents` = 0. epac-v3-016 `10⁻⁺` → `10⁻⁶`; ei-v3-039/042 μ₀ = 4π × 10⁻⁷.

## 2. Numbers / content
- verify prompt: every derived geometric quantity (r from circumference, A = πr², etc.) is recomputed explicitly.
- ei-v3-025: circumference 1 m → r = 1/2π m, A = 1/4π ≈ 0.0796 m² → ε = 7.96 mV, E = 7.96 mV/m.
- ew-v3-052 trap rewritten (B₀ = E₀/c, B ⊥ E ⊥ k). roaoi-v3-033 example replaced with a real worked case.
- Chemical formulas: `texfix.fix_formulas` (chemistry chapters) → Unicode subscripts (H₂O, H₂O₂, 2H₂); sbc-06 fixed; gate = 0.

## 3. Figures
- emwave: E and B drawn with the same sine, in phase, B in the perpendicular plane (no x-shift); ew-v3-052/057 re-rendered.
- Real font metrics: `kit.measure` now uses PIL with the actual Geist / DejaVu fonts per rendered line (clipping + collisions).
- nreaction: multiplicity (`3 1/0 n` → 3 ¹₀n) counts in A/Z conservation; Q in the figure must equal the card's Q (gate);
  n-v3-050 re-rendered with Q = card value. Nuclide superscript/subscript numbers count as card numbers in the number gate.
- optics: object distance in the figure must equal card u/f (gate); roaoi-v3-049 re-rendered.
- particles: liquid = close-packed but disordered; sbc-v3-006 re-rendered. Venn only when the card speaks of sets/overlap
  (gate); sbc-v3-062 → bar figure of the mole fractions.
- field arrows follow E at each arrow (verified: 0 inward arrows on +q); ecaf-v3-060 re-rendered.
- dnoram-v3-023, n-v3-049, semdasc-v3-030: off-idea flow figures re-rendered from card text.
- No-figure publish gate (gold.publish): a card without a figure gets a code concept figure or is not published.
  Physics/Chemistry cards without a figure: 0 (the 5 named cards got figures). Pilot maths/biology seed cards untouched.
- Spend on these fixes: $0.20 of reserve (cap $0.40).

## 4. Nuclei 13.6
- Top-up: 8 planned, 7 published after verify (s05), $0.145 (physics bucket).

## 5. Atoms (capability pre-flight run)
- 82 live cards; first-pass on capability-judged template cards 11/29 (38 %) — the batch contact-sheet judge was laxer than
  the per-card judge (Rutherford template had kinked paths; hlevels drew a default transition). Fixed: Rutherford paths now
  integrated Coulomb hyperbolas; hlevels supports `[1,"inf"]` and `[]`; capflight sheets 6 tiles (480 px) with the per-card
  strictness wording.

## 6. Chemistry pre-flight (batch 1, no drafting yet)
- NCERT chemistry headings are mixed-case → section parser now walks the canonical section list (name-matched).
- New templates: crt (cathode/canal rays), oildrop (Millikan), debroglie (standing wave orbit); filled orbital lobes with
  phase signs and axis labels.
- Structure of Atom re-run: 92 ideas, 53 template-planned, 44 pass the capability judge (83 % of template ideas),
  template coverage 48 % of ideas — below the 80 % rule; more templates needed before drafting.
- Tests: 107 passed (phase61/62), /api/openapi.json 200.
