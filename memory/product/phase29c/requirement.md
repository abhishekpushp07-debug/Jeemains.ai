# Phase 29c: Production deploy fix + Wit Cards logo (app icon, splash, favicon)

Version: phase-29c. Owner (12 Dec 2026): "Logo. Also deployment failed." Logo (public): https://customer-assets-4nw71qhi.emergentagent.net/job_rapid-rank--8vhe42xh/artifacts/da6646fb3b234553_IMG-20261212-WA0054.jpg (1600×1600, white background, glass diamond with Bio / Chem / Math / Phy facets + "Witcards" wordmark).

**Scope (isolated pocket):** backend `requirements.txt` / build config, `frontend/app.json` icon / splash / favicon / adaptive icon, `frontend/assets/images/` icon files, web title/favicon. **Not touched:** any screen, theme, Rapid Fire, Rank, data, behaviour.

## Functional requirements
- REQ-760 [always] The production build (deployer: Python 3.11, aarch64, `pip install -r backend/requirements.txt`) shall succeed. Last failure: BUILD exit status 2 during `pip install` around line 83–91 (pycparser / pydantic / pytest). Root-cause it; keep only packages the running app imports in `requirements.txt` (dev / test / profiling tools such as pytest, pytest-xdist, mypy, pyflakes, pycodestyle, py-spy, s5cmd go to `requirements-dev.txt`), pin only versions that exist on PyPI with aarch64 / py3.11 wheels, and prove it with a clean Python 3.11 venv install.
- REQ-761 [always] Deployment health check passes (env from env files only, `/api/health/content` ok, test seeding off, QA clocks off, no reference hosts, no private URLs).
- REQ-762 [always] App icon = the diamond mark only (no wordmark; facet labels may stay), centred with safe padding on a white / pearl background, 1024×1024 PNG; Android adaptive icon foreground (diamond within the 66 % safe zone) + white background; favicon; splash = full logo (diamond + "Witcards") centred on white, light and dark-safe. Files generated locally from the public logo URL into `frontend/assets/images/`.
- REQ-763 [always] App name, package (`com.witcards.app`), screens and behaviour stay unchanged.

## Quality requirements
```
Q-240 Tag: Deploy
      Scale: failures in a clean py3.11 `pip install -r requirements.txt` + backend start + /api/health/content
      Must: 0   Plan: 0
Q-241 Tag: Icon quality
      Scale: icon crisp at 48 px and 1024 px; diamond not cropped in circle / squircle masks
      Must: pass   Plan: pass
Q-242 Tag: Isolation
      Scale: changes to screens / behaviour; failing backend tests
      Must: 0   Plan: 0
```
