# Match W1 content pilot v2 - sample sheet (15 sets per chapter)

Columns: tile · level · type · verbatim source quote · trap · verifier (q1 entailed / q2 this anchor / q3 teaches) · lint.

## jee-phy-11-laws-of-motion

lint: {"fact_label_tile": 29, "anchor_broken_subscript": 1, "fact_ascii_subscript": 1}  
rejects: {"tile_fit": 17, "anchor_fit": 3, "number_not_in_source": 6, "under_2_after_gates": 8, "under_2_after_lint": 10, "quote_not_verbatim": 1, "verifier_teaches": 3, "verifier_this_anchor": 1, "under_2_after_verify": 1, "dup_fact_text": 1}

### Impulse J = ∫ F dt  ·  L20  ·  formula  ·  `md-wc-phy11-lom-03`
*why:* Quantifies the total effect of a force acting over time, equivalent to the change in momentum.  
*level reason:* Introductory concept in linear momentum and dynamics.  
*source:* wc-phy11-lom-03

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Unit: N·s | 15 | unit | “The area of the triangle under the F-t graph is Area = 1/2 × base × height = 1/2 × 4 s × 10 N = 20 N s.” |  | ✓/✓/✓ | clean |
| J = Δp | 25 | consequence | “Impulse is force multiplied by the time it acts, and it equals the change in momentum.” |  | ✓/✓/✓ | clean |
| Area under F−t graph | 30 | other | “For a varying force it is the area under the force–time graph.” |  | ✓/✓/✓ | clean |
| Δv = J / m | 40 | consequence | “Read impulse straight off an F–t graph as its area; divide by mass to get the change in velocity.” |  | ✓/✓/✓ | clean |

### Lami’s Theorem  ·  L30  ·  formula  ·  `md-wc-phy11-lom-06`
*why:* Provides a shortcut to solve equilibrium problems involving three concurrent forces.  
*level reason:* Standard tool for particle equilibrium in mechanics.  
*source:* wc-phy11-lom-06, wc-phy11-lom-v3-062

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| F₁/sinα = F₂/sinβ = F₃/sinγ | 20 | symbol | “F₁/sinα=F₂/sinβ=F₃/sinγ” |  | ✓/✓/✓ | clean |
| Forms a closed triangle | 35 | other | “Three concurrent forces in equilibrium, drawn head to tail, form a closed triangle.” |  | ✓/✓/✓ | clean |
| α is angle between F₂ and F₃ | 50 | condition | “each force is proportional to the sine of the angle between the other two.” |  | ✓/✓/✓ | clean |

### N = m(g ± a)  ·  L40  ·  formula  ·  `md-wc-phy11-lom-08`
*why:* Calculates the normal reaction or apparent weight of an object in an accelerating frame like a lift.  
*level reason:* Introduces non-inertial frame effects in a simple way.  
*source:* wc-phy11-lom-08

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Upward accel ↑: N = m(g + a) | 35 | consequence | “In a lift accelerating upward, the floor pushes harder: N = m(g + a).” |  | ✓/✓/✓ | clean |
| Free fall (a = g): N = 0 | 45 | value | “In free fall N = 0 (weightlessness).” |  | ✓/✓/✓ | clean |
| N = scale reading | 25 | symbol | “The normal reaction R (scale reading) changes when a lift accelerates” |  | ✓/✓/✓ | clean |

### tanθ = v²/(rg)  ·  L55  ·  formula  ·  `md-wc-phy11-lom-09`
*why:* Calculates the ideal banking angle for a road to eliminate reliance on friction for turning.  
*level reason:* Core application of circular motion and dynamics.  
*source:* wc-phy11-lom-09

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| N sinθ = mv²/r | 50 | cause | “horizontal part of the normal force can supply it.” |  | ✓/✓/✓ | clean |
| N cosθ = mg | 45 | condition | “Vertical: N cos 15° = mg” |  | ✓/✓/✓ | clean |
| Ideal speed: friction = 0 | 30 | condition | “A 1000 kg car takes a 100 m radius turn banked at 15° with no friction needed” |  | ✓/✓/✓ | clean |

