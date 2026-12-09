"""Run Your Institute, Phase 2 pocket 4: the report card as an A4 PDF (one student per card; a batch's cards in one file to print).
Same pages and fonts as the printable papers (inst_print.Sheet). Money as "Rs." because the print font has no rupee sign."""
import html
from datetime import date, datetime

import fitz
from starlette.concurrency import run_in_threadpool

from . import inst_fees as FE
from . import inst_print as PT
from . import inst_work as W
from .inst_fees_pdf import _rs

e = html.escape
TD_ = 'padding:2px 4px;border-bottom:0.5px solid #bbb;vertical-align:top'
TH_ = 'padding:2px 4px;border-bottom:1px solid #000;text-align:left'
CHUNK = 22   # table rows in one box, so long tables flow onto the next page


def _day(iso):
    return FE.day_text(iso)


def _pct(v):
    return '–' if v is None else f'{v:g}%'


class Card(PT.Sheet):
    def __init__(self, inst, logo, a, z):
        self.when = f'{_day(a)} to {_day(z)}'
        super().__init__(inst, logo, 'Report card', 'questions', False)

    def new_page(self, first=False):
        self.page, self.y = self.doc.new_page(width=PT.W, height=PT.H), PT.TOP
        if first:
            x = PT.L
            if self.logo:
                self.page.insert_image(fitz.Rect(PT.L, PT.TOP - 6, PT.L + 46, PT.TOP + 40), stream=self.logo, keep_proportion=True)
                x = PT.L + 58
            self.box(fitz.Rect(x, PT.TOP - 4, PT.R, PT.TOP + 22), f'<b>{e(self.inst["name"])}</b>', 16)
            self.box(fitz.Rect(x, PT.TOP + 22, PT.R, PT.TOP + 44), f'REPORT CARD · {e(self.when)}', 11.5)
            self.y = PT.TOP + 52
            self.page.draw_line((PT.L, self.y), (PT.R, self.y), color=PT.INK, width=0.8)
            self.y += 12

    def html(self, inner, size=10):
        for _ in range(2):
            self.ensure(size * 3)
            spare, _ = self.box(fitz.Rect(PT.L, self.y, PT.R, PT.BOTTOM), inner, size)
            if spare >= 0:
                self.y = PT.BOTTOM - spare + 6
                return
            self.new_page()
        self.text('(This part did not fit on a page.)', 9)

    def table(self, head, rows, size=9.5):
        hd = ''.join(f'<th style="{TH_}">{e(h)}</th>' for h in head)
        for i in range(0, len(rows), CHUNK):
            body = ''.join('<tr>' + ''.join(f'<td style="{TD_}">{c}</td>' for c in r) + '</tr>' for r in rows[i:i + CHUNK])
            self.html(f'<table style="width:100%;border-collapse:collapse"><tr>{hd}</tr>{body}</table>', size)


def _tiles(c):
    at, w, o, h = c['attendance'], c['work'], c['offline'], c['homework']
    cells = [('Attendance', _pct(at['percent'])), ('DPPs and tests', _pct(w['average'])), ('Offline tests', _pct(o['average'])),
             ('Homework', f"{h['handed']} of {h['given']}" if h['given'] else '–')]
    td = 'padding:6px;border:0.8px solid #888;text-align:center;width:25%'
    return '<table style="width:100%;border-collapse:collapse"><tr>' + ''.join(
        f'<td style="{td}"><span style="font-size:8.5pt;color:#444">{e(k)}</span><br><b style="font-size:15pt">{e(v)}</b></td>' for k, v in cells) + '</tr></table>'


def _one(s, c, fees):
    s.html(f'<b style="font-size:14pt">{e(c["name"])}</b><br>Student ID {e(c["code"])}' + (f' · {e(", ".join(c["batches"]))}' if c['batches'] else ''), 10.5)
    s.html(_tiles(c), 10)
    at = c['attendance']
    marked = at['present'] + at['late'] + at['absent'] + at['excused']
    s.heading('Attendance')
    s.html(f"Present {at['present']} · Late {at['late']} · Absent {at['absent']} · Excused {at['excused']} (classes marked: {marked})" if marked
           else 'No attendance marked in this period.', 10)
    if at['subjects']:
        s.table(['Subject', 'Classes', 'Attendance'], [[e(k), v['classes'], _pct(v['percent'])] for k, v in sorted(at['subjects'].items())])
    w = c['work']
    s.heading('Online DPPs and tests')
    s.html(f"Given {w['given']} · Done {w['done']} · Missed {w['missed']}" + (f" · Late {w['late']}" if w['late'] else '') + f" · Average {_pct(w['average'])}"
           if w['given'] else 'No DPP or test closed in this period.', 10)
    if w['items']:
        s.table(['Date', 'Title', 'Kind', 'Score', '%', 'Rank'], [
            [datetime.fromtimestamp(x['when'], W.IST).strftime('%d %b'), e(x['title']), x['kind'],
             f"{x['score']['score']:g} / {x['score']['maximum']:g}" if x['score'] else ('Missed' if x['state'] == 'missed' else 'Done'),
             _pct(round(x['score']['percentage'] or 0, 1)) if x['score'] else '–', f'{x["rank"][0]} of {x["rank"][1]}' if x['rank'] else '–'] for x in w['items']])
    o = c['offline']
    s.heading('Offline tests')
    if o['items']:
        s.table(['Date', 'Test', 'Marks', 'Total', 'Rank'], [
            [date.fromisoformat(x['held_on']).strftime('%d %b'), e(x['title']),
             'Absent' if x['absent'] else ', '.join(f'{e(n)} {m:g}' for n, m in zip(x['subjects'], x['marks'] or [])) if len(x['subjects']) > 1 else '',
             '–' if x['absent'] else f"{x['total']:g} / {x['out_of']:g}", f'{x["rank"][0]} of {x["rank"][1]}' if x['rank'] else '–'] for x in o['items']])
    else:
        s.html('No offline test results published in this period.', 10)
    h = c['homework']
    s.heading('Homework')
    s.html(f"Given {h['given']} · Handed in {h['handed']} · Checked {h['checked']} · Average marks {_pct(h['average'])}" if h['given']
           else 'No homework due in this period.', 10)
    if fees and c.get('fees'):
        f = c['fees']
        s.heading('Fees (as of today)')
        s.html(f"Fees {_rs(f['net'])} · Paid {_rs(f['paid'])} · Balance <b>{_rs(f['balance'])}</b>" + (f" · Overdue <b>{_rs(f['overdue'])}</b>" if f['overdue'] else '')
               if f['net'] or f['paid'] else 'No fee plan yet.', 10)
    s.y += 10
    s.html("Teacher's remarks: ______________________________________________________________________<br><br>"
           '<br>Class teacher: ____________________        Parent: ____________________', 10)


def build(inst, logo, cards, a, z, fees):
    s = Card(inst, logo, a, z)
    for i, c in enumerate(cards):
        if i:
            s.new_page(first=True)
        _one(s, c, fees)
    return s.finish()


async def render(inst, cards, a, z, fees):
    logo = None
    if inst.get('logo'):
        import tejas_storage as store
        try:
            logo = await run_in_threadpool(lambda: PT._png(store.get_object(inst['logo']['ref'])))
        except Exception:  # noqa: BLE001  a missing logo never stops a report card
            logo = None
    return await run_in_threadpool(build, inst, logo, cards, a, z, fees)
