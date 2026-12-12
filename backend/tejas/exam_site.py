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
           'start_limit': None,     # Phase 93 N: start requests a minute per student per process (LOCAL NeetLive: 10); None = no limit, as before     # Phase 93: a start / read may send the questions by reference to one immutable pack (/api/packs/{id}) when the client asks (LOCAL NeetLive: True after proof)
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
