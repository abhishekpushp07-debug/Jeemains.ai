"""High Chance 900, Chapter gaps: the official JEE Main 2026 Paper 1 syllabus units (NTA, jeemain.nta.nic.in, syllabus PDF of 31 Oct 2025;
a copy is in /app/memory/hc900/src/). Each unit carries the usual chapter names (NCERT / coaching books) that belong to it, so the owner's
own chapter names count under the right unit. Data only: nothing here reads or writes the database."""

SOURCE = 'NTA JEE Main 2026 syllabus (Paper 1), 31 Oct 2025'

JEE_UNITS = {
    'Physics': [
        (1, 'Units and Measurements', ('Units and Measurement', 'Physics and Measurement', 'Units and Dimensions', 'Dimensional Analysis', 'Errors in Measurement', 'Error Analysis', 'Measurement')),
        (2, 'Kinematics', ('Motion in a Straight Line', 'Motion in a Plane', 'Projectile Motion', 'Relative Motion', 'Circular Motion', 'Kinematics 1D', 'Kinematics 2D', 'Vectors')),
        (3, 'Laws of Motion', ('Newtons Laws of Motion', "Newton's Laws of Motion", 'NLM', 'Friction')),
        (4, 'Work, Energy and Power', ('Work Energy Power', 'Work and Energy', 'WEP', 'Collisions', 'Collision')),
        (5, 'Rotational Motion', ('System of Particles and Rotational Motion', 'Rotational Mechanics', 'Centre of Mass', 'Center of Mass', 'Rotational Dynamics', 'Rigid Body Dynamics',
                                  'Moment of Inertia', 'Torque', 'Rolling Motion')),
        (6, 'Gravitation', ('Gravity',)),
        (7, 'Properties of Solids and Liquids', ('Mechanical Properties of Solids', 'Mechanical Properties of Fluids', 'Thermal Properties of Matter', 'Elasticity',
                                                 'Fluid Mechanics', 'Fluids', 'Surface Tension', 'Viscosity', 'Calorimetry', 'Heat Transfer', 'Thermal Expansion', 'Properties of Matter')),
        (8, 'Thermodynamics', ('Heat and Thermodynamics',)),
        (9, 'Kinetic Theory of Gases', ('Kinetic Theory', 'KTG')),
        (10, 'Oscillations and Waves', ('Oscillations', 'Waves', 'Simple Harmonic Motion', 'SHM', 'Sound Waves', 'Wave Motion', 'Waves on a String')),
        (11, 'Electrostatics', ('Electric Charges and Fields', 'Electrostatic Potential and Capacitance', 'Electrostatic Potential', 'Capacitance', 'Capacitors', 'Electric Field',
                                'Electric Potential', 'Gauss Law')),
        (12, 'Current Electricity', ('Electric Current',)),
        (13, 'Magnetic Effects of Current and Magnetism', ('Moving Charges and Magnetism', 'Magnetism and Matter', 'Magnetic Effects of Current',
                                                           'Magnetic Effects of Electric Current', 'Magnetism', 'Magnetic Field')),
        (14, 'Electromagnetic Induction and Alternating Currents', ('Electromagnetic Induction', 'Alternating Current', 'Alternating Currents', 'EMI', 'AC')),
        (15, 'Electromagnetic Waves', ('EM Waves', 'EMW')),
        (16, 'Optics', ('Ray Optics', 'Wave Optics', 'Ray Optics and Optical Instruments', 'Geometrical Optics', 'Optical Instruments')),
        (17, 'Dual Nature of Matter and Radiation', ('Dual Nature of Radiation and Matter', 'Dual Nature', 'Photoelectric Effect')),
        (18, 'Atoms and Nuclei', ('Atoms', 'Nuclei', 'Nuclear Physics', 'Atomic Physics', 'Atomic Structure', 'Radioactivity', 'Bohr Model')),
        (19, 'Electronic Devices', ('Semiconductor Electronics', 'Semiconductors', 'Semiconductor Devices', 'Logic Gates', 'Electronics')),
        (20, 'Experimental Skills', ('Experimental Physics', 'Practical Physics', 'Experiments', 'Vernier Calipers', 'Screw Gauge')),
    ],
    'Chemistry': [
        (1, 'Some Basic Concepts in Chemistry', ('Some Basic Concepts of Chemistry', 'Mole Concept', 'Stoichiometry', 'Basic Concepts')),
        (2, 'Atomic Structure', ('Structure of Atom',)),
        (3, 'Chemical Bonding and Molecular Structure', ('Chemical Bonding', 'Bonding', 'Molecular Structure')),
        (4, 'Chemical Thermodynamics', ('Thermodynamics', 'Thermochemistry')),
        (5, 'Solutions', ('Colligative Properties',)),
        (6, 'Equilibrium', ('Chemical Equilibrium', 'Ionic Equilibrium')),
        (7, 'Redox Reactions and Electrochemistry', ('Redox Reactions', 'Electrochemistry', 'Redox')),
        (8, 'Chemical Kinetics', ('Kinetics',)),
        (9, 'Classification of Elements and Periodicity in Properties', ('Classification of Elements', 'Classification of Elements and Periodicity', 'Periodic Classification',
                                                                         'Periodic Table', 'Periodicity', 'Periodic Properties')),
        (10, 'p-Block Elements', ('p Block',)),
        (11, 'd- and f- Block Elements', ('d and f Block Elements', 'd and f Block', 'd Block Elements', 'f Block Elements', 'd Block', 'f Block', 'Transition Elements')),
        (12, 'Coordination Compounds', ('Coordination Chemistry',)),
        (13, 'Purification and Characterisation of Organic Compounds', ('Purification of Organic Compounds', 'Practical Organic Chemistry')),
        (14, 'Some Basic Principles of Organic Chemistry', ('General Organic Chemistry', 'GOC', 'Organic Chemistry Some Basic Principles and Techniques',
                                                            'Isomerism', 'IUPAC Nomenclature', 'Nomenclature')),
        (15, 'Hydrocarbons', ('Alkanes', 'Alkenes', 'Alkynes', 'Aromatic Hydrocarbons')),
        (16, 'Organic Compounds Containing Halogens', ('Haloalkanes and Haloarenes', 'Haloalkanes', 'Haloarenes', 'Alkyl Halides', 'Aryl Halides')),
        (17, 'Organic Compounds Containing Oxygen', ('Alcohols Phenols and Ethers', 'Aldehydes Ketones and Carboxylic Acids', 'Alcohols', 'Phenols', 'Ethers',
                                                     'Aldehydes and Ketones', 'Carboxylic Acids', 'Carbonyl Compounds')),
        (18, 'Organic Compounds Containing Nitrogen', ('Amines', 'Nitrogen Compounds', 'Nitrogen Containing Compounds', 'Diazonium Salts')),
        (19, 'Biomolecules', ()),
        (20, 'Principles Related to Practical Chemistry', ('Practical Chemistry', 'Salt Analysis', 'Qualitative Analysis')),
    ],
    'Mathematics': [
        (1, 'Sets, Relations and Functions', ('Sets', 'Sets and Relations', 'Relations and Functions', 'Functions', 'Relations')),
        (2, 'Complex Numbers and Quadratic Equations', ('Complex Numbers', 'Quadratic Equations', 'Complex Number', 'Quadratic Equation')),
        (3, 'Matrices and Determinants', ('Matrices', 'Determinants', 'Matrix', 'Determinant')),
        (4, 'Permutations and Combinations', ('Permutation and Combination', 'P and C', 'PnC', 'Permutation', 'Permutations', 'Combinations')),
        (5, 'Binomial Theorem and its Simple Applications', ('Binomial Theorem', 'Binomial')),
        (6, 'Sequence and Series', ('Progressions', 'AP GP HP')),
        (7, 'Limit, Continuity and Differentiability', ('Limits', 'Continuity', 'Differentiability', 'Limits and Continuity', 'Continuity and Differentiability', 'Limits and Derivatives',
                                                        'Differentiation', 'Methods of Differentiation', 'Application of Derivatives', 'Applications of Derivatives')),
        (8, 'Integral Calculus', ('Integrals', 'Integration', 'Indefinite Integration', 'Definite Integration', 'Indefinite Integrals', 'Definite Integrals',
                                  'Application of Integrals', 'Applications of Integrals', 'Area Under Curves')),
        (9, 'Differential Equations', ()),
        (10, 'Co-ordinate Geometry', ('Coordinate Geometry', 'Straight Lines', 'Circle', 'Circles', 'Conic Sections', 'Conics', 'Parabola', 'Ellipse', 'Hyperbola')),
        (11, 'Three Dimensional Geometry', ('3D Geometry', 'Introduction to Three Dimensional Geometry')),
        (12, 'Vector Algebra', ('Vectors', 'Vector')),
        (13, 'Statistics and Probability', ('Statistics', 'Probability', 'Probability Distribution')),
        (14, 'Trigonometry', ('Trigonometric Functions', 'Trigonometric Equations', 'Inverse Trigonometric Functions', 'Trigonometric Identities', 'Trigonometric Ratios')),
    ],
}

