"""Solution button during a JEE Main paper (Phase 6, pocket 1): the rules, with no database writes.
Which papers offer it (only JEE Main; never AITS, an "Aage ke AITS" TEST copy, a live exam, a competition or another exam), the owner's
switch for each kind of paper (off / test accounts only / all students, every one Off at first), the clock, and every refusal with its
code and Hinglish sentence. The clock, in one line: opening a solution moves the paper's end time forward by the sheet's time, and closing
it gives back what was not used, so the end time is always "close time + the paper time that was left at the open".
- The sheet's time: the question's 10 minutes still unused, but never more than the paper's solution total still unused.
- The paper's solution total: 5 hours minus the paper's own time (a 3-hour paper: 2 hours).
- When the sheet would use up that total, the end time becomes the sheet's own end: the paper submits by itself at that moment through
  today's deadline machinery ("Solution ka samay poora hone par apne-aap submit").
- An untimed paper (Mistake retry) has no clock: the solution simply opens; the answer is locked the same way."""
import time

from fastapi import HTTPException

from .db import db, now
from .exam_profile import profile as _exam_profile, Live, key as exam_key, slug as exam_slug
SCORE = _exam_profile()['score_name']   # 'Score 200' (JeeLive) / 'Score 650' (NEET UG)

PER_QUESTION = 600
TOTAL_HOURS = 5
SETTINGS = db.tejas_solution_settings
OPENS = db.tejas_solution_opens
STATES = ('off', 'test', 'all')
NEVER_SAVED = 'all'   # owner's decision (4 Dec): a type he never saved counts as Everyone; his own saved choice always wins
KINDS = Live(lambda: {   # the home exam's words (Phase 63): JeeLive's are unchanged
    'chapter': 'Chapter-wise tests',
    'mock': 'Owner ke mocks (Live exam nahi)',
    'pyq': 'PYQ aur 2027 Jan Attempt' if exam_key() == 'JEE Main' else f'PYQ aur {exam_key().split()[0]} 2027 paper',
    'choice': 'Student Choice aur High Chance',
    'score200': f'Bloodline aur Wing Fire ({SCORE})',
    'misfire': 'Misfire Mock',
    'matched': 'Matched papers',
    'retry': 'Galtiyan dobara (Mistake retry)',
    'practice': 'Baaki JEE Main practice tests' if exam_key() == 'JEE Main' else f'Baaki {exam_key()} practice tests',
})
KIND_OF_TEST = {'chapter': 'chapter', 'mock': 'mock', 'pyq': 'pyq', 'shift': 'pyq', 'choice': 'choice', 'high_chance': 'choice',
                'score200': 'score200', 'misfire': 'misfire', 'matched': 'matched', 'practice': 'practice'}
REFUSE = {   # code: (HTTP status, the sentence the student reads)
    'answer_locked': (409, 'Is sawaal ka solution dekh liya hai, isliye jawab pakka ho gaya. Sirf "Mark for review" badal sakte hain.'),
    'solution_open': (409, 'Ek solution abhi khula hai. Pehle use band kijiye.'),
    'question_time_over': (409, 'Is sawaal ke solution ke 10 minute poore ho gaye. Solution result mein milega.'),
    'already_seen': (409, 'Is sawaal ka solution ek baar dekh liya. Ab yeh result mein milega.'),
    'total_time_over': (409, 'Is paper mein solution ka kul samay poora ho gaya. Solution result mein milega.'),
    'submitted': (409, 'Paper submit ho chuka hai. Solution result mein milega.'),
    'not_ready': (409, 'Paper khulte hi Solution milega.'),
    'not_in_paper': (403, 'Is paper mein Solution button nahi hai.'),
    'switch_off': (403, 'Solution abhi band hai.'),
    'no_solution': (404, 'Is sawaal ka solution abhi nahi hai.'),
    'unknown_question': (404, 'Yeh sawaal is paper mein nahi hai.'),
    'not_yet_ended': (409, 'Paper ka samay abhi baaki hai, isliye abhi apne-aap submit nahi hua.'),
    'changed': (409, 'Paper ki haalat abhi badli. Dobara koshish kijiye.'),
    'closed': (409, 'Yeh solution abhi band hai. Dekhne ke liye "Solution" dabaiye.'),
}
WHY = Live(lambda: {   # why a paper offers no Solution: the reason code in the attempt's solution block
    'exam': 'Solution sirf JEE Main ke papers mein hai.' if exam_key() == 'JEE Main' else f'Solution sirf {exam_key()} ke papers mein hai.',
    'aits': 'AITS mein Solution nahi milta.',
    'test_copy': 'AITS ki TEST copy mein Solution nahi milta.',
    'live': 'Live exam mein Solution nahi milta.',
    'bonus': 'Bonus wale paper mein Solution nahi milta.',
    'no_time': 'Is paper ka apna samay 5 ghante ya zyada hai, isliye solution ka samay nahi bachta.',
    'switch_off': 'Is tarah ke paper mein Solution abhi band hai.',
})
_cache = {}


