# T1 adversarial probe (no DB): hc_chapters.near() false positives / misses on real JEE chapter names
import sys
sys.path.insert(0, '/app/backend')
from tejas.hc_chapters import near, key_of

QUIET = [  # different JEE chapters: must NOT be warned
    ('Definite Integration', 'Indefinite Integration'), ('Definite Integrals', 'Indefinite Integrals'),
    ('Organic Chemistry', 'Inorganic Chemistry'), ('Alkyl Halides', 'Aryl Halides'),
    ('Elastic Collisions', 'Inelastic Collisions'), ('p-Block Elements', 'd-Block Elements'), ('s Block', 'p Block'),
    ('3D Geometry', '2D Geometry'), ('Ray Optics', 'Wave Optics'), ('SHM', 'Wave Optics'), ('GOC', 'Organic Chemistry'),
    ('Mechanical Properties of Solids', 'Mechanical Properties of Fluids'), ('Parabola', 'Hyperbola'), ('Kinematics', 'Kinetics'),
    ('Electric Charges', 'Electric Current'), ('Capacitors', 'Capacitance'), ('Alkanes', 'Alkenes'), ('Alkenes', 'Alkynes'),
    ('Amines', 'Amides'), ('Ionic Equilibrium', 'Chemical Equilibrium'), ('Electrostatics', 'Magnetostatics'),
    ('Wave Motion', 'Wave Optics'), ('Heat Transfer', 'Heat Engine'), ('Thermodynamics', 'Thermochemistry'),
    ('COM', 'Conservation of Momentum and Collisions'), ('Centre of Mass', 'Conservation of Momentum'),
    ('Ellipse', 'Hyperbola'), ('Circle', 'Circles and Systems of Circles'), ('Sets', 'Statistics'),
    ('Simple Harmonic Motion', 'Damped Harmonic Motion'), ('Photoelectric Effect', 'Photoelectric Effects and Matter Waves'),
    ('Reversible Processes', 'Irreversible Processes'), ('Oxidation', 'Reduction'), ('Hydrocarbons', 'Hydrogen'),
    ('Magnetism', 'Magnetism and Matter'), ('Polymers', 'Polynomials'), ('Ideal Gas', 'Real Gas'),
    ('Nuclear Physics', 'Atomic Physics'), ('Indices', 'Index Numbers'), ('Vertex', 'Vortex'),
]
WARN = [  # same chapter written two ways: should be warned
    ('Matrices', 'Matrix'), ('Vertices', 'Vertex'), ('SHM', 'Simple Harmonic Motion'), ('AC', 'Alternating Current'),
    ('AOD', 'Application of Derivatives'), ('P & C', 'Permutations and Combinations'), ('GOC', 'General Organic Chemistry'),
    ('EMI', 'Electromagnetic Induction'), ('Ionic Equilibria', 'Ionic Equilibrium'), ('Thermal Properties of Matter', 'Thermal Property of Matter'),
    ('ITF', 'Inverse Trigonometric Functions'), ('LPP', 'Linear Programming Problem'), ('WPE', 'Work Power Energy'),
    ('Work, Energy and Power', 'Work Energy Power'), ('EMW', 'Electromagnetic Waves'), ('EM Waves', 'Electromagnetic Waves'),
    ('Haloalkanes and Haloarenes', 'Haloalkane & Haloarene'), ('Sequence and Series', 'Sequences & Series'), ('DE', 'Differential Equations'),
    ('Rotational Motion', 'Rotation Motion'), ('Moving Charges and Magnetism', 'Moving Charge & Magnetism'),
]
fp = [p for p in QUIET if near(key_of(p[0]), key_of(p[1]))]
miss = [p for p in WARN if not near(key_of(p[0]), key_of(p[1]))]
print('FALSE POSITIVES', len(fp), fp)
print('MISSES', len(miss), miss)
print(f'TOTAL {len(QUIET) + len(WARN)} PASS {len(QUIET) + len(WARN) - len(fp) - len(miss)} FAIL {len(fp) + len(miss)}')
