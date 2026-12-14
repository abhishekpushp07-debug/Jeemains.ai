"""Matched: one card per AITS question, resolved from its sources. Per field the owner's edit wins, then Source A (ChatGPT workbook), then
Source B (Claude workbook); B's own scores stay B's (shown beside, never used in place of A). Difficulty is always worked out here from
the six resolved inputs. Pure; no database."""
from . import matched_rubric as R

PATHS = tuple(f'path{i}_{p}' for i in (1, 2, 3) for p in ('chapter', 'topic', 'subtopic'))
SHARED = ('subject', 'format', 'printed_answer') + PATHS          # both workbooks say these: owner > A > B
A_ONLY = R.RATINGS[1:] + ('expected_seconds', 'style', 'visual_type', 'asked_target', 'givens', 'decisive_concept', 'solution_route',
                          'decisive_insight', 'decisive_step', 'worked_steps', 'traps', 'shortcut', 'stem', 'option_a', 'option_b', 'option_c',
                          'option_d', 'solution_text', 'visual_review', 'graph_representation', 'source_volume', 'question_page', 'key_page',
                          'solution_page', 'atlas_page', 'nearest_aits_id', 'internal_repeat_category')
B_KEEP = ('b_level', 'b_band', 'concept_gist', 'class_level', 'b_style', 'b_skill', 'b_book', 'b_theoretical_numerical', 'b_graph_involved',
          'b_concept_complexity', 'b_time_demand', 'b_shortcut_available', 'b_chapter_significance', 'b_pyq_repetition', 'b_judge_estimate',
          'b_match_potential_2027', 'b_calculation_load', 'b_trap_risk', 'b_ncert_alignment', 'b_multi_concept', 'b_formula_memory',
          'b_figure_dependence', 'b_same_topic_count', 'b_same_chapter_count', 'question_page', 'solution_page')
# What the owner may edit here. The printed key, subject and MCQ/numerical are the paper's: a key changes only through Fix.
TEXT_LIMIT = {**{f: 300 for f in PATHS}, **{f: 8000 for f in A_ONLY if f not in R.RATINGS and f not in (
    'expected_seconds', 'source_volume', 'question_page', 'key_page', 'solution_page', 'atlas_page', 'nearest_aits_id')}}
EDITABLE = set(PATHS) | set(R.RATINGS[1:]) | set(TEXT_LIMIT) | {'expected_seconds'}
CLEAR = ('unknown', 'not_applicable')


def check_edit(field, value):
    """The typed value of an owner's edit, or ValueError with the owner's words."""
    if field not in EDITABLE:
        raise ValueError('Yeh field yahan nahi badalta. Printed answer sirf Fix se badalta hai.')
    if field in R.RATINGS:
        v = R.score(value)
        if v is None:
            raise ValueError('Score 0 se 100 tak ka poora number hona chahiye.')
        return v
    if field == 'expected_seconds':
        if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 3600:
            raise ValueError('Seconds 0 se 3600 tak ka poora number.')
        return value
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Khaali nahi chhod sakte. Khaali karna ho to "Pata nahi" ya "Lagu nahi" chuniye.')
    if len(value) > TEXT_LIMIT[field]:
        raise ValueError(f'Zyada se zyada {TEXT_LIMIT[field]} akshar.')
    return value.strip()


def _owner(over, f):
    o = (over or {}).get(f)
    if not o:
        return None
    return (o.get('value') if o.get('state') == 'set' else None, 'owner', o.get('state'))


def resolve(a, b, over):
    """(fields {field: value}, provenance {field: 'owner'|'A'|'B'|None, 'owner:unknown'…}, difficulty {…}, flags [..]) for one card."""
    a, b = a or {}, b or {}
    fields, where = {}, {}
    for f in SHARED + A_ONLY:
        own = _owner(over, f)
        if own:
            fields[f], where[f] = own[0], 'owner' if own[2] == 'set' else 'owner:' + own[2]
        elif a.get(f) is not None:
            fields[f], where[f] = a[f], 'A'
        elif f in SHARED and b.get(f) is not None:
            fields[f], where[f] = b[f], 'B'
        else:
            fields[f], where[f] = None, None
    level, top, missing = R.difficulty(fields)
    # The level is always worked out from a score: the owner's and Source A's six inputs first; only where they give none, Source B's own score.
    # band_a / band_b: the band each workbook wrote ("Excel mein likha"), kept as written and never read for the level.
    score = level if level is not None else R.score(b.get('b_level'))
    diff = {'value': level, 'band': R.band(score), 'level': R.level(score), 'level_from': None if score is None else 'B' if level is None else 'A',
            'numerator': top, 'pending': missing, 'rubric': R.RUBRIC, 'levels': R.LEVELS_RULE,
            'imported_a': a.get('a_level'), 'imported_b': b.get('b_level'), 'band_a': a.get('a_band'), 'band_b': b.get('b_band'),
            'level_a': R.level(a.get('a_level')), 'level_b': R.level(b.get('b_level')), 'gap': R.level_gap(level, b.get('b_level'))}
    flags = []
    if a and b:
        for f in ('subject', 'format', 'printed_answer'):
            if a.get(f) is not None and b.get(f) is not None and a[f] != b[f]:
                flags.append('ab_' + f)
        if diff['gap'] is not None and diff['gap'] >= 2:   # A's score and B's score, both read by the same four levels
            flags.append('ab_level_gap')
        if (a.get('path1_chapter') or '').casefold() != (b.get('path1_chapter') or '').casefold():
            flags.append('ab_chapter_label')
    if missing:
        flags.append('difficulty_pending')
    return fields, where, diff, flags


def brief(fields, diff):
    """The small part of a card the lists and the grid read."""
    return {**{f: fields.get(f) for f in ('subject', 'format', 'printed_answer', 'path1_chapter', 'path1_topic', 'path1_subtopic')},
            'difficulty': diff['value'], 'band': diff['band'], 'level': diff['level']}
