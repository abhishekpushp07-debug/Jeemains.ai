# W4 Maths12 + all-tiles cleanup ($0) · root 22 Dec

Snapshots: `snap_math12_cleanup_20261222T0425.json` (items 1–2 + flagged sets), `snap_q3_retire_math12_20261222T0425.json` (item 4). All changes went back through the importer gates.

## 1. Placeholder ellipsis and bare anchors (all published tiles: Physics, Chemistry, Maths)
- New lint rule `placeholder_ellipsis` (lint.py, in anchor_flags + fact_flags, so the factory/importer can never emit it): bans `(...)`/`(…)` and an ellipsis straight after `=`, `(`, `:`, `⇒`, `→` (a hidden formula). Genuine series ellipsis between/after terms stays (`1² + 2² + … + n²`, `n = 0, 1, 2…`, `f(aₙ₋₁, aₙ₋₂, …)`).
- Scan: 13 ellipsis hits; 10 are genuine series continuations (kept: `P = P₁ + P₂ + …`, `n = 0, 1, 2...`, `φ = 0, 2π, 4π...`, `F⃗₁ = F⃗₁₂ + F⃗₁₃ + ...`, `Aromatic: 2, 6, 10, 14...`, `aₙ = f(aₙ₋₁, aₙ₋₂, ... )`, `a₁ + a₂ + a₃ + ...`, `1, 1, 2, 3, 5, 8...`, `Divide by p₁! p₂!...`, `A = |A₁| + A₂ + |A₃|...`); 3 placeholders fixed. Bare left-side anchors: 3 found, 2 completed (`sin⁻¹ x` in tf-v3-108 is a notation-concept set, kept). Every full formula fits (no square fallback needed, nothing retired).

| set_id | tile | from | to | why |
|---|---|---|---|---|
| mf-wc-chem12-s-v3-112 | mf-wc-chem12-s-v3-112.f1 | Value: 0.52 K kg mol⁻¹ | (retired: within-set duplicate) | near-duplicate |
| mf-wc-chem12-s-v3-112 | mf-wc-chem12-s-v3-112.r4 | Kb = 0.52 K kg mol⁻¹ | (retired: within-set duplicate) | near-duplicate |
| mf-wc-chem12-s-v3-133 | mf-wc-chem12-s-v3-133.f2 | Kb: 2.53 K kg/mol | (retired: within-set duplicate) | near-duplicate |
| mf-wc-math11-set-v3-024 | anchor | Ellipses (...) | Ellipsis: 1, 2, 3, … | placeholder ellipsis |
| mf-wc-math12-itf-v3-061 | anchor | 2 tan⁻¹ x = sin⁻¹(...) | 2 tan⁻¹ x = sin⁻¹(2x/(1 + x²)) | placeholder ellipsis |
| mf-wc-math12-itf-v3-063 | anchor | 2 tan⁻¹ x = tan⁻¹(...) | 2 tan⁻¹ x = tan⁻¹(2x/(1 − x²)) | placeholder ellipsis |
| mf-wc-math12-itf-v3-070 | anchor | 3 sin⁻¹ x | 3 sin⁻¹ x = sin⁻¹(3x − 4x³) | bare left side |
| mf-wc-math12-itf-v3-071 | anchor | 3 cos⁻¹ x | 3 cos⁻¹ x = cos⁻¹(4x³ − 3x) | bare left side |
| mf-wc-math12-itf-v3-077 | mf-wc-math12-itf-v3-077.f2 | Thus, x=0 is the only solution | (retired: within-set duplicate) | near-duplicate |

Conditions stay as facts (e.g. itf-v3-061 keeps `Condition: |x| ≤ 1`, itf-v3-070 `Domain: x ∈ [−½, ½]`).

