import copy
import uuid
from fastapi import APIRouter, Depends, HTTPException, Response, BackgroundTasks, Request
from pydantic import BaseModel, Field
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
from starlette.concurrency import run_in_threadpool
from .exam_profile import mcq_only
from .db import attempts, sets, files, db, uid, now, get, audit, clean
from .auth import current
from .packs import hydrate, insert_attempt
from .profiles import seal_profile
from .catalog import page as catalogue_page
from .content import summary, permitted
from tejas_core import public_question, score_attempt, crop_png, without_source
from tejas_storage import get_object, StorageError

from .idempotency import fingerprint, verify_start, bind_start_alias
from .contracts import EnvelopeResponse
from .derivatives import render_crop
from .pictures import pilot, stamp, answer as picture_answer
from .canonical import EPOCH_NOW, clocked_one, verify_ledger, database_now
from .live_window import guard as guard_live_start, answers_sealed
import asyncio
from fastapi import Query
from pydantic import ConfigDict
from .timeline_models import Batch
from .chapter_name import label as chapter_label

READY_SECONDS = 60

router = APIRouter(prefix="/api", tags=["Practice"])


class Start(BaseModel):
    model_config = ConfigDict(extra="forbid")
    start_key: str = Field(min_length=8, max_length=100)
    device_checked: bool = False
    preview: bool = False
    get_ready: bool = False


def pieces_of(q):
    """New look: the question picture(s) and one picture per option, in asset order (width and height in PDF points)."""
    return [{'part': r['part'], 'w': r['w'], 'h': r['h']} for r in q['c_refs']]


def delivered(q):
    p = public_question(q)
    if q.get('source_option_labels'):
        p['source_option_labels'] = q['source_option_labels']
    p["asset_count"] = len(q.get("q_refs", []))
    if q.get('render_mode') == 'written':
        p['asset_labels'] = [r.get('label', '') for r in q.get('q_refs', [])]
    if q.get('c_refs'):
        p['pieces'] = pieces_of(q)
    p.pop("q_refs", None)
    # Picture questions: the picture is the question. Machine text is never sent; accessible_text is only the screen-reader label.
    if q.get("render_mode") == "source":
        # Where the question was printed from is the Super Admin's, never the student's (papers frozen before this still carry it).
        if p.get("accessible_text"):
            p["accessible_text"] = without_source(p["accessible_text"])
        p["text"] = "" if p["asset_count"] else without_source(q.get("accessible_text", ""))
    return p


async def owned(id, u):
    a = await clocked_one(attempts, {"id": id, "user_id": u["id"]}, {"_id": 0, "command_receipts": 0, "response_schema": 0})
    if not a:
        raise HTTPException(404, "Attempt not found.")
    if a["status"] == "completed":
        ledger = await db.tejas_ledgers.find_one({"id": id}, {"_id": 0})
        if ledger:
            a["ledger"] = ledger
    a = await hydrate(a)
    verify_ledger(a)
    return a


async def ensure_grade(a, bg=None):
    """Embedded grading_status is the durable outbox if enqueue crashes."""
    if a.get("status") != "completed" or a.get("ledger") or a.get("grading_status") == "ready":
        return None
    from .jobs import enqueue, run_job
    j = await enqueue("grade", a["user_id"], a["set_id"], {"attempt_id": a["id"]})
    if j['status'] == 'failed':
        await attempts.update_one({'id': a['id'], 'grading_status': {'$ne': 'ready'}}, {'$set': {'grading_status': 'failed'}})
    if bg and j["status"] in ("queued", "running"):
        bg.add_task(run_job, j["id"])
    return j


async def finalize(id, reason="submitted", *, projection=None):
    t = EPOCH_NOW
    expired = {"$and": [{"$gt": ["$deadline", 0]}, {"$lte": ["$deadline", t]}]}
    fields = projection or {"_id": 0, "command_receipts": 0, "response_schema": 0}
    guard = {"id": id, "status": "active"}
    if reason == 'time_limit':
        guard['$expr'] = expired
    a = await attempts.find_one_and_update(
        guard,
        [{"$set": {
            "status": "completed", "submitted_at": {"$cond": [expired, "$deadline", t]},
            "sealed_at": t, "sealed_seq": {"$ifNull": ["$server_seq", 0]},
            "reason": {"$cond": [expired, "time_limit", reason]},
            "receipt": id, "grading_status": "queued",
        }}],
        projection=fields,
        return_document=ReturnDocument.AFTER,
    )
    if not a:
        a = await clocked_one(attempts, {"id": id}, fields)
    elif a.get('sealed_at'):
        a['_database_now'] = a['sealed_at']
    if not a:
        raise HTTPException(404, "Attempt not found.")
    return clean(a)


async def expire(a):
    if a['status'] == 'active' and a.get('deadline'):
        if '_database_now' not in a:
            state = await clocked_one(attempts, {'id': a['id'], 'user_id': a['user_id']}, {'_id': 0, 'id': 1, 'status': 1, 'deadline': 1})
            if not state:
                raise HTTPException(404, 'Attempt not found.')
            if state['status'] != 'active':
                a = await get(attempts, a['id'])
            a['_database_now'] = state['_database_now']
        if a['status'] == 'active' and a['_database_now'] >= a['deadline']:
            a = await finalize(a['id'], 'time_limit')
    return await hydrate(a)


TEST_COPY = {'test_pass': True, 'result_release': 'immediate'}  # an "Aage ke AITS" TEST copy: a practice paper, its result opens at once


def attempt_view(a, public=None):
    fields = [
        "id",
        "set_id",
        "title",
        "exam",
        "mode",
        "version",
        "rules",
        "started_at",
        "deadline",
        "status",
        "answers",
        "submitted_at",
        "receipt",
        "reason",
        "summary",
        "profile",
        "visited",
        "test_kind",
        "bonus_unlocked_at",
        "series_id", "series_date", "ready_until",
    ]
    return {
        **{k: a.get(k) for k in fields},
        "competition_end": a.get('competition_end'),
        'confidence_observations': {qid: {'probability': x.get('confidence'), 'response': x.get('normalized_value', x.get('value',''))} for qid,x in a.get('first_answers',{}).items()},
        'confidence_changed_questions': a.get('confidence_changed_questions', []),
        "questions": public if public is not None else [delivered(q) for q in a["questions"]],
        "server_now": a.get('_database_now', now()),
        "count": len(a["questions"]),
        **(TEST_COPY if a.get('test_pass') else {}),
    }


