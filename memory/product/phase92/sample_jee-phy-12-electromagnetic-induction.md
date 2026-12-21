# Sample sheet · jee-phy-12-electromagnetic-induction · 20 of 30 factory sets

## 1. Mag­net­ic Flux  ·  L15 (concept)  ·  `mf-wc-phy12-ei-v3-054`
- level reason: Foundational scalar quantity and unit definition in magnetism.
- why: Magnetic flux is a scalar quantity with the SI unit Weber (Wb), equivalent to one Tesla-meter squared (T·m²).
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-054

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 Wb = 1 T · m² | 15 | Standard SI unit definition for magnetic flux. | One weber is defined as the flux produced by a magnetic field of 1 Tesla passing perpendicularly through an area of 1 square meter. | wc-phy12-ei-v3-054 | yes / yes / yes | clean |  |
| 2 | 1 Wb = 1 kg·m²/(s²·A) | 30 | Advanced dimensional analysis required for unit conversion problems. | In base units, 1 Wb = 1 kg·m²/(s²·A). | wc-phy12-ei-v3-054 | yes / yes / yes | clean |  |

## 2. Flux Linkage = NΦB  ·  L20 (value)  ·  `mf-wc-phy12-ei-v3-032`
- level reason: Introductory terminology for inductance and Faraday's law.
- why: Combines flux through individual turns into a total value for multi-turn coils.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-032

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Unit: Wb-turn | 15 | Standard unit for linkage. | The total flux linkage is NΦ = 500 × 2 × 10⁻³ = 1.0 Wb-turn. | wc-phy12-ei-v3-032 | yes / yes / yes | clean |  |
| 2 | Needs tight winding | 45 | Identifies the physical limit of the approximation. | This approximation assumes the coil is 'closely wound' so that flux leakage between turns is negligible. | wc-phy12-ei-v3-032 | yes / yes / yes | clean |  |

## 3. N = nl  ·  L20 (formula)  ·  `mf-wc-phy12-ei-v3-040`
- level reason: Simple but vital geometric relation for inductors.
- why: Relates the total number of turns to the turn density and length of a solenoid.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-040

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | n: turns per unit meter | 15 | Basic definition of turn density. | Turn density 'n' represents the number of loops wound per unit meter along the solenoid's axis. | wc-phy12-ei-v3-040 | yes / yes / yes | clean |  |
| 2 | Used in NΦ cal­cu­la­tions | 30 | Application of N in Faraday's law context. | To find the total number of turns N involved in a flux linkage calculation, one must multiply this density by the relevant length l | wc-phy12-ei-v3-040 | yes / yes / yes | clean |  |

## 4. ΦB = B A cosθ  ·  L20 (formula)  ·  `mf-wc-phy12-ei-v3-058`
- level reason: Introduces the geometric components that determine flux.
- why: Magnetic flux Φ = B A cosθ can be changed by varying the field strength B, the loop area A, or the orientation angle θ.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-058

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | θ = 90° gives zero flux | 25 | Crucial orientation trap for flux calculations. | If the field is parallel to the plane of the loop (θ = 90°), the flux is zero. | wc-phy12-ei-v3-058 | yes / yes / yes | clean |  |
| 2 | Rotate coil to change θ | 30 | Explains the principle behind AC generators. | rotating the coil, which changes the angle θ between the field lines and the normal to the loop's plane. | wc-phy12-ei-v3-058 | yes / yes / yes | clean |  |
| 3 | Squeez­ing changes A | 40 | Identifies mechanical deformation as a method of induction. | changing the area A of the loop, for instance, by stretching or shrinking a flexible coil within a steady field. | wc-phy12-ei-v3-058 | yes / yes / yes | clean |  |

## 5. Induced Current Direction  ·  L22 (process)  ·  `mf-wc-phy12-ei-v3-002`
- level reason: Refinement of basic EMI principles.
- why: Determines the polarity of induced EMF based on the direction of magnetic flux change.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-002

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | N-in and S-out are same | 30 | Requires understanding flux change polarity. | pushing a South pole toward the coil causes a leftward deflection, which is opposite to the North pole's approach. | wc-phy12-ei-v3-002 | yes / yes / yes | clean |  |
| 2 | Speed does not flip sign | 40 | Common conceptual trap regarding vector signs. | Thinking that moving the magnet faster changes the direction. Speed changes magnitude; only direction of motion changes sign. | wc-phy12-ei-v3-002 | yes / yes / yes | clean |  |

