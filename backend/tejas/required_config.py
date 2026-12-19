"""Settings the server cannot run without: a missing or empty one stops the start with one line naming it (never a default)."""
import os
import sys
from urllib.parse import urlsplit

REQUIRED = ('MONGO_URL', 'DB_NAME', 'JWT_SECRET', 'WEBHOOK_CRON_SECRET', 'ADMIN_EMAIL', 'ADMIN_PASSWORD', 'FRONTEND_URL')


def missing(env=os.environ):
    return [n for n in REQUIRED if not (env.get(n) or '').strip()]


def bucket_problem(env=os.environ):
    """Supabase on (URL set) needs its own SUPABASE_BUCKET; a JeeLive bucket is refused unless this site is JeeLive itself."""
    if not (env.get('SUPABASE_URL') or '').strip():
        return None
    from .exam_profile import profile
    if profile().get('witcircle'):   # Phase 114 REQ-781/782: NeetLive never refuses to start over Supabase; Emergent is used and the Storage card says why
        return None
    b = (env.get('SUPABASE_BUCKET') or '').strip().lower()
    if not b:
        return 'required setting SUPABASE_BUCKET is missing or empty (Supabase is set)'
    own = (urlsplit(env.get('FRONTEND_URL') or '').hostname or '').removeprefix('www.')
    if b.startswith('jeelive') and b != 'jeelive-' + own.replace('.', '-'):  # only a site's own derived name may start with jeelive
        return 'SUPABASE_BUCKET names a JeeLive bucket; set this site\'s own bucket'
    return None


def refuse_start_if_missing():
    gone = missing()
    bad = bucket_problem()
    if bad and not gone:
        sys.stderr.write(f'START REFUSED: {bad}\n')
        sys.stderr.flush()
        os._exit(1)
    if gone:
        sys.stderr.write(f"START REFUSED: required setting {', '.join(gone)} is missing or empty\n")
        sys.stderr.flush()
        os._exit(1)
