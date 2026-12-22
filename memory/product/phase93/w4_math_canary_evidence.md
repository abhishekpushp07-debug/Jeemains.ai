# W4 evidence · Mathematics · batch canary · mode canary

- live cards 371 · eligible 330 · skipped 41 ({'worked_example': 22, 'long_derivation': 10, 'near_duplicate': 8, 'history_trivia': 1})
- spend $2.7425 · **$0.00831 per eligible card** (Must ≤ $0.004, Plan ≤ $0.003) · $0.0171 per set
- facts verified 636 · escalated to Pro 523 (82.2%) · booked since plan $2.7425
- calibration: Pro re-checked 29 Flash accepts, agreed on 22 = **75.9%** (threshold 97%) -> ALL facts to Pro
- card_review (q0 no): 61

| chapter | live | eligible | struct $0 sets | writer cards | sets (card / Q↔A) | cov. eligible | cov. all | bands | ceiling | L20 / L50 full | traps | $ | $/eligible | esc. % | calib agree |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| jee-math-11-sequences-and-series | 107 | 101 | 3 | 98 | 47 / 2 | 46% | 44% | {'L1-30': 24, 'L31-70': 25} | 65 | yes / yes | 2 | 0.7797 | 0.00772 | 84.8 | 2/4 |
| jee-math-12-integrals | 166 | 139 | 2 | 137 | 56 / 4 | 40% | 34% | {'L1-30': 30, 'L31-70': 27, 'L71-100': 3} | 85 | yes / yes | 1 | 1.2063 | 0.00868 | 80.0 | 11/15 |
| jee-math-11-straight-lines | 98 | 90 | 8 | 82 | 51 / 0 | 57% | 52% | {'L1-30': 34, 'L31-70': 17} | 65 | yes / yes | 0 | 0.7565 | 0.00841 | 82.8 | 9/10 |

## Flash accepts Pro rejected (calibration)

- `wc-math11-sas-v3-036` A, ar, ar², ..., arⁿ⁻¹ - Pro {'correct': True, 'entailed': True, 'this_anchor': False, 'teaches': False}: General terms of a G.P., not specific to the product
- `wc-math11-sas-v3-073` a is the first term - Pro {'correct': True, 'entailed': True, 'this_anchor': True, 'teaches': False}: Just a label for a standard variable.
- `wc-math12-i-v3-045` Represents area of semicircle - Pro {'correct': False, 'entailed': True, 'this_anchor': True, 'teaches': True}: Indefinite integral is an area function, not the area itself
- `wc-math12-i-v3-073` Uses additive property P₂ - Pro {'correct': True, 'entailed': True, 'this_anchor': True, 'teaches': False}: Method label / reference to a property name
- `wc-math12-i-v3-076` Graph: rotational symmetry - Pro {'correct': False, 'entailed': True, 'this_anchor': True, 'teaches': False}: Missing 'about the origin' for rotational symmetry
- `wc-math12-i-v3-175` Multiply by xⁿ⁻¹ - Pro {'correct': True, 'entailed': True, 'this_anchor': True, 'teaches': False}: This is a procedural method tip.
- `wc-math11-sl-v3-014` The line falls from left to right - Pro {'correct': False, 'entailed': True, 'this_anchor': True, 'teaches': True}: Missing the necessary condition (slope < 0) to be generally true.