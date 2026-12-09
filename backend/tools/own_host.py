"""Live-script guard: a tool that talks to a running site refuses any target that is not this site's own (FRONTEND_URL) or local."""
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / '.env')
LOCAL = {'127.0.0.1', 'localhost', '::1'}


def refuse_unless_own(url):
    host = (urlsplit(url).hostname or '').lower()
    own = (urlsplit(os.environ.get('FRONTEND_URL', '')).hostname or '').lower()
    if not host or (host != own and host not in LOCAL):
        sys.stderr.write(f'REFUSED: {host or url!r} is not this site\'s own host (FRONTEND_URL); nothing was sent\n')
        sys.stderr.flush()
        os._exit(2)
