"""TEST-ONLY helpers for institute_p8b_iso.py: small typed PDFs built in memory (never real customer files)."""
import fitz

QS = [(1, 'A ball falls 20 m. Find time.', ['1 s', '2 s', '3 s', '4 s']), (2, 'Unit of force is', ['joule', 'newton', 'watt', 'pascal']),
      (3, 'Speed of light order', ['1e3', '1e5', '1e8', '1e10']), (4, 'How many seconds in a minute?', None)]
KEY = ((1, 'B'), (2, 'B'), (3, 'C'), (4, '60'))


def _key_page(doc, pairs):
    p = doc.new_page(); p.insert_text((40, 60), 'Answer Key', fontsize=13); y = 100
    for num, ans in pairs:
        p.insert_text((40, y), f'Q{num}. ({ans})', fontsize=11); y += 20


def paper(key=KEY, subject='Physics'):
    """Questions on page 1; the answer key on page 2 when key is given."""
    doc = fitz.open()
    p = doc.new_page(); p.insert_text((40, 60), subject, fontsize=13); y = 100
    for num, text, opts in QS:
        p.insert_text((40, y), f'Q{num}. {text}', fontsize=11); y += 20
        for lab, o in zip('ABCD', opts or []):
            p.insert_text((60, y), f'({lab}) {o}', fontsize=11); y += 18
        y += 22
    if key:
        _key_page(doc, key)
    raw = doc.tobytes(); doc.close(); return raw


def key_only(pairs=KEY):
    doc = fitz.open(); _key_page(doc, pairs)
    raw = doc.tobytes(); doc.close(); return raw


def scanned():
    doc = fitz.open()
    for _ in range(2):
        pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 300, 400), 0); pix.clear_with(235)
        doc.new_page().insert_image(fitz.Rect(40, 40, 540, 700), pixmap=pix)
    raw = doc.tobytes(); doc.close(); return raw


def png():
    pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 20, 20), 0); pix.clear_with(200)
    return pix.tobytes('png')