# LOCAL (NeetLive): the NMC NEET UG units (public notice of 22 Dec 2025; copy in memory/neetlive/hc_syllabus_source/). Physics and Chemistry
# units as printed; each shared Biology unit split into Botany and Zoology by the Phase 27 chapter map (a unit with no chapter in a subject is
# left out of it, so no unit is empty). Each unit lists its pack chapters (tejas/exam_packs/neet-ug.json); their aliases come from syllabus.py.
NEET_SOURCE = 'NMC NEET UG syllabus, public notice of 22 Dec 2025 (NEET UG 2026)'
NEET_UNITS_MAP = {
    'Physics': [(1, 'Physics and Measurement', ('Units and Measurements',)), (2, 'Kinematics', ('Motion in a Straight Line', 'Motion in a Plane')),
                (3, 'Laws of Motion', ('Laws of Motion',)), (4, 'Work, Energy and Power', ('Work, Energy and Power',)),
                (5, 'Rotational Motion', ('System of Particles and Rotational Motion',)), (6, 'Gravitation', ('Gravitation',)),
                (7, 'Properties of Solids and Liquids', ('Mechanical Properties of Solids', 'Mechanical Properties of Fluids', 'Thermal Properties of Matter')),
                (8, 'Thermodynamics', ('Thermodynamics',)), (9, 'Kinetic Theory of Gases', ('Kinetic Theory',)), (10, 'Oscillations and Waves', ('Oscillations', 'Waves')),
                (11, 'Electrostatics', ('Electric Charges and Fields', 'Electrostatic Potential and Capacitance')), (12, 'Current Electricity', ('Current Electricity',)),
                (13, 'Magnetic Effects of Current and Magnetism', ('Moving Charges and Magnetism', 'Magnetism and Matter')),
                (14, 'Electromagnetic Induction and Alternating Currents', ('Electromagnetic Induction', 'Alternating Current')),
                (15, 'Electromagnetic Waves', ('Electromagnetic Waves',)), (16, 'Optics', ('Ray Optics and Optical Instruments', 'Wave Optics')),
                (17, 'Dual Nature of Matter and Radiation', ('Dual Nature of Radiation and Matter',)), (18, 'Atoms and Nuclei', ('Atoms', 'Nuclei')),
                (19, 'Electronic Devices', ('Semiconductor Electronics',)), (20, 'Experimental Skills', ('Experimental Skills',))],
    'Chemistry': [(1, 'Some Basic Concepts in Chemistry', ('Some Basic Concepts of Chemistry',)), (2, 'Atomic Structure', ('Structure of Atom',)),
                  (3, 'Chemical Bonding and Molecular Structure', ('Chemical Bonding and Molecular Structure',)), (4, 'Chemical Thermodynamics', ('Chemical Thermodynamics',)),
                  (5, 'Solutions', ('Solutions',)), (6, 'Equilibrium', ('Equilibrium',)), (7, 'Redox Reactions and Electrochemistry', ('Redox Reactions', 'Electrochemistry')),
                  (8, 'Chemical Kinetics', ('Chemical Kinetics',)), (9, 'Classification of Elements and Periodicity in Properties', ('Classification of Elements and Periodicity in Properties',)),
                  (10, 'p-Block Elements', ('p-Block Elements',)), (11, 'd- and f-Block Elements', ('d- and f-Block Elements',)), (12, 'Coordination Compounds', ('Coordination Compounds',)),
                  (13, 'Purification and Characterisation of Organic Compounds', ('Purification and Characterisation of Organic Compounds',)),
                  (14, 'Some Basic Principles of Organic Chemistry', ('Some Basic Principles of Organic Chemistry',)), (15, 'Hydrocarbons', ('Hydrocarbons',)),
                  (16, 'Organic Compounds Containing Halogens', ('Organic Compounds Containing Halogens',)), (17, 'Organic Compounds Containing Oxygen', ('Organic Compounds Containing Oxygen',)),
                  (18, 'Organic Compounds Containing Nitrogen', ('Organic Compounds Containing Nitrogen',)), (19, 'Biomolecules', ('Biomolecules',)),
                  (20, 'Principles Related to Practical Chemistry', ('Principles Related to Practical Chemistry',))],
    'Botany': [(1, 'Diversity in Living World', ('The Living World', 'Biological Classification', 'Plant Kingdom')),
               (2, 'Structural Organisation in Plants', ('Morphology of Flowering Plants', 'Anatomy of Flowering Plants')),
               (3, 'Cell Structure and Function', ('Cell: The Unit of Life', 'Cell Cycle and Cell Division')),
               (4, 'Plant Physiology', ('Photosynthesis in Higher Plants', 'Respiration in Plants', 'Plant Growth and Development')),
               (6, 'Reproduction', ('Sexual Reproduction in Flowering Plants',)), (7, 'Genetics and Evolution', ('Principles of Inheritance and Variation', 'Molecular Basis of Inheritance')),
               (8, 'Biology and Human Welfare', ('Microbes in Human Welfare',)), (10, 'Ecology and Environment', ('Organisms and Populations', 'Ecosystem', 'Biodiversity and Conservation'))],
    'Zoology': [(1, 'Diversity in Living World', ('Animal Kingdom',)), (2, 'Structural Organisation in Animals', ('Structural Organisation in Animals',)),
                (3, 'Cell Structure and Function', ('Biomolecules',)),
                (5, 'Human Physiology', ('Breathing and Exchange of Gases', 'Body Fluids and Circulation', 'Excretory Products and their Elimination', 'Locomotion and Movement',
                                         'Neural Control and Coordination', 'Chemical Coordination and Integration')),
                (6, 'Reproduction', ('Human Reproduction', 'Reproductive Health')), (7, 'Genetics and Evolution', ('Evolution',)), (8, 'Biology and Human Welfare', ('Human Health and Disease',)),
                (9, 'Biotechnology and Its Applications', ('Biotechnology: Principles and Processes', 'Biotechnology and its Applications'))],
}
NEET_LABELS = {'PHY': 'Physics', 'CHE': 'Chemistry', 'BOT': 'Botany', 'ZOO': 'Zoology'}
JEE_LABELS = {'PHY': 'Physics', 'CHE': 'Chemistry', 'MAT': 'Mathematics'}
VERSION = 'neet-ug-hc-units v1 (NMC 22 Dec 2025)'


