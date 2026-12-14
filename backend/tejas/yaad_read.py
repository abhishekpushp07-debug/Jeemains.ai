"""Matched › Yaad (Phase 2, pocket 3): each Yaad card is read once by Claude Opus 5.5 and kept for ever. Opus reads text only, so a card
with a printed figure first gets its figure written in words, once, by the website's own picture-reading AI. Only the question goes to the
AI (never a student's data). Inside Matched's own daily AI allowance; stops with the owner's "Roko". The calls of the day are counted."""
import asyncio
import contextvars
import hashlib
import json
import os
import uuid
from datetime import UTC, datetime
from functools import partial

from . import astra
from . import matched_ai as A
from . import yaad_fill as YF
from . import matched_store as S
from . import yaad_sync as YS
from .db import db, now
from .exam_profile import profile

HOME_NAME = profile()['key']   # the home exam's name in the prompt (JeeLive: JEE Main)
HOME_TAIL = HOME_NAME.replace(' ', '\n', 1) + ' questions.'

cards = db.tejas_yaad_cards
daily = db.tejas_yaad_daily
OPUS = ('anthropic', 'claude-opus-5-5')
VERSION = 'yaad-v1'
CALLS = {}   # tests put a script in place of a model: CALLS['opus'](system, text), CALLS['figure'](system, text, images)
RUN = contextvars.ContextVar('abhyaas_run', default=None)   # an Abhyaas run's worker counts its calls on the run
FIGURE = f"""ROLE You write in words what the printed question shows, so a reader who cannot see pictures can compare it with other questions.
INPUT the question's printed images and its typed words (data).
DO 1. Copy the question's words exactly (mathematics in LaTeX). 2. Describe every figure, graph, circuit, structure or table with every
label and value. 3. Write the options as printed.
OUTPUT JSON {{"text": "", "figure": "", "options": []}}
{A.RULES}"""
READ = f"""ROLE You write the fingerprint and the chapter tags of one {HOME_NAME} practice question, so it can later be compared with real {HOME_TAIL}
INPUT subject; answer format; the question's words; its options; its key; the figure in words when it has one; the chapter families of the
subject with their topics and subtopic families (one per line: family | topic | subtopic family).
DO 1. Paths: the primary chapter family, topic and subtopic family from the list; a second path only if that chapter is really needed. If no
listed topic or subtopic fits, write a new name and set is_new to true. 2. Two alternative chapter families another tagger might use.
3. Fingerprint F1 to F10 by the rules below. 4. key_agrees: does the key fit the question? 5. If the question is incomplete, say so under problems.
OUTPUT JSON {{"visual": {{"type": "None|Graph|Circuit|Diagram|Structure|Reaction scheme|Table", "description": ""}},
"paths": [{{"family": "", "topic": "", "subtopic_family": "", "is_new": false}}], "alt_families": [],
"fingerprint": {{"F1": "", "F2": "", "F3": "", "F4": "", "F5": "", "F6": "", "F7": "", "F8": "", "F9": "", "F10": ""}}, "key_agrees": true, "problems": []}}
{A.FINGERPRINT}
{A.RULES}"""


def call_opus(system, text):
    """One Claude Opus 5.5 call, blocking, text only."""
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    key = os.environ.get('EMERGENT_LLM_KEY', '')
    if not key:
        raise astra.AstraUnavailable('AI access is not configured. Contact the owner.')
    chat = LlmChat(api_key=key, session_id=str(uuid.uuid4()), system_message=system).with_model(*OPUS).with_params(max_tokens=6000, timeout=150, num_retries=0)
    try:
        raw = str(asyncio.run(chat.send_message(UserMessage(text=text))) or '')
    except Exception as exc:
        raise astra.provider_failure(exc) from None
    return json.loads(raw[raw.find('{'):raw.rfind('}') + 1]), {'model': OPUS[1], 'prompt_hash': hashlib.sha256(system.encode()).hexdigest()[:16]}


async def count(kind, chars):
    day = datetime.now(UTC).date().isoformat()
    await daily.update_one({'_id': day}, {'$inc': {'calls': 1, kind: 1, 'chars': chars}}, upsert=True)


async def gate():
    """Before every Yaad call (plan 1C.2): AITS Matched goes first, so Yaad waits while AITS has work (its switch On); then Yaad's own
    daily limit, taken one call at a time (a call that fails still counts, like Matched's allowance). Both stop Yaad with the reason on
    its tab; the 15-minute upkeep starts it again. Matched's overall allowance is still taken after this."""
    if (await S.settings())['ai_on']:
        lease = await S.col('locks').find_one({'_id': 'ai'}, {'until': 1}) or {}
        if lease.get('until', 0) > now() or (await A._real_next())[0] or await A._aits_next():
            raise A.Paused('AITS Matched pehle: uska kaam baaki hai, isliye Yaad ruki hai. AITS ka kaam poora hote hi Yaad apne aap aage chalegi.')
    limit, day = await YS.a_day(), datetime.now(UTC).date().isoformat()
    await daily.update_one({'_id': day}, {'$setOnInsert': {'calls': 0, 'taken': 0}}, upsert=True)
    taken = {'$ifNull': ['$taken', {'$ifNull': ['$calls', 0]}]}   # a day begun before this rule counts its calls so far
    if not await daily.find_one_and_update({'_id': day, '$expr': {'$lt': [taken, limit]}}, [{'$set': {'taken': {'$add': [taken, 1]}}}]):
        raise A.Paused(f'Aaj ki Yaad seema ({limit} AI calls) poori. Kal subah 5:30 baje (India) Yaad apne aap aage chalegi, ya seema badhaiye.')


