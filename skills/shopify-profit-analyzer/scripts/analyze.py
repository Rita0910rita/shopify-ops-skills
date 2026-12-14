"""Reconcile contribution per SKU for one normalized reporting period."""
import argparse
import csv
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

FIELDS = ("sku currency units gross discounts shipping_income refunds "
          "net_cogs fulfillment fees return_costs ad_cost").split()
OPERATING = FIELDS[7:11]


def amount(raw):
    if not raw:
        return None
    try:
        x = Decimal(raw)
    except InvalidOperation as exc:
        raise ValueError("Invalid amount.") from exc
    if not x.is_finite() or x < 0:
        raise ValueError("Use finite nonnegative totals in this template.")
    return x


def money(x):
    return None if x is None else str(x.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def analyze(stream):
    reader = csv.DictReader(stream)
    if reader.fieldnames != FIELDS:
        raise ValueError("Use the sample header exactly.")
    seen, currencies, results = set(), set(), []
    total = covered = known = Decimal(0)
    for n, row in enumerate(reader, 2):
        if None in row or None in row.values():
            raise ValueError(f"Row {n}: wrong number of fields.")
        r = {k: v.strip() for k, v in row.items()}
        sku = r['sku']
        if not sku or sku in seen or not r['currency'] or not r['units'].isdecimal():
            raise ValueError(f"Row {n}: check unique SKU, currency and whole units.")
        seen.add(sku)
        currencies.add(r['currency'])
        units = int(r['units'])
        a = {k: amount(r[k]) for k in FIELDS[3:]}
        if any(a[k] is None for k in FIELDS[3:7]) or a['discounts'] > a['gross']:
            raise ValueError(f"Row {n}: check gross, discounts, shipping and refunds.")
        revenue = a['gross'] - a['discounts'] + a['shipping_income']
        net = revenue - a['refunds']
        total += revenue
        missing = [k for k in OPERATING if a[k] is None]
        cm = None if missing else net - sum(a[k] for k in OPERATING)
        if cm is not None:
            covered += revenue
            known += cm
        after = None if cm is None or a['ad_cost'] is None else cm - a['ad_cost']
        results.append(dict(sku=sku, units=units, pre_refund_revenue=money(revenue),
                            net_revenue=money(net), contribution=money(cm),
                            per_unit=money(cm/units if units and cm is not None else None),
                            contribution_rate=float(cm/revenue) if revenue and cm is not None else None,
                            after_ads=money(after), missing_costs=missing,
                            ad_cost_known=a['ad_cost'] is not None))
    if len(currencies) != 1:
        raise ValueError("Supply a nonempty single-currency file.")
    complete = sum(not x['missing_costs'] for x in results)
    return dict(currency=currencies.pop(), pre_refund_revenue=money(total),
                covered_revenue=money(covered), covered_skus=complete,
                covered_contribution=money(known) if complete else None,
                all_sku_contribution=money(known) if complete == len(results) else None,
                results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    args = parser.parse_args()
    try:
        with open(args.csv, encoding="utf-8-sig", newline="") as fh:
            print(json.dumps(analyze(fh), indent=2))
    except ValueError as exc:
        parser.error(str(exc))
