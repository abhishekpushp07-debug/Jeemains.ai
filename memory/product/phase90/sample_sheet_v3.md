# Match W1 content pilot v3 - advanced sets (L60-100) + look-alike pairs

## jee-phy-11-laws-of-motion
new advanced sets: 1 · L60+ sets in chapter: {'L71-100': 1} · look-alike pairs (>= L35): {'frames-ref': 2}

lint {"fact_label_tile": 6, "anchor_worked_calc": 2, "fact_mixed_subscript": 1, "anchor_mixed_subscript": 2, "fact_level_below_55": 0} · rejects {"tile_fit": 16, "number_not_in_source": 3, "under_2_after_gates": 11, "quote_not_verbatim": 3, "under_2_after_lint": 2, "text_gate": 1, "anchor_fit": 3, "verifier_this_anchor": 4, "verifier_level_ok": 7, "verifier_entailed": 1, "verifier_teaches": 4, "under_2_after_verify": 4, "dup_vs_stored_anchor": 2}

### Pseudo Force · L85 · `m3-wc-phy11-lom-v3-022` · look-alike key `frames-ref`
*level reason:* Deals with non-inertial frames, a core topic for advanced mechanics problems.  
*why:* 

| fact | L | source quote | q1/q2/q3 | lint |
|---|---|---|---|---|
| Only for internal observers | 80 | “They only exist for observers inside the accelerating frame.” | ✓/✓/✓ | clean |
| Lift ↑: Feel heavier | 70 | “The man feels a downward pseudo force Fp = 50 × 2 = 100 N. Adding real weight 500 N, the total contact force is 600 N.” | ✓/✓/✓ | clean |

## jee-chem-11-chemical-bonding-and-molecular-structure
new advanced sets: 8 · L60+ sets in chapter: {'L60-70': 6, 'L71-100': 4} · look-alike pairs (>= L35): {'lk-wc-chem11-cbams-v3-067': 2, 'lk-wc-chem11-cbams-v3-075': 2, 'mo-sequence': 2}

lint {"fact_ascii_subscript": 8, "fact_ascii_minus": 2, "fact_label_tile": 6, "fact_level_below_55": 0} · rejects {"anchor_fit": 6, "under_2_after_lint": 3, "tile_fit": 15, "under_2_after_gates": 6, "quote_not_verbatim": 2, "verifier_level_ok": 3, "verifier_entailed": 1, "under_2_after_verify": 2, "verifier_this_anchor": 2}

### ψ_MO = ψ_A ± ψ_B · L90 · `m3-wc-chem11-cbams-v3-067` · look-alike key `lk-wc-chem11-cbams-v3-067`
*level reason:* Involves wave function mathematics and interference patterns in bonding.  
*why:* The mathematical foundation for Molecular Orbital Theory using Linear Combination of Atomic Orbitals.

| fact | L | source quote | q1/q2/q3 | lint |
|---|---|---|---|---|
| Antibonding: Nodal plane | 80 | “The subtraction creates an antibonding orbital (σ*) with a node.” | ✓/✓/✓ | clean |
| ψ is amplitude, not density | 75 | “It uses wave functions (ψ) to represent the amplitude of electron waves.” | ✓/✓/✓ | clean |

### C₂ Bonding Anomalies · L88 · `m3-wc-chem11-cbams-v3-095` · look-alike key `c2-structure`
*level reason:* Exposes a major exception to the general rule that double bonds contain one sigma bond.  
*why:* 

| fact | L | source quote | q1/q2/q3 | lint |
|---|---|---|---|---|
| Double bond: 2 π bonds | 90 | “the double bond in C₂ is unique because the highest occupied molecular orbitals are two degenerate π-orbitals, meaning both bonds are π bonds.” | ✓/✓/✓ | clean |
| Diamagnetic: All e⁻ paired | 70 | “This molecule is diamagnetic as all electrons are paired” | ✓/✓/✓ | clean |
| σ1s and σ*1s cancel | 60 | “The inner K-shell electrons (σ1s and σ*1s) cancel out.” | ✓/✓/✓ | clean |
| HOMO: π2p_x and π2p_y | 80 | “configuration is KK (σ2s)² (σ*2s)² (π2pₓ)² (π2py)².” | ✓/✓/✓ | clean |

