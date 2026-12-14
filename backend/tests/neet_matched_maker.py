"""TEST-ONLY (NeetLive Phase 75a): a synthetic NEET UG Matched fixture in the owner's three file shapes, so matched_iso246's flow runs on
NeetLive without the owner's real files (/root/matched is JeeLive's and absent here). Everything is made from the code's own column lists
(matched_sources) and the home pack's chapters (exam_packs/neet-ug.json); every word is TEST. Pure: no database, no AI.
make() -> {'A': bytes, 'B': bytes, 'pack': bytes, 'counts': {...}}. Needs the NEET site (TEJAS_SUITE_SITE=neet) before tejas is imported."""
import csv
import io
import zipfile

from openpyxl import Workbook

from tejas import exam_pack as EP
from tejas import matched_rubric as R
from tejas import matched_sources as MS

INPUTS = {'concept_depth': 42, 'reasoning_load': 40, 'execution_load': 58, 'recall_demand': 26, 'interpretation': 20, 'trap_risk': 38}   # Difficulty 41
PER = R.PER_MOCK // len(R.SUBJECTS)
TWO = 'BOOK_LABEL_B'   # matched_pairs.TWO: Source A and Source B name different chapters ("Do Excel, alag chapter")
SPLIT = {(1, 10), (1, 11), (2, 100)}


def subject(q):
    return R.SUBJECTS[(q - 1) // PER]


def family(q):
    fams = [f for f in EP.load(EP.home()).chapters['families'] if f['subject'] == subject(q)]
    f = fams[(q - 1) % PER % len(fams)]
    return f['family'], (f.get('topics') or ['TEST topic'])[0]


def key(m, q):
    return 'ABCD'[(m + q) % 4]


def _xlsx(sheets):
    wb = Workbook(write_only=True)
    for name, head, rows in sheets:
        ws = wb.create_sheet(name)
        ws.append(head)
        for r in rows:
            ws.append(r)
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def _a_row(m, q):
    fam, topic = family(q)
    v = {'aits_id': R.aits_id(m, q), 'mock': m, 'q': q, 'subject': subject(q), 'path1_chapter': fam, 'path1_topic': topic, 'path1_subtopic': f'TEST {topic} sub',
         'a_level': 41, 'a_band': 'Easy to medium', 'format': 'Single-correct MCQ', 'printed_answer': key(m, q), **INPUTS}
    return [v.get(f, 50 if kind == 'score' else None) for _, f, kind in MS.A_TAGS]


def _e_row(m, q):
    fam, _ = family(q)
    v = {'aits_id': R.aits_id(m, q), 'evidence_subject': subject(q), 'family': fam, 'stem': f'TEST NEET series M{m} Q{q}: which option fits {fam}?',
         'option_a': 'TEST a', 'option_b': 'TEST b', 'option_c': 'TEST c', 'option_d': 'TEST d', 'evidence_answer': key(m, q)}
    return [v.get(f) for _, f, _ in MS.A_EVIDENCE]


def _b_row(m, q):
    fam, topic = family(q)
    if (m, q) in SPLIT:
        fam = f'TEST other chapter {m}-{q}'
    v = {'mock': m, 'q': q, 'subject': subject(q), 'format': 'MCQ', 'path1_chapter': fam, 'path1_topic': topic, 'b_level': 41, 'printed_answer': key(m, q),
         'concept_gist': f'TEST gist M{m} Q{q}', 'class_level': '11'}
    return [v.get(f) for _, f, _ in MS.B_CARDS]


def _csv(head, rows):
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(head)
    w.writerows(rows)
    return out.getvalue().encode('utf-8')


def make():
    ids = [(m, q) for m in range(1, R.MOCKS + 1) for q in range(1, R.PER_MOCK + 1)]
    a = _xlsx([('Question Tags', [h for h, _, _ in MS.A_TAGS], (_a_row(m, q) for m, q in ids)),
               ('Search Evidence', [h for h, _, _ in MS.A_EVIDENCE], (_e_row(m, q) for m, q in ids))])
    b = _xlsx([('Cards', [h for h, _, _ in MS.B_CARDS], (_b_row(m, q) for m, q in ids))])
    fams = EP.load(EP.home()).chapters['families']
    topics = [(f['subject'], f['family'], f['family'], t, f'TEST {t} sub') for f in fams for t in (f.get('topics') or [])]
    owner_check = [R.aits_id(m, 7) for m in range(1, 16)]
    twins = [(R.aits_id(m, 1), R.aits_id(m + 1, 1), 'strong') for m in range(1, 11)]
    z = io.BytesIO()
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as w:
        w.writestr('chapter_families.csv', _csv(['subject', 'chapter_family', 'other_names_that_map_here'], [(f['subject'], f['family'], '') for f in fams]))
        w.writestr('topic_lists_source_A.csv', _csv(['subject', 'chapter_family', 'source_A_chapter', 'topic', 'subtopic_family'], topics))
        w.writestr('aits_identity_resolved.csv', _csv(['aits_id', 'subject', 'resolved_family', 'rule', 'other_families_for_search', 'structure', 'ask_type_by_rule'],
                                                      [(R.aits_id(m, q), subject(q), family(q)[0], TWO if (m, q) in SPLIT else 'TEST rule', '', 'single', 'value') for m, q in ids]))
        w.writestr('owner_check_list.csv', _csv(['aits_id'], [(x,) for x in owner_check]))
        w.writestr('test_twin_pairs.csv', _csv(['aits_id_1', 'aits_id_2', 'strength'], twins))
    return {'A': a, 'B': b, 'pack': z.getvalue(),
            'counts': {'split': len(SPLIT), 'cards': len(ids), 'families': len(fams), 'topics': len(topics), 'owner_check': len(owner_check), 'twins': len(twins)}}
