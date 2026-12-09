"""Run Your Institute, second stage pocket 4: printable papers (behind Super Admin's "Printable papers" switch).
Staff download a paper as an A4 PDF that reads well in black and white: the question paper (name and roll number lines, subject headings,
each question's picture exactly as students see it, or its typed words and options), the answer key, and the solutions. The institute's
name and logo head the first page; a paper holding JeeLive questions says "Questions from JeeLive.ai" in a small footer on every page.
Only the coaching's staff can download; students never get the key or solutions this way."""
import html
import io
import re
from typing import Literal

import fitz
from fastapi import APIRouter, Depends, HTTPException, Path, Response
from starlette.concurrency import run_in_threadpool

from ..db import files
from ..reports import latex_plain
from . import inst_papers as PA
from . import inst_store as S

router = APIRouter(prefix='/api/institutes/{iid}/papers/{rid}', tags=['Run Your Institute'])
CONTRACTS = {'inst_print.print_paper': ('institute_staff_any_paper_read', 'normal', 'read')}
MODELS = {}
W, H, L, R, TOP, BOTTOM = 595, 842, 42, 553, 48, 790
WHAT = {'questions': 'Question paper', 'key': 'Answer key', 'solutions': 'Solutions'}
INK, SOFT = (0, 0, 0), (0.3, 0.3, 0.3)


def _png(raw):
    from PIL import Image
    with Image.open(io.BytesIO(raw)) as im:
        out = io.BytesIO()
        im.convert('RGBA').save(out, 'PNG')
        return out.getvalue()


class Sheet:
    def __init__(self, inst, logo, paper_title, what, jeelive):
        self.doc, self.page, self.y = fitz.open(), None, TOP
        self.inst, self.logo, self.title, self.what, self.jeelive = inst, logo, paper_title, what, jeelive
        self.new_page(first=True)

    def new_page(self, first=False):
        self.page, self.y = self.doc.new_page(width=W, height=H), TOP
        if first:
            x = L
            if self.logo:
                self.page.insert_image(fitz.Rect(L, TOP - 6, L + 46, TOP + 40), stream=self.logo, keep_proportion=True)
                x = L + 58
            self.box(fitz.Rect(x, TOP - 4, R, TOP + 22), f'<b>{html.escape(self.inst["name"])}</b>', 16)
            self.box(fitz.Rect(x, TOP + 22, R, TOP + 44), html.escape(f'{self.title} · {WHAT[self.what]}'), 11.5)
            self.y = TOP + 52
            self.page.draw_line((L, self.y), (R, self.y), color=INK, width=0.8)
            self.y += 12

    def box(self, rect, inner, size=10.5, color='#000'):
        return self.page.insert_htmlbox(rect, f'<div style="font-family:sans-serif;font-size:{size}pt;line-height:1.4;color:{color}">{inner}</div>')

    def ensure(self, h):
        if self.y + h > BOTTOM:
            self.new_page()

    def text(self, words, size=10.5, indent=0, color='#000'):
        inner = html.escape(str(words)).replace('\n', '<br>')
        for _ in range(2):
            self.ensure(size * 2.2)
            spare, _ = self.box(fitz.Rect(L + indent, self.y, R, BOTTOM), inner, size, color)
            if spare >= 0:
                self.y = BOTTOM - spare + 4
                return
            self.new_page()
        self.box(fitz.Rect(L + indent, self.y, R, BOTTOM), re.sub(r'(\S{40})', '\\1\u200b', inner)[:4000], size * 0.9, color)
        self.y = BOTTOM

    def fit(self, png, indent):
        pix = fitz.Pixmap(png)
        w = min(R - L - indent, pix.width * 72 / 144)
        h = pix.height * w / pix.width
        if h > BOTTOM - TOP - 20:
            w, h = w * (BOTTOM - TOP - 20) / h, BOTTOM - TOP - 20
        return w, h

    def picture(self, png, indent=14):
        w, h = self.fit(png, indent)
        self.ensure(h + 6)
        self.page.insert_image(fitz.Rect(L + indent, self.y, L + indent + w, self.y + h), stream=png)
        self.y += h + 6

    def heading(self, words):
        self.ensure(40)
        self.y += 4
        self.box(fitz.Rect(L, self.y, R, self.y + 20), f'<b>{html.escape(words)}</b>', 12.5)
        self.y += 20
        self.page.draw_line((L, self.y), (R, self.y), color=SOFT, width=0.4)
        self.y += 8

    def finish(self):
        n = len(self.doc)
        for i, page in enumerate(self.doc, 1):
            page.draw_line((L, BOTTOM + 10), (R, BOTTOM + 10), color=SOFT, width=0.4)
            left = html.escape(f'{self.inst["name"]} · {self.title}')
            page.insert_htmlbox(fitz.Rect(L, BOTTOM + 14, 330, BOTTOM + 30), f'<div style="font-family:sans-serif;font-size:8pt;color:#444">{left}</div>')
            if self.jeelive:
                page.insert_htmlbox(fitz.Rect(330, BOTTOM + 14, 470, BOTTOM + 30), '<div style="font-family:sans-serif;font-size:7.5pt;color:#444;text-align:center">Questions from JeeLive.ai</div>')
            page.insert_htmlbox(fitz.Rect(470, BOTTOM + 14, R, BOTTOM + 30), f'<div style="font-family:sans-serif;font-size:8pt;color:#444;text-align:right">Page {i} of {n}</div>')
        self.doc.subset_fonts()
        out = self.doc.tobytes(garbage=3, deflate=True)
        self.doc.close()
        return out


