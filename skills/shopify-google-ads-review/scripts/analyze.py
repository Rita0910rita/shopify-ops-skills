#!/usr/bin/env python3
"""Summarize purchase-only Google Ads exports. No changes to campaigns."""

import argparse
import csv
import json
import re
import sys
from datetime import date
from decimal import Decimal, getcontext

getcontext().prec = 48


def records(path, parse):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        header = reader.fieldnames or []
        if sorted(header) != sorted(COLUMNS.split()):
            raise ValueError("Expected these exact headers once each: " + COLUMNS)
        found = False
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Line {reader.line_num}: wrong field count")
            found = True
            try:
                yield parse({key: value.strip() for key, value in row.items()})
            except ValueError as exc:
                raise ValueError(f"Line {reader.line_num}: {exc}") from exc
        if not found:
            raise ValueError("No data rows")


def required(row, key, choices=None):
    text = row[key]
    if not text:
        raise ValueError(f"Missing {key}")
    if choices and text not in choices:
        raise ValueError(f"{key} must be one of {', '.join(choices)}")
    return text


def day(row, key):
    value = required(row, key)
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError(f"Expected YYYY-MM-DD for {key}")
    return date.fromisoformat(value)


def number(row, key, *, integer=False, optional=False):
    value = row[key]
    if optional and not value:
        return None
    pattern = r"[0-9]{1,15}" if integer else r"[0-9]{1,15}(?:\.[0-9]{1,6})?"
    if not re.fullmatch(pattern, value):
        raise ValueError(f"Invalid or missing nonnegative {'integer' if integer else 'number'} for {key}")
    return int(value) if integer else Decimal(value)


def json_value(value):
    if isinstance(value, Decimal):
        if value == value.to_integral_value():
            return int(value)
        return float(value)
    if isinstance(value, date):
        return value.isoformat()
    raise TypeError(type(value).__name__)


def period_for(row):
    start, end = day(row, "start_date"), day(row, "end_date")
    if end < start:
        raise ValueError("end_date precedes start_date")
    code = required(row, "currency")
    if not re.fullmatch("[A-Z]{3}", code):
        raise ValueError("Use one uppercase three-letter currency per file")
    return (start, end), code


def totals(rows, fields):
    return {field: (sum(r[field] for r in rows)
                    if rows and all(r[field] is not None for r in rows) else None)
            for field in fields}


def ratio(value, base):
    return Decimal(value) / base if value is not None and base else None


def load_periods(path, parse):
    periods = {}
    currency = None
    for period, code, key, row in records(path, parse):
        if currency is not None and currency != code:
            raise ValueError("Mixed currencies")
        currency = code
        group = periods.setdefault(period, {})
        if key in group:
            raise ValueError(f"Duplicate key in period beginning {period[0]}")
        group[key] = row
    windows = sorted(periods)
    if any(previous[1] >= current[0] for previous, current in zip(windows, windows[1:])):
        raise ValueError("Overlapping report periods")
    return currency, {window: periods[window] for window in windows}


COLUMNS = ("start_date end_date currency campaign_key campaign_type intent "
           "cost clicks purchases purchase_value reporting_status")
FIELDS = ("cost", "clicks", "purchases", "purchase_value")
STATUSES = ("verified", "immature", "missing_purchases", "mixed_goals", "tracking_error")


def parse(row):
    period, currency = period_for(row)
    status = required(row, "reporting_status", STATUSES)
    key = required(row, "campaign_key")
    result = {"campaign_key": key, "campaign_type": required(row, "campaign_type"),
              "intent": required(row, "intent"), "reporting_status": status,
              "cost": number(row, "cost"),
              "clicks": number(row, "clicks", integer=True, optional=True),
              "purchases": number(row, "purchases", optional=(status != "verified")),
              "purchase_value": number(row, "purchase_value", optional=(status != "verified"))}
    if status == "verified" and result["purchases"] == 0 and result["purchase_value"]:
        raise ValueError("Positive verified value without purchase credit")
    return period, currency, key, result


def metrics(row, allowance):
    value, cost = row["purchase_value"], row["cost"]
    return {"roas": ratio(value, cost), "cpa": ratio(cost, row["purchases"]),
            "cpc": ratio(cost, row["clicks"]),
            "contribution_above_target": (value * allowance - cost
                                          if value is not None and allowance is not None else None)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--margin", help="Pre-ad contribution fraction, e.g. 0.40")
    parser.add_argument("--target", help="Post-ad contribution fraction, e.g. 0.10")
    args = parser.parse_args()
    if (args.margin is None) != (args.target is None):
        raise ValueError("Provide both --margin and --target, or neither")
    model = allowance = None
    if args.margin is not None:
        margin, target = (number(vars(args), key) for key in ("margin", "target"))
        if max(margin, target) > 1:
            raise ValueError("Use fractions from 0 to 1")
        allowance = margin - target
        model = {"margin": margin, "target": target, "break_even_roas": ratio(1, margin),
                 "target_roas": ratio(1, allowance) if allowance > 0 else None,
                 "positive_spend_can_meet_target": allowance > 0}

    currency, periods = load_periods(args.csv, parse)
    output = []
    for (start, end), group in periods.items():
        verified = [r for r in group.values() if r["reporting_status"] == "verified"]
        excluded = [r for r in group.values() if r["reporting_status"] != "verified"]
        summary = totals(verified, FIELDS)
        for row in verified:
            row.update(metrics(row, allowance))
        if allowance is not None:
            verified.sort(key=lambda r: r["contribution_above_target"])
        output.append({"start_date": start, "end_date": end,
                       "total_cost": sum(r["cost"] for r in group.values()),
                       "excluded_cost": sum(r["cost"] for r in excluded),
                       "verified_count": len(verified),
                       "verified_totals": {**summary, **metrics(summary, allowance)},
                       "verified_campaigns": verified, "excluded_campaigns": excluded})
    return {"currency": currency, "contribution_model": model, "periods": output}


if __name__ == "__main__":
    try:
        print(json.dumps(main(), default=json_value, allow_nan=False, indent=2))
    except (OSError, csv.Error, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(2)