@router.get("/my/sets")
async def my_sets(exam: str = "", q: str = "", page: int = 1, u=Depends(current)):
    from .catalog import available
    from .structure import visibility

    await visibility()
    data = await catalogue_page(available(u, exam, q), page)
    return {"items": [summary(s) for s in data], "page": page}


@router.get("/my/sets/{id}")
async def my_set(id: str, u=Depends(current)):
    from .structure import hidden_from, path_for, visibility
    await visibility()
    if not await sets.find_one({'id': id}, {'_id': 1}):
        from .choice import paper_page
        return await paper_page(id, u)
    s = await get(sets, id)
    if s["status"] != "published" or not permitted(s, u, at=await database_now()) or await hidden_from(s, u):
        raise HTTPException(404, "This set is not available to your account.")
    return {**summary(s), 'catalog_path': await path_for(s), **(TEST_COPY if s.get('test_pass') else {})}


PREFLIGHT_FAILED = {400: 'no_questions', 403: 'not_allowed', 404: 'not_available', 409: 'not_open_now', 422: 'invalid', 429: 'too_many'}


@router.post("/sets/{id}/preflight")
async def preflight(id: str, data: dict, u=Depends(current)):
    try:
        return await preflight_checks(id, data, u)
    except HTTPException as e:
        from .jl_track import track_server
        track_server('preflight_failed', u.get('id'), {'set_id': id, 'reason': PREFLIGHT_FAILED.get(e.status_code, 'other')})
        raise


async def preflight_checks(id, data, u):
    from .papers import HEADER, paper
    s = await sets.find_one({'id': id}, HEADER)
    if not s:
        from .choice import preflight_paper
        return await preflight_paper(id, u, data)
    preview = data.get("preview") and u["role"] in ["owner", "reviewer"]
    t = await database_now()
    from .structure import hidden_from
    if not preview and (s["status"] != "published" or not permitted(s, u, at=t) or await hidden_from(s, u)):
        raise HTTPException(404, "This set is not available.")
    if not preview:
        guard_live_start(s, t)
    entry = await paper(s)
    if not entry.count:
        raise HTTPException(400, "This set has no questions yet.")
    await db.tejas_preflight.update_one(
        {"user_id": u["id"], "set_id": id},
        {
            "$set": {
                "revision": s["revision"],
                "at": t,
                "test_response": str(data.get("test_response", ""))[:30],
            }
        },
        upsert=True,
    )
    return {
        "ok": True,
        "message": "Connection checked. No attempt or timer has started.",
        "server_now": t,
    }


async def with_solution(a, u, view):
    """The attempt view with its Solution block and end time, as GET /attempts/{id} gives them (a paper opens with its button, owner 5 Dec)."""
    _STARTED.set(a)   # Phase 93: the start's own attempt, so its pack needs no second read
    from .solution_live import attach
    view["solution"], view["deadline"] = await attach(a, u)
    return view


_STARTED = __import__('contextvars').ContextVar('started_attempt')


@router.post("/sets/{id}/start")
async def start(id: str, data: Start, request: Request, u=Depends(current)):
    from .student_pack import by_reference, wanted, start_allowed
    wait = start_allowed(u['id'])
    if wait:   # Phase 93 N: a calm answer, never an error page; the same start key later still opens the same attempt
        raise HTTPException(429, 'Thoda ruko, paper khul raha hai. Ek minute baad phir se Start dabao.', headers={'Retry-After': str(wait)})
    view = await _start(id, data, u)
    from .phone import record_surface
    await record_surface(request, view.get('id'), u['id'], 'surface_start')   # Phase 107 C: additive, X-JL-Surface only
    if wanted(request) and view.get('status') == 'active' and pilot(u) and isinstance(view.get('questions'), list):
        # the pack is the read's pack (with the asset revisions a read stamps; cached per pack, no extra read when warm)
        a = _STARTED.get(None)
        if not a or a.get('id') != view['id']:
            a = await attempts.find_one({'id': view['id']}, {'questions': 1, 'pack_id': 1, 'set_id': 1, 'user_id': 1})
        a = await hydrate(dict(a))
        await stamp(view['questions'], a)
    return await by_reference(view, request)   # Phase 93 C: the questions by reference only when the site and the client ask; else as before


