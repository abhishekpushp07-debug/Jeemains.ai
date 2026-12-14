"""Matched: the owner's Engine Pack (.zip of CSV files from the Build Book) read into reference tables: chapter families and the names
that map to them, Source A's topic lists, each AITS question's resolved family, the anchor cards, the owner-check list and the near-copy
pairs. Pure; a file the pack does not carry is reported, never invented."""
import csv
import io
import posixpath
import zipfile

from .exam_profile import nl   # noqa: E402  Matched owner words on NeetLive
from . import matched_rubric as R
from .matched_grade import norm

MAX_ZIP, MAX_UNZIPPED = 20 * 2**20, 80 * 2**20
FILES = {
    'chapter_families.csv': ('subject', 'chapter_family', 'other_names_that_map_here'),
    'topic_lists_source_A.csv': ('subject', 'chapter_family', 'source_A_chapter', 'topic', 'subtopic_family'),
    'aits_identity_resolved.csv': ('aits_id', 'subject', 'resolved_family', 'rule', 'other_families_for_search', 'structure', 'ask_type_by_rule'),
    'anchor_cards.csv': ('aits_id', 'subject'),
    'owner_check_list.csv': ('aits_id',),
    'test_twin_pairs.csv': ('aits_id_1', 'aits_id_2', 'strength'),
    'rehearsal_21jan2026_shift1_reference.csv': ('real_q', 'subject', 'hand_grade', 'matched_aits_id'),
}
REQUIRED = ('chapter_families.csv', 'topic_lists_source_A.csv', 'aits_identity_resolved.csv')


class PackError(ValueError):
    def __init__(self, code, say):
        super().__init__(say)
        self.code, self.say = code, say


def _tables(raw):
    if len(raw) > MAX_ZIP:
        raise PackError('too_big', 'Pack 20 MB se bada hai.')
    try:
        z = zipfile.ZipFile(io.BytesIO(raw))
        infos = z.infolist()
    except zipfile.BadZipFile:
        raise PackError('not_zip', 'Yeh .zip file nahi hai.') from None
    if sum(i.file_size for i in infos) > MAX_UNZIPPED:
        raise PackError('too_big', 'Pack khulne par bahut bada ho jaata hai.')
    by = {}
    for i in infos:
        name = posixpath.basename(i.filename)
        if name in FILES and not i.is_dir():
            if name in by:
                raise PackError('twice', f'{name} pack mein do baar hai.')
            by[name] = i
    lost = [n for n in REQUIRED if n not in by]
    if lost:
        raise PackError('missing', 'Pack mein yeh file nahi: ' + ', '.join(lost))
    out = {}
    for name, info in by.items():
        text = z.read(info).decode('utf-8-sig', errors='replace')
        rows = list(csv.DictReader(io.StringIO(text)))
        head = set(rows[0]) if rows else set()
        need = [c for c in FILES[name] if c not in head]
        if need:
            raise PackError('columns', f'{name} mein column nahi: ' + ', '.join(need))
        out[name] = [{k: (v or '').strip() for k, v in r.items() if k} for r in rows]
    return out


def _split(text):
    return [x.strip() for x in str(text or '').split('|') if x.strip()]


def read(raw):
    """{families, aliases, topics, identity {card key: …}, anchors, owner_check, twins, counts, problems}."""
    t = _tables(raw)
    families, aliases, problems = [], {}, []
    for r in t['chapter_families.csv']:
        if r['subject'] not in R.SUBJECTS or not r['chapter_family']:
            problems.append({'file': 'chapter_families.csv', 'say': f"Line chhodi: {r['subject']} / {r['chapter_family']}"})
            continue
        families.append({'subject': r['subject'], 'family': r['chapter_family'], 'other_names': _split(r['other_names_that_map_here']),
                         'per_shift': r.get('jee_q_per_shift') or ''})
        for name in [r['chapter_family'], *_split(r['other_names_that_map_here'])]:
            aliases.setdefault(r['subject'] + '|' + norm(name), r['chapter_family'])
    known = {(f['subject'], f['family']) for f in families}
    topics = [{'subject': r['subject'], 'family': r['chapter_family'], 'chapter_a': r['source_A_chapter'], 'topic': r['topic'], 'subtopic': r['subtopic_family']}
              for r in t['topic_lists_source_A.csv'] if r['subject'] in R.SUBJECTS and r['chapter_family']]
    for x in topics:
        if x['chapter_a']:
            aliases.setdefault(x['subject'] + '|' + norm(x['chapter_a']), x['family'])
    identity = {}
    for r in t['aits_identity_resolved.csv']:
        at = R.parse_id(r['aits_id'])
        if not at or not R.in_scope(*at):
            problems.append({'file': 'aits_identity_resolved.csv', 'say': nl(f"AITS ID samajh nahi aaya: {r['aits_id'][:40]}")})
            continue
        if (r['subject'], r['resolved_family']) not in known:
            problems.append({'file': 'aits_identity_resolved.csv', 'say': f"{r['aits_id']}: family '{r['resolved_family'][:60]}' list mein nahi."})
        identity[R.card_key(*at)] = {'subject': r['subject'], 'family': r['resolved_family'], 'rule': r['rule'],
                                     'others': _split(r['other_families_for_search']), 'structure': r['structure'], 'ask_type': r['ask_type_by_rule'],
                                     'topic_a': r.get('topic_A', ''), 'subtopic_a': r.get('subtopic_family_A', ''), 'family_a': r.get('family_source_A', '')}
    def keys(rows, col):
        return [R.card_key(*p) for p in (R.parse_id(r[col]) for r in rows) if p and R.in_scope(*p)]
    anchors = keys(t.get('anchor_cards.csv', []), 'aits_id')
    owner_check = keys(t.get('owner_check_list.csv', []), 'aits_id')
    twins = []
    for r in t.get('test_twin_pairs.csv', []):
        a, b = R.parse_id(r['aits_id_1']), R.parse_id(r['aits_id_2'])
        if a and b and R.in_scope(*a) and R.in_scope(*b):
            twins.append((R.card_key(*a), R.card_key(*b), r['strength']))
    rehearsal = []
    for r in t.get('rehearsal_21jan2026_shift1_reference.csv', []):
        at = R.parse_id(r['matched_aits_id'])
        if r['real_q'].isdigit():
            rehearsal.append({'n': int(r['real_q']), 'subject': r['subject'], 'family': r.get('chapter_family_by_claude', ''), 'summary': r.get('one_line_summary', '')[:300],
                              'grade': (r['hand_grade'].split() or [''])[0].upper()[:2], 'card': R.card_key(*at) if at and R.in_scope(*at) else ''})
    counts = {'families': len(families), 'topics': len(topics), 'identity': len(identity), 'anchors': len(anchors),
              'owner_check': len(owner_check), 'twins': len(twins), 'rehearsal': len(rehearsal), 'problems': len(problems), 'files': sorted(t)}
    return {'families': families, 'aliases': aliases, 'topics': topics, 'identity': identity, 'anchors': anchors,
            'owner_check': owner_check, 'twins': twins, 'rehearsal': rehearsal, 'counts': counts, 'problems': problems[:200]}
