"""Phase 103e L (REQ-609/610, JRN-539): drop leftover disposable DBs. Only names starting "tejas_isolated_" are ever considered (any other
name, the preview DB included, is never dropped). A DB is kept when a running suite holds it: its name is in a running process's command
line or environment, or MongoDB shows an operation on it right now. The suite lock (/root/p2/suite.lock, the one solo.sh uses) is taken for
the whole run, so no solo suite starts meanwhile. Dry run by default; --apply drops. Counts → memory/neetlive/ISOLATED_DBS_P103.json.
Run: cd /app/backend && python ../scripts/neetlive/drop_isolated_dbs.py [--apply] [--wait 600]"""
import argparse, fcntl, json, os, sys, time
from pathlib import Path
from pymongo import MongoClient

PREFIX = 'tejas_isolated_'
LOCK = Path('/root/p2/suite.lock')
OUT = Path('/app/memory/neetlive/ISOLATED_DBS_P103.json')


def held_by_processes(names):
    text = []
    for p in Path('/proc').iterdir():
        if p.name.isdigit() and int(p.name) != os.getpid():
            for f in ('cmdline', 'environ'):
                try:
                    text.append((p / f).read_bytes().decode('utf-8', 'replace'))
                except OSError:
                    pass
    blob = '\n'.join(text)
    return {n for n in names if n in blob}


def held_by_ops(cli, names):
    ns = set()
    for op in cli.admin.aggregate([{'$currentOp': {'allUsers': True, 'idleConnections': False}}]):
        db = (op.get('ns') or '').split('.', 1)[0]
        if db in names:
            ns.add(db)
    return ns


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--apply', action='store_true'); p.add_argument('--wait', type=int, default=600)
    p.add_argument('--lock', default=str(LOCK)); p.add_argument('--only-prefix', default=PREFIX)
    a = p.parse_args(argv)
    if not a.only_prefix.startswith(PREFIX):
        print(f'REFUSED: --only-prefix must start with {PREFIX}'); return 2
    lock = Path(a.lock); lock.parent.mkdir(parents=True, exist_ok=True)
    fd = open(lock, 'w')
    end = time.time() + a.wait
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB); break
        except BlockingIOError:
            if time.time() > end:
                print(f'REFUSED: a suite holds {lock}'); return 75
            time.sleep(5)
    cli = MongoClient(os.environ['MONGO_URL'])
    before = cli.list_database_names()
    iso = [n for n in before if n.startswith(PREFIX) and n.startswith(a.only_prefix)]
    held = held_by_processes(iso) | held_by_ops(cli, iso)
    drop = [n for n in iso if n not in held and n.startswith(PREFIX) and n != os.environ.get('DB_NAME')]
    print(f'databases {len(before)} · isolated {len(iso)} · held {len(held)} · to drop {len(drop)}')
    for n in sorted(held):
        print('  kept (held):', n)
    if a.apply:
        for n in drop:
            assert n.startswith(PREFIX)
            cli.drop_database(n)
    after = cli.list_database_names()
    others_before = sorted(n for n in before if not n.startswith(PREFIX))
    others_after = sorted(n for n in after if not n.startswith(PREFIX))
    rep = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'applied': a.apply, 'before': {'total': len(before), 'isolated': len(iso)},
           'after': {'total': len(after), 'isolated': sum(n.startswith(PREFIX) for n in after)}, 'held': sorted(held),
           'other_dbs_unchanged': others_before == others_after, 'other_dbs': others_after}
    print(json.dumps(rep['before']), '→', json.dumps(rep['after']), '· other DBs unchanged', rep['other_dbs_unchanged'])
    if a.apply and a.only_prefix == PREFIX:
        OUT.write_text(json.dumps(rep, indent=1))
    return 0 if rep['other_dbs_unchanged'] else 1


if __name__ == '__main__':
    sys.exit(main())
