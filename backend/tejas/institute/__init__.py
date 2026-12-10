"""Run Your Institute (JeeLive Coaching): a free workspace for coaching institutes, in small separate pockets.
Each pocket is one module here; this file only lists them, so adding a pocket never touches another one or JeeLive's own modules."""
from . import inst_admin, inst_bank, inst_build, inst_calendar, inst_core, inst_courses, inst_cover, inst_drive, inst_fees, inst_fees_pdf, inst_followup, inst_homework, inst_makeup, inst_notices, inst_offline, inst_online, inst_papers, inst_parents, inst_pdf, inst_people, inst_print, inst_public, inst_reports, inst_setup, inst_timetable, inst_today, inst_work, inst_workload
from . import inst_watch
from . import inst_store

MODULES = (inst_core, inst_admin, inst_setup, inst_people, inst_timetable, inst_cover, inst_notices, inst_today, inst_drive, inst_papers, inst_pdf, inst_bank, inst_build, inst_print, inst_parents, inst_followup, inst_fees, inst_fees_pdf, inst_work, inst_homework, inst_offline, inst_makeup, inst_reports, inst_public, inst_workload, inst_calendar, inst_online, inst_courses, inst_watch)
routers = [m.router for m in MODULES] + [inst_core.media, inst_people.entry, inst_parents.entry, inst_followup.cron]
CONTRACTS = {k: v for m in MODULES for k, v in m.CONTRACTS.items()}
MODELS = {k: v for m in MODULES for k, v in m.MODELS.items()}
UPLOADS = ('inst_core.upload_logo', 'inst_people.import_preview', 'inst_drive.put_part', 'inst_papers.upload_photo', 'inst_homework.put_part', 'inst_offline.sheet')
LIMITS = {k: v for m in MODULES for k, v in getattr(m, 'LIMITS', {}).items()}


async def indexes():
    await inst_store.indexes()
    for m in MODULES:
        if hasattr(m, 'indexes'):
            await m.indexes()


__all__ = ['CONTRACTS', 'LIMITS', 'MODELS', 'UPLOADS', 'indexes', 'routers']