def _neet_units():
    """{subject: [(n, unit, also)]}: also = the unit's pack chapters + their aliases (syllabus.ALIASES), so printed names count under it."""
    from .syllabus import ALIASES
    out = {}
    for subject, rows in NEET_UNITS_MAP.items():
        al = ALIASES.get('neet-ug', {}).get(subject, {})
        out[subject] = [(n, name, tuple(dict.fromkeys([*chs, *(a for a, c in al.items() if c in chs)]))) for n, name, chs in rows]
    return out


def _home_neet():
    from .exam_profile import slug
    return slug() == 'neet-ug'


NEET = _home_neet()
UNITS = _neet_units() if NEET else JEE_UNITS
LABELS = NEET_LABELS if NEET else JEE_LABELS
if NEET:
    SOURCE = NEET_SOURCE


def label_subject(prefix):
    """The subject a book label (PHY-001 …) stands for, or None (NEET: MAT- and unknown prefixes are not offered)."""
    return LABELS.get(str(prefix or '').upper())


def label_reason(prefix, subject=None):
    got = label_subject(prefix)
    if not got:
        return f"Label '{prefix}-' is not a High Chance label here ({', '.join(k + '-' for k in LABELS)}). The rows are held."
    if subject and got != subject:
        return f"Label '{prefix}-' is {got}, not {subject}. The rows are held."
    return ''

