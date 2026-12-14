"""TEST-ONLY (NeetLive Phase 75): run a pure JeeLive suite (one that does not use the isolated harness) under the JeeLive profile
(the MACHINE default, as when assets/exams/site.json is absent). Use: python tests/jee_site_run.py tests/exam_pack_check.py"""
import os
import runpy
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tejas.exam_site as E  # noqa: E402

E.SITE.clear()
E.SITE.update(E.load('/nonexistent/site.json'))
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
