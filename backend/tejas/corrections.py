"""Explicit score correction versions. Original attempts, ledgers and reports are immutable."""

import copy
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from .db import db, sets, attempts, get, now, audit
from .auth import owner
from .safety import Capability, require_capability
from .packs import seal, unpack, hydrate
from pymongo.errors import DuplicateKeyError
from .canonical import FrozenLedger, source_commitment, verify_ledger
from tejas_core import score_attempt

router = APIRouter(prefix="/api", tags=["Score corrections"])


async def freeze_ledger(a):
    from starlette.concurrency import run_in_threadpool
    if a['status'] != 'completed':
        raise ValueError('Only sealed attempts may have a frozen ledger')
    verify_ledger(a)
    if a.get('ledger'):
        return a['ledger']
    result = await run_in_threadpool(score_attempt, a)
    fields = [
        "id",
        "response",
        "normalized_response",
        "accepted_answers",
        "outcome",
        "disposition",
        "marks",
        "marks_exact",
        "reason_code",
        "accepted_at",
        "content_version",
        "key_version",
        "profile_id",
        "solution_release",
        "marked",
    ]
    ledger = FrozenLedger(
        _id=a['id'], id=a['id'], attempt_id=a['id'], user_id=a['user_id'],
        summary=result['summary'], rows=[{k: q.get(k) for k in fields} for q in result['questions']],
        engine_version=1, created_at=now(), source_commitment=source_commitment(a),
        source_pack_id=a.get('pack_id'), sealed_seq=a.get('sealed_seq', 0),
    )
    try:
        await db.tejas_ledgers.update_one({'id': a['id']}, {'$setOnInsert': ledger.to_mongo()}, upsert=True)
    except DuplicateKeyError:
        pass
    stored = await db.tejas_ledgers.find_one({'id': a['id']}, {'_id': 0})
    verify_ledger({**a, 'ledger': stored})
    return stored


async def resolve(a, version):
    """Phase 46 T1: no version asked (or 'latest') = the latest key version this attempt has, else the original."""
    if version not in (None, '', 'latest'):
        return version
    v = await db.tejas_score_versions.find_one({'attempt_id': a['id'], 'user_id': a['user_id']}, {'_id': 0, 'id': 1}, sort=[('key_version', -1), ('created_at', -1)])
    return v['id'] if v else 'original'


async def with_grade(a, version=None):
    if not version or version == "original":
        return a
    grade = await db.tejas_score_versions.find_one(
        {"id": version, "attempt_id": a["id"], "user_id": a["user_id"]}, {"_id": 0}
    )
    if not grade:
        raise HTTPException(
            404, "This score version is not available for this attempt."
        )
    out = copy.deepcopy(a)
    out['original_summary'] = a['ledger']['summary']
    out['original_ledger'] = copy.deepcopy(a['ledger'])
    out["questions"] = await unpack(grade["pack_id"])
    out["ledger"] = grade["ledger"]
    out["key_version"] = grade["key_version"]
    out["score_version"] = grade["id"]
    out["change_note"] = grade["note"]
    return out


