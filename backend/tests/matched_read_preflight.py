"""Paid preflight (owner-approved trial, 8 Dec): one Matched real-question read on the PREVIEW copy of a PYQ paper. Writes nothing to any
database: no daily slot, no read saved. Prints time, picture size, tokens, cost hints and whether the reply passes the reader's checks.
Usage: python tests/matched_read_preflight.py <set_id> <number> [<number> ...]"""
import asyncio
import json
import sys
import time

sys.path.insert(0, '.')
from tejas import astra  # noqa: E402
from tejas import matched_ai as A  # noqa: E402
from tejas import matched_store as S  # noqa: E402
from tejas.db import db  # noqa: E402

seen = {}
_orig = astra._ObservedChat._execute_completion


async def _spy(self, messages):
    response = await _orig(self, messages)
    hp = getattr(response, '_hidden_params', {}) or {}
    seen['cost'] = hp.get('response_cost')
    seen['headers'] = {k: v for k, v in (hp.get('additional_headers') or {}).items() if 'cost' in k.lower() or 'spend' in k.lower()}
    return response

astra._ObservedChat._execute_completion = _spy


async def one(set_id, number):
    s = await db.tejas_sets.find_one({'id': set_id}, {'_id': 0, 'questions': 1})
    q = next(x for x in s['questions'] if str(x.get('number')) == str(number))
    subject = q.get('subject') or q.get('section')
    lines, _ = await A._topics(subject)
    t0 = time.time()
    images = await A._images(q)
    t1 = time.time()
    text = json.dumps({'subject': subject, 'answer_format': 'NUM' if q.get('type') == 'numerical' else 'MCQ', 'official_key': q.get('answer'),
                       'question_text': A._text(q.get('text'), 6000), 'options': q.get('options') if isinstance(q.get('options'), dict) else None,
                       'families': lines}, ensure_ascii=False)
    print(f'Q{number} {subject}: pictures {len(images)} ({sum(map(len, images)) // 1024} KB) in {t1 - t0:.1f}s, topic lines {len(lines)}')
    try:
        value, meta = await asyncio.get_running_loop().run_in_executor(None, A.call_model, A.READ_REAL, text, images)
    except Exception as e:  # noqa: BLE001
        print(f'  CALL FAILED after {time.time() - t1:.1f}s: {type(e).__name__}: {e}')
        return
    print(f'  reply in {time.time() - t1:.1f}s usage={json.dumps(meta.get("usage"))[:400]}')
    print(f'  cost hint={seen.get("cost")} headers={seen.get("headers")}')
    try:
        fp = A.fingerprint(value.get('fingerprint'))
        paths = A._paths(value, subject, await S.aliases())
        print('  CHECKS PASS: F1=', fp['F1'][:90], '| path=', paths[0])
    except Exception as e:  # noqa: BLE001
        print(f'  CHECKS FAIL: {type(e).__name__}: {e}')
    sol = value.get('solution') or {}
    print('  stem:', A._text(value.get('stem'), 300))
    print('  options:', [A._text(o, 80) for o in (value.get('options') or [])][:4])
    print('  answer:', sol.get('answer'), '| key:', q.get('answer'), '| key_agrees:', value.get('key_agrees'), '| steps:', len(sol.get('steps') or []))
    print('  problems:', value.get('problems'))


async def main():
    for n in sys.argv[2:]:
        await one(sys.argv[1], n)

asyncio.run(main())