async def _start(id, data, u):
    # Phase 93 H: ONE read for both "this start key already made an attempt" and "this student already has this set open"
    # (user_id inside each branch: each uses its own index). The open one is used at the same point as before, after the set's mode is known.
    found = await attempts.find(
        {"$or": [{"user_id": u["id"], "start_key": data.start_key}, {"user_id": u["id"], "start_request_keys": data.start_key},
                 {"user_id": u["id"], "set_id": id, "status": "active"}]}, {"_id": 0}).to_list(8)
    existing = next((d for d in found if d.get("start_key") == data.start_key or data.start_key in (d.get("start_request_keys") or [])), None)
    if existing:
        existing = {k: v for k, v in existing.items() if k not in ("command_receipts", "response_schema")}
    open_here = [d for d in found if d.get("set_id") == id and d.get("status") == "active"]
    if existing:
        verify_start(existing, id, data)
        existing = await expire(existing)
        return await with_solution(existing, u, attempt_view(existing))
    from .papers import HEADER, paper, start_data
    s = await clocked_one(sets, {'id': id}, HEADER)
    chosen = None
    if not s:
        from .choice import start_parts
        s, chosen = await start_parts(id, u)
    if not s:
        raise HTTPException(404, 'This set is not available.')
    started_at = s.pop('_database_now')
    preview = data.preview and u["role"] in ["owner", "reviewer"]
    from .live_series import series_mode, guard_start, window, valid_paper
    mode = "preview" if preview else (series_mode(s, started_at) or "practice")
    series_live = mode == 'series_live'
    competition_id = str(uuid.uuid5(uuid.NAMESPACE_URL, 'competition:' + id + ':' + u['id'])) if (s.get('competition') or series_live) and not preview else None
    if competition_id:
        first = await attempts.find_one({'id': competition_id}, {'_id': 0, 'command_receipts': 0, 'response_schema': 0})
        if first:
            await bind_start_alias(first, id, data)
            first = await expire(first)
            return await with_solution(first, u, attempt_view(first))
    active = next((d for d in open_here if d.get("mode") == mode), None)
    if active:
        active = await expire(active)
        if active["status"] == "active":
            await bind_start_alias(active, id, data)
            return await with_solution(active, u, attempt_view(active))
    if not preview:   # Phase 98 F: "Naye start roko" stops only a NEW attempt; an open one above was already returned, saves / submits never ask
        from .live_day import refuse
        await refuse('starts')
    from .structure import hidden_from
    if not preview and (s["status"] != "published" or not permitted(s, u, at=started_at) or await hidden_from(s, u)):
        from .structure import visibility
        newer = id in (await visibility())['attempt_hidden_why'] and u['role'] != 'owner'
        raise HTTPException(404, f"Is {'paper' if mcq_only(s.get('exam')) else 'shift'} ka naya paper aa gaya hai, list se naya paper kholiye." if newer else "This set is not available to start.")
    entry = chosen or await paper(s)
    if not preview:
        guard_start(s, started_at, early=u['role'] == 'owner')
        guard_live_start(s, started_at)
        if s.get('series_id') and not valid_paper({**s, 'questions': entry.questions}):
            raise HTTPException(409, 'This series paper needs owner review before new attempts can start.')
    if not entry.count:
        raise HTTPException(400, "No questions are available.")
    await start_data(entry, s, delivered)
    from .exam_navigation import classify_set
    a = {
        "test_kind": classify_set(s),
        "id": competition_id or uid(),
        "user_id": u["id"],
        "set_id": id,
        "start_key": data.start_key,
        "start_request_keys": [data.start_key],
        "start_receipts": {fingerprint(data.start_key): fingerprint({"operation": "start", "set_id": id, **data.model_dump(exclude={"start_key"})})},
        "start_fingerprint": fingerprint({"operation": "start", "set_id": id, **data.model_dump(exclude={"start_key"})}),
        "server_seq": 0,
        "command_count": 0,
        "title": s.get("display_title") or s["title"],   # Phase 37: the name students see in the list (e.g. "NEET UG PYQ · 2025")
        "exam": s["exam"],
        "version": s["version"],
        "rules": copy.deepcopy(s["rules"]),
        "profile": copy.deepcopy(entry.profile),
        "visited": [],
        "questions": entry.questions,
        "attribution": s.get("attribution", ""),
        "report_allowed": bool(s.get("rights_report")),
        "mode": mode,
        "status": "active",
        "answers": {},
        'first_answers': {},
        'answer_history_version': 1,
        'solution_events_version': 1,
        'solution_opened': [],
        "started_at": started_at,
        "_database_now": started_at,
        "deadline": 0,
        "parent_attempt": None,
    }
    if not preview and s.get('series_id'):
        guard_start(s, a['started_at'], early=u['role'] == 'owner')
        if series_mode(s, a['started_at']) != mode:
            raise HTTPException(409, 'The series day changed. Reload before starting.')
        a.update(series_id=s['series_id'], series_date=s['series_date'], test_kind='mock')
        if series_live:
            from .live_series import set_window
            a['competition_end'] = set_window(s)['closes_at']
            a['competition_ranked'] = False
    if s.get('test_pass'):
        a['test_pass'] = True  # counted nowhere: its result opens only from the "Aage ke AITS" page
    if s.get('competition') and not preview:
        a['competition_end'] = s['end_at']
        a['competition_ranked'] = u.get('role') == 'student' and u.get('access_type') == 'unverified_phone'
    seconds = a["rules"]["minutes"] * 60
    if data.get_ready:
        # 60 seconds to read the rules while the paper loads; the clock starts after it (or at Begin now).
        lead = READY_SECONDS if not (seconds and a.get('competition_end')) else max(0, min(READY_SECONDS, a['competition_end'] - seconds - started_at))
        if lead:
            a['ready_until'] = started_at + lead
    if seconds:
        a["deadline"] = a.get('ready_until', started_at) + seconds
        if a.get('competition_end'):
            a['deadline'] = min(a['deadline'], a['competition_end'])
    inserted = True
    try:
        await insert_attempt(a, entry.pack_id, entry.response_schema)
        from .jl_track import track_server
        track_server('attempt_started', u['id'], {'set_id': a.get('set_id'), 'exam': a.get('exam'), 'mode': a.get('mode')}, key=a['id'])
    except DuplicateKeyError:
        inserted = False
        a = await attempts.find_one({'id': competition_id}, {'_id': 0}) if competition_id else None
        if not a:
            a = await attempts.find_one(
                {"user_id": u["id"], "set_id": id, "mode": mode, "status": "active"}
            )
        if not a:
            a = await attempts.find_one(
                {"user_id": u["id"], "start_key": data.start_key}, {"_id": 0, "command_receipts": 0, "response_schema": 0}
            )
            if a:
                verify_start(a, id, data)
        if not a:
            raise HTTPException(409, "Another start is being resolved. Retry with the same identifier.")
        await bind_start_alias(a, id, data)
    await audit(u["id"], "Attempt started", a["id"], mode)
    if not inserted:
        a = await hydrate(a)
    return await with_solution(a, u, attempt_view(a, entry.public) if inserted else attempt_view(a))


