#!/usr/bin/env python3
"""Compare two consecutive seven-day periods and optionally a weekly sales goal."""

import argparse
import csv
import json
import re
from datetime import date
from fractions import Fraction

FIELDS = (
    "date sessions orders net_sales"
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


def week(records, dates):
    sessions, orders, sales = (sum(records[d][i] for d in dates) for i in range(3))
    return {
        "start": dates[0].isoformat(),
        "end": dates[-1].isoformat(),
        "sessions": sessions,
        "orders": orders,
        "net_sales": sales,
        "orders_per_session_pct": Fraction(100 * orders, sessions) if sessions else None,
        "sales_per_order": sales / orders if orders else None,
    }


def analyze(rows, target):
    records = {}
    for line, row in rows:
        day = parse_day(row["date"], line)
        if day in records:
            raise ValueError(f"line {line}: duplicate date")
        for field in ("sessions", "orders"):
            if not re.fullmatch(r"[0-9]{1,15}", row[field]):
                raise ValueError(f"line {line}: {field} must be a nonnegative integer")
        records[day] = (
            int(row["sessions"]), int(row["orders"]),
            amount(row["net_sales"], f"line {line}, net_sales"),
        )
    dates = sorted(records)
    if len(dates) != 14 or (dates[-1] - dates[0]).days != 13:
        raise ValueError("supply exactly fourteen consecutive dates")
    prior = week(records, dates[:7])
    current = week(records, dates[7:])
    result = {"prior": prior, "current": current, "changes": {}, "goal": None}
    for key in ("sessions", "orders", "net_sales"):
        diff = current[key] - prior[key]
        result["changes"][key] = {
            "delta": diff,
            "change_pct": Fraction(100 * diff, prior[key]) if prior[key] > 0 else None,
        }
    if target is not None:
        goal = amount(target, "target")
        if goal <= 0:
            raise ValueError("target must be positive")
        result["goal"] = {
            "target": goal,
            "sales_minus_target": current["net_sales"] - goal,
            "attainment_pct": 100 * current["net_sales"] / goal,
        }
    s0, s1 = prior["sessions"], current["sessions"]
    o0, o1 = prior["orders"], current["orders"]
    if min(s0, s1, o0, o1) == 0:
        result["effects"] = None
        result["warning"] = "zero weekly sessions or orders, decomposition unavailable"
    else:
        r0, r1 = Fraction(o0, s0), Fraction(o1, s1)
        v0, v1 = prior["sales_per_order"], current["sales_per_order"]
        result["effects"] = {
            "traffic": (s1 - s0) * r0 * v0,
            "order_rate": s1 * (r1 - r0) * v0,
            "sales_per_order": s1 * r1 * (v1 - v0),
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="local CSV matching examples/demo.csv")
    parser.add_argument("--target", help="positive sales goal for the latest seven days")
    args = parser.parse_args()
    try:
        result = analyze(read_rows(args.csv), args.target)
        print(json.dumps(result, default=render, indent=2, allow_nan=False))
    except (OSError, csv.Error, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
