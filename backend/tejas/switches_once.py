"""Plan (10 Dec 2026) Phase 1, pocket 3: the switches the owner asked to be On after this deployment go On once, the first time a server
starts with this code; recorded in tejas_migrations and never again, so an Off the owner sets later stays Off. Run Your Institute for
everyone with every part; "Naya Matched students ko" (its own five checks still guard every shift); "Sirf mera hal dikhao" (the AI's
solution stays saved, only hidden where the owner's own is there). Limits stay as they are. "AI wale level aur tags students ko" waits
for the whole reading to finish (yaad_auto turns it On once)."""
import logging

from .db import audit, db, now
from .institute import inst_store as IS

log = logging.getLogger(__name__)
DONE = 'switches-on-2026-12'
ACTOR = 'deploy'


async def apply_once():
    if await db.tejas_migrations.find_one({'_id': DONE, 'state': 'done'}, {'_id': 1}):
        return False
    t = now()
    await IS.flags.update_one({'_id': IS.FLAG}, {'$set': {'mode': 'all', **{f'parts.{k}': True for k in IS.PARTS}, 'by': ACTOR, 'at': t}}, upsert=True)
    IS.forget()
    await db.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'auto_publish': True, 'auto_at': t, 'auto_by': ACTOR}}, upsert=True)
    await db.tejas_site_flags.update_one({'_id': 'one_solution'}, {'$set': {'on': True, 'at': t, 'by': ACTOR}}, upsert=True)
    await audit(ACTOR, 'Institutes settings', 'institutes', 'mode=all, every part On (once, at deployment)')
    await audit(ACTOR, 'Matched auto publish', 'yaad', 'on=True (once, at deployment)')
    await audit(ACTOR, 'One solution switch', 'one_solution', 'on=True (once, at deployment)')
    await db.tejas_migrations.update_one({'_id': DONE}, {'$set': {'state': 'done', 'finished_at': now(), 'parts': sorted(IS.PARTS)}}, upsert=True)
    log.info('deployment switches turned On once: institutes (all parts), new Matched for students, the owner\'s own solution only')
    return True
