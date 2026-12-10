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
           'series': {}}             # the home exam's All India series constant (series_const.JEE when empty)            # the home exam's subject profile (exam_profile.JEE when empty)           # papers carry a shift (JEE); False = one paper a year, the name leaves the shift out          # e.g. '{exam} PYQ · {year}'; empty = the PYQ keeps the title it was given
FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'exams', 'site.json')


def load(path=FILE):
    site = dict(JEELIVE)
    if os.path.exists(path):
        with open(path) as fh:
            site.update({k: v for k, v in json.load(fh).items() if k in JEELIVE})
    return site


SITE = load()
