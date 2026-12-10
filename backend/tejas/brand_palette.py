"""MACHINE: the colours of the backend picture makers (A4 analysis PDF, share picture). There is no CSS there, so they read this.
JeeLive's values are the default; a site sets its own in assets/brand/palette.json (LOCAL). Hex strings only."""
import hashlib, json, os

JEELIVE = {
    'ink': '#12121A', 'mute': '#6B6B7A', 'action': '#D91221', 'wrong': '#D91221', 'correct': '#1A945C', 'amber': '#D18C1A',
    'info': '#2961D1', 'line': '#DBDBE6', 'soft': '#F2F2F7', 'white': '#FFFFFF',
    'share_bg': '#08080A', 'share_band': '#D91222', 'share_text': '#F8FAFC', 'share_muted': '#B0B0BF', 'share_dim': '#9292A5',
    'share_card': '#14141C', 'share_card_line': '#67202C', 'share_tile': '#0F0F14', 'share_tile_line': '#2A2A38',
    'share_track': '#2A1018', 'share_fill': '#E11D48', 'share_rank': '#FF6974',
    'subjects': {},
}
FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'brand', 'palette.json')


def load(path=FILE):
    p = dict(JEELIVE, subjects=dict(JEELIVE['subjects']))
    if os.path.exists(path):
        with open(path) as fh:
            own = json.load(fh)
        p['subjects'].update(own.pop('subjects', {}))
        p.update({k: v for k, v in own.items() if k in JEELIVE})
    return p


P = load()
SIG = hashlib.sha1(json.dumps(P, sort_keys=True).encode()).hexdigest()[:10]  # stored PDF / share pictures carry it


def hex_(key):
    return P[key]


def pdf(key):
    """The colour as MuPDF wants it: three floats 0..1."""
    h = P[key].lstrip('#')
    return tuple(round(int(h[i:i + 2], 16) / 255, 4) for i in (0, 2, 4))


def subject(name, fallback='share_fill'):
    """A subject's own colour by its name (Physics, Chemistry, Botany, Zoology ...); unknown names get the fallback key."""
    n = (name or '').strip().lower()
    for k, v in P['subjects'].items():
        if n.startswith(k):
            return v
    return P[fallback]
