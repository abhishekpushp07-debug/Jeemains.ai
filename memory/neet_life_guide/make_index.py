"""Builds 03_SCREENS.md and 04_CLICK_FLOWS.md from screens/manifest.jsonl (written by backend/tests/screens316.py).
Run: python3 /app/memory/neet_life_guide/make_index.py
"""
import json
from collections import OrderedDict
from pathlib import Path

G = Path(__file__).resolve().parent
WORLDS = {
    '305': ('Main student world', 'Signed-out pages, the whole student website (found by following its own links) and every Super Admin page. Fake students; '
            'some sample papers use placeholder questions. My Tests "Completed", series Analysis and two series tabs were re-shot after the sample '
            'attempts got a start time (real attempts always have one).'),
    '227': ('All India series', 'A student with attempted days: series page, archive, analysis and a day result. (Its sample days cannot be started; '
            'the full paper flow is in world 207.)'),
    '291': ('Rank, Matched, Misfire', 'Rank tools with the app server, Matched shift pages, Misfire; owner Matched and Level aur Tags.'),
    '277': ('High Chance', 'Student High Chance lists; owner High Chance page.'),
    '306': ('Score 200', 'Bloodline and Wing Fire for students; the owner Score 200 page.'),
    '309': ('Aage ke AITS', "The owner's test phone: Aage ke AITS; Super Admin Students."),
    '314': ('App-first glimpse (Android)', 'A signed-out Android phone with the owner switch On: Home glimpse and the pages it may open.'),
    '207': ('Paper player + Super Admin machine pages', 'A student opens a machine-cut Live paper: Start → player → mark → palette → submit → result; '
            'then the owner exam, upload, fix, library and final-check pages.'),
    '207u': ('Upload machine', 'Owner uploads a chapter-wise PDF: every click, the progress, the new upload in the list, its chapter page.'),
    'write': ('Write a mock by hand', 'Owner opens Write on a mock-wise type page, names the mock and lands in the editor.'),
    'gaps': ('Older and less-visited pages', 'Student Exams list, an exam\'s Mocks, Book series; owner Studio, a Studio set, a chapter book, upload repair pages.'),
    'preview': ('Shared preview link', 'Owner makes a section preview link; a signed-out visitor opens it.'),
    'neet': ('NEET Life Home designs', 'Three baby pink + blood red designs painted over the Home (browser only).'),
}


NOT_PICTURED = [
    ('/my-tests', 'Old address: sends you to /profile (My Tests), which is pictured.'),
    ('/exams, /book-series, /book-series/:id', 'Old addresses: they open Home (checked in world gaps, pictures 001 and 003).'),
    ('/studio, /studio/:id', 'Old addresses: they open Super Admin (checked in world gaps, pictures 004 and 005).'),
    ('/super-admin/uploads', 'Old address; only sends you to the current upload pages, which are pictured.'),
    ('/competitions/:id and /competitions/:id/compare/:key', 'Older competitions pages; no test world has a competition yet. /competitions itself is pictured.'),
    ('/studio/imports/:id', 'Paper-import review page (opened from High Chance admin "Dekho" and paper uploads); no test world has an import yet.'),
    ('/owner-login, /login, /signup after a code is sent', 'The empty forms are pictured; code-sent and wrong-code states need a real phone or email.'),
]


def rows():
    seen = OrderedDict()
    for line in open(G / 'screens' / 'manifest.jsonl'):
        r = json.loads(line)
        if (G / 'screens' / r['file']).exists():
            seen[(r['world'], r['n'], r['size'])] = r
    return list(seen.values())


def link(r, label):
    return f"[{label}](screens/{r['file']})" if r else ''


def main():
    rs = rows()
    by = OrderedDict()
    for r in rs:
        by.setdefault(r['world'], OrderedDict()).setdefault(r['n'], {})[r['size']] = r
    out = ['# 03 · Screen atlas: every JEELIVE screen, phone and laptop', '',
           f'{len(rs)} pictures. Each row is one page or one tab press; open the phone or laptop picture. Made by `backend/tests/screens316.py`.', '']
    flows = ['# 04 · Click flows: a picture after every click', '', 'Phone pictures shown; laptop picture linked under each step.', '']
    for w, items in by.items():
        name, note = WORLDS.get(w, (w, ''))
        items = OrderedDict(sorted(items.items()))
        out += [f'## World {w} · {name}', '', note, '', '| # | Page or step | URL | Who | Phone | Laptop | Note |', '|---|---|---|---|---|---|---|']
        cur = None
        for n, sz in items.items():
            r = sz.get('phone') or sz.get('laptop')
            warn = (sz.get('phone') or {}).get('warn') or (sz.get('laptop') or {}).get('warn') or ''
            out.append(f"| {n} | {r['title'].replace('|', '/')} | `{r['url'][:70]}` | {r['role']} | {link(sz.get('phone'), 'phone')} | "
                       f"{link(sz.get('laptop'), 'laptop')} | {('shows an error: ' + warn[:60]) if warn else ''} |")
            if ': ' in r['title'] and not r['title'].startswith(('Page ', 'Tab ')):
                flow, step = r['title'].split(': ', 1)
                if flow != cur:
                    flows += [f'## {flow} (world {w})', '']; cur = flow
                ph = sz.get('phone')
                flows += [f'**{n} · {step}**  ', (f"![{step}](screens/{ph['file']})  " if ph else ''), link(sz.get('laptop'), 'laptop picture'), '']
        out.append('')
    out += ['## Routes with no picture (and why)', '', '| Route | Why |', '|---|---|'] + [f'| `{a}` | {b} |' for a, b in NOT_PICTURED] + ['']
    (G / '03_SCREENS.md').write_text('\n'.join(out))
    (G / '04_CLICK_FLOWS.md').write_text('\n'.join(flows))
    print('pictures', len(rs), 'worlds', len(by), 'flow lines', len(flows))


if __name__ == '__main__':
    main()
