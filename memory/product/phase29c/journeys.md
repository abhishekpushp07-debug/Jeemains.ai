# Phase 29c journeys

- **JRN-360**
  - steps: Clean Python 3.11 venv: `pip install -r backend/requirements.txt`; start backend; GET /api/health/content and /api/openapi.json.
  - expected: Install succeeds with no errors; backend starts; both return 200 / ok.
- **JRN-361**
  - steps: Run the full backend suite with requirements-dev installed.
  - expected: All pass, same count as before (286).
- **JRN-362**
  - steps: Open the web preview; look at the tab favicon and title; check app.json icon / adaptive icon / splash paths exist.
  - expected: Wit Cards diamond favicon; icon files exist at correct sizes; splash shows the full logo on white.
- **JRN-363**
  - steps: Open Home, Rank, Rapid Fire, Me.
  - expected: Unchanged.
