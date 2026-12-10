"""High Chance 900, Chapter gaps (owner only, reads only): which chapters and which official JEE Main syllabus units have too few
questions, so the owner knows which PDFs to upload next. "Too few" is a number the owner sets (10 at the start). A chapter with MCQs
but no numerical is flagged apart. A unit's count is the sum of the owner's chapters that belong to it (same name, a usual book name,
or a near spelling); a chapter that matches no unit is listed apart, never counted as a gap. Counts are the chapters card's (Phase 2)."""
from fastapi import APIRouter, Depends, Query
from pydantic import Field

from . import high_chance as HC
from .auth import owner
from .db import audit
from .hc_chapters import key_of, loose, near, table
from .hc_syllabus import SOURCE, UNITS, VERSION
from . import syllabus as SY
from .request_contracts import Payload

router = APIRouter(prefix='/api/admin/high-chance', tags=['High chance gaps'])
FEW = 10
_OWN = 'owner_only_high_chance_list_and_settings'
CONTRACTS = {'hc_gaps.owner_gaps': (_OWN, 'normal', 'read'), 'hc_gaps.save_few': (_OWN, 'control', 'revision_checked_update_audited')}
_units = {s: [(n, name, [key_of(a) for a in (name, *also)]) for n, name, also in rows] for s, rows in UNITS.items()}
_matches = {}


class GapFew(Payload):
    few: int = Field(ge=1, le=300)
    expected_revision: int = Field(ge=0, le=10**9)


MODELS = {'hc_gaps.save_few': GapFew}


def few_of(cfg):
    v = (cfg or {}).get('gap_few')
    return v if isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 300 else FEW


def unit_of(subject, key):
    """The syllabus unit number a chapter belongs to: the same name or a usual book name first, then a near spelling; else None."""
    hit = _matches.get((subject, key))
    if hit is not None or (subject, key) in _matches:
        return hit
    lk = loose(key)
    found = next((n for n, _, keys in _units.get(subject, ()) if any(loose(k) == lk for k in keys)), None)
    if found is None:
        found = next((n for n, _, keys in _units.get(subject, ()) if any(near(k, key) for k in keys)), None)
    if len(_matches) > 5000:
        _matches.clear()
    _matches[(subject, key)] = found
    return found


def view(subject, t, few):
    units = {n: {'number': n, 'name': name, 'mcq': 0, 'numerical': 0, 'total': 0, 'chapters': []} for n, name, _ in _units.get(subject, ())}
    unmatched = []
    for c in t['chapters']:
        n = unit_of(subject, c['key'])
        if n is None:
            unmatched.append(c['name'])
            continue
        u = units[n]
        u['mcq'] += c['mcq']
        u['numerical'] += c['numerical']
        u['total'] += c['total']
        u['chapters'].append(c['name'])
    for u in units.values():
        u['state'] = 'none' if not u['total'] else 'few' if u['total'] < few else 'ok'
        u['no_numerical'] = bool(u['total']) and not u['numerical']
    rows = list(units.values())
    below = sorted(({k: c[k] for k in ('name', 'mcq', 'numerical', 'total')} for c in t['chapters'] if c['total'] < few), key=lambda c: (c['total'], c['name']))
    return {'subject': subject, 'few': few, 'source': SOURCE if subject in UNITS else '', 'units': rows, 'missing': sum(u['state'] == 'none' for u in rows),
            'few_units': sum(u['state'] == 'few' for u in rows), 'below': below,
            'no_numerical': [c['name'] for c in t['chapters'] if c['mcq'] and not c['numerical']],
            'unmatched': unmatched, 'held': [{'name': x, 'reason': SY.held_reason(x, subject)} for x in unmatched] if SY.chapters() else [],
            'version': VERSION, 'without_chapter': t['none']['total'], 'chapters': len(t['chapters']), 'revision': t['revision']}


@router.get('/{exam}/gaps')
async def owner_gaps(exam: str, subject: str = Query(..., max_length=40), u=Depends(owner)):
    HC._exam(exam)
    HC._subject(subject)
    cfg = await HC.settings.find_one({'_id': HC.EXAM}, {'gap_few': 1})
    return view(subject, await table(subject), few_of(cfg))


@router.put('/{exam}/gaps')
async def save_few(exam: str, body: GapFew, u=Depends(owner)):
    """The number under which a chapter or a unit counts as having too few questions (all three subjects)."""
    HC._exam(exam)
    await HC.claim(body.expected_revision, u, {'gap_few': body.few})
    await audit(u['id'], 'High chance gaps: too few', 'high-chance:' + HC.EXAM, str(body.few))
    return {'message': f'Ab {body.few} se kam sawaal wale chapters "kam" dikhenge.', **(await HC.page())}
