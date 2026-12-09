"""This site's own address, from FRONTEND_URL (required at start): every link or text that sends someone somewhere uses it."""
import os
from urllib.parse import urlsplit


def origin():
    u = urlsplit(os.environ['FRONTEND_URL'])
    return f'{u.scheme}://{u.netloc}'


def host():
    return urlsplit(os.environ['FRONTEND_URL']).hostname or ''