def refuse(code, **fields):
    status, message = REFUSE[code]
    raise HTTPException(status, {'code': code, 'message': message, **fields}, headers={'Retry-After': '2'} if code == 'not_ready' else None)


def kind_of(a):
    """(switch kind, '') for a paper that may offer Solution, else (None, reason code)."""
    if a.get('exam') not in (exam_key(), exam_slug()):   # the home exam only; sets keep its display name, the slug is accepted too
        return None, 'exam'
    if a.get('test_pass'):
        return None, 'test_copy'
    if a.get('series_id'):
        return None, 'aits'
    if a.get('mode') == 'series_live' or a.get('competition_end'):
        return None, 'live'
    if (a.get('rules') or {}).get('bonus_rule'):
        return None, 'bonus'
    if a.get('mode') == 'preview':
        return 'preview', ''
    if a.get('mode') == 'retry':
        return 'retry', ''
    return KIND_OF_TEST.get(a.get('test_kind') or 'practice', 'practice'), ''


async def switches():
    """{kind: 'off' | 'test' | 'all'} and the revision, kept for a few seconds."""
    hit = _cache.get('s')
    if hit and hit[0] > time.monotonic():
        return hit[1]
    doc = await SETTINGS.find_one({'_id': 'jee-main'}) or {}
    value = {'switches': {k: (doc.get('switches') or {}).get(k, NEVER_SAVED) for k in KINDS}, 'revision': doc.get('revision', 0),
             'updated_at': doc.get('updated_at'), 'updated_by': doc.get('updated_by')}
    _cache['s'] = (time.monotonic() + 5, value)
    return value


def forget():
    _cache.clear()


async def offer(a, user_id):
    """(offered, reason code, kind) for this student and this paper, from the switch as it is right now."""
    kind, why = kind_of(a)
    if not kind:
        return False, why, None
    if kind == 'preview':
        return True, '', kind
    minutes = (a.get('rules') or {}).get('minutes') or 0
    if minutes and minutes * 60 >= TOTAL_HOURS * 3600:
        return False, 'no_time', kind
    state = (await switches())['switches'].get(kind, 'off')
    if state == 'all':
        return True, '', kind
    if state == 'test':
        from .test_accounts import ids
        if user_id in await ids():
            return True, '', kind
    return False, 'switch_off', kind


def has_solution(q):
    """A written or picture solution, or a saved AI solution. A key-only question has none."""
    written = bool((q.get('solution') or '').strip()) and q.get('solution_kind') != 'answer_key_only'
    return written or bool(q.get('s_refs')) or bool(q.get('ai_solution'))


def allowance(a):
    minutes = (a.get('rules') or {}).get('minutes') or 0
    return max(0, TOTAL_HOURS * 3600 - minutes * 60) if minutes else None


def active(sol, t):
    """The solution open right now, or None (a sheet whose time ran out is closed, whether or not it was written down yet)."""
    o = (sol or {}).get('open')
    return o if o and (o.get('until') is None or o['until'] > t) else None


def opening(a, qid, t):
    """The open for question qid at time t: {until, paper_left, ends_paper, deadline}, or a refusal code."""
    sol = a.get('live_solution') or {}
    if qid in (sol.get('locked') or []):   # once closed, a question's solution does not open again in this test (only in the result)
        return 'already_seen'
    used = (sol.get('used') or {}).get(qid, 0)
    total = allowance(a)
    if total is None:   # untimed: no clock at all
        return {'until': None, 'paper_left': None, 'ends_paper': False, 'deadline': a.get('deadline') or 0}
    if used >= PER_QUESTION - .5:
        return 'question_time_over'
    left = total - sol.get('spent', 0)
    if left <= .5:
        return 'total_time_over'
    sheet = min(PER_QUESTION - used, left)
    paper_left = max(0.0, a['deadline'] - t)
    ends = sheet >= left - .001
    until = t + sheet
    return {'until': until, 'paper_left': paper_left, 'ends_paper': ends, 'deadline': until if ends else until + paper_left}