## 2. Within-set duplicates and worked-example sets
- Deterministic duplicate test: same canonical token sequence after dropping filler (thus/so/only/valid/the…), or one tile's sequence (≥ 4 tokens, with its value) contained in the other's. Mirror pairs (x-axis/y-axis, ∪/∩, â = b̂ vs |a⃗| = |b⃗|) were rejected on review.
- Retired: chem12-s-v3-133 `Kb: 2.53 K kg/mol` (kept `Benzene: Kb = 2.53 K kg/mol`); chem12-s-v3-112 `Value: 0.52 K kg mol⁻¹` and `Kb = 0.52 K kg mol⁻¹` (kept `Water: Kb = 0.52 K kg/mol`).
- **itf-v3-077 not changed:** dropping `Thus, x=0 is the only solution` would leave 1 fact (below minimum, so the whole set would retire), and it is a worked-example set, which root said not to retire now. It is flagged for the W9/W10 audit with the duplicate noted.
- Importer: {'imported': 7, 'rejected': [], 'status': 'ok'}
- Worked-example sets flagged (`audit_flags: ["worked_example"]` + `audit_note` on the set, no content change): 14

  - mf-wc-phy11-uam-v3-002 · `n₁u₁ = n₂u₂` · worked-example card title · card: Numerical measure and units in results
  - mf-wc-phy11-mpos-v3-050 · `Series Wires` · worked-example card title · card: Series Wires: Calculating Total Elongation
  - mf-wc-phy11-t-v3-033 · `1 calorie` · worked-example card title · card: Calorie Definition: Water from 14.5°C to 15.5°C
  - mf-wc-phy12-a-v3-038 · `r₀ for 5.5 MeV on Au` · worked-example card title · card: Numerical Value of r₀ for 5.5 MeV Alpha on Gold
  - mf-wc-phy12-n-v3-007 · `Chlorine atomic mass` · worked-example card title · card: Chlorine Case Study: Isotopic Mixture
  - mf-wc-phy12-n-v3-030 · `Mass defect ΔM` · worked-example card title · card: Calculation of Mass Defect ΔM
  - mf-wc-phy12-es-v3-003 · `T = MSR + (N × LC)` · worked-example card title · card: Calculating Total Reading with Vernier Calipers
  - mf-wc-phy12-es-v3-168 · `1/θ = (k/E)R + (kG/E)` · worked-example card title · card: Determining k and G from 1/θ vs R Graph
  - mf-wc-phy11-g-v3-027 · `11.2 km/s` · worked-example card title · card: Numerical Value: Earth's 11.2 km/s Barrier
  - mf-wc-phy12-epac-v3-117 · `p(total) = Nₐ × p(molecule)` · worked-example card title · card: Calculating total dipole moment of a mole
  - mf-wc-phy12-epac-v3-138 · `V = kQ/r` · worked-example card title · card: Calculating Potential: Numerical Example
  - mf-wc-chem11-sbc-v3-010 · `Physical properties` · worked-example card title · card: Calculating Product Mass: 2 Moles of Water
  - mf-wc-math12-de-v3-112 · `x² + 1 = 0` · solution wording · card: Solutions to Algebraic Equations as Numbers
  - mf-wc-math12-itf-v3-077 · `sin⁻¹(1−x) − 2sin⁻¹ x = π/2` · solution wording · card: The Equation sin⁻¹(1-x) - 2 sin⁻¹ x = π/2

## 3. Cramped single-letter labels
- Scan (trig/geometry `p =`, `b =`, `h =` with ≥ 2 labels): 1 genuine hit, does not fit expanded, left as is: `sin⁻¹(a/c): p = a, h = c` (itf-v3-072; `perpendicular = a, hypotenuse = c` fails the fit gate). One false hit ignored: va-v3-053 `b = λa` (b is a vector).

## 4. math12 q3 retire (conservative, same rule as math11) + overbar/abbreviation re-scan
- 7 tiles retired · 4 sets trimmed and re-imported · 3 sets retired whole (below the 2-fact minimum) · importer {'mf': {'imported': 4, 'rejected': [], 'status': 'ok'}}
- Kept on review (they state a property or convention): `Allows flat segments`, `Represents concavity change`, `Standard forms: center origin`, `Represents plane rotation`, `Makes identical angles`, `θ is the acute angle`.

| set_id | fact_id | tile | reason | anchor | set retired |
|---|---|---|---|---|---|
| mf-wc-math12-aoi-v3-097 | mf-wc-math12-aoi-v3-097.f1 | Split at: zeros of function | method tip | Area to x-axis | yes |
| mf-wc-math12-d-v3-003 | mf-wc-math12-d-v3-003.f2 | Symbol: Vertical bars || | label | |A| = det(A) | no |
| mf-wc-math12-d-v3-040 | mf-wc-math12-d-v3-040.f1 | Multiply equation by A⁻¹ | method tip | A⁻¹ from Polynomials | no |
| mf-wc-math12-p-v3-141 | mf-wc-math12-p-v3-141.f1 | E is the fair price | label | E(X) = Σ xᵢ P(xᵢ) | no |
| mf-wc-math12-va-v3-080 | mf-wc-math12-va-v3-080.f2 | Allows expansion of i, j, k | meta | a⃗ × (b⃗ + c⃗) = a⃗ × b⃗ + a⃗ × c⃗ | yes |
| mf-wc-math12-va-v3-062 | mf-wc-math12-va-v3-062.f2 | Avoids calculating θ | meta | |a⃗×b⃗|² = |a|²|b|²−(a·b)² | no |
| mf-wc-math12-va-v3-088 | mf-wc-math12-va-v3-088.f2 | a is the scalar part | label | q = a + bi + cj + dk | yes |

- Overbar / vector-mark scan on math12: 0 hits (alignment + pattern scan).
- Abbreviations: `Max: |a||b| at θ = 0` → `Maximum: |a||b| at θ = 0`; `Min: -|a||b| at θ = π` → `Minimum: -|a||b| at θ = π`; `Mag: area of parallel­ogram` → `Magnitude: area of parallel­ogram` · importer {'mf': {'imported': 2, 'rejected': [], 'status': 'ok'}}