### Atwood Machine  ·  L50  ·  process  ·  `md-wc-phy11-lom-10`
*why:* Classic system to study tension and acceleration of connected masses over a pulley.  
*level reason:* Standard multi-body problem in mechanics.  
*source:* wc-phy11-lom-10

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| a = (m₁ − m₂)g / (m₁ + m₂) | 40 | consequence | “a=((m₁₋ₘ₂) g)/(m₁₊ₘ₂)” |  | ✓/✓/✓ | clean |
| T = 2m₁m₂g / (m₁ + m₂) | 45 | consequence | “T=(2m₁ₘ₂ g)/(m₁₊ₘ₂)” |  | ✓/✓/✓ | clean |
| m₂g − T = m₂a (downward) | 55 | consequence | “it accelerates downward, so m₂g − T = m₂a.” | → `md-wc-phy11-lom-v3-065`: For a block accelerating downward, weight mg is the larger force; use mg − T = ma. | ✓/✓/✓ | clean |
| Light string: T is uniform | 30 | condition | “tension is the same on both sides.” |  | ✓/✓/✓ | clean |

### Inertial Motion  ·  L25  ·  concept  ·  `md-wc-phy11-lom-v3-008`
*why:* Conceptualizes the property of a body to maintain constant velocity without external intervention.  
*level reason:* Conceptual bridge from Aristotelian to Newtonian physics.  
*source:* wc-phy11-lom-v3-008

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| v = constant if no F_ext | 15 | condition | “For a body on a smooth horizontal floor, v = constant if no external horizontal force is applied.” |  | ✓/✓/✓ | clean |
| Rest ≡ Uniform linear motion | 50 | consequence | “Uniform linear motion and a state of rest are physically equivalent” |  | ✓/✓/✓ | clean |

### d = h / sinθ  ·  L45  ·  formula  ·  `md-wc-phy11-lom-v3-010`
*why:* Relates the distance traveled along an incline to the target height and the slope angle.  
*level reason:* Involves geometric and trigonometric interpretation of motion.  
*source:* wc-phy11-lom-v3-010

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| d ∝ 1/sinθ | 45 | consequence | “As slope angle θ decreases, distance d increases for a fixed h because d is inversely proportional to sin θ.” |  | ✓/✓/✓ | clean |
| θ → 0 ⇒ d → ∞ | 60 | consequence | “as the angle approaches zero, the distance required to reach the target height becomes progressively larger.” |  | ✓/✓/✓ | clean |

### Inertia  ·  L15  ·  concept  ·  `md-wc-phy11-lom-v3-012`
*why:* It is the fundamental property quantifying a body's resistance to any change in its state of motion.  
*level reason:* Introduces the foundational property of matter in classical mechanics.  
*source:* wc-phy11-lom-v3-012

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Inertia ∝ Mass | 15 | value | “The greater the mass of an object, the greater its inertia and the more force required to change its velocity.” |  | ✓/✓/✓ | clean |
| Not a force | 25 | other | “It is not a force, but a quality quantified by mass.” |  | ✓/✓/✓ | clean |

### Newton’s first law  ·  L20  ·  formula  ·  `md-wc-phy11-lom-v3-013`
*why:* Establishes that motion does not require a force to be maintained, only to be changed.  
*level reason:* Core law of motion covered early in Class 11.  
*source:* wc-phy11-lom-v3-013

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Σ F⃗ext = 0 ⇒ v⃗ = constant | 10 | condition | “Every physical body maintains its current state of rest or continues moving at a constant speed in a straight line” |  | ✓/✓/✓ | clean |
| Applies in inertial frames | 45 | condition | “This law is foundational to classical mechanics and defines the behavior of objects in equilibrium. It applies strictly in inertial frames.” |  | ✓/✓/✓ | clean |

### Inertial frame  ·  L45  ·  concept  ·  `md-wc-phy11-lom-v3-016`
*why:* A reference system where Newton's Laws apply directly without needing pseudo-forces.  
*level reason:* Frame of reference is a critical conceptual hurdle for solving mechanics problems.  
*source:* wc-phy11-lom-v3-016

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| a⃗frame = 0 | 40 | condition | “Any frame that is at rest or moving with a uniform velocity relative to an established inertial frame is also inertial.” |  | ✓/✓/✓ | clean |
| No pseudo forces | 50 | consequence | “An inertial frame is a reference system in which Newton’s First Law holds true without the need for imaginary or pseudo forces.” |  | ✓/✓/✓ | clean |