def closing(o, t):
    """(seconds used by this sheet, the paper's new end time) when it closes at time t (or at its own end, if that came first)."""
    end = t if o.get('until') is None else min(t, o['until'])
    used = max(0.0, end - o['opened_at'])
    if o.get('until') is None:
        return used, None
    return used, (o['until'] if o.get('ends_paper') and t >= o['until'] else end + o['paper_left'])


def block(a, questions, offered, reason, t):
    """The attempt's "solution" block for the website and the app (A1). With no Solution: offered false and the reason only."""
    if not offered:
        return {'offered': False, 'reason': reason, 'reason_text': WHY.get(reason, ''), 'server_now': t, 'version': 0}
    sol = a.get('live_solution') or {}
    used, locked = sol.get('used') or {}, set(sol.get('locked') or [])
    total = allowance(a)
    o = active(sol, t)
    out = {'offered': True, 'reason': '', 'server_now': t, 'version': sol.get('version', 0), 'per_question_seconds': PER_QUESTION if total else None,
           'total_seconds': total, 'total_left': None if total is None else max(0.0, total - sol.get('spent', 0) - (t - o['opened_at'] if o else 0)),
           'open': None, 'questions': {}}
    if o:
        out['open'] = {'question_id': o['qid'], 'opened_at': o['opened_at'], 'until': o.get('until'),
                       'question_left': None if o.get('until') is None else max(0.0, o['until'] - t),
                       'paper_left': o.get('paper_left'), 'ends_paper': bool(o.get('ends_paper'))}
    for q in questions:
        u = used.get(q['id'], 0) + (t - o['opened_at'] if o and o['qid'] == q['id'] else 0)
        out['questions'][q['id']] = {'has': has_solution(q), 'locked': q['id'] in locked, 'seconds_used': round(u, 1),
                                     'time_over': bool(total) and u >= PER_QUESTION - .5}
    return out


def mark_only(old, body):
    """A save that changes only "Mark for review": always allowed, even on a locked question or while a solution is open."""
    old = old or {}
    return old.get('normalized_value', old.get('value', '')) == body.get('value', '') and old.get('confidence') == body.get('confidence')


def guard_save(a, qid, old, body, t):
    """Refuses a save that would change a locked answer, or any answer while a solution is open. Returns the extra database guard that keeps
    the same rule true at the moment of writing (a solution opened in between wins), on every save that changes more than the mark."""
    if mark_only(old, body):
        return {}
    sol = a.get('live_solution') or {}
    o = active(sol, t)
    if o:
        refuse('solution_open', open_question_id=o['qid'], deadline=a.get('deadline'), server_now=t)
    if qid in (sol.get('locked') or []):
        refuse('answer_locked', question_id=qid, deadline=a.get('deadline'), server_now=t)
    return {'live_solution.locked': {'$ne': qid}, '$and': [{'$or': [{'live_solution.open': None}, {'live_solution.open': {'$exists': False}},
                                                                     {'live_solution.open.until': {'$lte': t}}]}]}


def seen(a):
    """Per question seconds of solution seen during the paper, and the summary (for results, analysis and the app)."""
    sol = a.get('live_solution') or {}
    per = {k: round(v, 1) for k, v in (sol.get('used') or {}).items()}
    o = sol.get('open')
    if o and a.get('submitted_at'):   # open when the paper ended: counted up to the end
        used, _ = closing(o, a['submitted_at'])
        per[o['qid']] = round(per.get(o['qid'], 0) + used, 1)
    over = bool(o and o.get('ends_paper') and a.get('reason') == 'time_limit' and abs((a.get('submitted_at') or 0) - (o.get('until') or -1)) < 1)
    return per, {'count': len(set(sol.get('locked') or [])), 'seconds': round(sum(per.values()), 1), 'solution_time_over': over}


async def log_open(a, qid, kind, t):
    await OPENS.insert_one({'attempt_id': a['id'], 'user_id': a['user_id'], 'set_id': a.get('set_id'), 'question_id': qid, 'kind': kind, 'at': t,
                            'title': a.get('title', '')[:160], 'number': a.get('number')})


def today_start():
    from datetime import datetime, timedelta, timezone
    ist = timezone(timedelta(hours=5, minutes=30))
    d = datetime.now(ist).replace(hour=0, minute=0, second=0, microsecond=0)
    return d.timestamp()


__all__ = ['PER_QUESTION', 'KINDS', 'REFUSE', 'WHY', 'refuse', 'kind_of', 'switches', 'forget', 'offer', 'has_solution', 'allowance', 'active',
           'opening', 'closing', 'block', 'mark_only', 'guard_save', 'seen', 'log_open', 'today_start', 'now', 'SETTINGS', 'OPENS', 'STATES']
