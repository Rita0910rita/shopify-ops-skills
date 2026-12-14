#!/usr/bin/env python3
"""Explain a daily sales change using eight complete days of SKU data."""

import argparse
import csv
import json
import re
from datetime import date
from fractions import Fraction

FIELDS = (
    "date sku gross_sales discounts merchandise_returns"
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


def analyze(rows):
    history = {}
    days = set()
    for line, row in rows:
        day = parse_day(row["date"], line)
        sku = row["sku"]
        if not sku:
            raise ValueError(f"line {line}: SKU required")
        records = history.setdefault(sku, {})
        if day in records:
            raise ValueError(f"line {line}: duplicate date and SKU")
        amounts = [amount(row[key], f"line {line}, {key}") for key in FIELDS[2:]]
        if min(amounts) < 0:
            raise ValueError(f"line {line}: expected nonnegative sales and deductions")
        records[day] = amounts
        days.add(day)

    dates = sorted(days)
    if len(days) != 8 or (dates[-1] - dates[0]).days != 7:
        raise ValueError("supply exactly eight consecutive dates")
    target = dates[-1]
    details = []
    for sku, records in history.items():
        if records.keys() != days:
            raise ValueError(f"incomplete coverage for {sku!r}, verify missing dates")
        averages = [sum(records[d][i] for d in dates[:-1]) / 7 for i in range(3)]
        gross, discount, returns = records[target]
        baseline = averages[0] - averages[1] - averages[2]
        current = gross - discount - returns
        delta = current - baseline
        details.append({
            "sku": sku,
            "baseline_net": baseline,
            "target_net": current,
            "delta": delta,
            "change_pct": 100 * delta / baseline if baseline > 0 else None,
            "gross_effect": gross - averages[0],
            "discount_effect": averages[1] - discount,
            "returns_effect": averages[2] - returns,
        })

    baseline = sum(item["baseline_net"] for item in details)
    current = sum(item["target_net"] for item in details)
    total = current - baseline
    for item in details:
        item["contribution_pct"] = 100 * item["delta"] / total if total else None
    details.sort(key=lambda item: (-abs(item["delta"]), item["sku"]))
    return {
        "baseline_start": dates[0].isoformat(),
        "baseline_end": dates[-2].isoformat(),
        "target_date": target.isoformat(),
        "baseline_net": baseline,
        "target_net": current,
        "delta": total,
        "change_pct": 100 * total / baseline if baseline > 0 else None,
        "losses": [item for item in details if item["delta"] < 0],
        "gains": [item for item in details if item["delta"] > 0],
        "unchanged": [item for item in details if item["delta"] == 0],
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