async def run_regrade(job):
    require_capability(Capability.REGRADE)
    s = job["payload"]["set_snapshot"]
    from .scoring import check_policies
    check_policies(s["questions"])   # before any version is written: an unknown policy writes nothing
    latest = {q["id"]: q for q in s["questions"]}
    created = skipped = 0
    from .jobs import require_lease
    from starlette.concurrency import run_in_threadpool
    from .exam_site import SITE
    show = bool(SITE.get('regrade_progress'))   # Phase 95 J (NeetLive): job.regrade = how far the background regrade has got (job.progress stays the shared 0–100)
    total = await attempts.count_documents({"set_id": s["id"], "status": "completed", "version": {"$lt": s["version"]}}) if show else 0

    async def progress(final=False):
        if show and (final or (created + skipped) % 25 == 0):
            from .jobs import jobs as job_rows
            await job_rows.update_one({"id": job["id"]}, {"$set": {"regrade": {"done": created + skipped, "total": total, "created": created, "skipped": skipped}}})
    async for record in attempts.find(
        {"set_id": s["id"], "status": "completed", "version": {"$lt": s["version"]}},
        {"_id": 0, "command_receipts": 0, "response_schema": 0, "start_receipts": 0},
    ).batch_size(50):
        await require_lease(job)
        a = await hydrate(record)
        qs = []
        compatible = True
        for old in a["questions"]:
            q = latest.get(old["id"])
            if not q or any(
                q.get(k) != old.get(k)
                for k in ["number", "type", "text", "options", "q_refs"]
            ):
                compatible = False
                break
            revised = copy.deepcopy(old)
            for k in [
                "answer",
                "accepted_answers",
                "disposition",
                "solution",
                "s_refs",
                "solution_accessible_text",
                "review_note",
            ]:
                revised[k] = q.get(
                    k,
                    (
                        []
                        if k in ["accepted_answers", "s_refs"]
                        else "standard" if k == "disposition" else ""
                    ),
                )
            qs.append(revised)
        if not compatible or any(
            a["rules"].get(k) != s["rules"].get(k)
            for k in ["correct", "wrong", "skipped"]
        ):
            skipped += 1
            await progress()
            continue
        graded = copy.deepcopy(a)
        graded["questions"] = qs
        graded.pop("ledger", None)
        graded["key_version"] = graded["graded_version"] = s["version"]
        result = await run_in_threadpool(score_attempt, graded)
        pack_id = await seal(qs)
        gid = f"{a['id']}-key-{s['version']}"
        fields = [
            "id",
            "response",
            "normalized_response",
            "accepted_answers",
            "outcome",
            "disposition",
            "marks",
            "marks_exact",
            "reason_code",
            "accepted_at",
            "content_version",
            "key_version",
            "profile_id",
            "solution_release",
            "marked",
        ]
        ledger = {
            "summary": result["summary"],
            "rows": [{k: q.get(k) for k in fields} for q in result["questions"]],
            "engine_version": 1,
        }
        await require_lease(job)
        before = await freeze_ledger(a)   # the attempt's original ledger (kept as it was)
        changed = [r['id'] for r, o in zip(ledger['rows'], before.get('rows', [])) if r.get('marks') != o.get('marks')]
        await db.tejas_score_versions.update_one(
            {"id": gid},
            {
                "$setOnInsert": {
                    "id": gid,
                    "attempt_id": a["id"],
                    "user_id": a["user_id"],
                    "set_id": s["id"],
                    "pack_id": pack_id,
                    "key_version": s["version"],
                    "note": job["payload"]["note"],
                    "created_at": now(),
                    "ledger": ledger,
                    "score_changed": (result["summary"].get("score"), result["summary"].get("maximum")) != (before["summary"].get("score"), before["summary"].get("maximum")),
                    "changed_questions": changed,
                }
            },
            upsert=True,
        )
        # Phase 35 K2: rank and class stats follow the corrected score; the original ledger stays on the attempt, untouched.
        await attempts.update_one({"id": a["id"]}, {"$set": {"summary": result["summary"], "current_score_version": gid, "graded_version": s["version"],
                                                             "original_summary": a.get("original_summary") or before["summary"]}})
        from .class_stats import record, entries
        await entries.update_one({"attempt_id": a["id"]}, {"$set": {"stale": True}})   # lets record() replace this attempt's own row
        await record({**graded, "ledger": ledger, "questions": qs, "summary": result["summary"]})
        from .cohorts import record as cohort_record   # Phase 54 C1: Compare follows the latest key too (the cohort itself stays the paper's)
        await cohort_record({**a, "questions": qs, "key_version": s["version"], "graded_version": s["version"]}, ledger, replace=True)
        created += 1
        await progress()
    await progress(True)
    from . import board_live
    await board_live.finish_regrade(job, s['id'])   # Phase 96 G (NeetLive): the boards switch to the new key now; flag off: nothing
    return f"Correction versions created for {created} completed attempts. {skipped} incompatible content/rule snapshots were left unchanged. Original scores and reports are preserved."


@router.post("/studio/sets/{id}/regrade")
async def regrade(id: str, data: dict, bg: BackgroundTasks, u=Depends(owner)):
    require_capability(Capability.REGRADE)
    s = await get(sets, id)
    note = str(data.get("note", "")).strip()
    if len(note) < 10:
        raise HTTPException(
            400,
            "Provide a clear student-facing correction note of at least 10 characters.",
        )
    if s["status"] != "published" or any(not q.get("approved") for q in s["questions"]):
        raise HTTPException(
            400, "Publish the fully reviewed correction version before regrading."
        )
    from .jobs import enqueue, run_job

    j = await enqueue(
        "regrade",
        u["id"],
        id,
        {"set_snapshot": s, "note": note, "key": f"{id}-v{s['version']}"},
    )
    bg.add_task(run_job, j["id"])
    await audit(u["id"], "Score correction requested", id, note)
    return j


# ---- Phase 35 K1–K3: the Super Admin key-correction picker (NEET wording) -------------------------------------------------------
POLICY_WORDS = {'standard': 'naya sahi option {answer}', 'bonus_all': 'sabko +4 (bonus)', 'multiple_accepted': '{accepted} sab sahi maane gaye',
                'dropped': 'paper se hata diya (maximum ghat gaya)'}


def _label(q):
    return f"{q.get('subject') or 'Q'} Q{q.get('original_number') or q['number']}"