@router.get("/attempts")
async def history(page: int = 1, u=Depends(current)):
    fields = {k: 1 for k in ("id", "set_id", "title", "exam", "mode", "version", "rules", "started_at", "deadline", "status", "submitted_at", "receipt", "reason", "summary", "profile", "count", "grading_status", "competition_end", "series_id")}
    data = await attempts.find({"user_id": u["id"], 'test_pass': {'$ne': True}}, {"_id": 0, **fields, '_database_now': EPOCH_NOW}).sort("started_at", -1).skip((max(1, min(page, 10000)) - 1) * 20).limit(20).to_list(20)
    for a in data:
        t = a.pop('_database_now')
        if a["status"] == "active" and a["deadline"] and t >= a["deadline"]:
            closed = await finalize(a["id"], "time_limit", projection={'_id': 0, **fields})
            a.update({k: v for k, v in closed.items() if k in fields})
        a["server_now"] = t
    return {"items": data, "page": page}


@router.get("/attempts/{id}")
async def read_attempt(id: str, request: Request, u=Depends(current)):
    a = await expire(await owned(id, u))
    view = attempt_view(a)
    if pilot(u):
        await stamp(view["questions"], a)
    from .solution_live import attach
    view["solution"], view["deadline"] = await attach(a, u)
    from .student_pack import by_reference
    return await by_reference(view, request)


@router.post("/attempts/{id}/begin")
async def begin(id: str, u=Depends(current)):
    """Begin now: ends the get-ready countdown early, so the student's full time starts from this moment."""
    a = await clocked_one(attempts, {"id": id, "user_id": u["id"]}, {"_id": 0, "status": 1, "deadline": 1, "ready_until": 1, "rules.minutes": 1, "competition_end": 1,
                                                                  "set_id": 1, "exam": 1, "mode": 1})
    if not a:
        raise HTTPException(404, "Attempt not found.")
    t = a["_database_now"]
    if a["status"] == "active" and a.get("ready_until", 0) > t:
        change = {"ready_until": t}
        if a["deadline"]:
            change["deadline"] = min(t + a["rules"]["minutes"] * 60, a.get("competition_end") or float("inf"))
        done = await attempts.find_one_and_update({"id": id, "user_id": u["id"], "status": "active", "ready_until": a["ready_until"]}, {"$set": change},
                                                  projection={"_id": 0, "ready_until": 1, "deadline": 1}, return_document=ReturnDocument.AFTER)
        if done:
            from .jl_track import track_server
            track_server('attempt_started', u['id'], {'set_id': a.get('set_id'), 'exam': a.get('exam'), 'mode': a.get('mode')}, key=id)
        a.update(done or await attempts.find_one({"id": id, "user_id": u["id"]}, {"_id": 0, "ready_until": 1, "deadline": 1}))
    return {"ready_until": a.get("ready_until"), "deadline": a["deadline"], "server_now": t}


async def picture_scope(a, u, kind, score_version):
    """New picture answers: a finished attempt loads its pictures in bulk too; solutions under the rule of the one-picture route."""
    done, solution = a["status"] == "completed", kind == "solution"
    if solution and (not done or answers_sealed(a, a["_database_now"])):
        raise HTTPException(403, "Solution assets remain private until submission.")
    if a.get("set_deleted"):
        raise HTTPException(404, "This test is no longer available.")
    pack_id = a.get("pack_id")
    if done and score_version and score_version != "original":
        grade = await db.tejas_score_versions.find_one({"id": score_version, "attempt_id": a["id"], "user_id": u["id"]}, {"_id": 0, "pack_id": 1})
        if not grade:
            raise HTTPException(404, "This score version is not available for this attempt.")
        pack_id = grade["pack_id"]
    return pack_id, done, solution


@router.get("/attempts/{id}/assets/pack")
async def asset_pack(id: str, offset: int = Query(0, ge=0, le=5000), limit: int = Query(12, ge=1, le=16), look: str = Query('', pattern='^(cut)?$'),
                     kind: str = '', picture_format: str = Query('', alias='format'), score_version: str = 'original', u=Depends(current)):
    """Question pictures of an active attempt in paper order, many per response, so the whole paper loads in a few requests.
    Body: 4-byte big-endian header length, JSON header {total, items:[{question_id, index, size}]}, then the PNG bytes in order."""
    from .attempt_status import owned_header
    from .packs import entry_for
    from .media import picture_refs, assemble
    a = await owned_header(id, u)
    if pilot(u):
        from .media import _render
        pack_id, done, solution = await picture_scope(a, u, kind, score_version)
        questions = (await entry_for(pack_id)).questions if pack_id else (await attempts.find_one({"id": id, "user_id": u["id"]}, {"_id": 0, "questions": 1}))["questions"]
        refs = picture_refs(questions, done or a.get("bonus_unlocked_at"), look == 'cut', solution)
        part = refs[offset:offset + limit]
        sources = {f["id"]: f async for f in files.find({"id": {"$in": list({r["file_id"] for _, _, r, _ in part})}}, {"_id": 0})}
        found = await run_in_threadpool(_render, sources, [p for p in part if p[2]["file_id"] in sources], picture_format == "webp")
        if part and not found:
            raise StorageError("No picture of this part could be read.")
        return Response(await run_in_threadpool(assemble, len(refs), found, True), media_type="application/octet-stream", headers={"Cache-Control": "private, no-store"})
    if a["status"] != "active":
        raise HTTPException(409, "This attempt is no longer active.")
    if a.get("pack_id"):
        questions = (await entry_for(a["pack_id"])).questions
    else:
        questions = (await attempts.find_one({"id": id, "user_id": u["id"]}, {"_id": 0, "questions": 1}))["questions"]
    refs = picture_refs(questions, a.get("bonus_unlocked_at"), look == 'cut')
    part = refs[offset:offset + limit]
    sources = {f["id"]: f async for f in files.find({"id": {"$in": list({r["file_id"] for _, _, r, _ in part})}}, {"_id": 0})}
    rendered = await asyncio.gather(*(run_in_threadpool(render_crop, sources[r["file_id"]], r) for _, _, r, _ in part if r["file_id"] in sources), return_exceptions=True)
    # A picture that cannot render is left out; the app then loads it on its own, so one bad crop never blocks the rest.
    found = [(qid, i, b, kind) for (qid, i, _, kind), b in zip([p for p in part if p[2]["file_id"] in sources], rendered) if isinstance(b, bytes)]
    if part and not found:
        raise StorageError("No picture of this part could be read.")
    return Response(assemble(len(refs), found), media_type="application/octet-stream", headers={"Cache-Control": "private, no-store"})


