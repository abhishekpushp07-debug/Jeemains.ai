"""TEST-ONLY Phase 36 (REQ-317): synthetic chapter-wise TEST NEET books, one a subject. Never real content; every page says TEST.
make(subject) -> (pdf bytes, truth). Each chapter: a 'Chapter n: Name' heading, 10 questions (A)–(D), then its own answer key page.
- Botany: 'The Living World'; 'Animal Kingdom' printed by mistake for Plant Kingdom (the wrong chapter, fixed by the owner);
  'TEST Imaginary Chapter' (not one of the 82 names: held).
- Zoology: 'Animal Kingdom', 'Structural Organisation in Animals', 'Biomolecules' (also a Chemistry name: the owner picks the subject).
- Physics: no headings at all (the owner marks the starts and names the chapters).
- Chemistry: 'Some Basic Concepts of Chemistry', 'Atomic Structure' (not the syllabus wording: renamed to 'Structure of Atom'),
  'Chemical Bonding and Molecular Structure'.
"""
import fitz

SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
W, H = 595, 842
PER = 10
BOOKS = {
    'Botany': ['The Living World', 'Animal Kingdom', 'TEST Imaginary Chapter'],
    'Zoology': ['Animal Kingdom', 'Structural Organisation in Animals', 'Biomolecules'],
    'Physics': ['Units and Measurements', 'Motion in a Straight Line', 'Motion in a Plane'],
    'Chemistry': ['Some Basic Concepts of Chemistry', 'Atomic Structure', 'Chemical Bonding and Molecular Structure'],
}
FINAL = {   # what each chapter is once the owner has finished in ChapterSplit
    'Botany': ['The Living World', 'Plant Kingdom', None],
    'Zoology': ['Animal Kingdom', 'Structural Organisation in Animals', 'Biomolecules'],
    'Physics': ['Units and Measurements', 'Motion in a Straight Line', 'Motion in a Plane'],
    'Chemistry': ['Some Basic Concepts of Chemistry', 'Structure of Atom', 'Chemical Bonding and Molecular Structure'],
}


def key(subject, chapter, n):
    return 'ABCD'[(n + chapter + len(subject)) % 4]


def page(doc):
    p = doc.new_page(width=W, height=H)
    p.insert_font(fontname='dj', fontfile=SANS)
    p.insert_text((40, 30), 'TEST synthetic NEET chapter-wise book · not real content', fontsize=7, fontname='dj')
    return p


def make(subject):
    doc, truth = fitz.open(), {'subject': subject, 'chapters': [], 'keys': {}}
    headless = subject == 'Physics'
    p = page(doc); p.insert_text((40, 70), f'TEST NEET {subject} Chapter-wise Practice', fontsize=15, fontname='dj')
    p.insert_text((40, 100), 'TEST synthetic book: chapter tests with answer keys.', fontsize=10.5, fontname='dj')
    for c, name in enumerate(BOOKS[subject], 1):
        p = page(doc); start = len(doc); y = 70
        if not headless:
            p.insert_text((40, y), f'Chapter {c}: {name}', fontsize=15, fontname='dj')
        y += 36
        for n in range(1, PER + 1):
            if y > H - 120:
                p = page(doc); y = 70
            p.insert_text((40, y), f'{n}. TEST {subject} chapter {c} question {n}: choose the keyed option.', fontsize=10.5, fontname='dj'); y += 18
            for lab in 'ABCD':
                p.insert_text((58, y), f'({lab}) option {lab} for chapter {c} question {n}', fontsize=10.5, fontname='dj'); y += 16
            y += 14
        p = page(doc); kp = len(doc)
        p.insert_text((40, 70), 'Answer Key' if headless else f'Answer Key – Chapter {c}', fontsize=13, fontname='dj'); y = 106
        for n in range(1, PER + 1):
            k = key(subject, c, n); truth['keys'][(c, n)] = k
            p.insert_text((40, y), f'Q{n}. ({k})', fontsize=10.5, fontname='dj'); y += 20
        truth['chapters'].append({'printed': name, 'final': FINAL[subject][c - 1], 'question_page': start, 'key_page': kp})
    raw = doc.tobytes(deflate=True); truth['pages'] = len(doc); doc.close()
    return raw, truth


if __name__ == '__main__':
    for s in BOOKS:
        raw, t = make(s)
        print(s, len(raw), 'bytes', t['pages'], 'pages', [(c['printed'], c['question_page'], c['key_page']) for c in t['chapters']])
