"""MACHINE: the home exam's All India series constant, in one place (front: frontend/src/lib/exams.js SERIES). JeeLive's JEE series is the
default; a site sets its own under "series" in assets/exams/site.json (LOCAL; NeetLive: /series/all-india-neet, id all-india-neet-2026-27,
placeholder dates until the owner confirms them). The old JEE addresses stay in code: `alias` serves each route under the home slug too."""
from datetime import date, timedelta

from fastapi.routing import APIRoute

from .exam_site import SITE

JEE = {'slug': 'all-india-jee', 'id': 'all-india-jee-2026-27', 'title': 'All India JEE Mains Test Series', 'short': 'All India JEE Mains',
       'first_date': '2026-12-09', 'days': 50, 'placeholder': False}
JEE_SLUG, JEE_ID = JEE['slug'], JEE['id']

HOME = {**JEE, **(SITE.get('series') or {})}
SLUG, ID, TITLE, SHORT = HOME['slug'], HOME['id'], HOME['title'], HOME['short']
FIRST = date.fromisoformat(HOME['first_date'])
TOTAL = HOME['days']
LAST = FIRST + timedelta(days=TOTAL - 1)
PLACEHOLDER = bool(HOME.get('placeholder'))
PATH = '/series/' + SLUG


def alias(router):
    """Serve every /…/all-india-jee… route of this router under the home slug as well (same endpoint, so the same contract); none removed."""
    if SLUG == JEE_SLUG:
        return
    for r in list(router.routes):
        if isinstance(r, APIRoute) and f'/series/{JEE_SLUG}' in r.path:
            router.routes.append(APIRoute(r.path.replace(f'/series/{JEE_SLUG}', f'/series/{SLUG}', 1), r.endpoint, methods=list(r.methods),
                                          response_model=r.response_model, status_code=r.status_code, tags=r.tags, dependencies=r.dependencies,
                                          name=r.name, include_in_schema=r.include_in_schema, response_class=r.response_class,
                                          operation_id=f'{r.name}_{SLUG.replace("-", "_")}_{"_".join(sorted(r.methods)).lower()}'))