### F⃗ext = M a⃗cm  ·  L55  ·  formula  ·  `md-wc-phy11-lom-v3-019`
*why:* Simplifies systems by showing only external forces affect the motion of the center of mass.  
*level reason:* Connects Newton's laws to the Center of Mass chapter.  
*source:* wc-phy11-lom-v3-019, wc-phy11-lom-v3-033

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Internal forces sum to zero | 50 | consequence | “According to Newton's Third Law, these pairs sum to zero and thus cannot change the total momentum” |  | ✓/✓/✓ | clean |
| Cannot lift self by hair | 35 | example | “You cannot lift yourself off the ground by pulling your own hair because your hand and hair are part of the same system” |  | ✓/✓/✓ | clean |

### Non-Inertial Frame  ·  L30  ·  concept  ·  `md-wc-phy11-lom-v3-022`
*why:* Crucial for solving mechanics problems from the perspective of accelerating observers like lifts or rotating platforms.  
*level reason:* Foundational concept for advanced Newton's Laws problems involving moving observers.  
*source:* wc-phy11-lom-v3-022

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Newton's laws do not hold | 25 | consequence | “In these frames, Newton's Laws do not hold in their standard form because objects appear to accelerate” |  | ✓/✓/✓ | clean |
| Requires pseudo force | 35 | consequence | “To solve problems while sitting inside such a frame, we introduce pseudo forces.” |  | ✓/✓/✓ | clean |
| Earth: Non-inertial | 45 | example | “Even the Earth is non-inertial due to its rotation, but the effect is small enough to be ignored” |  | ✓/✓/✓ | clean |

### p⃗ = m v⃗  ·  L15  ·  formula  ·  `md-wc-phy11-lom-v3-024`
*why:* Defines the 'quantity of motion' which determines the impact and difficulty of stopping a body.  
*level reason:* Entry-level mechanics definition used throughout physics.  
*source:* wc-phy11-lom-v3-024

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Unit: kg·m/s | 10 | unit | “ensure mass is in kg and velocity in m/s to get momentum in kg·m/s.” |  | ✓/✓/✓ | clean |
| System p: Vector sum | 30 | consequence | “For a system of particles, the total momentum is the vector sum of individual momenta.” |  | ✓/✓/✓ | clean |

### p̂ = v̂  ·  L35  ·  concept  ·  `md-wc-phy11-lom-v3-025`
*why:* Establishes that momentum is always collinear with velocity because mass is a positive scalar.  
*level reason:* Focuses on vector properties and conceptual implications beyond simple magnitude.  
*source:* wc-phy11-lom-v3-025

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Mass is positive scalar | 20 | cause | “Since mass m is always a positive scalar, the direction of the momentum vector p = mv is identical” |  | ✓/✓/✓ | clean |
| Dir change requires force | 40 | consequence | “change in direction requires an external force, proving that force is needed to change the momentum vector” |  | ✓/✓/✓ | clean |
| Circle: p is not constant | 50 | example | “direction of p changes continuously as the direction of v changes. This change in direction requires an external force” |  | ✓/✓/✓ | clean |

### F⃗ = ma⃗  ·  L15  ·  formula  ·  `md-wc-phy11-lom-v3-028`
*why:* The standard simplified form of the Second Law used for most rigid body mechanics.  
*level reason:* Core formula for Class 11 mechanics.  
*source:* wc-phy11-lom-v3-028

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Condition: dm/dt = 0 | 20 | condition | “When the mass m of a body does not change with time, the term dm/dt becomes zero.” |  | ✓/✓/✓ | clean |
| F is NET external force | 30 | condition | “Always remember that 'a' is the acceleration produced by the 'net' external force acting on the body.” |  | ✓/✓/✓ | clean |

## jee-chem-11-chemical-bonding-and-molecular-structure