@router.get("/attempts/{id}/assets/links")
async def asset_links(id: str, look: str = Query('', pattern='^(cut)?$'), kind: str = '', picture_format: str = Query('', alias='format'),
                      score_version: str = 'original', u=Depends(current)):
    """The same pictures as /assets/pack, as public links a CDN can cache: {total, limit, cdn, expires_at, parts:[url]}.
    Fetch part k without cookies; it covers pictures k*limit .. k*limit+limit-1 in the /assets/pack format."""
    from .attempt_status import owned_header
    from .media import pack_links
    a = await owned_header(id, u)
    if pilot(u):
        from .media import TAGGED, SOLUTION, WEBP
        pack_id, done, solution = await picture_scope(a, u, kind, score_version)
        if not pack_id:
            raise HTTPException(404, "This paper loads its pictures through /assets/pack.")
        return await pack_links(a, look == 'cut', pack_id, TAGGED | (SOLUTION if solution else 0) | (WEBP if picture_format == 'webp' else 0))
    if a["status"] != "active":
        raise HTTPException(409, "This attempt is no longer active.")
    if not a.get("pack_id"):
        raise HTTPException(404, "This paper loads its pictures through /assets/pack.")
    return await pack_links(a, look == 'cut')


class Visit(BaseModel):
    question_id: str = Field(min_length=36, max_length=36)


@router.post("/attempts/{id}/visit")
async def visit_question(id: str, data: Visit, u=Depends(current)):
    from uuid import UUID
    qid = data.question_id
    try:
        UUID(qid)
    except ValueError:
        raise HTTPException(400, "Unknown question identity.")
    a = await clocked_one(attempts, {"id": id, "user_id": u["id"]}, {"_id": 0, "status": 1, "deadline": 1, "visited": 1, "ready_until": 1, f"response_schema.{qid}": 1, "questions.id": 1})
    if not a:
        raise HTTPException(404, "Attempt not found.")
    if a["status"] != "active" or (a["deadline"] and a['_database_now'] >= a["deadline"]):
        if a["status"] == "active":
            await finalize(id, "time_limit")
        raise HTTPException(409, "The attempt has ended.")
    if a.get("ready_until", 0) > a['_database_now']:
        raise HTTPException(409, "Your paper opens in a few seconds.", headers={"Retry-After": "2"})
    if qid not in a.get("response_schema", {}) and not any(q["id"] == qid for q in a.get("questions", [])):
        raise HTTPException(400, "Unknown question identity.")
    t = {"$divide": [{"$toLong": "$$NOW"}, 1000]}
    updated = await attempts.find_one_and_update({"id": id, "user_id": u["id"], "status": "active", "$expr": {"$or": [{"$eq": ["$deadline", 0]}, {"$gt": ["$deadline", t]}]}}, {"$addToSet": {"visited": qid}}, projection={"_id": 0, "visited": 1, "deadline": 1}, return_document=ReturnDocument.AFTER)
    if not updated:
        raise HTTPException(409, "The attempt has ended.")
    return {**updated, "server_now": a['_database_now']}


class BonusEntry(BaseModel):
    id: str
    bonus_unlocked_at: float
    server_now: float


@router.post("/attempts/{id}/bonus", response_model=BonusEntry)
async def unlock_bonus(id: str, u=Depends(current)):
    a = await clocked_one(attempts, {"id": id, "user_id": u["id"]}, {"_id": 0, "status": 1, "deadline": 1, "rules": 1, "answers": 1,
                                "response_schema": 1, "server_seq": 1, "bonus_unlocked_at": 1})
    if not a:
        raise HTTPException(404, "Attempt not found.")
    if not (a.get("rules") or {}).get("bonus_rule"):
        raise HTTPException(400, "This test has no bonus section.")
    if a.get("bonus_unlocked_at"):
        return {"id": id, "bonus_unlocked_at": a["bonus_unlocked_at"], "server_now": a['_database_now']}
    if a["status"] != "active" or (a["deadline"] and a['_database_now'] >= a["deadline"]):
        if a["status"] == "active":
            await finalize(id, "time_limit")
        raise HTTPException(409, "The attempt has ended.")
    main = [qid for qid, s in a.get("response_schema", {}).items() if not s.get("bonus")]
    missing = sum(not str(a.get("answers", {}).get(qid, {}).get("normalized_value", "")).strip() for qid in main)
    if missing:
        raise HTTPException(409, f"Answer all {len(main)} main questions first. {missing} still unanswered.")
    t = {"$divide": [{"$toLong": "$$NOW"}, 1000]}
    # server_seq CAS: no main answer may change between the completeness check and the lock.
    updated = await attempts.find_one_and_update(
        {"id": id, "user_id": u["id"], "status": "active", "bonus_unlocked_at": {"$exists": False},
         "server_seq": a.get("server_seq", 0), "$expr": {"$or": [{"$eq": ["$deadline", 0]}, {"$gt": ["$deadline", t]}]}},
        [{"$set": {"bonus_unlocked_at": t}}], projection={"_id": 0, "bonus_unlocked_at": 1}, return_document=ReturnDocument.AFTER)
    if not updated:
        raise HTTPException(409, "Your answers changed or time ended. Reload and try again.")
    await audit(u["id"], "Bonus section entered", id, "Main answers locked")
    return {"id": id, "bonus_unlocked_at": updated["bonus_unlocked_at"], "server_now": updated["bonus_unlocked_at"]}


class SubmissionReceipt(BaseModel):
    id: str
    receipt: str
    status: str
    submitted_at: float
    sealed_seq: int = 0
    grading_status: str
    command_state: str = "applied"


