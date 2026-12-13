"""Phase 34a sample: 10 checked slides for every Home ring (JEE 6, NEET 8), written to /app/content_kit/stories/samples/.
Every fact was checked against NCERT (Class 11/12) by the builder. NEET Physics / Chemistry use the same NCERT facts
as JEE (one syllabus), under their own ring.   cd /app/backend && python -m features.stories.samples"""
import json
from pathlib import Path

OUT = Path("/app/content_kit/stories/samples")
F, X, C = "formula", "fact", "concept"
R = {
    ("Physics", 11): [
        ("kinematics-third", F, "Third equation of motion", r"v^2 = u^2 + 2as", "For constant acceleration a, speed changes from u to v over a displacement s.", "Motion in a Straight Line"),
        ("projectile-range", F, "Range of a projectile", r"R = \frac{u^2 \sin 2\theta}{g}", "On level ground the range is greatest at θ = 45°, and angles θ and 90° − θ give the same range.", "Motion in a Plane"),
        ("newton-second", F, "Newton's second law", r"\vec F = \frac{d\vec p}{dt}", "Force equals the rate of change of momentum; for constant mass this is F = ma.", "Laws of Motion"),
        ("work-energy", C, "Work–energy theorem", r"W_{\text{net}} = \Delta K", "The work done by the net force on a body equals the change in its kinetic energy.", "Work, Energy and Power"),
        ("moment-inertia-ring", F, "Ring about its axis", r"I = MR^2", "All the mass of a thin ring sits at distance R from its axis; a solid disc about the same axis has I = MR²/2.", "System of Particles and Rotational Motion"),
        ("escape-speed", F, "Escape speed", r"v_e = \sqrt{\frac{2GM}{R}}", "For Earth this is about 11.2 km/s, and it does not depend on the mass of the body thrown.", "Gravitation"),
        ("youngs-modulus", F, "Young's modulus", r"Y = \frac{F/A}{\Delta L/L}", "Tensile stress divided by tensile strain; its SI unit is the pascal (N/m²).", "Mechanical Properties of Solids"),
        ("first-law", F, "First law of thermodynamics", r"\Delta Q = \Delta U + \Delta W", "Heat given to a system goes into raising its internal energy and into work done by the system.", "Thermodynamics"),
        ("shm-period", F, "Simple pendulum", r"T = 2\pi\sqrt{\frac{L}{g}}", "For small swings the period depends only on the length and g, not on the mass or the amplitude.", "Oscillations"),
        ("wave-speed", F, "Speed of a wave", r"v = f\lambda", "Wave speed equals frequency times wavelength; on a string, v = √(T/μ).", "Waves"),
    ],
    ("Physics", 12): [
        ("coulomb", F, "Coulomb's law", r"F = \frac{1}{4\pi\varepsilon_0}\frac{q_1 q_2}{r^2}", "The force between two point charges varies as the product of the charges and inversely as the square of the distance.", "Electric Charges and Fields"),
        ("capacitor-energy", F, "Energy in a capacitor", r"U = \frac{1}{2}CV^2", "A charged capacitor stores energy in its electric field; also U = Q²/2C.", "Electrostatic Potential and Capacitance"),
        ("ohm", F, "Ohm's law", r"V = IR", "At constant temperature the current in a conductor is proportional to the voltage across it.", "Current Electricity"),
        ("lorentz", F, "Magnetic force on a charge", r"\vec F = q\,\vec v \times \vec B", "The force is perpendicular to both v and B, so a magnetic field does no work on a moving charge.", "Moving Charges and Magnetism"),
        ("faraday", F, "Faraday's law", r"\varepsilon = -\frac{d\Phi_B}{dt}", "The induced emf equals the rate of change of magnetic flux; the minus sign is Lenz's law.", "Electromagnetic Induction"),
        ("resonance", F, "Resonant frequency", r"\omega_0 = \frac{1}{\sqrt{LC}}", "In a series LCR circuit the current is largest when the driving frequency equals 1/√(LC).", "Alternating Current"),
        ("lens-formula", F, "Lens formula", r"\frac{1}{v} - \frac{1}{u} = \frac{1}{f}", "With the Cartesian sign convention, distances are measured from the optical centre of the lens.", "Ray Optics and Optical Instruments"),
        ("photoelectric", F, "Einstein's photoelectric equation", r"K_{\max} = h\nu - \phi_0", "Electrons are emitted only if the light's frequency is above the threshold ν₀ = φ₀/h, however bright the light.", "Dual Nature of Radiation and Matter"),
        ("de-broglie", F, "de Broglie wavelength", r"\lambda = \frac{h}{p}", "Every moving particle has a wavelength equal to Planck's constant divided by its momentum.", "Dual Nature of Radiation and Matter"),
        ("decay-law", F, "Radioactive decay", r"N = N_0 e^{-\lambda t}", "The half-life is T½ = ln 2 / λ ≈ 0.693/λ.", "Nuclei"),
    ],
    ("Chemistry", 11): [
        ("mole", X, "Avogadro's number", r"N_A = 6.022 \times 10^{23}\ \text{mol}^{-1}", "One mole of any substance contains 6.022 × 10²³ elementary entities.", "Some Basic Concepts of Chemistry"),
        ("bohr-energy", F, "Energy of a hydrogen orbit", r"E_n = -\frac{2.18 \times 10^{-18}}{n^2}\ \text{J}", "The electron's energy in the nth Bohr orbit of hydrogen; it is −13.6 eV for n = 1.", "Structure of Atom"),
        ("uncertainty", F, "Heisenberg's uncertainty principle", r"\Delta x \cdot \Delta p \geq \frac{h}{4\pi}", "Position and momentum of an electron cannot both be known exactly at the same time.", "Structure of Atom"),
        ("periodic-trend", X, "Atomic radius trend", None, "Atomic radius decreases across a period from left to right and increases down a group.", "Classification of Elements and Periodicity in Properties"),
        ("bond-order", F, "Bond order", r"\text{B.O.} = \frac{N_b - N_a}{2}", "Half the difference of bonding and antibonding electrons; for O₂ it is 2, and O₂ is paramagnetic.", "Chemical Bonding and Molecular Structure"),
        ("gibbs", F, "Gibbs energy", r"\Delta G = \Delta H - T\Delta S", "A process is spontaneous at constant temperature and pressure when ΔG is negative.", "Thermodynamics"),
        ("kp-kc", F, "Kp and Kc", r"K_p = K_c (RT)^{\Delta n}", "Δn is the moles of gaseous products minus the moles of gaseous reactants.", "Equilibrium"),
        ("ph", F, "pH", r"\text{pH} = -\log[\text{H}^+]", "At 25 °C pure water has pH 7, because [H⁺] = [OH⁻] = 10⁻⁷ mol/L.", "Equilibrium"),
        ("oxidation", C, "Oxidation and reduction", None, "Oxidation is loss of electrons (oxidation number rises); reduction is gain of electrons (oxidation number falls).", "Redox Reactions"),
        ("huckel", F, "Hückel's rule", r"(4n + 2)\ \pi\ \text{electrons}", "A planar, cyclic, fully conjugated ring is aromatic when it has 4n + 2 π electrons, like benzene with 6.", "Hydrocarbons"),
    ],
    ("Chemistry", 12): [
        ("raoult", F, "Raoult's law", r"p_A = x_A\, p_A^{\circ}", "The partial vapour pressure of a component equals its mole fraction times its pure vapour pressure.", "Solutions"),
        ("elevation", F, "Boiling point elevation", r"\Delta T_b = K_b\, m", "The rise in boiling point is proportional to the molality of the solute particles.", "Solutions"),
        ("nernst", F, "Nernst equation", r"E = E^{\circ} - \frac{0.059}{n}\log Q", "Cell potential at 298 K for n electrons transferred and reaction quotient Q.", "Electrochemistry"),
        ("gibbs-cell", F, "Gibbs energy of a cell", r"\Delta G^{\circ} = -nFE^{\circ}_{\text{cell}}", "F is the Faraday constant, about 96487 C per mole of electrons.", "Electrochemistry"),
        ("first-order", F, "First-order half-life", r"t_{1/2} = \frac{0.693}{k}", "The half-life of a first-order reaction does not depend on the starting concentration.", "Chemical Kinetics"),
        ("arrhenius", F, "Arrhenius equation", r"k = A\,e^{-E_a/RT}", "The rate constant rises with temperature; Ea is the activation energy.", "Chemical Kinetics"),
        ("lanthanoid", X, "Lanthanoid contraction", None, "The steady fall in size from La to Lu comes from poor shielding by 4f electrons.", "The d- and f-Block Elements"),
        ("eff-atomic", C, "Spin-only magnetic moment", r"\mu = \sqrt{n(n+2)}\ \text{BM}", "n is the number of unpaired electrons; Fe³⁺ with 5 has μ ≈ 5.92 BM.", "Coordination Compounds"),
        ("sn2", C, "SN2 reaction", None, "A one-step substitution with backside attack that inverts the configuration at the carbon.", "Haloalkanes and Haloarenes"),
        ("glucose", X, "Glucose", r"\text{C}_6\text{H}_{12}\text{O}_6", "An aldohexose; in solution it exists mainly as cyclic α and β pyranose forms.", "Biomolecules"),
    ],
    ("Maths", 11): [
        ("ap-sum", F, "Sum of an AP", r"S_n = \frac{n}{2}\left[2a + (n-1)d\right]", "The sum of the first n terms of an arithmetic progression with first term a and common difference d.", "Sequences and Series"),
        ("gp-sum", F, "Sum of a GP", r"S_n = \frac{a(r^n - 1)}{r - 1},\ r \neq 1", "The sum of the first n terms of a geometric progression with ratio r.", "Sequences and Series"),
        ("binomial", F, "General term", r"T_{r+1} = \binom{n}{r} a^{n-r} b^{r}", "The (r + 1)th term in the expansion of (a + b)ⁿ.", "Binomial Theorem"),
        ("npr", F, "Permutations", r"{}^{n}P_{r} = \frac{n!}{(n-r)!}", "The number of ordered arrangements of r objects chosen from n different objects.", "Permutations and Combinations"),
        ("ncr", F, "Combinations", r"{}^{n}C_{r} = \frac{n!}{r!\,(n-r)!}", "The number of ways to choose r objects from n when order does not matter.", "Permutations and Combinations"),
        ("iota", X, "Powers of i", r"i^2 = -1,\quad i^4 = 1", "Powers of i repeat every four: i, −1, −i, 1.", "Complex Numbers and Quadratic Equations"),
        ("slope", F, "Slope of a line", r"m = \tan\theta = \frac{y_2 - y_1}{x_2 - x_1}", "θ is the angle the line makes with the positive x-axis.", "Straight Lines"),
        ("circle", F, "Circle", r"(x - h)^2 + (y - k)^2 = r^2", "The circle with centre (h, k) and radius r.", "Conic Sections"),
        ("sin-limit", F, "A standard limit", r"\lim_{x \to 0}\frac{\sin x}{x} = 1", "x is in radians; this limit gives the derivative of sin x.", "Limits and Derivatives"),
        ("identity", F, "Pythagorean identity", r"\sin^2 x + \cos^2 x = 1", "True for every real x; dividing by cos²x gives 1 + tan²x = sec²x.", "Trigonometric Functions"),
    ],
    ("Maths", 12): [
        ("product-rule", F, "Product rule", r"\frac{d}{dx}(uv) = u\frac{dv}{dx} + v\frac{du}{dx}", "The derivative of a product of two differentiable functions.", "Continuity and Differentiability"),
        ("chain-rule", F, "Chain rule", r"\frac{dy}{dx} = \frac{dy}{du}\cdot\frac{du}{dx}", "Differentiate the outer function, then multiply by the derivative of the inner one.", "Continuity and Differentiability"),
        ("power-int", F, "Power rule of integration", r"\int x^n\,dx = \frac{x^{n+1}}{n+1} + C,\ n \neq -1", "For n = −1 the integral is log |x| + C.", "Integrals"),
        ("by-parts", F, "Integration by parts", r"\int u\,v\,dx = u\int v\,dx - \int\left(\frac{du}{dx}\int v\,dx\right)dx", "Choose u in the order ILATE: inverse, logarithmic, algebraic, trigonometric, exponential.", "Integrals"),
        ("inverse-matrix", F, "Inverse of a matrix", r"A^{-1} = \frac{1}{|A|}\,\operatorname{adj} A", "A square matrix has an inverse only when its determinant is not zero.", "Matrices"),
        ("det-product", X, "Determinant of a product", r"|AB| = |A|\,|B|", "For square matrices of the same order.", "Determinants"),
        ("dot", F, "Dot product", r"\vec a \cdot \vec b = |\vec a|\,|\vec b|\cos\theta", "Two non-zero vectors are perpendicular exactly when their dot product is zero.", "Vector Algebra"),
        ("bayes", F, "Bayes' theorem", r"P(E_i \mid A) = \frac{P(E_i)P(A \mid E_i)}{\sum_j P(E_j)P(A \mid E_j)}", "Updates the probability of a cause Eᵢ once event A has happened.", "Probability"),
        ("tan-inverse", F, "A sum of inverse tangents", r"\tan^{-1}x + \cot^{-1}x = \frac{\pi}{2}", "True for every real x.", "Inverse Trigonometric Functions"),
        ("area", F, "Area under a curve", r"A = \int_a^b y\,dx", "The area between y = f(x) ≥ 0, the x-axis and the lines x = a and x = b.", "Application of Integrals"),
    ],
    ("Botany", 11): [
        ("binomial-name", X, "Binomial nomenclature", None, "Given by Carolus Linnaeus: every species has a genus name and a species epithet, like Mangifera indica.", "The Living World"),
        ("five-kingdom", X, "Five kingdoms", None, "R.H. Whittaker (1969) proposed Monera, Protista, Fungi, Plantae and Animalia.", "Biological Classification"),
        ("chara", X, "Chara", None, "A green alga (Chlorophyceae); its oogonium sits above the antheridium on the same branch.", "Plant Kingdom"),
        ("bryophytes", X, "Amphibians of the plant kingdom", None, "Bryophytes need water for fertilisation; the main plant body is the haploid gametophyte.", "Plant Kingdom"),
        ("aestivation", X, "Vexillary aestivation", None, "Seen in pea and bean flowers: the large standard petal overlaps the two wings, which overlap the keel.", "Morphology of Flowering Plants"),
        ("cell-theory", X, "Cell theory", None, "Schleiden and Schwann proposed it; Rudolf Virchow added that new cells arise from pre-existing cells.", "Cell: The Unit of Life"),
        ("meiosis", X, "Crossing over", None, "Happens at pachytene of prophase I of meiosis, when non-sister chromatids exchange segments.", "Cell Cycle and Cell Division"),
        ("photosynthesis", F, "Photosynthesis", r"6\text{CO}_2 + 12\text{H}_2\text{O} \xrightarrow{\text{light}} \text{C}_6\text{H}_{12}\text{O}_6 + 6\text{O}_2 + 6\text{H}_2\text{O}", "The oxygen released comes from water, not from carbon dioxide.", "Photosynthesis in Higher Plants"),
        ("glycolysis", X, "Glycolysis", None, "Happens in the cytoplasm: one glucose gives two pyruvate, with a net gain of 2 ATP and 2 NADH.", "Respiration in Plants"),
        ("auxin", X, "Auxins", None, "Indole-3-acetic acid (IAA) is a natural auxin; auxins cause apical dominance and help cuttings root.", "Plant Growth and Development"),
    ],
    ("Botany", 12): [
        ("double-fertilisation", X, "Double fertilisation", None, "One male gamete fuses with the egg (syngamy), the other with the two polar nuclei, giving the triploid endosperm.", "Sexual Reproduction in Flowering Plants"),
        ("mendel-ratio", F, "Monohybrid ratio", r"3 : 1", "Mendel's F₂ phenotypic ratio for one character; the genotypic ratio is 1 : 2 : 1.", "Principles of Inheritance and Variation"),
        ("dihybrid", F, "Dihybrid ratio", r"9 : 3 : 3 : 1", "The F₂ phenotypic ratio when two independently assorting genes are followed.", "Principles of Inheritance and Variation"),
        ("dna-replication", X, "Semiconservative replication", None, "Meselson and Stahl showed it in E. coli with ¹⁵N: each new DNA keeps one old strand.", "Molecular Basis of Inheritance"),
        ("lac-operon", X, "Lac operon", None, "Lactose acts as the inducer: it binds the repressor so the structural genes z, y and a are transcribed.", "Molecular Basis of Inheritance"),
        ("ten-percent", X, "Ten per cent law", None, "Lindeman: only about 10% of the energy at one trophic level passes on to the next.", "Ecosystem"),
        ("logistic", F, "Logistic growth", r"\frac{dN}{dt} = rN\left(\frac{K - N}{K}\right)", "Growth slows as the population N approaches the carrying capacity K.", "Organisms and Populations"),
        ("hotspots", X, "Biodiversity hotspots", None, "India has parts of three of the 34 hotspots: the Western Ghats and Sri Lanka, Indo-Burma, and the Himalaya.", "Biodiversity and Conservation"),
        ("bt-cotton", X, "Bt cotton", None, "Carries cry genes from Bacillus thuringiensis; cryIAc and cryIIAb protect it from cotton bollworms.", "Biotechnology and its Applications"),
        ("ecori", X, "EcoRI", None, "A restriction enzyme from E. coli RY13 that cuts at GAATTC and leaves sticky ends.", "Biotechnology: Principles and Processes"),
    ],
    ("Zoology", 11): [
        ("coelom", X, "Coelom", None, "A body cavity lined by mesoderm; animals with one, like annelids and chordates, are coelomates.", "Animal Kingdom"),
        ("notochord", X, "Chordates", None, "All chordates have a notochord, a dorsal hollow nerve cord and pharyngeal gill slits at some stage.", "Animal Kingdom"),
        ("cardiac-output", F, "Cardiac output", r"\text{CO} = \text{SV} \times \text{HR}", "About 70 mL per beat × 72 beats per minute ≈ 5 L of blood per minute in an adult.", "Body Fluids and Circulation"),
        ("blood-groups", X, "Universal donor", None, "Group O has no A or B antigens on its red cells, so O blood can be given to any ABO group.", "Body Fluids and Circulation"),
        ("tidal-volume", X, "Tidal volume", None, "About 500 mL of air moves in or out in one normal breath.", "Breathing and Exchange of Gases"),
        ("nephron", X, "Nephron", None, "The kidney's working unit; each human kidney has about one million of them.", "Excretory Products and their Elimination"),
        ("sarcomere", X, "Sarcomere", None, "The contractile unit of muscle, between two Z lines; during contraction the I band and H zone shorten.", "Locomotion and Movement"),
        ("resting-potential", X, "Resting membrane", None, "At rest the axon's outside is positive and the inside negative, kept by the Na⁺/K⁺ pump.", "Neural Control and Coordination"),
        ("insulin", X, "Insulin", None, "Made by the β-cells of the islets of Langerhans; it lowers blood glucose.", "Chemical Coordination and Integration"),
        ("epithelium", X, "Columnar epithelium", None, "Tall cells lining the stomach and intestine; with microvilli they form a brush border.", "Structural Organisation in Animals"),
    ],
    ("Zoology", 12): [
        ("spermatogenesis", X, "Spermatogenesis", None, "Starts at puberty in the seminiferous tubules; each primary spermatocyte gives four sperms.", "Human Reproduction"),
        ("oogenesis", X, "Oogenesis", None, "Each primary oocyte gives one ovum and polar bodies; the second meiotic division finishes only after sperm entry.", "Human Reproduction"),
        ("implantation", X, "Implantation", None, "The blastocyst embeds in the endometrium of the uterus.", "Human Reproduction"),
        ("ivf", X, "ZIFT and IUT", None, "ZIFT places an embryo of up to 8 blastomeres in the fallopian tube; IUT places one of more than 8 in the uterus.", "Reproductive Health"),
        ("hardy-weinberg", F, "Hardy–Weinberg", r"p^2 + 2pq + q^2 = 1", "Allele and genotype frequencies stay constant when no evolutionary force acts.", "Evolution"),
        ("miller", X, "Miller's experiment", None, "In 1953, sparks through CH₄, NH₃, H₂ and water vapour at 800 °C gave amino acids.", "Evolution"),
        ("malaria", X, "Malaria", None, "Caused by Plasmodium; the female Anopheles mosquito carries it, and haemozoin causes the chill and fever.", "Human Health and Disease"),
        ("antibody", X, "Antibody shape", None, "Each antibody has two heavy and two light polypeptide chains, written H₂L₂.", "Human Health and Disease"),
        ("lab", X, "Curd", None, "Lactic acid bacteria (Lactobacillus) turn milk into curd and also raise its vitamin B₁₂.", "Microbes in Human Welfare"),
        ("biogas", X, "Biogas", None, "Methanogens such as Methanobacterium, found in cattle dung, produce mostly methane.", "Microbes in Human Welfare"),
    ],
}
RINGS = [("JEE", s, c) for s in ("Physics", "Chemistry", "Maths") for c in (11, 12)] + [("NEET", s, c) for s in ("Physics", "Chemistry", "Botany", "Zoology") for c in (11, 12)]


def slides(subject: str, cls: int) -> list:
    return [{"id": i, "kind": k, "title": t, **({"latex": lx} if lx else {}), "text": x, "chapter": ch,
             "source": "https://ncert.nic.in/textbook.php"} for i, k, t, lx, x, ch in R[(subject, cls)]]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for exam, s, c in RINGS:
        (OUT / f"{exam.lower()}-{s.lower()}-{c}.json").write_text(json.dumps({"format": "story.v1", "exam": exam, "subject": s, "class": c, "slides": slides(s, c)}, ensure_ascii=False, indent=1))
    print(len(RINGS), "files in", OUT)


if __name__ == "__main__":
    main()