lint: {"fact_label_tile": 9, "fact_ascii_subscript": 6}  
rejects: {"tile_fit": 9, "number_not_in_source": 2, "quote_not_verbatim": 6, "under_2_after_gates": 6, "text_gate": 3, "under_2_after_lint": 1, "anchor_fit": 1, "verifier_teaches": 1}

top-up (next 40 cards): appended 14 · lint {"fact_label_tile": 12, "fact_ascii_subscript": 2, "anchor_ascii_minus": 1} · rejects {"tile_fit": 6, "under_2_after_gates": 4, "anchor_fit": 2, "quote_not_verbatim": 4, "text_gate": 1, "under_2_after_lint": 3, "number_not_in_source": 2, "verifier_this_anchor": 7, "under_2_after_verify": 2, "dup_fact_text": 1, "under_2_after_dedup": 1}

### Octet rule  ·  L10  ·  concept  ·  `md-wc-chem11-cbams-v3-002`
*why:* Explains the stability and stoichiometry of most second-period chemical compounds.  
*level reason:* Essential introductory concept for all chemical bonding.  
*source:* wc-chem11-cbams-v3-002

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Target: ns²np⁶ configuration | 10 | condition | “Atoms gain, lose, or share electrons to reach a stable configuration of eight valence electrons, mimicking noble gases.” |  | ✓/✓/✓ | clean |
| Helium: stable duplet | 15 | condition | “Helium is the sole exception, achieving stability with a 'duplet' of two electrons.” |  | ✓/✓/✓ | clean |

### Group valence  ·  L15  ·  value  ·  `md-wc-chem11-cbams-v3-004`
*why:* Determines the combining capacity of elements based on their Lewis valence electron dots.  
*level reason:* Introductory periodic property application.  
*source:* wc-chem11-cbams-v3-004

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Groups 1−4: Valence = dots | 15 | condition | “For elements in groups 1-4, the valence is typically the number of dots.” |  | ✓/✓/✓ | clean |
| Oxygen: Group valence 2 | 10 | example | “Oxygen has 6 dots; its common valence is 8 - 6 = 2.” |  | ✓/✓/✓ | clean |

### Electrovalence  ·  L20  ·  concept  ·  `md-wc-chem11-cbams-v3-010`
*why:* Quantifies electron transfer and the resulting charge in ionic compound formation.  
*level reason:* Specific term for ionic bonding capacity.  
*source:* wc-chem11-cbams-v3-010

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Metal: Positive electrovalence | 20 | consequence | “For a metal, the electrovalence is positive and equals the number of electrons lost to reach a stable octet.” |  | ✓/✓/✓ | clean |
| Σ nᵢ zᵢ = 0 | 30 | condition | “The sum of the products of the number of ions and their electrovalence must be zero to maintain electrical neutrality” |  | ✓/✓/✓ | clean |
| Mg value: +2 | 20 | value | “Magnesium loses two electrons to achieve the Neon configuration, so its electrovalence is +2.” |  | ✓/✓/✓ | clean |

### Covalent bond  ·  L15  ·  concept  ·  `md-wc-chem11-cbams-v3-012`
*why:* Primary linkage in molecules where electron transfer is energetically unfavorable.  
*level reason:* Foundational theory for molecular chemistry.  
*source:* wc-chem11-cbams-v3-012

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Link via shared e⁻ pair | 10 | other | “He introduced the term 'covalent bond' to describe the link formed when two atoms share a pair of electrons.” |  | ✓/✓/✓ | clean |
| Kernel: non-participatory | 25 | condition | “Lewis dots represent valence electrons only; inner shell electrons (the kernel) are ignored” |  | ✓/✓/✓ | clean |
| H₂: each contributes 1 e⁻ | 15 | example | “They share their single valence electrons to form a H-H bond.” |  | ✓/✓/✓ | clean |

