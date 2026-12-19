"""TEST-ONLY Phase 114 (Q-132): runs an older storage suite under the JeeLive profile (the site dict swapped to JEELIVE before the suite
imports anything), to prove JeeLive's storage behaviour (the wait rule, the derived bucket name) is unchanged.
Run: cd /app/backend && python tests/jee_profile_run114.py tests/storage_dual216.py   (SUPABASE_* and STORAGE_ROOT are cleared here)"""
import runpy, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import os  # noqa: E402
for k in [k for k in os.environ if k.startswith('SUPABASE_')] + ['STORAGE_ROOT']:   # JeeLive runs without this pod's NeetLive storage settings
    os.environ.pop(k, None)
from tejas import exam_site as ES  # noqa: E402
ES.SITE.clear(); ES.SITE.update(ES.JEELIVE)
target = sys.argv[1]
sys.argv = [target] + sys.argv[2:]
runpy.run_path(target, run_name='__main__')
