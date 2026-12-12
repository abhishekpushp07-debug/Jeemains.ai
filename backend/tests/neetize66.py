"""TEST-ONLY Phase 66: make a NEET UG copy of a JeeLive High Chance / Score 200 suite (tests/n66_<name>.py), so the same controls are
proven on NeetLive's four subjects. Mathematics -> Zoology (its NMC unit names), MAT- -> ZOO-, jee-main -> neet-ug, JEE Main -> NEET UG,
the site profile NEET. The copy is a starting point: what is JEE-only by design (numericals, three subjects) is edited by hand after.
Run: python tests/neetize66.py hc_label324 [more ...]
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MATH = {'Sets, Relations and Functions': 'Human Physiology', 'Complex Numbers and Quadratic Equations': 'Structural Organisation in Animals',
        'Matrices and Determinants': 'Genetics and Evolution', 'Permutations and Combinations': 'Biology and Human Welfare',
        'Binomial Theorem': 'Biotechnology and Its Applications', 'Sequence and Series': 'Ecology and Environment',
        'Limit, Continuity and Differentiability': 'Diversity in Living World', 'Integral Calculus': 'Cell Structure and Function',
        'Differential Equations': 'Human Physiology', 'Coordinate Geometry': 'Genetics and Evolution', 'Three Dimensional Geometry': 'Ecology and Environment',
        'Vector Algebra': 'Biotechnology and Its Applications', 'Statistics and Probability': 'Biology and Human Welfare', 'Trigonometry': 'Structural Organisation in Animals'}
WORDS = [("'jee-main'", "'neet-ug'"), ('jee-main', 'neet-ug'), ('JEE Main', 'NEET UG'), ('Mathematics', 'Zoology'), ('Maths', 'Zoology'),
         ('MAT-', 'ZOO-'), ("'MAT'", "'ZOO'"), ('mathematics', 'zoology')]


def neetize(name):
    src = (HERE / f'{name}.py').read_text()
    for a, b in MATH.items():
        src = src.replace(a, b)
    for a, b in WORDS:
        src = src.replace(a, b)
    src = re.sub(r"'Zoology': (True|False|\d+)\}", lambda m: f"'Zoology': {m.group(1)}, 'Botany': {'False' if m.group(1) in ('True', 'False') else 0}}}", src)
    src = re.sub(r'^(\s*)(from|import) (hc_\w+|high_chance_iso277|t200_\w+)\b', r'\1\2 n66_\3', src, flags=re.M)
    doc = re.match(r'(\s*""".*?"""\n)', src, re.S)
    head = doc.group(1) if doc else ''
    body = src[len(head):]
    out = head + "import os as _os\n_os.environ['TEJAS_SUITE_SITE'] = 'neet'   # n66: the NEET UG copy (tests/neetize66.py)\n" + body
    (HERE / f'n66_{name}.py').write_text(out)
    return f'n66_{name}.py'


if __name__ == '__main__':
    for n in sys.argv[1:]:
        print(neetize(n))
