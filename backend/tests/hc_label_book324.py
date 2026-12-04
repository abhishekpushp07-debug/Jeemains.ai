"""TEST-ONLY iteration 324 fixture: a small label-style High Chance book (PHY-001 ... with a UNIT heading, a key table, worked solution
pages and an index), built with PyMuPDF. PHY-004's key (D) and its printed solution answer (A) disagree on purpose."""
import uuid

import fitz

HEAD, FOOT = 25, 830
TAG = uuid.uuid4().hex[:6]


def mcq(y, label, text, opts):
    return [(60, y, label), (200, y, 'Single-correct MCQ'), (60, y + 20, text),
            (60, y + 45, 'A'), (80, y + 45, opts[0]), (300, y + 45, 'B'), (320, y + 45, opts[1]),
            (60, y + 65, 'C'), (80, y + 65, opts[2]), (300, y + 65, 'D'), (320, y + 65, opts[3])]


def solution(label, text, answer):
    return [(60, HEAD, 'Worked solution'), (60, 80, label), (60, 100, text), (60, 130, 'Answer'), (60, 145, answer)]


BOOK = [
    [(60, HEAD, 'TEST 324 High Chance Physics')] + mcq(80, 'PHY-001', f'TEST 324 {TAG} A ball is thrown up. Find its height.', ['2 m', '3 m', '4 m', '5 m'])
    + [(60, 200, 'PHY-002'), (200, 200, 'Numerical answer'), (60, 220, 'TEST 324 Find the speed in m/s.')],
    [(60, HEAD, 'TEST 324 High Chance Physics'), (60, 80, 'UNIT 3'), (60, 95, 'Laws of Motion')]
    + mcq(130, 'PHY-003', 'TEST 324 A block on a smooth plane. Find the force.', ['1 N', '2 N', '4 N', '8 N'])
    + mcq(260, 'PHY-004', 'TEST 324 Two blocks are tied. Find the tension.', ['3 N', '5 N', '6 N', '9 N']),
    [(60, HEAD, 'TEST 324 Answer key'), (60, 80, 'QUESTION'), (200, 80, 'KEY'), (300, 80, 'RESULT'), (450, 80, 'PAGE'),
     (60, 100, 'PHY-001'), (200, 100, 'B'), (300, 100, '3 m'), (450, 100, '4'),
     (60, 120, 'PHY-002'), (200, 120, '12'), (300, 120, '12 m/s'), (450, 120, '5'),
     (60, 140, 'PHY-003'), (200, 140, 'C'), (300, 140, '4 N'), (450, 140, '6'),
     (60, 160, 'PHY-004'), (200, 160, 'D'), (300, 160, '9 N'), (450, 160, '7')],
    solution('PHY-001', 'TEST 324 Using v^2 = u^2 - 2gh the height is 3 m.', '(B) 3 m'),
    solution('PHY-002', 'TEST 324 Using v = u + at.', 'v=12 m/s'),
    solution('PHY-003', 'TEST 324 F = ma gives 4 N.', '(C) 4 N'),
    solution('PHY-004', 'TEST 324 T = 3 N on the lighter block.', '(A) 3 N'),
    [(60, HEAD, 'Question index'), (60, 80, 'UNIT 2 · Kinematics'), (60, 100, '001'), (100, 100, '002'),
     (60, 140, 'UNIT 3 · Laws of Motion'), (60, 160, '003'), (100, 160, '004')],
]


def book_pdf(pages=BOOK):
    doc = fitz.open()
    for i, lines in enumerate(pages, 1):
        p = doc.new_page()
        for x, y, t in lines:
            p.insert_text((x, y), t, fontsize=10)
        p.insert_text((60, FOOT), f'TEST 324 page {i}', fontsize=8)
    raw = doc.tobytes()
    doc.close()
    return raw


def plain_pdf(pages):
    return book_pdf([[(60, 80, f'TEST 324 plain {uuid.uuid4().hex} page {i}')] for i in range(pages)])



def tag_bank_xlsx():
    import io
    import openpyxl
    wb = openpyxl.Workbook()
    wb.active.title = 'Overview'
    ws = wb.create_sheet('Question Tags')
    ws.append(['AITS ID', 'Subject', 'Primary chapter', 'Primary topic', 'Secondary chapter', 'Difficulty /100', 'Answer format'])
    for r in (['PHY-001', 'Physics', 'Kinematics', 'Projectile height', None, 24, 'Single-correct MCQ'],
              ['PHY-002', 'Physics', 'Kinematics', 'Speed from impulse', None, 55, 'Numerical answer'],
              ['PHY-003', 'Physics', 'Laws of Motion', 'Smooth plane force', None, 85, 'Single-correct MCQ']):
        ws.append(r)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
