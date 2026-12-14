"""Measure co-purchases on normalized, net retained Shopify order lines."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from itertools import combinations


def analyze(stream, min_orders=2):
    reader = csv.DictReader(stream)
    expected = ['order_key', 'sku', 'net_qty']
    if reader.fieldnames != expected or min_orders < 1:
        raise ValueError("Use the sample header and a positive minimum order count.")
    baskets = defaultdict(set)
    seen = set()
    for n, row in enumerate(reader, 2):
        if None in row or not all((row[k] or '').strip() for k in expected):
            raise ValueError(f"Row {n}: missing or extra field.")
        order, sku, qty = (row[k].strip() for k in expected)
        if (order, sku) in seen:
            raise ValueError(f"Row {n}: aggregate to one line per order and SKU.")
        seen.add((order, sku))
        if not qty.isdecimal():
            raise ValueError(f"Row {n}: net_qty must be a nonnegative integer.")
        if int(qty):
            baskets[order].add(sku)
    total = len(baskets)
    if not total:
        raise ValueError("No eligible baskets.")
    counts, pairs = Counter(), Counter()
    for items in baskets.values():
        counts.update(items)
        pairs.update(combinations(sorted(items), 2))
    results = []
    for (a, b), joint in pairs.items():
        if joint >= min_orders:
            results.append(dict(a=a, b=b, orders_a=counts[a], orders_b=counts[b],
                                together=joint, support=joint / total,
                                b_given_a=joint / counts[a], a_given_b=joint / counts[b],
                                lift=joint * total / (counts[a] * counts[b])))
    results.sort(key=lambda x: (-x['together'], -x['lift'], x['a'], x['b']))
    return dict(orders=total, distinct_skus=len(counts), min_orders=min_orders,
                observed_pairs=len(pairs), pairs=results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--min-orders", type=int, default=2)
    args = parser.parse_args()
    try:
        with open(args.csv, encoding="utf-8-sig", newline="") as fh:
            print(json.dumps(analyze(fh, args.min_orders), indent=2))
    except ValueError as exc:
        parser.error(str(exc))
