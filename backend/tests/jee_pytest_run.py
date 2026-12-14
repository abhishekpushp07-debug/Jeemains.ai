"""TEST-ONLY Phase 103e B: run a pytest suite under the JeeLive profile (assets/exams/site.json ignored), as jee_site_run.py does for main scripts.
Run: cd /app/backend && python tests/jee_pytest_run.py tests/<suite>.py"""
import os, sys
sys.path.insert(0, '/app/backend')
import tejas.exam_site as E
E.SITE.clear(); E.SITE.update(E.load('/nonexistent/site.json'))
import pytest
sys.exit(pytest.main(['-q', '-p', 'no:cacheprovider', '-n0'] + sys.argv[1:]))
