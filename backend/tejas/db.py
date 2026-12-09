import logging, os, time, uuid
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection, AsyncIOMotorDatabase
from fastapi import HTTPException
from pymongo.errors import PyMongoError
from .runtime import DB_POOL, DB_WAIT_MS
from pymongo.write_concern import WriteConcern

client = AsyncIOMotorClient(
    os.environ["MONGO_URL"], maxPoolSize=DB_POOL, minPoolSize=0,
    maxConnecting=2, waitQueueTimeoutMS=DB_WAIT_MS,
    serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=15000,
    tz_aware=True,
)
# A requested acknowledgement policy, NOT proof of replicated/multi-AZ durability.
# The preview is standalone; quorum/failover qualification remains a release gate.
db = client.get_database(os.environ["DB_NAME"], write_concern=WriteConcern(w="majority", j=True, wtimeout=5000))
users = db.tejas_users
sessions = db.tejas_sessions
sets = db.tejas_sets
attempts = db.tejas_attempts
files = db.tejas_files
jobs = db.tejas_jobs
audits = db.tejas_audits


def uid():
    return str(uuid.uuid4())


def now():
    return time.time()


def clean(v):
    if isinstance(v, dict):
        return {k: clean(x) for k, x in v.items() if k != "_id"}
    if isinstance(v, list):
        return [clean(x) for x in v]
    if isinstance(v, datetime):
        return v.isoformat()
    return v


async def get(coll, id):
    projection = {"_id": 0}
    if coll.name == "tejas_attempts":
        projection.update({"command_receipts": 0, "response_schema": 0})
    if coll.name == "tejas_sets":
        projection["questions.ai_solution"] = 0  # owner-side AI tags are read only by the solutions/review routes
    if coll.name == 'tejas_attempts':
        from .canonical import clocked_one
        d = await clocked_one(coll, {'id': id}, projection)
    else:
        d = await coll.find_one({"id": id}, projection)
    if not d:
        raise HTTPException(404, "This item is unavailable or does not exist.")
    if coll.name == "tejas_attempts" and d.get("pack_id"):
        from .packs import hydrate

        d = await hydrate(d)
    if coll.name == "tejas_attempts" and d.get("status") == "completed":
        ledger = await db.tejas_ledgers.find_one({"id": id}, {"_id": 0})
        if ledger:
            d["ledger"] = ledger
            from .canonical import verify_ledger
            verify_ledger(d)
    return d


async def audit(actor, action, resource, detail=""):
    await audits.insert_one(
        {
            "id": uid(),
            "actor": actor,
            "action": action,
            "resource": resource,
            "detail": detail[:2000],
            "at": now(),
        }
    )


INDEX_PROBLEMS = []


class SafeIndexes:
    """Index builds never stop the server from starting. A failed one is logged and shown in the nightly data check."""
    def __init__(self, target):
        self._t = target

    def __getattr__(self, name):
        value = getattr(self._t, name)
        return SafeIndexes(value) if isinstance(value, (AsyncIOMotorCollection, AsyncIOMotorDatabase)) else value

    def __getitem__(self, name):
        return SafeIndexes(self._t[name])

    async def create_index(self, keys, **options):
        try:
            return await self._t.create_index(keys, **options)
        except PyMongoError as e:
            INDEX_PROBLEMS.append({'collection': self._t.name, 'keys': str(keys), 'error': type(e).__name__, 'detail': str(e)[:200]})
            logging.getLogger(__name__).error('Index on %s %s was not built: %s', self._t.name, keys, e)