def _answer(q):
    a = q.get('answer')
    return ', '.join(a) if isinstance(a, list) else str(a if a is not None else '')


def _pictures(q, key, crops):
    return [crops[r['file_id'], i] for i, r in enumerate(q.get(key) or []) if (r['file_id'], i) in crops]


GUTTER = 36


def _question(s, q, crops):
    refs = q.get('q_refs') or []
    pics = _pictures(q, 'q_refs', crops) if q.get('render_mode') != 'written' else []
    s.ensure((s.fit(pics[0], GUTTER)[1] if pics else 30) + 8)
    s.box(fitz.Rect(L, s.y, L + GUTTER, s.y + 18), f'<b>Q{q["number"]}.</b>', 10.5)
    if q.get('render_mode') != 'written':
        for png in pics:
            s.picture(png, GUTTER)
    else:
        s.text(latex_plain(q.get('text') or ''), 10.5, GUTTER)
        for i, r in enumerate(refs):
            if not r.get('label') and (r['file_id'], i) in crops:
                s.picture(crops[r['file_id'], i], GUTTER)
        for label, words in (q.get('options') or {}).items():
            s.text(f'({label}) {latex_plain(words)}', 10.5, GUTTER + 8)
            for i, r in enumerate(refs):
                if r.get('label') == f'Option {label}' and (r['file_id'], i) in crops:
                    s.picture(crops[r['file_id'], i], GUTTER + 20)
    if q.get('type') == 'integer':
        s.text('Answer with a number.', 9, GUTTER, '#444')
    s.y += 8


def _key(s, qs):
    by = {}
    for q in qs:
        by.setdefault(q.get('subject') or 'Questions', []).append(q)
    for subject, rows in by.items():
        s.heading(subject)
        cells = [f'<td style="width:20%;padding:3pt 0;white-space:nowrap"><b>{q["number"]}.</b> {html.escape(_answer(q))}</td>' for q in rows]
        cells += ['<td style="width:20%"></td>'] * (-len(cells) % 5)
        lines = ['<tr>' + ''.join(cells[i:i + 5]) + '</tr>' for i in range(0, len(cells), 5)]
        for i in range(0, len(lines), 20):
            chunk = '<table style="width:100%;font-family:sans-serif;font-size:10.5pt">' + ''.join(lines[i:i + 20]) + '</table>'
            s.ensure(min(20, len(lines) - i) * 20 + 10)
            spare, _ = s.page.insert_htmlbox(fitz.Rect(L, s.y, R, BOTTOM), chunk)
            s.y = BOTTOM - spare + 8