## 6. εavg = −ΔΦ / Δt  ·  L25 (formula)  ·  `mf-wc-phy12-ei-v3-062`
- level reason: Basic finite-difference calculation for EMF.
- why: The average induced emf is the negative ratio of the change in magnetic flux to the elapsed time interval.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-062

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | ΔΦ = Φfinal − Φinitial | 20 | Essential procedural detail for correct signs in Lenz's law. | Always subtract the initial flux from the final flux to get the correct sign of ΔΦ. | wc-phy12-ei-v3-062 | yes / yes / yes | clean |  |
| 2 | Is not in­stan­ta­neous emf | 45 | Distinguishes between average and derivative-based emf. | this calculation provides only the mean value over the interval, not the instantaneous emf. | wc-phy12-ei-v3-062 | yes / yes / yes | clean |  |

## 7. ε = Blv  ·  L30 (formula)  ·  `mf-wc-phy12-ei-v3-021`
- level reason: Foundational formula for Class 12 EMI and JEE Mains.
- why: The fundamental formula for emf in a straight conductor moving in a field.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-021

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | B, l, v must be per­pen­dic­u­lar | 40 | Essential geometric requirement for the basic formula. | velocity, the length of the rod, and the magnetic field lines are all mutually perpendicular. | wc-phy12-ei-v3-021 | yes / yes / yes | clean | → mf-wc-phy12-ei-v3-051: Perpendicularity is for motional emf (Blv); flux (051) uses the cosine of the angle with normal. |
| 2 | v parallel to B: ε = 0 | 50 | Crucial trap for non-perpendicular motion. | If the rod moves parallel to the field or its own length, the emf is zero. | wc-phy12-ei-v3-021 | yes / yes / yes | clean |  |
| 3 | Rod acts like a battery | 30 | Conceptual model for circuit analysis. | In a circuit, this rod acts like a battery with a potential difference Blv. | wc-phy12-ei-v3-021 | yes / yes / yes | clean |  |

## 8. Ideal solenoid model  ·  L30 (concept)  ·  `mf-wc-phy12-ei-v3-043`
- level reason: Standard field approximation taught in early electromagnetism.
- why: Standard assumptions for calculating inductance by neglecting field fringing at ends.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-043

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | l >> r: B is axial inside | 15 | Basic definition of the ideal solenoid field geometry. | In the ideal solenoid model, the magnetic field is perfectly axial and constant inside | wc-phy12-ei-v3-043 | yes / yes / yes | clean |  |
| 2 | B = 0 outside ideal coil | 20 | Fundamental approximation for long solenoids. | In the ideal solenoid model, the magnetic field is perfectly axial and constant inside, while vanishing outside. | wc-phy12-ei-v3-043 | yes / yes / yes | clean |  |
| 3 | l > 10r: neglect edge effects | 40 | Numerical threshold for applying the approximation. | assume the solenoid length l is significantly larger than its radius r (typically l > 10r) | wc-phy12-ei-v3-043 | yes / yes / yes | clean |  |
| 4 | Real M < cal­cu­lat­ed M | 65 | Understands the direction of error in the ideal model. | account for edge effects, the calculated inductance would be slightly lower because the field strength decreases | wc-phy12-ei-v3-043 | yes / yes / yes | clean |  |

## 9. ε = −N dΦB/dt  ·  L30 (formula)  ·  `mf-wc-phy12-ei-v3-056`
- level reason: Practical application of Faraday's Law to multi-turn coils.
- why: For a coil with N closely wound turns, the total induced emf is N times the emf of a single turn, because the turns are in series.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-056

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Negative sign: Lenz's Law | 35 | Connects the mathematical sign to the physical directionality principle. | The negative sign in the formula is a requirement of Lenz's law, indicating that the induced emf creates a current whose magnetic field opposes the original flux change. | wc-phy12-ei-v3-056 | yes / yes / yes | clean |  |
| 2 | Needs closely wound turns | 60 | Identifies the specific physical constraint for the validity of the formula. | The approximation fails if the coil is not closely wound or if the magnetic field is highly non-uniform across the coil's volume. | wc-phy12-ei-v3-056 | yes / yes / yes | clean |  |

## 10. In­duc­tance Factors  ·  L35 (concept)  ·  `mf-wc-phy12-ei-v3-034`
- level reason: Covers intrinsic properties and physical dependencies.
- why: Determines how physical construction and core material change the inductance value.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-034

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | L ∝ N² for a solenoid | 45 | Specific geometric dependency often tested in JEE. | L ∝ N² for a solenoid. Doubling the number of turns in the same length quadruples the inductance. | wc-phy12-ei-v3-034 | yes / yes / yes | clean | → mf-wc-phy12-ei-v3-042: Self-inductance L scales with N²; Mutual inductance M scales with the product n1*n2. |
| 2 | L is constant for a setup | 35 | Corrects common misconception about L varying with I. | L and M do not depend on the current I or the flux Φ themselves, but rather on how the device is built. | wc-phy12-ei-v3-034 | yes / yes / yes | clean |  |
| 3 | Iron core in­creas­es L | 30 | Material property effect on inductance. | A core with high relative permeability, such as soft iron, significantly increases the magnetic field for the same current, thereby increasing the inductance. | wc-phy12-ei-v3-034 | yes / yes / yes | clean |  |

