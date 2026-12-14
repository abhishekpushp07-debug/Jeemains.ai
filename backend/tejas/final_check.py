"""Super Admin "Final check" (plan charan 12): the owner's steps before "deploy", in order, each with what this server holds now.
Read only: it changes nothing, makes no AI call and never shows a secret (only whether it is set)."""
import os
from fastapi import APIRouter, Depends
from .auth import owner
from .db import attempts, now
from . import levels as LV, matched_publish as MP, test_accounts
from .machine import cron_runs

router = APIRouter(prefix='/api/admin/final-check', tags=['Final check (read only)'])
CONTRACTS = {'final_check.final_check': ('owner_only_read_only_checklist_no_secret_values', 'normal', 'read')}
CARDS = 3750
SECRETS = (('APP_SERVER_KEY', 'App server ki gupt pehchaan'), ('WEBSITE_CEO_TOKEN', 'CEO signups export'), ('CEO_DASHBOARD_KEY', 'CEO dashboard'))
NOTE = 'Asli Excel par nahi dekha gaya: jab tak aap asli Excel aur asli AITS PDF yahan nahi lagate, har report mein yeh line rahegi.'


def step(key, title, done, line, go=None, state=None):
    return {'key': key, 'title': title, 'state': state or ('done' if done else 'todo'), 'line': line, 'go': go}


def file_line(f):
    return (f.get('filename') or 'file') if f else 'nahi lagi'


def cron_line(c):
    ran = 'abhi tak nahi chali' if c['minutes_ago'] is None else f"{c['minutes_ago']} min pehle chali"
    fail = f" · aakhri baar fail {int((now() - c['failed_at']) // 60)} min pehle ({c['error']})" if c['failed'] else ''
    ix = c['indexnow']
    return f"Jaanch: {ran}{fail} · IndexNow: {ix['status']}" + (f" ({ix['minutes_ago']} min pehle)" if ix['minutes_ago'] is not None else '')


@router.get('')
async def final_check(u=Depends(owner)):
    lv, students = await LV.view(), await MP.owner_view(u)
    strip, homes, levels = lv['strip'], {h['key']: h for h in lv['homes']}, lv['levels']
    ex, jod = strip['excel'], strip['jod']
    counts = ' · '.join(f"{levels['names'].get(k, k)} {levels['all'].get(k, 0):,}" for k in levels['order'])
    tests = list(await test_accounts.ids())
    tried = await attempts.count_documents({'user_id': {'$in': tests}, 'status': 'completed'}) if tests else 0
    shift = homes.get('shift') or {}
    live = sum(1 for s in students['shifts'] if s['published'])
    mocks = sum(1 for m in students['mocks'] if m.get('published'))
    keys = [(label, len(os.environ.get(k, '')) >= 24) for k, label in SECRETS]
    cron = await cron_runs(now())

    def switch(key):
        h = homes.get(key) or {}
        return step('switch_' + key, f"Level aur Tags: \"{h.get('name', key)}\" On", h.get('on'),
                    f"{'On' if h.get('on') else 'Off'} · card se level {h.get('card', 0):,} · Medium {h.get('medium', 0):,}. Pehle TEST account se ek result kholiye, phir On.", '/super-admin/levels')
    steps = [
        step('excel', 'Matched › Upload: Engine Pack, Source A, Source B → dry run → "Lagao"', ex['cards'] >= CARDS and ex.get('a') and ex.get('b'),
             f"Cards {ex['cards']:,} / {CARDS:,} · Source A: {file_line(ex.get('a'))} · Source B: {file_line(ex.get('b'))}", '/super-admin/matched?tab=upload'),
        step('levels', 'Matched ka pehla page: 4 level ki ginti', ex['cards'] > 0, counts if ex['cards'] else 'Excel lagne ke baad ginti dikhegi.', '/super-admin/matched',
             state='info' if ex['cards'] else 'todo'),
        step('gap', 'Matched › Issues › "Level A vs B"', ex['cards'] > 0, f"A aur B mein 2 ya zyada level ka farq: {levels['gap']:,} sawaal", '/super-admin/matched?tab=issues&kind=level',
             state='info' if ex['cards'] else 'todo'),
        step('jod', 'Master › JEE Main › All India Test Series: "Jod banao" → taaza', jod['made'] and jod['fresh'] and not jod['running'],
             ('Jod chal raha hai…' if jod['running'] else f"Jod {'taaza' if jod['fresh'] else 'purana (naya upload aaya)' if jod['made'] else 'abhi bana nahi'}") + f" · \"Aap dekhiye\" mein {jod['review']:,}", '/super-admin'),
        step('names', 'AITS ke analysis mein chapter ke naam On', strip['names']['on'], f"{'On' if strip['names']['on'] else 'Off'} · naam wale sawaal {strip['names']['named']:,}", '/super-admin/levels'),
        switch('chapters'),
        switch('aits'),
        step('test_account', 'Students mein TEST account par "Test account" lagana', bool(tests), f"Test account: {len(tests)}", '/super-admin/students'),
        step('test_paper', 'TEST account se ek paper shuru se ant tak (app ko batana)', tried > 0, f"TEST account ke poore attempt: {tried}. App ko batana aapka kaam hai; yeh page use nahi dekh sakta."),
        step('shift', 'Har JEE Main shift ke baad: upload → Fix → Live → "Level sheet" → dry run → "Lagao"', shift.get('papers', 0) > 0 and not shift.get('no_sheet'),
             f"2027 Jan Attempt: {shift.get('papers', 0)} Live paper · bina level sheet {shift.get('no_sheet', 0)} · level switch {'On' if shift.get('on') else 'Off'}", '/super-admin/levels'),
        step('matched', 'Matched › Students tak: jaanch ki mez → "Publish" → shift ka paper → mock', live > 0,
             f"Students tak {live} shift · {mocks} mock · Home card {students['card']}", '/super-admin/matched?tab=students'),
        step('cron', 'Scheduled jaanch (har 15 min) aur IndexNow (har ghante): aakhri baar', cron['last_run'] and not cron['late'] and not cron['failed'], cron_line(cron)),
        step('secrets', 'Gupt pehchaan (Secrets mein, live par dono taraf)', all(ok for _, ok in keys), ' · '.join(f"{label}: {'set' if ok else 'nahi'}" for label, ok in keys)),
        step('deploy', '"deploy"', False, 'Deploy sirf aapke "deploy" likhne par. Usse pehle Emergent support ki likhit pushti: deploy ke baad live usi database se juda rahe jisse aaj juda hai.',
             state='wait'),
    ]
    todo = [s for s in steps if s['state'] in ('done', 'todo')]
    return {'steps': steps, 'done': sum(1 for s in todo if s['state'] == 'done'), 'total': len(todo), 'note': NOTE, 'at': now()}