### H₂O Lewis structure  ·  L30  ·  structure  ·  `md-wc-chem11-cbams-v3-016`
*why:* Prototypical structure showing how lone pair repulsion dictates bent molecular geometry.  
*level reason:* Core example for molecular structure study.  
*source:* wc-chem11-cbams-v3-016

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Total valence e⁻ = 8 | 20 | value | “Oxygen has 6 valence electrons and each Hydrogen has 1, totaling 8 electrons.” |  | ✓/✓/✓ | clean |
| Oxygen: 2 lone pairs | 30 | other | “The remaining 4 electrons reside on the Oxygen as two lone pairs.” |  | ✓/✓/✓ | clean |
| Geometry: Bent (VSEPR) | 45 | consequence | “VSEPR theory correctly predicts a bent shape due to the repulsion between these lone pairs and bond pairs.” |  | ✓/✓/✓ | clean |

### CCl₄ Lewis structure  ·  L30  ·  structure  ·  `md-wc-chem11-cbams-v3-017`
*why:* Illustrates 4-fold single bonding and octet completion on terminal atoms.  
*level reason:* Standard tetrahedral Lewis structure example.  
*source:* wc-chem11-cbams-v3-017

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Total valence e⁻ = 32 | 25 | value | “Total Valence e⁻ = 4 + 4(7) = 32” |  | ✓/✓/✓ | clean |
| 4 single covalent bonds | 30 | other | “By forming four single covalent bonds, the central carbon atom completes its octet.” |  | ✓/✓/✓ | clean |

### Ionic bond formation  ·  L45  ·  process  ·  `md-wc-chem11-cbams-v3-018`
*why:* Requires a favorable balance of ionization energy, electron gain, and lattice release.  
*level reason:* Connects energetics to chemical bonding.  
*source:* wc-chem11-cbams-v3-018

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Favors: Low IE metals | 40 | condition | “Elements with low Ionization Enthalpy (IE) lose electrons more readily” |  | ✓/✓/✓ | clean |
| Favors: High negative Δ_egH | 40 | condition | “elements with high negative Electron Gain Enthalpy (EGE) release more energy upon gaining electrons.” |  | ✓/✓/✓ | clean |

### Bond length  ·  L15  ·  concept  ·  `md-wc-chem11-cbams-v3-022`
*why:* Defines the stable equilibrium distance between nuclei where attractive and repulsive forces are balanced.  
*level reason:* Foundational metric for molecular geometry in Class 11.  
*source:* wc-chem11-cbams-v3-022

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Unit: pm | 5 | unit | “Equilibrium distance between nuclei of two bonded atoms in a molecule, typically in picometres (pm).” |  | ✓/✓/✓ | clean |
| R = r(A) + r(B) | 15 | symbol | “total length R equals the sum of the individual covalent radii rA and rB of the bonded atoms” |  | ✓/✓/✓ | clean |
| Multiple bonds are shorter | 20 | consequence | “multiple bonds are significantly shorter than single bonds between the same atoms” |  | ✓/✓/✓ | clean |

### r_vdW > r_cov  ·  L30  ·  concept  ·  `md-wc-chem11-cbams-v3-025`
*why:* Covalent bonds involve orbital overlap that pulls nuclei closer, whereas vdW interactions do not.  
*level reason:* Critical conceptual comparison for understanding steric effects.  
*source:* wc-chem11-cbams-v3-025

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| No orbital overlap in r_vdW | 30 | cause | “van der Waals interactions do not involve orbital overlap; atoms merely 'touch' at their outer electronic boundaries” |  | ✓/✓/✓ | clean |
| Noble gases: only r_vdW | 40 | other | “Noble gases are usually only assigned van der Waals radii because they don't typically bond” |  | ✓/✓/✓ | clean |

### Bond enthalpy (ΔₐHᶿ)  ·  L30  ·  formula  ·  `md-wc-chem11-cbams-v3-027`
*why:* Measures the strength of a chemical bond by the energy required to break it into gaseous atoms.  
*level reason:* Key energetic parameter for bond strength analysis.  
*source:* wc-chem11-cbams-v3-027

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Unit: kJ mol⁻¹ | 10 | unit | “heat required to dissociate one mole of a particular bond in the gaseous state into individual gaseous atoms. The standard unit is kJ mol⁻¹” |  | ✓/✓/✓ | clean |
| Stronger bond = higher ΔₐHᶿ | 20 | consequence | “higher numerical value indicates a more stable and stronger bond” |  | ✓/✓/✓ | clean |