### Paramagnetism of O₂ · L82 · `m3-wc-chem11-cbams-v3-097` · look-alike key `lk-wc-chem11-cbams-v3-075`
*level reason:* Complex quantum reasoning explaining why liquid oxygen is magnetic.  
*why:* 

| fact | L | source quote | q1/q2/q3 | lint |
|---|---|---|---|---|
| μ ≈ 2.83 Bohr Magnetons | 72 | “Magnetic moment μ = √(2(2+2)) = √8 ≈ 2.83 Bohr Magnetons.” | ✓/✓/✓ | clean |
| e⁻ in π*2px¹ and π*2py¹ | 75 | “the last two electrons enter the degenerate π*2px and π*2py antibonding orbitals.” | ✓/✓/✓ | clean |

### O₂ MO Configuration · L75 · `m3-wc-chem11-cbams-v3-096` · look-alike key `mo-sequence`
*level reason:* Focuses on the energy level crossover that occurs at Z > 7.  
*why:* 

| fact | L | source quote | q1/q2/q3 | lint |
|---|---|---|---|---|
| σ2pz < π2px and π2py | 80 | “The MO energy sequence changes for Z > 7, where σ2pz becomes lower in energy than the π2p orbitals.” | ✓/✓/✓ | clean |
| N_b = 10 and N_a = 6 | 65 | “10 occupy bonding molecular orbitals (Nb = 10) and 6 occupy antibonding molecular orbitals (Na = 6).” | ✓/✓/✓ | clean |

### ∠ H−C−C = 121° in Ethene · L70 · `m3-wc-chem11-cbams-v3-128`
*level reason:* Covers specific experimental bond angle deviations and pi-bond structural rigidity.  
*why:* Explains why ethene deviates from the ideal 120° trigonal planar bond angle due to pi bond repulsion.

| fact | L | source quote | q1/q2/q3 | lint |
|---|---|---|---|---|
| H−C−H angle = 117.6° | 70 | “Experimental data shows the H–C–C angle is 121° and the H–C–H angle is 117.6°.” | ✓/✓/✓ | clean |
| C=C distance = 134 pm | 75 | “In C₂H₄, C-C distance = 134 pm, C-H = 108 pm.” | ✓/✓/✓ | clean |

### Average Bond Enthalpy · L70 · `m3-wc-chem11-cbams-v3-029`
*level reason:* Distinguishing between step-wise and average bond dissociation energies.  
*why:* Simplifies complex multi-step dissociations into a single usable energy value.

| fact | L | source quote | q1/q2/q3 | lint |
|---|---|---|---|---|
| Breaking identical bonds: variable | 70 | “In polyatomic molecules, the energy required to break identical bonds is not constant for each step.” | ✓/✓/✓ | clean |
| ΔH_avg = Total / Bond count | 55 | “calculated by taking the total enthalpy change for complete dissociation into atoms and dividing by the total number of bonds broken.” | ✓/✓/✓ | clean |

### Chemistry Dipole Notation · L65 · `m3-wc-chem11-cbams-v3-170` · look-alike key `dipole-vec`
*level reason:* Focuses on the specific convention shift from physics which is a common source of sign errors in JEE.  
*why:* 

| fact | L | source quote | q1/q2/q3 | lint |
|---|---|---|---|---|
| Crossed tail (↣) at δ+ center | 60 | “The cross is placed at the positive end (low electron density), and the arrowhead points toward the negative end” | ✓/✓/✓ | clean |
| Arrowhead: To high e⁻ density | 60 | “arrowhead points toward the negative end (high electron density). This depicts the direction of electron density shift.” | ✓/✓/✓ | clean |
| Vector math: Unchanged | 75 | “this notation is specifically for molecular polarity and does not change the underlying vector mathematics.” | ✓/✓/✓ | clean |

### Bond Order = 0 · L60 · `m3-wc-chem11-cbams-v3-091`
*level reason:* Uses MO stability calculations to explain physical non-existence.  
*why:* 

| fact | L | source quote | q1/q2/q3 | lint |
|---|---|---|---|---|
| N_b = N_a ⇒ Instability | 60 | “bonding MO provide stability, but two in the antibonding MO introduce an equal amount of instability.” | ✓/✓/✓ | clean |
| No net stability gain | 55 | “meaning the molecule is energetically unfavorable compared to two separate atoms.” | ✓/✓/✓ | clean |
