"""Builds the sample DPP that Run Your Institute's "From a PDF" guide offers teachers (a PDF laid out the way JeeLive's free PDF
machine reads best) and pictures of its two pages for the guide. Run: cd /app/backend && python tools/make_institute_sample.py"""
from pathlib import Path

import fitz

OUT = Path('/app/frontend/public/downloads')
QUESTIONS = {
    'Physics': [(1, 'A ball is dropped from a height of 20 m. Taking g = 10 m/s², the time it takes to reach the ground is',
                 ['1 s', '2 s', '3 s', '4 s']),
                (2, 'The SI unit of force is', ['joule', 'newton', 'watt', 'pascal']),
                (3, 'A car moves at 36 km/h. Its speed in m/s is', None)],
    'Chemistry': [(4, 'The number of moles in 22 g of CO2 is', ['0.25', '0.5', '1', '2']),
                  (5, 'The atomic number of carbon is', None)],
}
KEY = [(1, 'B'), (2, 'B'), (3, '10'), (4, 'B'), (5, '6')]


def build():
    doc = fitz.open()
    p = doc.new_page(width=595, height=842)
    p.insert_text((40, 50), 'Kinematics and Mole Concept - DPP 1', fontsize=15)
    p.insert_text((40, 72), 'Single correct: one option is right. Numerical: write a whole number.', fontsize=10)
    y = 110
    for subject, qs in QUESTIONS.items():
        p.insert_text((40, y), subject, fontsize=13); y += 30
        for num, text, opts in qs:
            p.insert_text((40, y), f'{num}. {text}', fontsize=11); y += 20
            for lab, o in zip('ABCD', opts or []):
                p.insert_text((60, y), f'({lab}) {o}', fontsize=11); y += 18
            y += 20
        y += 10
    k = doc.new_page(width=595, height=842)
    k.insert_text((40, 60), 'Answer Key', fontsize=13); y = 100
    for num, ans in KEY:
        k.insert_text((40, y), f'{num}. {ans}', fontsize=11); y += 20
    raw = doc.tobytes()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'institute-sample-dpp.pdf').write_bytes(raw)
    for i, page in enumerate(doc, 1):
        clip = fitz.Rect(0, 0, 595, 650 if i == 1 else 230)
        page.get_pixmap(matrix=fitz.Matrix(1.4, 1.4), clip=clip).save(str(OUT / f'institute-sample-dpp-page{i}.png'))
    doc.close()
    return raw


if __name__ == '__main__':
    build()
    print('written', sorted(x.name for x in OUT.iterdir() if x.name.startswith('institute-sample')))
