# Overbar / vector-mark + abbreviation regate ($0) · root 22 Dec

- snapshot `snap_overbar_20261222T0320.json` · scope: ALL published tiles (Physics, Chemistry, Maths)
- font check: U+0304 (combining macron) has the same coverage as the already-safe hat U+0302 in the app's tile fonts (Geist-700 has both; Geist-600 neither, falls back like the vector arrow U+20D7) -> lint SAFE_MARK now includes U+0304; marks written as base letter + U+0304 (x̄, z̄, ν̄).
- scan: deterministic alignment of each tile against its source cards' text (marks stripped, subscripts/brackets/spaces normalised; a mark is a hit only where every source occurrence of that window carries it) + pattern scan (mean LHS `x = …Σ…`, deviation `xᵢ − x`, same operand `z − z`, trailing `− x²`), each only where the source writes the marked symbol.
- scan hits rejected on review: `Fcf = mω² R` (a magnitude: no arrow), `σ²(x + a) = σ²(x)` (x is the variable, not the mean). Retired earlier by the q3 pass: `(xᵢ − x)² ≥ 0`, `σ² = Σfixi²/N − x²` sets.
- importer: {'mf': {'imported': 10, 'rejected': [], 'status': 'ok'}}

| set_id | tile | from | to |
|---|---|---|---|
| mf-wc-chem11-soa-v3-028 | anchor | ν = RH(1/n₁²−1/n₂²) | ν̄ = RH(1/n₁²−1/n₂²) |
| mf-wc-chem12-e-v3-124 | mf-wc-chem12-e-v3-124.f2 | Freq: 550 to 5000 Hz | Frequency: 550 to 5000 Hz |
| mf-wc-math12-i-v3-143 | mf-wc-math12-i-v3-143.f2 | Coeff: 1/(a·b) before tan⁻¹ | Coefficient: 1/(a·b) before tan⁻¹ |
| mf-wc-math11-cnaqe-v3-019 | anchor | Im(z) = (z − z)/(2i) | Im(z) = (z − z̄)/(2i) |
| mf-wc-math11-p-v3-016 | mf-wc-math11-p-v3-016.f1 | Prob: P(A ∩ B) = 0 | Probability: P(A ∩ B) = 0 |
| mf-wc-math11-s-v3-004 | mf-wc-math11-s-v3-004.f1 | Pos: (n+1)/2 if n is odd | Position: (n+1)/2 if n is odd |
| mf-wc-math11-s-v3-022 | anchor | x = (Σ fᵢ xᵢ)/N | x̄ = (Σ fᵢ xᵢ)/N |
| mf-wc-math11-s-v3-034 | anchor | Σ fᵢ |xᵢ − x| | Σ fᵢ |xᵢ − x̄| |
| mf-wc-math11-s-v3-034 | mf-wc-math11-s-v3-034.f2 | fi |xi − x| for grouped data | fi |xi − x̄| for grouped data |
| mf-wc-math12-aod-v3-046 | mf-wc-math12-aod-v3-046.f1 | Max: f(c) ≥ f(x) nearby | Maximum: f(c) ≥ f(x) nearby |
| mf-wc-math12-aod-v3-047 | mf-wc-math12-aod-v3-047.f2 | Max: P'(x) = 0 and P''(x) < 0 | Maximum: P'(x) = 0 and P''(x) < 0 |

Kept (abbreviation would not fit): `Approx: ΣF(x)Δx`; `Hot/Conc: NaClO₃ + NaCl`; `Conc: 0.03% by volume`
`Temp:` is left alone (it marks temporary element names, not temperature).
