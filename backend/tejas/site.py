"""This site's own address, from FRONTEND_URL (required at start): every link or text that sends someone somewhere uses it."""
import os
from urllib.parse import urlsplit


def origin():
    u = urlsplit(os.environ['FRONTEND_URL'])
    return f'{u.scheme}://{u.netloc}'


def host():
    return urlsplit(os.environ['FRONTEND_URL']).hostname or ''


def public_host():
    """Phase 46 T8: the address printed for people to type (share picture): the site's LOCAL public_host, else this server's own host."""
    from .exam_site import SITE
    return SITE.get('public_host') or host()