## 11. B = μ₀nI  ·  L35 (formula)  ·  `mf-wc-phy12-ei-v3-039`
- level reason: Fundamental solenoid field behavior.
- why: The magnetic field inside a long solenoid is uniform and follows this simple law.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-039

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | B is uniform inside | 30 | Crucial assumption for solenoid calculations. | For a long solenoid, the magnetic field inside is approximately uniform and given by μ₀nI. | wc-phy12-ei-v3-039 | yes / yes / yes | clean |  |
| 2 | B is nearly zero outside | 35 | Standard approximation for electromagnetism problems. | Inside a long solenoid, B is constant. Outside, B is nearly zero. | wc-phy12-ei-v3-039 | yes / yes / yes | clean |  |
| 3 | Valid for l >> radius | 45 | Defines the validity limits of the uniform field model. | This approximation is valid as long as the solenoids are much longer than their radii | wc-phy12-ei-v3-039 | yes / yes / yes | clean |  |

## 12. F⃗ = q(v⃗ × B⃗)  ·  L40 (formula)  ·  `mf-wc-phy12-ei-v3-023`
- level reason: Foundational concept for Class 12 Electrodynamics.
- why: Explains how moving charges in a conductor generate motional emf through magnetic force.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-023

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Fmag = qvB if v ⊥ B | 25 | Basic magnitude calculation for perpendicular motion. | For a rod moving perpendicular to B, this force magnitude is qvB, directed along the length | wc-phy12-ei-v3-023 | yes / yes / yes | clean |  |
| 2 | e⁻ move opposite to v⃗ × B⃗ | 45 | Requires applying vector cross product with a negative charge sign. | Electrons are pushed toward one end, leaving the other end positive. This separation creates an internal electric field | wc-phy12-ei-v3-023 | yes / yes / yes | clean |  |
| 3 | qE balances qvB at steady V | 55 | Involves the concept of dynamic equilibrium in conductors. | At equilibrium, the electric force qE balances the magnetic force qvB, maintaining a steady potential difference | wc-phy12-ei-v3-023 | yes / yes / yes | clean |  |

## 13. [M L² T⁻² A⁻²]  ·  L40 (value)  ·  `mf-wc-phy12-ei-v3-036`
- level reason: Dimensional analysis is a common JEE topic.
- why: The dimensional formula for inductance, critical for dimensional analysis in JEE.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-036

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Derived from L = 2U/I² | 50 | Advanced dimensional derivation using energy relations. | It can also be derived from the energy formula U = ½LI², where L = 2U/I², giving [M L² T⁻²] / [A²]. | wc-phy12-ei-v3-036 | yes / yes / yes | clean |  |
| 2 | [L] = [ε] [T] [A⁻¹] | 45 | Standard derivation from Faraday's law form. | Calculate L dimensions from EMF ε = L(dI/dt). [L] = [ε] [T] [A⁻¹]. | wc-phy12-ei-v3-036 | yes / yes / yes | clean |  |

## 14. ε = ½BωR²  ·  L45 (formula)  ·  `mf-wc-phy12-ei-v3-028`
- level reason: Common application of motional emf involving basic calculus.
- why: Defines the potential difference induced between the center and tip of a rotating metallic rod.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-028

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | dε = Bωr dr | 40 | Integration element setup for rotating systems. | The motional emf induced in this tiny element is dε = Bv dr = Bωr dr. | wc-phy12-ei-v3-028 | yes / yes / yes | clean |  |
| 2 | ε relates to axle and tip | 30 | Identifying where the voltage is measured. | The induced emf exists between the center and the outer end. | wc-phy12-ei-v3-028 | yes / yes / yes | clean |  |
| 3 | Uses average v = ωR/2 | 50 | Logical shortcut for linear gradients. | Treat the rod as moving with its average velocity vavg = ωR/2. Then ε = B × L × vavg | wc-phy12-ei-v3-028 | yes / yes / yes | clean |  |

## 15. M = μᵣ μ₀ n₁ n₂ π r₁² l  ·  L45 (formula)  ·  `mf-wc-phy12-ei-v3-046`
- level reason: Standard calculation for solenoid induction with cores.
- why: Calculates mutual inductance when a permeable core enhances the magnetic coupling.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-046

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | M scales by μᵣ | 30 | Basic effect of a medium on inductance. | the mutual inductance M scales from its vacuum value M₀ to μᵣM₀. | wc-phy12-ei-v3-046 | yes / yes / yes | clean |  |
| 2 | μ = μᵣμ₀ mul­ti­pli­er | 40 | Common trap involving relative vs absolute permeability. | Using absolute permeability μ instead of μᵣ in the multiplier; remember μ = μᵣμ₀. | wc-phy12-ei-v3-046 | yes / yes / yes | clean |  |

