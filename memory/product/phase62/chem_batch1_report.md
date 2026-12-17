# Chemistry batch 1 (Dec 2026)

## Pre-flight (capability, root rule ≥ 80 % judged coverage incl. pre-verified Commons photos)
| chapter | judged templates + photos / 92 ideas |
|---|---|
| Structure of Atom | 81.5 % |
| Classification of Elements | 82.6 % |
| Chemical Bonding | 88.0 % |
| Thermodynamics | 85.9 % |
| Equilibrium | 82.6 % |

- New code-computed templates: kit_chem3.py (≈ 45 families), kit_chem4.py (13 families, batch 2), ptable regions; tests
  `tests/test_phase62_chem3_kit.py` (96 passed).
- capflight: one strict judge call per 6-tile sheet (tiles independent, arithmetic before failing), reasons saved;
  `second_pass` re-assigns failed / concept / unverified-photo ideas twice with the judge's reasons (`rollout.SECOND` extra families).

## Drafted (stopped by the Universal Key "Daily spend limit reached")
| chapter | cards | sections | first-pass (template) | text-figure share |
|---|---|---|---|---|
| Structure of Atom | 81 | 6/6 | 31/63 = 49 % | 57 % |
| Classification | 80 | 7/7 | 47/69 = 68 % | 36 % |
- Bonding, Thermodynamics, Equilibrium: pre-flight cached, not drafted.
- Chemistry spend $4.43 / $16.50.
- Gates on the live cards: no-figure 0, leaks 0, exponents 0, formulas 0 (3 repaired by code).

## Causes of the first-pass gap and fixes
- drafter changed the judged spec's numbers → the judged spec is now forced on the card (gold).
- bohr printed emission data on non-emission cards → orbits-only mode, Z support.
- concept-flow steps cut mid-clause ("Despite this") → _fit needs ≥ 3 words and no discourse-marker start.
- object-storage 503 crashed a run → put_blob retries 5xx; the fetch cache is best-effort.