def _solution(s, q, crops):
    s.ensure(60)
    s.box(fitz.Rect(L, s.y, L + GUTTER, s.y + 18), f'<b>Q{q["number"]}.</b>', 10.5)
    s.text(f'Answer: {_answer(q)}', 10.5, GUTTER)
    ai = q.get('ai_solution') or {}
    pics = _pictures(q, 's_refs', crops)
    if pics:
        for png in pics:
            s.picture(png, GUTTER)
    elif q.get('render_mode') == 'written' and q.get('solution_kind') == 'supplied_worked':
        s.text(latex_plain(q.get('solution') or ''), 10, GUTTER)
    elif ai.get('steps'):
        steps = [f'{i}. {latex_plain(x.get("explanation") or "")}' for i, x in enumerate(ai['steps'], 1)]
        s.text('\n'.join(([f'Concept: {latex_plain(ai["concept"])}'] if ai.get('concept') else []) + steps), 10, GUTTER)
    else:
        s.text('Answer key only.', 9.5, GUTTER, '#444')
    s.y += 6


def _build(inst, logo, p, what, crops):
    qs = p['questions']
    s = Sheet(inst, logo, p['title'], what, any(q.get('jeelive') for q in qs))
    if what == 'questions':
        subjects = list(dict.fromkeys(q.get('subject') or 'Questions' for q in qs))
        s.text(f'{len(qs)} questions · {", ".join(subjects)}', 10)
        s.text('Name: ______________________________     Roll no: ____________     Batch: ____________', 10.5)
        s.y += 6
    if what == 'key':
        _key(s, qs)
        return s.finish()
    last = None
    for q in qs:
        if (q.get('subject') or 'Questions') != last:
            last = q.get('subject') or 'Questions'
            s.heading(last)
        (_question if what == 'questions' else _solution)(s, q, crops)
    return s.finish()


def _crops(p, what, sources):
    from ..derivatives import render_crop
    keys = ('q_refs',) if what == 'questions' else ('s_refs',) if what == 'solutions' else ()
    out = {}
    for q in p['questions']:
        for k in keys:
            for i, r in enumerate(q.get(k) or []):
                f = sources.get(r['file_id'])
                if f:
                    out[r['file_id'], i] = render_crop(f, r, 2)
    return out


@router.get('/print/{what}')
async def print_paper(what: Literal['questions', 'key', 'solutions'] = Path(), iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need_part('print')
    inst, _ = await S.need(iid, u, S.STAFF)
    p = await PA._paper(iid, rid)
    if not p['questions']:
        raise HTTPException(409, 'Add questions to the paper first.')
    ids = list({r['file_id'] for q in p['questions'] for k in ('q_refs', 's_refs') for r in q.get(k) or []})
    sources = {f['id']: f async for f in files.find({'id': {'$in': ids}, 'is_deleted': {'$ne': True}}, {'_id': 0})} if ids else {}
    logo = None
    if inst.get('logo'):
        import tejas_storage as store
        try:
            logo = await run_in_threadpool(lambda: _png(store.get_object(inst['logo']['ref'])))
        except Exception:  # noqa: BLE001  a missing logo never stops printing
            logo = None
    try:
        crops = await run_in_threadpool(_crops, p, what, sources)
        raw = await run_in_threadpool(_build, inst, logo, p, what, crops)
    except Exception:  # noqa: BLE001
        raise HTTPException(503, 'The PDF could not be made just now. Please try again in a minute.')
    await S.log(iid, u, 'Paper printed', f'{p["title"]}: {WHAT[what]}')
    name = re.sub(r'[^A-Za-z0-9 ._-]+', '', f'{p["title"]} - {WHAT[what]}').strip()[:90] or 'paper'
    return Response(raw, media_type='application/pdf', headers={'Content-Disposition': f'attachment; filename="{name}.pdf"', 'Cache-Control': 'private, no-store'})