@router.get("/admin/key-corrections/{id}")
async def key_picker(id: str, u=Depends(owner)):
    s = await get(sets, id)
    versions = await db.tejas_set_versions.find({'set_id': id}, {'_id': 0, 'questions': 0}).sort('version', -1).to_list(20)
    return {'id': id, 'title': s.get('title'), 'exam': s.get('exam'), 'version': s.get('version', 1), 'status': s.get('status'), 'versions': versions,
            'questions': [{'id': q['id'], 'label': _label(q), 'number': q['number'], 'type': q.get('type'), 'options': sorted(q.get('options') or {}),
                           'answer': q.get('answer'), 'disposition': q.get('disposition', 'standard'), 'accepted_answers': q.get('accepted_answers', [])}
                          for q in s.get('questions', [])]}


@router.post("/admin/key-corrections/{id}")
async def save_key_corrections(id: str, data: dict, bg: BackgroundTasks, u=Depends(owner)):
    """Saves the picked keys as a new paper version beside the old one, then re-grades every completed attempt (Phase 25 ledger versions)."""
    require_capability(Capability.PUBLICATION); require_capability(Capability.REGRADE)
    s = await get(sets, id)
    if s.get('status') != 'published':
        raise HTTPException(400, 'Sirf Live (published) paper ki key sudhaari ja sakti hai.')
    changes = data.get('changes') or []
    if not isinstance(changes, list) or not 1 <= len(changes) <= 50:
        raise HTTPException(422, 'Kam se kam ek sawaal ki key chuno.')
    by = {q['id']: q for q in s['questions']}
    new = copy.deepcopy(s); qs = {q['id']: q for q in new['questions']}; said, warnings = [], []
    for c in changes:
        q = qs.get(str(c.get('question_id')))
        policy = c.get('disposition')
        if not q or policy not in POLICY_WORDS:
            raise HTTPException(422, 'Har sawaal ke liye ek sahi choice chuno.')
        letters = sorted(q.get('options') or {})
        if policy == 'standard':
            if c.get('answer') not in letters:
                raise HTTPException(422, f"{_label(q)}: naya sahi option {', '.join(letters)} me se chuno.")
            q.update(answer=c['answer'], disposition='standard', accepted_answers=[])
        elif policy == 'multiple_accepted':
            acc = sorted({str(x) for x in c.get('accepted_answers') or []})
            if len(acc) < 2 or any(x not in letters for x in acc):
                raise HTTPException(422, f'{_label(q)}: kam se kam do sahi option chuno.')
            q.update(disposition='multiple_accepted', accepted_answers=acc)
        else:
            q.update(disposition=policy, accepted_answers=[])
            if policy == 'dropped' and s.get('exam') == 'NEET UG':
                warnings.append(_label(q))
        norm = lambda x: (x.get('answer'), x.get('disposition') or 'standard', sorted(x.get('accepted_answers') or []))   # older questions lack the last two
        if norm(q) != norm(by[q['id']]):
            said.append(f"{_label(q)}: " + POLICY_WORDS[policy].format(answer=q.get('answer'), accepted=' / '.join(q.get('accepted_answers') or [])))
    if not said:
        raise HTTPException(422, 'Koi key nahi badli.')
    if warnings and s.get('exam') == 'NEET UG':   # worked out on the new paper, so several drops in one save add up
        mx = lambda qs: sum((x.get('scoring') or s['rules'])['correct'] for x in qs if (x.get('disposition') or 'standard') != 'dropped')
        warnings = [f"NEET: {', '.join(warnings)} paper se hat jayenge, maximum {mx(s['questions']):g} → {mx(new['questions']):g}. NTA dropped sawaal par sabko +4 deta hai: uske liye 'Sabko +4 (bonus)' chuno."]
    from .scoring import check_policies
    check_policies(new['questions'])
    owner_note = str(data.get('note') or '').strip()[:300]
    note = 'Answer key update: ' + '; '.join(said) + '.' + (f' {owner_note}' if owner_note else '')
    old_version = s.get('version', 1)
    new['version'] = old_version + 1; new['revision'] = s.get('revision', 0) + 1; new['key_note'] = note; new.pop('_id', None)
    done = await sets.update_one({'id': id, 'version': old_version}, {'$set': {'questions': new['questions'], 'version': new['version'], 'revision': new['revision'], 'key_note': note}})
    if not done.modified_count:
        raise HTTPException(409, 'Paper abhi badla hai. Reload karke phir save karo.')
    await db.tejas_set_versions.update_one({'id': f'{id}-v{old_version}'}, {'$setOnInsert': {'id': f'{id}-v{old_version}', 'set_id': id, 'version': old_version,
                                            'questions': s['questions'], 'saved_at': now(), 'replaced_by': old_version + 1}}, upsert=True)
    from .jobs import enqueue, run_job
    j = await enqueue('regrade', u['id'], id, {'set_snapshot': new, 'note': note, 'key': f"{id}-v{new['version']}"})
    bg.add_task(run_job, j['id'])
    await audit(u['id'], 'Key correction saved', id, note)
    return {'version': new['version'], 'previous_version': old_version, 'note': note, 'warnings': warnings, 'job': j}
