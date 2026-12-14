"""This site's own address, from FRONTEND_URL (required at start): every link or text that sends someone somewhere uses it."""
import os
from types import SimpleNamespace
from urllib.parse import urlsplit


def origin():
    u = urlsplit(os.environ['FRONTEND_URL'])
    return f'{u.scheme}://{u.netloc}'


def host():
    return urlsplit(os.environ['FRONTEND_URL']).hostname or ''


def public_origin():
    """Root decision (A): this site's public identity (canonical, sitemaps, texts that name the site): LOCAL site_url, else FRONTEND_URL. Never the API base."""
    from .exam_site import SITE
    return (SITE.get('site_url') or '').rstrip('/') or origin()


def public_name():
    return urlsplit(public_origin()).hostname or host()


public = SimpleNamespace(host=public_name)   # site.host() in texts that name the site (the owner's Hinglish lines stay byte-identical)


def public_host():
    """Phase 46 T8: the address printed for people to type (share picture): the site's LOCAL public_host, else this server's own host."""
    from .exam_site import SITE
    return SITE.get('public_host') or public_name()