async def indexes():
    g = globals()
    db, users, sessions, sets, attempts, files, jobs, audits = (SafeIndexes(g[n]) for n in ('db', 'users', 'sessions', 'sets', 'attempts', 'files', 'jobs', 'audits'))
    await db.tejas_books.create_index([('owner_id', 1), ('created_at', -1)])
    await db.tejas_guides.create_index([('status', 1), ('deleted_at', 1), ('published_at', -1)])
    await db.tejas_step_hangs.create_index('at')
    await db.tejas_choice_papers.create_index('id', unique=True)
    await db.tejas_choice_papers.create_index([('user_id', 1), ('created_at', -1)])
    await db.tejas_choice_papers.create_index([('exam_slug', 1), ('day', 1)])
    await db.tejas_hc_items.create_index([('subject', 1), ('removed', 1), ('position', 1)])
    await db.tejas_hc_items.create_index('import_id')
    await db.tejas_hc_items.create_index('id', unique=True)

    await db.tejas_books.create_index('deleting.at', sparse=True)
    await db.tejas_book_parts.create_index([('book_id', 1), ('number', 1)], unique=True)
    await db.tejas_book_pages.create_index([('book_id', 1), ('number', 1)], unique=True)
    await db.tejas_book_mocks.create_index([('book_id', 1), ('order', 1)])
    await db.tejas_book_cuts.create_index('book_id')
    await db.tejas_book_allowances.create_index([('book_id', 1), ('state', 1), ('created_at', 1)])
    await sets.create_index([('book_import_id', 1), ('mock_number', 1)])
    await sets.create_index('picture_wait.state', sparse=True)  # the few tests that wait for their pictures to be proven
    # One paper per day in each series; several series may share a calendar date.
    if 'series_date_1' in await sets.index_information():
        try:
            await sets.drop_index('series_date_1')
        except Exception:
            pass  # another instance dropped it first
    await sets.create_index([('series_id', 1), ('series_date', 1)], unique=True, name='series_day_unique',
                            partialFilterExpression={'series_date': {'$type': 'string'}})
    await attempts.create_index([('user_id', 1), ('series_id', 1), ('started_at', -1)])
    await db.tejas_solution_opens.create_index([('at', -1)])   # Solution during a paper: the owner's counts
    await db.tejas_solution_opens.create_index([('question_id', 1), ('set_id', 1)])
    for name in ('tejas_smart_imports', 'tejas_smart_papers', 'tejas_smart_questions',
                 'tejas_smart_keys', 'tejas_ai_solutions', 'tejas_ai_settings',
                 'tejas_ai_daily', 'tejas_ai_limits', 'tejas_cohorts', 'tejas_cohort_snapshots',
                 'tejas_cohort_entries'):
        await db[name].create_index('id', unique=True)
    await db.tejas_class_entries.create_index([('cohort_id', 1), ('handle', 1)])
    await db.tejas_class_entries.create_index('attempt_id')
    await db.tejas_class_entries.create_index('user_id')
    await db.tejas_class_entries.create_index([('cohort_id', 1), ('score', -1), ('submitted_at', 1)])
    await db.tejas_learnings.create_index([('user_id', 1), ('submitted_at', -1)])
    await db.tejas_phone_profiles.create_index('display_key', sparse=True)
    await db.tejas_phone_profiles.create_index('purge_after', sparse=True, name='account_purge_due')
    await db.tejas_analysis.create_index('attempt_id')
    await db.tejas_analysis.create_index('user_id')
    await db.tejas_analysis.create_index('expires_at', expireAfterSeconds=0)
    await db.tejas_attempt_timeline.create_index('user_id')
    await db.tejas_saved_tests.create_index([('user_id', 1), ('set_id', 1)], unique=True)
    await db.tejas_saved_tests.create_index([('user_id', 1), ('saved_at', -1)])
    await attempts.create_index([('user_id', 1), ('exam', 1), ('mode', 1), ('status', 1), ('submitted_at', -1)])
    await db.tejas_question_reports.create_index([('set_id', 1), ('version', 1), ('question_id', 1), ('source_hash', 1)])
    await db.tejas_manual_solves.create_index([('trigger', 1), ('state', 1), ('lease_until', 1)])
    await db.tejas_manual_solves.create_index('set_id')
    await db.tejas_question_reports.create_index([('user_id', 1), ('attempt_id', 1)])
    await db.tejas_question_reports.create_index([('status', 1), ('created_at', -1)])
    await db.tejas_smart_imports.create_index('request_key', unique=True)
    await db.tejas_smart_imports.create_index([('owner_id', 1), ('created_at', -1)])
    await db.tejas_smart_papers.create_index([('import_id', 1), ('created_at', 1)])
    await db.tejas_smart_questions.create_index([('paper_id', 1), ('source_page', 1), ('original_number', 1)])
    await db.tejas_smart_questions.create_index([('import_id', 1), ('source_page', -1)])
    await db.tejas_ai_solutions.create_index([('auto_import_id', 1), ('state', 1)])
    await db.tejas_ai_limits.create_index('expires_at', expireAfterSeconds=0)
    await db.tejas_ai_daily.create_index('expires_at', expireAfterSeconds=0)
    await db.tejas_cohort_entries.create_index([('cohort_id', 1), ('user_id', 1)], unique=True)
    await db.tejas_cohort_entries.create_index([('cohort_id', 1), ('score', -1)])
    await attempts.create_index([('set_id', 1), ('version', 1), ('status', 1), ('mode', 1), ('cohort_indexed', 1), ('submitted_at', 1), ('id', 1)])
    await db.tejas_chapter_books.create_index('id', unique=True)
    await db.tejas_chapter_uploads.create_index('id', unique=True)
    await sets.create_index([('chapter_book_id',1),('chapter_number',1)])
    await db.tejas_reviews.create_index('id', unique=True)
    await db.tejas_reviews.create_index([('user_id',1),('attempt_id',1),('score_version',1)])
    await db.tejas_imports.create_index('id', unique=True)
    await db.tejas_imports.create_index([('created_at', -1)])
    await attempts.create_index([('set_id',1),('mode',1),('competition_ranked',1),('summary.score',-1)])
    await db.tejas_phone_profiles.create_index("id", unique=True)
    await db.tejas_phone_profiles.create_index("phone", unique=True)
    # speed plan (5 Dec): test_accounts.ids() reads only the handful of test accounts, not every student's profile
    await db.tejas_phone_profiles.create_index('test_account', name='test_accounts_only', partialFilterExpression={'test_account': True})
    await db.tejas_phone_limits.create_index("expires_at", expireAfterSeconds=0)
    for c in [
        users,
        sessions,
        sets,
        attempts,
        files,
        jobs,
        audits,
        db.tejas_ledgers,
        db.tejas_score_versions,
    ]:
        await c.create_index("id", unique=True)
    await users.create_index("email", unique=True)
    await sessions.create_index("expires_at", expireAfterSeconds=0)
    await sets.create_index([("status", 1), ("exam", 1)])
    await attempts.create_index([("user_id", 1), ("started_at", -1)])
    await attempts.create_index([('user_id', 1), ('mode', 1), ('set_id', 1), ('started_at', -1), ('id', -1)], name='chapter_attempt_latest')
    await attempts.create_index([('user_id', 1), ('exam', 1), ('started_at', -1), ('id', -1)], name='exam_attempt_history')
    await attempts.create_index([("user_id", 1), ("start_key", 1)], unique=True)
    await attempts.create_index([("user_id", 1), ("start_request_keys", 1)], unique=True, partialFilterExpression={"start_request_keys": {"$exists": True}})
    await attempts.create_index(
        [("user_id", 1), ("set_id", 1), ("mode", 1)],
        unique=True,
        partialFilterExpression={"status": "active"},
    )
    await attempts.create_index([("status", 1), ("deadline", 1)])
    await sets.create_index(
        [("status", 1), ("audience", 1), ("exam", 1), ("created_at", -1)]
    )
    await db.tejas_preflight.create_index([("user_id", 1), ("set_id", 1)], unique=True)
    await db.tejas_misfires.create_index([('user_id', 1), ('status', 1), ('at', -1), ('number', 1)])
    await db.tejas_misfires.create_index([('user_id', 1), ('subject', 1), ('status', 1)])
    await db.tejas_chapter_stats.create_index([('user_id', 1), ('at', 1)])
    await db.tejas_misfire_sync.create_index([('user_id', 1)])
    # CEO dashboard: day ranges over sign-ups and tests, the usage log and Mission contacts.
    await attempts.create_index('started_at', name='ceo_started')
    await attempts.create_index('submitted_at', name='ceo_submitted')
    await db.tejas_phone_profiles.create_index('created_at', name='ceo_signed_up')
    await db.tejas_phone_profiles.create_index('last_active_at', name='ceo_active', sparse=True)
    await db.tejas_events.create_index('id', unique=True)
    await db.tejas_events.create_index([('at', 1), ('name', 1)])
    await db.tejas_events.create_index([('user_id', 1), ('at', -1)])
    await db.tejas_events.create_index('expires_at', expireAfterSeconds=0)
    await db.tejas_invite_contacts.create_index('id', unique=True)
    await db.tejas_invite_contacts.create_index([('user_id', 1), ('phone', 1)], unique=True)
    await db.tejas_invite_contacts.create_index([('at', -1)])
    await db.tejas_invite_contacts.create_index('phone')
    # JLive Command feed: one AITS day's live attempts, the access log (kept 180 days), report fingerprints and prepare jobs.
    await attempts.create_index([('series_id', 1), ('series_date', 1), ('mode', 1), ('started_at', -1)], name='ceo_feed_day')
    await db.tejas_ceo_feed_log.create_index([('at', -1)])
    await db.tejas_ceo_feed_log.create_index('expires_at', expireAfterSeconds=0)
    await db.tejas_report_files.create_index([('attempt_id', 1), ('version', 1), ('first_at', -1)])

    await db.tejas_rf_codes.create_index('expires_at', expireAfterSeconds=0)   # Rapid Fire one-time codes: 60 s
    await db.tejas_rf_links.create_index('sid')
    await db.tejas_rf_links.create_index('user_id')
    await db.tejas_rf_links.create_index('expires_at', expireAfterSeconds=0)   # a day after its website session runs out

    await jobs.create_index([("status", 1), ("lease_until", 1)])
    await audits.create_index([("resource", 1), ("at", -1)])
    await db.tejas_login_limits.create_index("expires_at", expireAfterSeconds=0)
    await db.tejas_score_versions.create_index(
        [("attempt_id", 1), ("user_id", 1), ("created_at", -1)]
    )
    await attempts.create_index([("set_id", 1), ("status", 1), ("version", 1)])
    await jobs.create_index([("set_id", 1), ("created_at", -1)])
    await files.create_index([("set_id", 1), ("created_at", -1)])

    await attempts.create_index([("status", 1), ("grading_status", 1), ("submitted_at", 1)])
    await attempts.create_index([('set_id', 1), ('mode', 1), ('competition_ranked', 1), ('status', 1), ('grading_status', 1), ('summary.score', -1), ('id', 1)], name='competition_rank')
    await attempts.create_index([('set_id', 1), ('mode', 1), ('status', 1), ('grading_status', 1), ('summary.score', -1)], name='series_day_rank')
    await attempts.create_index([('series_id', 1), ('mode', 1), ('status', 1), ('grading_status', 1), ('competition_end', 1)], name='series_board_count')
    await db.tejas_series_board.create_index([('gen', 1), ('total', -1), ('last_at', 1), ('_id', 1)], name='series_board_order')
    await db.tejas_series_board.create_index([('gen', 1), ('handle', 1)], name='series_board_handle')
    await attempts.create_index([('set_id', 1), ('version', 1), ('status', 1), ('grading_status', 1)], name='set_grading_backlog')
    await db.tejas_integrity_archive.create_index([('kind', 1), ('archived_at', -1)])
    await sets.create_index([('test_kind', 1), ('status', 1), ('pyq_date', -1), ('pyq_shift', 1)], name='pyq_date_catalogue')
    await jobs.create_index([('kind', 1), ('status', 1), ('created_at', 1)], name='job_lane_fifo')
    await jobs.create_index([("kind", 1), ("status", 1), ("next_run_at", 1), ("created_at", 1)])
    await attempts.create_index([('user_id', 1), ('status', 1), ('submitted_at', -1)], name='own_released_history')
    await db.tejas_question_records.create_index([('exam_slug', 1), ('state', 1), ('mock', 1), ('q', 1)], name='question_record_state')
    await db.tejas_question_records.create_index([('qids', 1)], name='question_record_by_question')
    await db.tejas_question_records.create_index([('seen', 1)], name='question_record_by_seen')