### Bond order  ·  L20  ·  concept  ·  `md-wc-chem11-cbams-v3-028`
*why:* Quantifies the number of shared electron pairs, directly predicting bond strength and length.  
*level reason:* Fundamental concept relating Lewis structures to bond properties.  
*source:* wc-chem11-cbams-v3-028

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| N₂: bond order 3 | 15 | example | “for N≡N (triple) it is 3” |  | ✓/✓/✓ | clean |
| B.O. ↑: Bond enthalpy ↑ | 25 | consequence | “as bond order increases, the bond enthalpy rises significantly” |  | ✓/✓/✓ | clean |

### μ⃗net = Σ μ⃗ᵢ  ·  L55  ·  process  ·  `md-wc-chem11-cbams-v3-036`
*why:* Determines total molecular polarity via vector addition of bond dipoles.  
*level reason:* Requires spatial visualization and vector math for polarity prediction.  
*source:* wc-chem11-cbams-v3-036

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Symmetry: μ = 0 | 40 | condition | “highly symmetrical, allowing the bond dipoles to cancel each other out” |  | ✓/✓/✓ | clean |
| NH₃ vs NF₃: NH₃ more polar | 70 | cause | “In NH₃, the lone pair dipole adds to the H-bond dipoles, making it more polar than NF₃” |  | ✓/✓/✓ | clean |

### PCl₅ Structure  ·  L25  ·  structure  ·  `md-wc-chem11-cbams-v3-061`
*why:* Standard example of sp³d hybridisation and trigonal bipyramidal geometry in hypervalent molecules.  
*level reason:* Core inorganic structure taught early in chemical bonding.  
*source:* wc-chem11-cbams-v3-061

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Hybridisation: sp³d | 20 | cause | “Phosphorus in PCl₅ undergoes sp³d hybridisation by mixing one 3s, three 3p, and one 3d orbital.” |  | ✓/✓/✓ | clean |
| Equatorial angles: 120° | 30 | value | “Three bonds lie in a single plane (equatorial) with 120° angles” |  | ✓/✓/✓ | clean |
| Axial angles: 90° | 30 | value | “while two bonds are perpendicular to this plane (axial) at 90°.” |  | ✓/✓/✓ | clean |
| Solid state: Exists as ions | 85 | condition | “In the solid state, it can even exist as ions.” |  | ✓/✓/✓ | clean |

### SF₆ Structure  ·  L25  ·  structure  ·  `md-wc-chem11-cbams-v3-062`
*why:* Classic example of octahedral geometry where all six bonds are identical.  
*level reason:* Standard molecular geometry taught in Class 11 bonding.  
*source:* wc-chem11-cbams-v3-062

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| Hybridisation: sp³d² | 20 | cause | “Mixing these six orbitals creates six equivalent sp³d² hybrid orbitals.” |  | ✓/✓/✓ | clean |
| All S−F bonds: Equivalent | 45 | consequence | “making all six S-F bonds identical in length and strength.” | → `md-wc-chem11-cbams-v3-063`: In SF₆, all bonds are equivalent; in PCl₅, axial and equatorial bonds differ. | ✓/✓/✓ | clean |
| Bond angles: All 90° | 30 | value | “resulting in 90° angles between all adjacent bonds.” |  | ✓/✓/✓ | clean |

### PCl₅ Bond Lengths  ·  L55  ·  value  ·  `md-wc-chem11-cbams-v3-063`
*why:* Explains the reactivity of PCl₅ and why it dissociates into PCl₃ and Cl₂.  
*level reason:* Focuses on the specific physical chemistry of TBP bond asymmetry.  
*source:* wc-chem11-cbams-v3-063

| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |
|---|---|---|---|---|---|---|
| r(axial) > r(equatorial) | 50 | value | “axial bonds are pushed slightly further from the nucleus, so they are longer” |  | ✓/✓/✓ | clean |
| Equatorial: 2 ax pairs at 90° | 65 | cause | “The three equatorial bonds are subject to repulsion from two bond pairs at 120° and two at 90°.” |  | ✓/✓/✓ | clean |
| Axial bonds: Weaker | 55 | consequence | “they are longer and have lower bond dissociation enthalpy than equatorial bonds.” |  | ✓/✓/✓ | clean |
