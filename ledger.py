"""A small, reproducible operations review. Python 3.10+ and SQLite."""
import argparse
import csv
import sqlite3
from collections import defaultdict
from pathlib import Path
from statistics import mean
from math import floor

from fixture import seed

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'


def select(db, sql, args=()):
    return [dict(r) for r in db.execute(sql, args)]


def connect():
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    db.executescript((ROOT/'schema.sql').read_text())
    seed(db)
    db.executescript((ROOT/'metrics.sql').read_text())
    validate(db)
    return db


def validate(db):
    checks = {
        'orphan': 'PRAGMA foreign_key_check',
        'missing carton': 'SELECT shipment FROM shipments EXCEPT SELECT shipment FROM legs',
        'overship': '''SELECT order_id FROM orders JOIN legs USING(order_id)
                       GROUP BY order_id HAVING sum(shipped_qty)>cartons''',
        'bad SKU or date': '''SELECT serial FROM cartons c JOIN lots l USING(lot)
            JOIN shipments s USING(shipment) JOIN orders o USING(order_id)
            WHERE o.sku<>l.sku OR c.received>s.shipped OR o.ordered>s.shipped OR s.shipped>=l.expiry''',
        'future entry': '''SELECT event_day FROM events, snapshot WHERE event_day>as_of''',
        'SKU usage gap': 'SELECT sku FROM pace WHERE usable<14',
    }
    for issue, query in checks.items():
        row = db.execute(query).fetchone()
        if row:
            raise ValueError(f'{issue}: {tuple(row)}')


def expiry(db, multiplier=1.0):
    """FEFO scenario with shared demand. Unsold expired stock leaves the queue."""
    if multiplier < 0:
        raise ValueError('Demand must be non-negative')
    sold = defaultdict(int)
    data = select(db, '''SELECT s.*, p.product, u.per_day, u.usable FROM stock s
                      JOIN pace u USING(sku) JOIN products p USING(sku)
                      ORDER BY s.sku, s.expiry, s.lot''')
    for row in data:
        sku = row['sku']
        # No dispatch on expiry day. Snapshot is close of business.
        capacity = floor(row['per_day'] * multiplier * max(row['days_left']-1, 0))
        allocated = min(row['on_hand'], max(0, capacity - sold[sku]))
        sold[sku] += allocated
        row.update(per_day=round(row['per_day'],2), projected_use=allocated,
                   at_risk=row['on_hand']-allocated)
    return data


def kpis(db):
    orders = select(db, 'SELECT * FROM service')
    closed = [o for o in orders if o['status']!='Open']
    cold = select(db, "SELECT * FROM legs WHERE delivered IS NOT NULL AND cold_status!='Ambient'")
    known = [r for r in cold if r['cold_status']!='Missing']
    lots = expiry(db)
    def ratio(a,b):
        return round(100*a/b,1) if b else None
    on_time = sum(o['status']=='On time' for o in closed)
    good = sum(r['cold_status']=='Within band' for r in known)
    return dict(due=len(orders),on_time=on_time,closed=len(closed),open=len(orders)-len(closed),
                otd=ratio(on_time,len(orders)),cold=len(cold),known=len(known),within=good,
                compliance=ratio(good,len(known)),coverage=ratio(len(known),len(cold)),
                cycle=round(mean(o['cycle_days'] for o in closed),1) if closed else None,
                freight=round(mean(o['freight_cents'] for o in closed)/100,2) if closed else None,
                stock=sum(l['on_hand'] for l in lots),risk=sum(l['at_risk'] for l in lots))


def export(name, rows):
    with (OUT/f'{name}.csv').open('w',encoding='utf-8',newline='') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def build(db):
    from scorecard import render
    from reports import write
    OUT.mkdir(exist_ok=True)
    k = kpis(db)
    clinics = select(db,'SELECT * FROM clinics ORDER BY otd_pct,clinic')
    risk = sorted(expiry(db),key=lambda x: -x['at_risk'])
    export('clinics',clinics)
    export('lots',risk)
    export('orders',select(db,'SELECT * FROM service ORDER BY order_id'))
    export('shipments',select(db,'SELECT * FROM legs ORDER BY shipment'))
    export('example_trace',select(db,"SELECT * FROM events WHERE serial='S-1001B-01' ORDER BY step"))
    export('scenario',[dict(demand_multiplier=m,cartons_at_risk=sum(l['at_risk'] for l in expiry(db,m)))
                       for m in [0.8,1.0,1.2]])
    render(k,clinics,risk,OUT)
    write(db)
    print(k)


if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--trace',metavar='SERIAL')
    cli.add_argument('--db',type=Path,help='Also save a new database for local SQL exploration.')
    opt=cli.parse_args()
    con=connect()
    if opt.trace:
        rows=select(con,'SELECT * FROM events WHERE serial=? ORDER BY step',(opt.trace,))
        if not rows:
            cli.error('Unknown serial')
        for row in rows:
            print(*row.values(),sep=' | ')
    else:
        build(con)
    if opt.db:
        if opt.db.exists():
            cli.error('Choose a new database filename')
        disk=sqlite3.connect(opt.db)
        con.backup(disk)
        disk.close()
