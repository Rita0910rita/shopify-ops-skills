#!/usr/bin/env python3
"""Reconcile four daily metrics for each shop without modifying the supplied ledger."""

import argparse
import csv
import json
import re
from collections import Counter
from datetime import date, timedelta
from fractions import Fraction

FIELDS = (
    "shop domain currency timezone local_date metric source_status source_value "
    "ledger_status ledger_value"
).split()


def read_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        headers = next(reader, [])
        if sorted(headers) != sorted(FIELDS):
            raise ValueError("expected these columns exactly: " + ", ".join(FIELDS))
        count = 0
        for values in reader:
            if not values:
                continue
            if len(values) != len(headers):
                raise ValueError(f"line {reader.line_num}: wrong number of fields")
            count += 1
            yield reader.line_num, dict(zip(headers, map(str.strip, values)))
        if not count:
            raise ValueError("no input rows")


def render(value):
    if isinstance(value, Fraction):
        return round(float(value), 6)
    raise TypeError(type(value).__name__)


def parse_day(text, line):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        raise ValueError(f"line {line}: expected YYYY-MM-DD")
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise ValueError(f"line {line}: invalid calendar date") from None


def amount(text, field):
    if not re.fullmatch(r"-?[0-9]{1,15}(?:\.[0-9]{1,4})?", text):
        raise ValueError(f"{field}: expected a plain amount with up to four decimals")
    return Fraction(text)


METRICS = ("gross_sales", "signed_discounts", "signed_merchandise_returns", "orders")


def parse_pair(line, row):
    metric = row["metric"]
    source = row["source_status"]
    ledger = row["ledger_status"]
    if metric not in METRICS:
        raise ValueError(f"line {line}: unknown metric")
    if source not in ("ok", "failed", "missing"):
        raise ValueError(f"line {line}: unknown source_status")
    if ledger not in ("recorded", "manual", "blank", "error"):
        raise ValueError(f"line {line}: unknown ledger_status")

    def value(field, expected):
        raw = row[field]
        if not expected:
            if raw:
                raise ValueError(f"line {line}: expected blank {field} for this status")
            return None
        if metric == "orders":
            if not re.fullmatch(r"[0-9]{1,15}", raw):
                raise ValueError(f"line {line}: expected nonnegative order count")
            return int(raw)
        number = amount(raw, f"line {line}, {field}")
        if (metric == "gross_sales" and number < 0) or (metric.startswith("signed_") and number > 0):
            raise ValueError(f"line {line}: check sign convention for {metric}")
        return number

    left = value("source_value", source == "ok")
    right = value("ledger_value", ledger in ("recorded", "manual"))
    diff = None
    if left is None:
        status = "source_" + source
    elif right is None:
        status = "ledger_" + ledger
    else:
        diff = left - right
        status = "mismatch" if diff else "match"
    return {
        "line": line, "status": status,
        "source_status": source, "source_value": left,
        "ledger_status": ledger, "ledger_value": right, "difference": diff,
    }


def analyze(rows):
    shops, cells, days = {}, {}, set()
    for line, row in rows:
        domain = row["domain"].lower()
        identity = {field: row[field] for field in ("shop", "currency", "timezone")}
        if not domain or not all(identity.values()) or not re.fullmatch(r"[A-Z]{3}", row["currency"]):
            raise ValueError(f"line {line}: provide shop, domain, currency and timezone")
        if shops.setdefault(domain, identity) != identity:
            raise ValueError(f"line {line}: inconsistent store identity for domain")
        day = parse_day(row["local_date"], line)
        key = domain, day, row["metric"]
        if key in cells:
            raise ValueError(f"line {line}: duplicate domain, date and metric")
        cells[key] = parse_pair(line, row)
        days.add(day)
    start, end = min(days), max(days)
    span = (end - start).days + 1
    expected = len(shops) * span * len(METRICS)
    if expected > 250000:
        raise ValueError("over 250000 expected cells, split into smaller date ranges")
    counts = Counter()
    exceptions = []
    for domain in sorted(shops):
        for offset in range(span):
            day = start + timedelta(days=offset)
            for metric in METRICS:
                pair = cells.get((domain, day, metric), {"status": "missing_pair"})
                counts[pair["status"]] += 1
                if pair["status"] != "match":
                    exceptions.append({
                        "domain": domain, "date": day.isoformat(),
                        "currency": shops[domain]["currency"], "metric": metric, **pair,
                    })
    matched = counts["match"]
    compared = matched + counts["mismatch"]
    return {
        "start": start.isoformat(), "end": end.isoformat(), "shops": shops,
        "expected": expected, "comparable": compared, "matched": matched,
        "unresolved": expected - matched, "counts": dict(counts),
        "coverage_pct": Fraction(100 * compared, expected),
        "match_pct_of_comparable": Fraction(100 * matched, compared) if compared else None,
        "exceptions": exceptions,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="local CSV matching examples/demo.csv")
    args = parser.parse_args()
    try:
        result = analyze(read_rows(args.csv))
        print(json.dumps(result, default=render, indent=2, allow_nan=False))
    except (OSError, csv.Error, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
