"""Score 200: the structured DNA of a release. Wing Fire comes as Wing_Fire_Source_Text.txt (one JSON record a line: a manifest,
table_row records, question records); Bloodline as Bloodline_Final_DNA.xlsx (published tabs). Both are read into one shape:
{'kind', 'items': {id: {'tags': {column: value}, 'evidence': {...}, 'factors': {...}, 'credited': bool | None}}, 'tables': {name: [rows]}}."""
import io
import json
import re

from .t200_read import POS as _POS
ID = re.compile(r'^(BL|WF)-\d{2}-\d{%d}$' % _POS)   # JeeLive BL-01-07; NEET UG BL-01-007 (Phase 66)
TABS = {'tags': 'Question Tags', 'evidence': 'Search Evidence', 'factors': 'Factor Profiles'}
TABLES = ('Overview', 'Mock Plan', 'Chapter Weightage', 'Mock Weightage', 'Score Guide')


class MetaError(ValueError):
    pass


def _none(v):
    return None if v in (None, '', 'None') else v


def read_text(raw):
    """Wing Fire text companion: every ordered value list matched to its manifest headers."""
    try:
        lines = raw.decode('utf-8').splitlines()
        manifest = json.loads(lines[0])
    except (UnicodeDecodeError, ValueError, IndexError):
        raise MetaError('Text file JSON lines jaisi nahi hai (pehli line manifest honi chahiye).') from None
    if manifest.get('record_type') != 'manifest':
        raise MetaError('Text file ki pehli line manifest nahi hai.')
    qcols, tcols = manifest.get('question_columns') or {}, manifest.get('table_columns') or {}
    items, tables, bad = {}, {t: [] for t in TABLES}, 0
    for n, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except ValueError:
            bad += 1
            continue
        if r.get('record_type') == 'table_row':
            name, cells = r.get('table'), r.get('cells') or []
            cols = tcols.get(name)
            tables.setdefault(name, []).append(dict(zip(cols, cells)) if cols and len(cols) == len(cells) else {'cells': cells})
        elif r.get('record_type') == 'question':
            qid = str(r.get('question_id') or '')
            rec = {'credited': r.get('credited_figure')}
            for part in ('tags', 'search_evidence', 'factor_profile'):
                cols, vals = qcols.get(part) or [], r.get(part) or []
                if len(cols) != len(vals):
                    bad += 1
                rec[{'search_evidence': 'evidence', 'factor_profile': 'factors'}.get(part, part)] = dict(zip(cols, vals))
            items[qid] = rec
    return {'kind': 'text', 'manifest': {k: v for k, v in manifest.items() if k not in ('question_columns', 'table_columns')},
            'items': items, 'tables': tables, 'bad_lines': bad}


def _sheet_rows(ws):
    rows = [[c for c in row] for row in ws.iter_rows(values_only=True)]
    return [r for r in rows if any(v not in (None, '') for v in r)]


def read_xlsx(raw):
    """Bloodline workbook: the item tabs joined by Question ID (kept as text), the named tables as row dicts."""
    from openpyxl import load_workbook
    try:
        wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    except Exception:  # noqa: BLE001  a damaged workbook is the owner's to replace
        raise MetaError('Excel khul nahi saka. Sahi .xlsx bhejiye.') from None
    names = {n.strip().lower(): n for n in wb.sheetnames}
    items, tables = {}, {t: [] for t in TABLES}
    for part, tab in TABS.items():
        ws = wb[names[tab.lower()]] if tab.lower() in names else None
        if ws is None:
            continue
        rows = _sheet_rows(ws)
        head = next((i for i, r in enumerate(rows) if 'Question ID' in [str(v).strip() if v is not None else '' for v in r]), None)
        if head is None:
            continue
        cols = [str(v).strip() if v is not None else '' for v in rows[head]]
        for r in rows[head + 1:]:
            row = dict(zip(cols, r))
            qid = str(row.get('Question ID') or '').strip()
            if ID.match(qid):
                items.setdefault(qid, {'credited': None})[part] = row
    if 'question tags' not in names or not items:
        raise MetaError('Excel mein "Question Tags" tab (Question ID ke saath) nahi mila.')
    for t in TABLES:
        ws = wb[names[t.lower()]] if t.lower() in names else None
        if ws is None:
            continue
        rows = _sheet_rows(ws)
        if t == 'Overview':
            tables[t] = [{'cells': list(r)} for r in rows]
            continue
        key = 'Factor' if t == 'Score Guide' else 'Mock' if t in ('Mock Plan', 'Mock Weightage') else 'Chapter scope'
        head = next((i for i, r in enumerate(rows) if key in [str(v).strip() if v is not None else '' for v in r]), None)
        if head is None:
            continue
        cols = [str(v).strip() if v is not None else '' for v in rows[head]]
        tables[t] = [dict(zip(cols, r)) for r in rows[head + 1:]]
    for rec in items.values():
        flag = (rec.get('tags') or {}).get('Credited figure')
        rec['credited'] = None if flag is None else str(flag).strip().lower() in ('true', 'yes', '1', 'y')
    return {'kind': 'xlsx', 'manifest': {}, 'items': items, 'tables': tables, 'bad_lines': 0}


def read_meta(raw, filename=''):
    if raw[:2] == b'PK' or filename.lower().endswith('.xlsx'):
        return read_xlsx(raw)
    return read_text(raw)


def tag(rec, column):
    return _none((rec.get('tags') or {}).get(column))


def evidence(rec, column):
    return _none((rec.get('evidence') or {}).get(column))
