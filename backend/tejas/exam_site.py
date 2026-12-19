"""MACHINE: which built-in exams this site seeds, and its home exam. JeeLive's values are the default;
a site sets its own in assets/exams/site.json (LOCAL). Exams known to the code but not listed stay in code, unseeded and hidden."""
import json, os

JEELIVE = {'builtin': ['jee-main', 'bitsat', 'comedk'], 'home': 'jee-main',
           'sections': {},           # kind -> [name, description]: the site's own section wording (structure.SECTION_DEFAULTS when absent)
           'hub_order': [],          # section slugs in the student hub's order for a fresh seed (empty = the code's seed order)
           'attempt_in_hub': False,  # the year's real paper also shows as a hub section (JeeLive: only from its Home card)
           'pyq_title': '',
           'shifts': True,
           'profile': {},            # the home exam's subject profile (exam_profile.JEE when empty)
           'series': {},             # the home exam's All India series constant (series_const.JEE when empty)
           'released_holds': [],    # Phase 35 K4: content holds this site has lifted ('publication', 'regrade'); MACHINE none
           'site_url': None,      # root decision (A), public identity only: canonical / og / sitemap / guides / site texts / IndexNow / app fallback (None = FRONTEND_URL; LOCAL NeetLive https://neetlive.ai). Never the API base.
           'own_origins': [],     # extra browser origins of this site allowed by CORS next to FRONTEND_URL + CORS_ORIGINS (LOCAL NeetLive: neetlive.ai, www.)
           'public_host': None,   # Phase 46 T8: the public site address on the share picture (None = this server's own FRONTEND_URL host)
           'inner_folder': None,   # Phase 39 S2 — MACHINE JeeLive: new objects under jeelive/…; LOCAL NeetLive: 'neetlive' (old keys stay readable)
           'storage_root': None,    # LOCAL NeetLive: 'neetlive' — storage refuses any request while STORAGE_ROOT differs
           'unique_pictures': False,  # Phase 38: a picture byte for byte on another question is refused (409) by Picture badlo (LOCAL NeetLive: True)
           'off_at_start': [],      # Phase 36: home-exam section kinds that start switched Off (hidden) until the owner turns them On (LOCAL NeetLive: chapters)
           'auto_reread': True,     # a book read by an older reader version is re-read by itself (LOCAL NeetLive: False, the owner chooses)
           'split_pack': False,
           'batch_save': False,
           'batch_limit': None,
           'regrade_progress': False,   # Phase 95 I: a regrade job shows {done, total, created, skipped} as it runs (LOCAL NeetLive: True)
           'staff_login_audit': False,   # Phase 97 F: an audit row per staff sign-in try, no password (LOCAL NeetLive: True)
           'auth_soft_address': False,   # Phase 97: an address in its wrong-PIN wait still lets a correct PIN sign in (LOCAL NeetLive: True)
           'signup_ip_limit': None,   # Phase 97: sign-ups per address per 15 min (None: 60 as before; LOCAL NeetLive: 600)
           'infra_card': False,
           'owner_sync': False,   # Phase 106: owner password sign-in follows ADMIN_EMAIL / ADMIN_PASSWORD at every start (LOCAL NeetLive: True)
           'app_keys': False,
           'rank_neet': False,
           'app_chapters': False,
           'launch_switches': False,   # Phase 111: one-time launch switches On at startup + Switches summary (LOCAL NeetLive: True)   # Phase 108: app_chapter / app_chapters beside official chapter names (LOCAL NeetLive: True)   # Phase 108: /api/rank/neet + /api/rank/x/neet/* to the real Witcircle app server (LOCAL NeetLive: True)   # Phase 107: Super Admin › App connection keys, X-JL-Surface, class_level (LOCAL NeetLive: True)
           'content_check': False,   # Phase 102: the content checker blocks publishing a NEET UG paper that fails it (LOCAL NeetLive: True)
           'same_origin_writes': False,   # Phase 103e: a write whose Origin is the request's own Host is not cross-origin (LOCAL NeetLive: True)
           'read_wait': False,   # Phase 101: GET reads wait ≤ 1 s for a read slot (LOCAL NeetLive: True)   # Phase 100: the owner's Infra card (LOCAL NeetLive: True)
           'live_day': False,   # Phase 98: the owner's live-day control room, its switches and the student banner (LOCAL NeetLive: True)
           'board_live': False,   # Phase 96: boards from live counts kept on each graded attempt, no analysis build per read (LOCAL NeetLive: True)
           'pdf_limit': None,       # Phase 95 H: report PDFs a minute per student per process (LOCAL NeetLive: 5); None = no limit
           'result_split': False,   # Phase 95 E: GET /results?view=summary + X-NL-Result: 1 gives the score first (LOCAL NeetLive: True)
           'grade_sweep': False,    # Phase 95: each process sweeps the grade queue (LOCAL NeetLive: True); off = graded when the submit / result request dispatches, as before
           'grade_lease': None,     # Phase 95: grade job lease seconds (LOCAL NeetLive: 60); None = TEJAS_JOB_LEASE_SECONDS (900)     # Phase 94 J: batch save requests a minute per student per process (LOCAL NeetLive: 240); None = no budget     # Phase 94: POST /api/attempts/{id}/answers/batch is served (LOCAL NeetLive: True); off = 404, the one-answer save as before
           'start_limit': None,     # Phase 93 N: start requests a minute per student per process (LOCAL NeetLive: 10); None = no limit, as before     # Phase 93: a start / read may send the questions by reference to one immutable pack (/api/packs/{id}) when the client asks (LOCAL NeetLive: True after proof)
           'rapid_fire_return': None,    # Phase 113: the app's one Rapid Fire sign-in return address (LOCAL NeetLive: …/api/arena/neetlive-signin); RAPID_FIRE_RETURN_URLS overrides
           'rapid_fire_signout': None,   # Phase 113: the app's sign-out push address (LOCAL NeetLive: …/api/rf/neetlive-signout)
           'service': 'jeemains.ai'}   # the name /api/health reports (LOCAL: NeetLive neetlive.ai)            # the home exam's subject profile (exam_profile.JEE when empty)           # papers carry a shift (JEE); False = one paper a year, the name leaves the shift out          # e.g. '{exam} PYQ · {year}'; empty = the PYQ keeps the title it was given
FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'exams', 'site.json')


def load(path=FILE):
    site = dict(JEELIVE)
    if os.path.exists(path):
        with open(path) as fh:
            site.update({k: v for k, v in json.load(fh).items() if k in JEELIVE})
    return site


SITE = load()
_SEEN = {'mtime': os.path.getmtime(FILE) if os.path.exists(FILE) else 0}


def released_holds():
    """Phase 35 K4: the site file's released_holds, re-read when the file changes (no restart: content_hold.py takes effect at once).
    Only while SITE is this file's site; a suite that swapped in the JeeLive default keeps its own value."""
    try:
        m = os.path.getmtime(FILE)
    except OSError:
        return SITE.get('released_holds') or []
    if m != _SEEN['mtime']:
        _SEEN['mtime'] = m
        fresh = load()
        if fresh.get('service') == SITE.get('service'):
            SITE['released_holds'] = fresh.get('released_holds') or []
    return SITE.get('released_holds') or []
