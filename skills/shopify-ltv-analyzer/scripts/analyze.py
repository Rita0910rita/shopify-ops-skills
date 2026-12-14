"""Calculate fixed-window customer value by first-order month and channel."""
import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

WINDOWS = (30, 60, 90, 180, 365)
FIELDS = "customer_key order_key ordered_at channel net_sales variable_costs cac currency as_of".split()


def number(value, signed=False):
    if not value:
        return None
    try:
        x = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("Invalid monetary amount.") from exc
    if not x.is_finite() or (not signed and x < 0):
        raise ValueError("Supply finite amounts and nonnegative costs.")
    return x


def iso(value):
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.utcoffset() is None:
        raise ValueError("Include an explicit UTC offset in each timestamp.")
    return parsed


def money(value):
    return None if value is None else str(value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def analyze(stream):
    reader = csv.DictReader(stream)
    if reader.fieldnames != FIELDS:
        raise ValueError("Use the sample header exactly.")
    histories, seen, scopes = defaultdict(list), set(), set()
    for n, row in enumerate(reader, 2):
        if None in row or None in row.values():
            raise ValueError(f"Row {n}: wrong number of fields.")
        key, oid, local, channel, net, cost, cac, cur, cutoff = (row[k].strip() for k in FIELDS)
        if not key or not oid or oid in seen or not net or not cur:
            raise ValueError(f"Row {n}: missing required field or repeated order.")
        seen.add(oid)
        timestamp = iso(local)
        as_of = iso(cutoff).astimezone(timezone.utc)
        scopes.add((cur, as_of))
        if timestamp >= as_of:
            raise ValueError(f"Row {n}: order outside snapshot.")
        histories[key].append((timestamp.astimezone(timezone.utc), timestamp.strftime('%Y-%m'),
                               channel or 'Unknown', number(net, True), number(cost), number(cac)))
    if len(scopes) != 1:
        raise ValueError("Supply one nonempty currency and cutoff scope.")
    currency, cutoff = scopes.pop()
    cohorts = defaultdict(list)
    for orders in histories.values():
        orders.sort(key=lambda x: x[0])
        if len(orders) > 1 and orders[0][0] == orders[1][0]:
            raise ValueError("Tied first-order timestamps need a verified sequence.")
        if any(o[5] is not None for o in orders[1:]):
            raise ValueError("Put acquisition cost only on the first order.")
        cohorts[orders[0][1:3]].append(orders)
    report = []
    for (month, channel), members in sorted(cohorts.items()):
        count = len(members)
        costs = [m[0][5] for m in members]
        acquisition = None if None in costs else sum(costs)
        rows = []
        for days in WINDOWS:
            limit = timedelta(days=days)
            if any(m[0][0] + limit > cutoff for m in members):
                rows.append(dict(days=days, status="incomplete"))
                continue
            eligible = [[o for o in m if o[0] - m[0][0] < limit] for m in members]
            orders = [o for seq in eligible for o in seq]
            net = sum(o[3] for o in orders)
            missing = sum(o[4] is None for o in orders)
            cm = None if missing else net - sum(o[4] for o in orders)
            covered = None if cm is None or acquisition is None else cm >= acquisition
            repeat = sum(len(seq) > 1 for seq in eligible)
            rows.append(dict(days=days, status="complete", repeat_customers=repeat,
                             repeat_rate=repeat/count, net_sales_per_customer=money(net/count),
                             orders_missing_cost=missing,
                             contribution_per_customer=money(None if cm is None else cm/count),
                             recovered_at_checkpoint=covered))
        report.append(dict(first_month=month, channel=channel, customers=count,
                           cac=money(None if acquisition is None else acquisition/count),
                           first_observed_recovery_days=next((r['days'] for r in rows
                                                             if r.get('recovered_at_checkpoint')), None),
                           windows=rows))
    return dict(as_of_exclusive=cutoff.isoformat(), currency=currency, cohorts=report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    args = parser.parse_args()
    try:
        with open(args.csv, encoding="utf-8-sig", newline="") as fh:
            print(json.dumps(analyze(fh), indent=2))
    except ValueError as exc:
        parser.error(str(exc))
