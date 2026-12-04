"""TEST-ONLY plan Phase 3 (4 Dec): near-name warning for short forms and -ices plurals (owner page only; it never changes a name). Pure, no DB writes.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_near_p3.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import RESULTS, check  # noqa: E402
from hc_chapters319_t1 import APART, SAME  # noqa: E402
from tejas import hc_chapters as C  # noqa: E402

WARN = [('Matrices', 'Matrix'), ('Matrices and Determinants', 'Matrix & Determinant'), ('Vertices', 'Vertex'), ('Indices', 'Index'),
        ('SHM', 'Simple Harmonic Motion'), ('Simple Harmonic Motion', 'S.H.M.'), ('AC', 'Alternating Current'), ('AOD', 'Application of Derivatives'),
        ('P & C', 'Permutations and Combinations'), ('P and C', 'Permutation & Combination'), ('GOC', 'General Organic Chemistry'),
        ('EMI', 'Electro Magnetic Induction'), ('EMI', 'Electromagnetic Induction'), ('EMW', 'Electromagnetic Waves'), ('EM Waves', 'Electromagnetic Waves')]
QUIET = APART + [('SHM', 'Wave Optics'), ('AC', 'DC Circuits'), ('P & C', 'Probability'), ('GOC', 'Organic Chemistry'), ('Matrices', 'Determinants'),
                 ('AOD', 'Area Under Curves'), ('EMI', 'Electromagnetic Waves'), ('Complex Numbers', 'Coordination Complexes'), ('p Block', 's Block'),
                 ('Vectors', 'Vertex'), ('Index', 'Indefinite Integration'), ('Definite Integration', 'Indefinite Integration'),
                 ('Organic Chemistry', 'Inorganic Chemistry'), ('Alkyl Halides', 'Aryl Halides'), ('Elastic Collisions', 'Inelastic Collisions'),
                 ('Reversible Processes', 'Irreversible Processes'), ('Electromagnetic Waves', 'Electromagnetic Induction')]


def run():
    near = lambda a, b: C.near(C.key_of(a), C.key_of(b))  # noqa: E731
    miss = [f'{a} / {b}' for a, b in WARN if not near(a, b)]
    check('short forms and -ices plurals are warned (both ways)', not miss and all(near(b, a) for a, b in WARN), miss)
    loud = [f'{a} / {b}' for a, b in QUIET if near(a, b)]
    check('different chapters stay quiet: the old list (p/s block, 1D/2D, I/II, Wave/Ray Optics ...) and new look-alikes', not loud, loud)
    fn = [f'{a} / {b}' for a, b in SAME if not near(a, b)]
    check('the T1 list of same chapters is now warned in full (Matrices / Matrix and SHM were its known misses)', not fn, fn)
    check('similar(): a short form pairs with its full name by shown names',
          C.similar({C.key_of('SHM'): 'SHM', C.key_of('Simple Harmonic Motion'): 'Simple Harmonic Motion', C.key_of('Optics'): 'Optics'})
          == [['SHM', 'Simple Harmonic Motion']])
    check('the chapter key itself is unchanged (warning only): "Matrices" and "Matrix" stay two keys', C.key_of('Matrices') != C.key_of('Matrix'))
    f = [n for n, ok, _ in RESULTS if not ok]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    run()