async def ask(kind, system, text, images=()):
    """One counted call inside Matched's daily allowance: 'opus' (reads, shortlists, first checker), 'figure' or 'second' (the website's GPT)."""
    await gate()
    await A._reserve()
    if RUN.get():
        await db.tejas_abhyaas_runs.update_one({'_id': RUN.get()}, {'$inc': {'calls': 1}})
    if kind == 'opus':
        call = partial(CALLS['opus'], system, text) if 'opus' in CALLS else partial(call_opus, system, text)
    else:
        f = CALLS.get(kind) or A.call_model
        call = partial(f, system, text, list(images))
    value, meta = await asyncio.get_running_loop().run_in_executor(A._POOL, call)
    if not isinstance(value, dict):
        raise TypeError('reply')
    await count(kind, len(system) + len(text) + len(json.dumps(value)))
    return value, {k: (meta or {}).get(k) for k in ('model', 'prompt_hash')}


async def home_question(c):
    """The card's question as the website keeps it (for its pictures)."""
    h = c.get('home') or {}
    if h.get('section') == 'High Chance':
        return ((await db.tejas_hc_items.find_one({'_id': h['question_id']}, {'question': 1})) or {}).get('question')
    if h.get('section') in ('Bloodline', 'Wing Fire'):
        p = await db.tejas_choice_papers.find_one({'id': h['set_id'], 'questions.id': h['question_id']}, {'_id': 0, 'questions.$': 1})
        return ((p or {}).get('questions') or [None])[0]
    return await A._question(h.get('set_id'), h.get('question_id'))


async def figure_of(c):
    q = await home_question(c)
    images = await A._images(q) if q else []
    if not images:
        return {'text': '', 'figure': '', 'options': []}
    value, _ = await ask('figure', FIGURE, json.dumps({'typed_words': A._text(c.get('text'), 4000)}, ensure_ascii=False), images)
    out = {'text': A._text(value.get('text'), 6000), 'figure': A._text(value.get('figure'), 3000), 'options': [A._text(o, 800) for o in (value.get('options') or [])[:4]]}
    await cards.update_one({'_id': c['_id']}, {'$set': {'figure': out}})
    return out


async def read_card(c, alias):
    """Reads one card (its figure first when it has one). A bad reply twice puts it aside as failed with its reason."""
    try:
        fig = c.get('figure') or (await figure_of(c) if c.get('pictures') else {})
        lines, _ = await YF.topics(c['subject'])
        text = json.dumps({'subject': c['subject'], 'answer_format': 'NUM' if c.get('type') == 'integer' else 'MCQ',
                           'question_text': A._text(c.get('text') or fig.get('text'), 6000), 'options': c.get('options') or fig.get('options') or [],
                           'key': c.get('answer'), 'figure_in_words': fig.get('figure') or None, 'families': lines}, ensure_ascii=False)
        value, meta = await ask('opus', READ, text)
        fp = A.fingerprint(value.get('fingerprint'))
        read = {'state': 'done', 'fingerprint': fp, 'words': A.fp_words(fp), 'paths': A._paths(value, c['subject'], alias),
                'alt_families': [S.family_of(alias, c['subject'], A._text(x, 200)) for x in (value.get('alt_families') or [])[:2] if A._text(x)],
                'visual': value.get('visual') if isinstance(value.get('visual'), dict) else {},
                'key_agrees': value.get('key_agrees') if isinstance(value.get('key_agrees'), bool) else None,
                'problems': [A._text(p, 300) for p in (value.get('problems') or [])[:6]], 'at': now(), 'version': VERSION, **meta}
        await cards.update_one({'_id': c['_id'], 'read.state': 'unread'}, {'$set': {'read': read}})
    except (ValueError, TypeError, KeyError, AttributeError) as e:
        tries = (c.get('read') or {}).get('tries', 0) + 1
        await cards.update_one({'_id': c['_id']}, {'$set': {'read.tries': tries, 'read.why': type(e).__name__, **({'read.state': 'failed'} if tries >= 2 else {})}})
    except astra.AstraUnavailable as e:
        if A.BAD_REPLY not in str(e):
            raise
        await cards.update_one({'_id': c['_id']}, {'$set': {'read.state': 'failed', 'read.why': 'bad reply'}})


async def next_card():
    return await cards.find_one({'read.state': 'unread', 'gone': {'$ne': True}}, sort=[('order', 1), ('visible_from', 1), ('_id', 1)])


async def today():
    return await daily.find_one({'_id': datetime.now(UTC).date().isoformat()}, {'_id': 0}) or {'calls': 0}
