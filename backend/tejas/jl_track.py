"""JLive Command server events: facts the website is sure of, sent only after its own database write succeeded.
Fire-and-forget: one background task per event, 2 s timeout, never raises, never delays a response. Sent only for a student
profile that has not turned usage analytics off (Profile). Props are scalars only; never a phone, name, PIN or token."""
import asyncio, logging, os, uuid
from datetime import datetime, timezone
import httpx
from .db import db

def collector():
    """The owner's event collector (JLIVE_COLLECTOR_URL); empty = no events."""
    return os.environ.get('JLIVE_COLLECTOR_URL', '').strip().rstrip('/')
_tasks = set()


def event_id(name, key):
    """A fact has one id for good (an attempt submitted twice is one event): the collector drops the repeat."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f'jlive-command:{name}:{key}'))


def clean(props):
    out = {}
    for k, v in (props or {}).items():
        if v is None or len(out) >= 30:
            continue
        if isinstance(v, str):
            out[k] = v[:200]
        elif isinstance(v, (bool, int, float)):
            out[k] = v
    return out


def track_server(name, uid, props=None, key=None):
    """Schedules the event and returns at once. key = a stable id for facts that must count once."""
    try:
        eid = event_id(name, key) if key else str(uuid.uuid4())
        task = asyncio.get_running_loop().create_task(_send(name, uid, clean(props), eid))
        _tasks.add(task)
        task.add_done_callback(_tasks.discard)
    except Exception:  # noqa: BLE001  tracking never touches the request
        pass


async def post(path, body, secret, timeout=2):
    async with httpx.AsyncClient(timeout=timeout) as c:
        return await c.post(collector() + path, json=body, headers={'Authorization': f'Bearer {secret}'})


async def _send(name, uid, props, eid):
    try:
        secret = os.environ.get('JLIVE_TRACKING_SECRET_KEY')
        if not secret or not uid or not collector():
            return
        p = await db.tejas_phone_profiles.find_one({'id': uid}, {'_id': 0, 'id': 1, 'analytics_opt_out': 1})
        if not p or p.get('analytics_opt_out'):
            return  # staff accounts, and students who turned analytics off
        at = datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')
        body = {'events': [{'event_id': eid, 'event_name': name, 'occurred_at': at, 'uid': uid, 'props': props}]}
        for attempt in range(2):  # one retry with the same event_id
            try:
                r = await post('/server', body, secret)
                if r.status_code < 500:
                    return
            except httpx.HTTPError:
                pass
            if not attempt:
                await asyncio.sleep(1)
    except Exception:  # noqa: BLE001
        logging.getLogger(__name__).info('JLive Command event %s not sent', name)