## 16. Lenz’s law (open circuit)  ·  L50 (concept)  ·  `mf-wc-phy12-ei-v3-014`
- level reason: Conceptual hurdle involving open circuits and terminal potential.
- why: Clarifies that emf induction is independent of current flow.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-014

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Emf induced despite zero I | 50 | Corrects a common misconception about the necessity of a circuit. | In an open circuit, no current flows, but an emf is still induced across the ends | wc-phy12-ei-v3-014 | yes / yes / yes | clean |  |
| 2 | De­ter­mines polarity of emf | 40 | Deeper understanding of the law's physical meaning. | it fundamentally determines the polarity of the induced electromotive force (emf). | wc-phy12-ei-v3-014 | yes / yes / yes | clean | → mf-wc-phy12-ei-v3-055: Faraday's Law gives magntitude; Lenz's law determines the direction/polarity. |

## 17. Mul­ti-spoke wheel emf  ·  L50 (process)  ·  `mf-wc-phy12-ei-v3-029`
- level reason: Conceptual extension of rotating rod emf frequently asked in PYQs.
- why: Analyzes how multiple spokes in the same magnetic field affect total voltage.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-029

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Total ε = single spoke ε | 55 | Counter-intuitive result for many students. | the total potential difference remains equal to the emf of a single branch, regardless of the number of branches. | wc-phy12-ei-v3-029 | yes / yes / yes | clean | → mf-wc-phy12-ei-v3-066: This would happen in series; spokes share the same endpoints, so it's parallel. |
| 2 | N reduces internal r | 70 | Advanced practical implication of parallel sources. | They only reduce the internal resistance of the system. | wc-phy12-ei-v3-029 | yes / yes / yes | clean |  |

## 18. M = μ₀ n₁ n₂ π r₁² l  ·  L55 (formula)  ·  `mf-wc-phy12-ei-v3-042`
- level reason: Standard JEE formula for solenoid systems.
- why: Formula for mutual inductance between two long co-axial solenoids.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-042

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | M ∝ volume of inner coil | 60 | Insightful geometric interpretation for quick solving. | M is proportional to n₁, n₂, and the volume of the inner solenoid (V = πr₁²l). | wc-phy12-ei-v3-042 | yes / yes / yes | clean |  |
| 2 | μᵣ core in­creas­es M | 45 | Effect of medium on mutual inductance. | If a core with relative permeability μᵣ is inserted, M increases by that factor. | wc-phy12-ei-v3-042 | yes / yes / yes | clean |  |

## 19. M = (μ₀ π r₁²)/(2 r₂)  ·  L55 (formula)  ·  `mf-wc-phy12-ei-v3-048`
- level reason: Specific geometry derivation often asked in JEE.
- why: Mutual inductance for concentric loops, where the small loop is at the center.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-048

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Valid only for r₁ << r₂ | 50 | Crucial assumption for uniform field approximation. | This specific formula is valid only for the r₁ << r₂ limit. | wc-phy12-ei-v3-048 | yes / yes / yes | clean |  |
| 2 | M ∝ (Small Radius)² | 40 | Identifies scaling relationship to avoid numerator/denominator swaps. | M is proportional to (Small Radius)² / (Large Radius). | wc-phy12-ei-v3-048 | yes / yes / yes | clean |  |
| 3 | M ∝ 1 / (Large Radius) | 40 | Identifies scaling relationship for the outer loop. | M is proportional to (Small Radius)² / (Large Radius). | wc-phy12-ei-v3-048 | yes / yes / yes | clean |  |

## 20. ∮ E⃗ · dl⃗ = −dΦB/dt  ·  L80 (concept)  ·  `mf-wc-phy12-ei-v3-026`
- level reason: High-level concept bridging EMI and Maxwell's Equations.
- why: Maxwell's equation showing that changing magnetic fields generate non-conservative electric fields.
- lint/fit: clean · schema: ok · sources: wc-phy12-ei-v3-026

| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Induced E-field is non-stat­ic | 75 | Distinguishes between electrostatic and electrodynamic fields. | the electric field generated by a time-varying magnetic field is non-conservative. | wc-phy12-ei-v3-026 | yes / yes / yes | clean |  |
| 2 | Exists in a vacuum | 85 | Essential for understanding Electromagnetic Wave propagation. | These fields exist even in a vacuum where no conductors are present. | wc-phy12-ei-v3-026 | yes / yes / yes | clean |  |
| 3 | Work in closed path ≠ 0 | 90 | Mathematical contrast with conservative electrostatic fields. | For these fields, the line integral of E around a closed path is not zero; it equals the induced emf. | wc-phy12-ei-v3-026 | yes / yes / yes | clean |  |