class SubmitBody(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    timeline: Batch | None = None  # the last time events ride on the submit
    auto: bool = False  # an automatic submit at 00:00 (apps): refused with the new end time while the paper's time is not up
    manual: bool = False  # the student's own Submit press (website, new app): never taken for an old phone counting to an old end time


@router.post("/attempts/{id}/submit", response_model=SubmissionReceipt)
async def submit(id: str, bg: BackgroundTasks, response: Response, request: Request, data: SubmitBody | None = None, u=Depends(current)):
    from .phone import record_surface
    await record_surface(request, id, u['id'], 'surface_submit')   # Phase 107 C: additive, X-JL-Surface only
    h = await clocked_one(attempts, {"id": id, "user_id": u["id"]}, {"_id": 0, "status": 1, "deadline": 1, "live_solution.past_deadlines": 1})
    if h and h["status"] == "active" and h.get("deadline") and h["deadline"] - h["_database_now"] > 1:
        t0 = h["_database_now"]
        stale = not (data and data.manual) and any(p - 5 <= t0 <= p + 45 for p in (h.get("live_solution") or {}).get("past_deadlines") or [])   # an old phone counting to an old end time
        if (data and data.auto) or stale:
            from .solution_rules import refuse
            refuse('not_yet_ended', deadline=h['deadline'], server_now=t0)
    timeline = data.timeline if data else None
    cursor = None
    if timeline:
        from .timeline import HEADER as TIME_HEADER, accept
        a = await clocked_one(attempts, {"id": id, "user_id": u["id"]}, TIME_HEADER)
        if a:
            try:
                cursor = await accept(id, u["id"], timeline, a, a["_database_now"])
            except Exception:
                cursor = None  # the submit itself never waits on the time record
    else:
        a = await attempts.find_one({"id": id, "user_id": u["id"]}, {"_id": 0, "id": 1})
    if not a:
        raise HTTPException(404, "Attempt not found.")
    from .attempt_status import HEADER
    a = await finalize(id, projection={**HEADER, "exam": 1, "mode": 1})
    if a.get("status") == "completed":
        from .jl_track import track_server
        track_server('attempt_submitted', u['id'], {'set_id': a.get('set_id'), 'exam': a.get('exam'), 'mode': a.get('mode')}, key=id)
    # Dispatch is best effort; the seal/outbox survives a failure here.
    try:
        await ensure_grade(a, bg)
    except Exception:
        import logging
        logging.getLogger(__name__).error("Grade dispatch delayed; durable outbox retained")
    grading = a.get("grading_status", "ready" if a.get("summary") else "queued")
    receipt = {"id": id, "receipt": a["receipt"], "status": a["status"], "submitted_at": a["submitted_at"], "sealed_seq": a.get("sealed_seq", 0), "grading_status": grading}
    headers = {"Location": f"/api/attempts/{id}/results", "Retry-After": "2"}
    if timeline:
        return EnvelopeResponse({**SubmissionReceipt(**receipt).model_dump(), "timeline_cursor": cursor}, status_code=200 if grading == "ready" else 202, headers=headers)
    response.status_code = 200 if grading == "ready" else 202
    response.headers.update(headers)
    return receipt


@router.get("/attempts/{id}/results")
async def results(id: str, bg: BackgroundTasks, request: Request, score_version: str = "latest", u=Depends(current), confidence_threshold: float = 0.2, view: str = ''):
    if not 0 <= confidence_threshold <= 1:
        raise HTTPException(422, 'Confidence threshold must be between 0 and 1.')
    from .corrections import with_grade

    a = await expire(await owned(id, u))
    t = a.get('_database_now', now())
    if a.get('set_deleted'):
        # The owner deleted this test: only the score line is kept.
        return {'id': id, 'title': a['title'], 'exam': a.get('exam'), 'status': 'deleted', 'submitted_at': a.get('submitted_at'),
                'summary': a.get('summary'), 'server_now': t}
    if a['status'] == 'completed' and answers_sealed(a, t):
        # Live exam: score now; answers, solutions and ranks wait until every live student's time is up.
        sealed = {'id': id, 'title': a['title'], 'status': 'embargoed', 'release_at': a['competition_end'], 'receipt': a.get('receipt'), 'server_now': t, 'series_id': a.get('series_id')}
        if a.get('summary') and a.get('grading_status') == 'ready':
            sealed.update(summary=a['summary'], score_released=True)
        else:
            job = await ensure_grade(a, bg)
            sealed.update(summary=None, score_released=True, grading_status=(job or {}).get('status', 'queued'), retry_after_ms=2000)
        return sealed
    if a["status"] == "completed":
        if not a.get("ledger"):
            job = await ensure_grade(a, bg)
            key_fix = (job or {}).get("status") == "failed" and any(x in (job or {}).get("error", "") for x in ("scoring policy", "no accepted keys", "accepted-answer policy"))
            return EnvelopeResponse({"id": id, "receipt": a.get("receipt"), "status": "grading", "grading_status": (job or {}).get("status", "queued"), **({"grading_reason": "answer_key"} if key_fix else {}), "job_id": (job or {}).get("id"), "retry_after_ms": 2000}, status_code=202, headers={"Retry-After": "2"})
        versions = await db.tejas_score_versions.find({"attempt_id": id, "user_id": u["id"]}, {"_id": 0, "ledger": 0, "pack_id": 0}).sort("created_at", -1).to_list(50)
        if score_version in ('', 'latest'):   # Phase 46 T1: the latest key is the default (corrections.resolve, from the list read once)
            score_version = max(versions, key=lambda v: (v.get('key_version') or 0, v.get('created_at') or ''))['id'] if versions else 'original'
        a = await with_grade(a, score_version)
        from .exam_site import SITE
        if view == 'summary' and a['status'] == 'completed' and SITE.get('result_split') and request.headers.get('x-nl-result') == '1':
            # Phase 95 E (opt-in): the score and subjects first; the full result (questions, analytics, review) is the same URL without view.
            # The summary is the asked version's ledger (as the full result's), not the attempt's latest summary: "original" stays the original.
            return {'id': id, 'title': a.get('title'), 'exam': a.get('exam'), 'status': a['status'], 'receipt': a.get('receipt'),
                    'submitted_at': a.get('submitted_at'), 'series_id': a.get('series_id'), 'summary': a['ledger']['summary'], 'grade_versions': versions,
                    'score_version': a.get('score_version', 'original'), 'change_note': a.get('change_note', 'Original scoring, preserved as submitted.'),
                    'server_now': t, 'view': 'summary'}
    if a["status"] != "completed":
        raise HTTPException(403, "Solutions are released only after submission.")
    result = score_attempt(a)
    await chapter_label(a, result["questions"])   # one chapter, one name, without its number (a label only)
    for q in result["questions"]:
        q["asset_count"] = len(q.get("q_refs", []))
        q["solution_asset_count"] = len(q.get("s_refs", []))
        if q.get('render_mode') == 'written':
            q['asset_labels'] = [r.get('label', '') for r in q.get('q_refs', [])]
        if q.get('render_mode') == 'source':
            if q.get('accessible_text'):
                q['accessible_text'] = without_source(q['accessible_text'])
            q['text'] = '' if q['asset_count'] else q.get('accessible_text', '')
        if q.get('c_refs'):
            q['pieces'] = pieces_of(q)
    if pilot(u):
        await stamp(result["questions"], a, a.get("score_version", "original") != "original")
    from .insights import insights
    from .reviews import states_for, review_summary
    a['review_states'] = await states_for(a)
    a['review_tracking_enabled'] = True
    from .analytics import build_analytics
    from .solution_rules import seen as seen_of
    per, solution_seen = seen_of(a)
    locked = set((a.get('live_solution') or {}).get('locked') or [])
    for q in result['questions']:
        q['solution_seen_in_test'] = q['id'] in locked
        q['solution_seen_seconds'] = per.get(q['id'], 0)
    mock_card = None
    if a.get('test_kind') == 'misfire':
        from .misfire_mock import card
        mock_card = await card(a, result['questions'])
    return {
        **attempt_view(a),
        **result,
        'analytics': build_analytics(a, result, confidence_threshold),
        'review': review_summary(a, result['questions']),
        'insights': insights(result),
        "grade_versions": versions,
        "score_version": a.get("score_version", "original"),
        "change_note": a.get(
            "change_note", "Original scoring, preserved as submitted."
        ),
        "report_allowed": a.get("report_allowed", False),
        "attribution": a.get("attribution", ""),
        'solution_seen': solution_seen,
        **({'misfire': mock_card} if mock_card else {}),
    }


@router.get("/attempts/{id}/questions/{qid}/asset/{kind}/{index}")
async def asset(
    id: str,
    qid: str,
    kind: str,
    index: int,
    request: Request,
    score_version: str = "original",
    picture_format: str = Query('', alias='format'),
    u=Depends(current),
):
    from .attempt_status import owned_header
    from .packs import question
    a = await owned_header(id, u)
    from .solution_rules import active as sheet_open
    o = sheet_open(a.get('live_solution'), a['_database_now']) if a['status'] == 'active' else None
    live = a['status'] == 'active' and (bool(o and o['qid'] == qid) or a.get('mode') == 'preview')   # its sheet is open in the paper
    if live and a.get('mode') != 'preview':   # the owner may have switched Solution off since: no more pictures from that sheet
        from .solution_rules import offer
        k = await attempts.find_one({'id': id, 'user_id': u['id']}, {'_id': 0, 'exam': 1, 'rules': 1, 'mode': 1, 'test_kind': 1, 'series_id': 1,
                                                                  'test_pass': 1, 'competition_end': 1})
        live = (await offer(k or {}, u['id']))[0]
    if kind not in ['question', 'solution', 'piece'] or kind == 'solution' and not live and (a['status'] != 'completed' or answers_sealed(a, a['_database_now'])):
        raise HTTPException(403, 'Solution assets remain private until submission.')
    pack_id = a.get('pack_id')
    if a['status'] == 'completed' and score_version and score_version != 'original':
        grade = await db.tejas_score_versions.find_one({'id': score_version, 'attempt_id': id, 'user_id': u['id']}, {'_id': 0, 'pack_id': 1})
        if not grade:
            raise HTTPException(404, 'This score version is not available for this attempt.')
        pack_id = grade['pack_id']
    if pack_id:
        q = await question(pack_id, qid)
    else:
        legacy = await attempts.find_one({'id': id, 'user_id': u['id']}, {'_id': 0, 'questions': {'$elemMatch': {'id': qid}}})
        q = next(iter((legacy or {}).get('questions', [])), None)
    if not q or (a['status'] == 'active' and q.get('bonus') and not a.get('bonus_unlocked_at')):
        raise HTTPException(404, 'Question not found.')
    refs = q.get({"question": "q_refs", "piece": "c_refs"}.get(kind, "s_refs"), [])
    if not 0 <= index < len(refs):
        raise HTTPException(404, "Asset not found.")
    f = await get(files, refs[index]["file_id"])
    if pilot(u):
        return await picture_answer(request, f, refs[index], picture_format == "webp")
    return Response(
        await run_in_threadpool(render_crop, f, refs[index]), media_type="image/png",
        headers={"Cache-Control": "private, no-store"},
    )


class SolutionConsulted(BaseModel):
    question_id: str
    recorded: bool


@router.post('/attempts/{id}/questions/{qid}/solution-open', response_model=SolutionConsulted)
async def solution_consulted(id: str, qid: str, u=Depends(current)):
    a = await owned(id, u)
    if a['status'] != 'completed' or answers_sealed(a, a.get('_database_now', now())):
        raise HTTPException(403, 'Solutions are not released for this attempt yet.')
    if not any(q['id'] == qid for q in a['questions']):
        raise HTTPException(404, 'Question not found.')
    await attempts.update_one({'id':id,'user_id':u['id'],'status':'completed'}, {'$addToSet':{'review_solution_opened':qid}})
    if a.get('solution_events_version') != 1:
        return SolutionConsulted(question_id=qid, recorded=False)
    await attempts.update_one({'id':id,'user_id':u['id'],'status':'completed'}, {'$addToSet':{'solution_opened':qid}})
    return SolutionConsulted(question_id=qid, recorded=True)


@router.post("/attempts/{id}/retry")
async def retry(id: str, data: dict, u=Depends(current)):
    from .corrections import with_grade

    a = await expire(await owned(id, u))
    if answers_sealed(a, a.get('_database_now', now())):
        raise HTTPException(403, 'Revision attempts unlock when the competition window closes.')
    if a["status"] == "completed" and not a.get("ledger"):
        raise HTTPException(409, "Your answers are sealed. Wait for grading before starting a retry.", headers={"Retry-After": "2"})
    if a["status"] == "completed":
        a = await with_grade(a, data.get("score_version"))
    if a["status"] != "completed":
        raise HTTPException(400, "Complete the original attempt first.")
    qs = [
        q
        for q in score_attempt(a)["questions"]
        if q["outcome"] in ["incorrect", "skipped"]
    ]
    if not qs:
        raise HTTPException(
            400, "There are no incorrect or skipped questions to retry."
        )
    start_key = str(data.get("start_key", ""))
    if not 8 <= len(start_key) <= 100:
        raise HTTPException(400, "A retry request identifier of 8–100 characters is required.")
    retry_hash = fingerprint({"operation": "retry", "parent_attempt": id, "score_version": data.get("score_version") or "original"})
    started = a.get('_database_now') or now()
    existing = await attempts.find_one({"$or": [{"user_id": u["id"], "start_key": start_key}, {"user_id": u["id"], "start_request_keys": start_key}]}, {"id": 1, "parent_attempt": 1, "retry_fingerprint": 1})
    if existing:
        if existing.get("parent_attempt") != id or (existing.get("retry_fingerprint") and existing["retry_fingerprint"] != retry_hash):
            raise HTTPException(409, "This retry identifier belongs to a different request.")
        return {"id": existing["id"]}
    active = await attempts.find_one(
        {"user_id": u["id"], "set_id": a["set_id"], "mode": "retry", "status": "active"}
    )
    if active:
        if active.get("parent_attempt") != id or (active.get("retry_fingerprint") and active["retry_fingerprint"] != retry_hash):
            raise HTTPException(409, "Finish your existing revision attempt before starting a different one.")
        from .idempotency import bind_retry_alias
        await bind_retry_alias(active, start_key, retry_hash)
        return {"id": active["id"]}
    a.update(
        {
            "id": uid(),
            "title": a["title"] + " — Mistake retry",
            "parent_attempt": id,
            "start_key": start_key,
            "retry_fingerprint": retry_hash,
            "server_seq": 0,
            "command_count": 0,
            "questions": qs,
            "rules": {k: v for k, v in {**a["rules"], "minutes": 0}.items() if k != "bonus_rule"},
            "mode": "retry",
            "status": "active",
            "answers": {},
            'first_answers': {},
            'answer_history_version': 1,
            'solution_events_version': 1,
            'solution_opened': [],
            "started_at": started,
            "deadline": 0,
        }
    )
    for k in [
        "_id",
        "summary",
        "submitted_at",
        "receipt",
        "reason",
        "ledger",
        "score_version",
        "change_note",
        "visited",
        "start_fingerprint",
        "start_request_keys",
        "start_receipts",
        "grading_status",
        "sealed_at",
        "sealed_seq",
        "command_receipts",
        'confidence_changed_questions',
        'review_states',
        'review_tracking_enabled',
        'review_solution_opened',
        'competition_end',
        'competition_ranked',
        'bonus_unlocked_at',
        'series_id',
        'series_date',
        'live_solution',   # a retry starts with no solution seen, nothing locked, no time used
    ]:
        a.pop(k, None)
    a['start_request_keys'] = [start_key]
    a['retry_receipts'] = {fingerprint(start_key): retry_hash}
    a["visited"] = []
    a["profile"] = await seal_profile(
        {
            "exam": a["exam"],
            "year": a.get("profile", {}).get("year", ""),
            "source": "Untimed revision of an existing attempt; repeated exposure, not a readiness estimate.",
            "rules": a["rules"],
            "questions": qs,
        }
    )
    try:
        await insert_attempt(a)
    except DuplicateKeyError:
        a = await attempts.find_one(
            {"user_id": u["id"], "$or": [
                {"start_key": start_key},
                {"start_request_keys": start_key},
                {"set_id": a["set_id"], "mode": "retry", "status": "active"},
            ]}, {"_id": 0, "id": 1, "parent_attempt": 1, "retry_fingerprint": 1},
        )
        if not a or a.get("parent_attempt") != id or a.get("retry_fingerprint") != retry_hash:
            raise HTTPException(409, "A different start or revision request already used this identifier.")
        from .idempotency import bind_retry_alias
        await bind_retry_alias(a, start_key, retry_hash)
    await audit(
        u["id"],
        "Mistake retry started",
        a["id"],
        f"Original {id}; untimed; repeated exposure",
    )
    return {"id": a["id"]}


@router.post("/attempts/{id}/report")
async def report(id: str, bg: BackgroundTasks, data: dict, u=Depends(current)):
    from .corrections import with_grade

    a = await expire(await owned(id, u))
    if answers_sealed(a, a.get('_database_now', now())):
        raise HTTPException(403, 'Reports unlock when the competition window closes.')
    from .corrections import resolve
    version = await resolve(a, str(data.get("score_version") or "latest"))
    if a["status"] == "completed" and not a.get("ledger"):
        await ensure_grade(a, bg)
        raise HTTPException(409, "Your answers are sealed. The report becomes available after grading.", headers={"Retry-After": "2"})
    if a["status"] == "completed":
        a = await with_grade(a, version)
    if a["status"] != "completed":
        raise HTTPException(403, "Submit before generating your report.")
    if not a.get("report_allowed"):
        raise HTTPException(
            403,
            "Personal report redistribution rights have not been confirmed for this source.",
        )
    from .jobs import enqueue, run_job

    j = await enqueue(
        "report", u["id"], a["set_id"], {"attempt_id": id, "score_version": version, "template_version": "jeemains-ai-v1"}
    )
    bg.add_task(run_job, j["id"])
    return j
