# Phase 29c report: deploy fix and app icon (12 Dec 2026)

## 1. Deploy

### Root cause
- The build broke because `backend/requirements.txt` was a mixed freeze: it held runtime packages plus about 80 dev, test and profiling tools (pytest, pytest-xdist, mypy, pyflakes, pycodestyle, py-spy, s5cmd and others). It even pinned packages that are not installed in this container (httptools, uvloop), so it was never a clean freeze of the running env. Everything the deployer's pip had to fetch was a chance to fail; it died at `pytest==9.2.0` with exit 2.
- Which file the deployer read:
  - The deployer's lines (pycparser==3.12 at line 83, pytest==9.2.0 at line 91) are not in this container. Locally it was pycparser==3.11 at line 108 and pytest==9.1.1 at line 116.
  - `git HEAD:backend/requirements.txt` matched the local file.
  - Nothing in the repo, the scripts or `.emergent/` writes `requirements.txt`, and no other file on disk has those pins.
  - So the deployer read a different snapshot, one with newer upgraded pins. Its versions match the latest PyPI releases.
  - With only runtime packages left, an upgraded copy of this file can no longer pull those tools in.
- **Second blocker, found in the clean venv:** the line `litellm @ <wheel URL>#sha256=…` clashed with emergentintegrations' own requirement `litellm @ <same URL>` (no hash). The result was `ResolutionImpossible`, so the install failed even with the local file.

### Fix
- `requirements.txt`: 89 lines, holding the dependency closure of what the running app imports (fastapi, starlette, uvicorn, motor, pymongo, pydantic, python-dotenv, bcrypt, reportlab, websockets, emergentintegrations and litellm). It keeps the existing pins, plus the missing transitive `lazy-importer`.
- The litellm wheel line is kept, but its URL now matches emergentintegrations' URL exactly (no `#sha256`).
- `requirements-dev.txt`: holds `-r requirements.txt` plus all dev, test and profiling tools.

### Proof
- **Clean venv:** python 3.11, aarch64, `/tmp/venv29c`.
  - `pip install -r requirements.txt` exits 0 using wheels only (0 source builds), and `pip check` is clean.
  - No pytest, mypy, flake8, pycodestyle or py-spy got installed.
  - Uvicorn from the venv: `/api/health/content` returned `{"status":"ok",…,"files_ok":true}`, `/api/openapi.json` returned 200 (123 KB), and the rank PDF returned 200.
- **Full backend suite:** **286 passed in 694 s**.
- **Deployment health check:** status warn, with no blockers. Its one warning is the existing root `.gitignore` `.env` patterns, which the platform injects anyway. Every check came back true, including dependency manifests valid, compilation passed and app.json asset paths present.
- **Frontend:** tsc 0, eslint 0, web export OK.

## 2. Logo

All four files are made from the owner's 1600×1600 logo and saved in `frontend/assets/images/`.
- **`icon.png`** (1024, opaque white): the diamond only, no wordmark. It sits within 44% of the radius from the centre, so circle and squircle masks don't cut it.
- **`adaptive-icon.png`** (1024): the diamond inside the 66% safe circle, on `backgroundColor #FFFFFF`.
- **`favicon.png`** (48).
- **`splash-icon.png`**: the full logo (diamond + "Witcards"). The splash background is `#FFFFFF` in both light and dark.

`app.json` only had its icon, adaptiveIcon, favicon and splash fields changed. The name, slug, `com.witcards.app` and every screen are unchanged.

Shots in `shots/`:
- `icon_masks.png`: square, circle, squircle, and adaptive with circle and squircle masks.
- `icon_48.png`
- `splash_390.png`

No git writes. No Phase 29b.
