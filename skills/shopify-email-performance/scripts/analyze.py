#!/usr/bin/env python3
"""Compare two complete email send periods within a single provider."""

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


COLUMNS = ("start_date end_date currency kind message_key audience delivered "
           "unique_clickers unsubscribes attributed_revenue")
FIELDS = ("delivered", "unique_clickers", "unsubscribes", "attributed_revenue")
KINDS = ("campaign", "flow")


def parse(row):
    period, code = period_for(row)
    key = (required(row, "kind", KINDS), required(row, "message_key"))
    counts = {field: number(row, field, integer=True, optional=True) for field in FIELDS[:3]}
    counts["attributed_revenue"] = number(row, "attributed_revenue", optional=True)
    if all(value is None for value in counts.values()):
        raise ValueError("No observations for message")
    base = counts["delivered"]
    if base is not None:
        for field in ("unique_clickers", "unsubscribes"):
            if counts[field] is not None and counts[field] > base:
                raise ValueError(f"{field} exceeds delivered")
        if base == 0 and counts["attributed_revenue"]:
            raise ValueError("Positive send-cohort revenue without deliveries")
    return period, code, key, {"audience": required(row, "audience"), **counts}


def rates(row):
    if not row:
        return None
    base = row["delivered"]
    return {**row, "click_rate": ratio(row["unique_clickers"], base),
            "unsubscribe_rate": ratio(row["unsubscribes"], base),
            "revenue_per_delivery": ratio(row["attributed_revenue"], base)}


def changes(before, after):
    if before is None or after is None:
        return None

    def delta(name):
        if before[name] is not None and after[name] is not None:
            return after[name] - before[name]
        return None

    volume = efficiency = None
    if delta("revenue_per_delivery") is not None:
        volume = delta("delivered") * before["revenue_per_delivery"]
        efficiency = delta("attributed_revenue") - volume
    result = {"revenue_change": delta("attributed_revenue"),
              "delivery_change": delta("delivered"),
              "volume_effect": volume, "revenue_per_delivery_effect": efficiency}
    for field in ("click_rate", "unsubscribe_rate"):
        diff = delta(field)
        result[field + "_change_pp"] = diff * 100 if diff is not None else None
    return result


def compare(kind, prior, current):
    pairs = []
    keys = {key for key in prior.keys() | current.keys() if key[0] == kind}
    for key in sorted(keys):
        before, after = rates(prior.get(key)), rates(current.get(key))
        if before is None:
            match = "current_only"
        elif after is None:
            match = "prior_only"
        elif before["audience"] != after["audience"]:
            match = "audience_changed"
        else:
            match = "matched"
        pairs.append({"message_key": key[1], "match": match, "prior": before, "current": after,
                      "change": changes(before, after) if match == "matched" else None})

    def priority(pair):
        change = (pair["change"] or {}).get("revenue_change")
        return (change is None, -abs(change) if change is not None else 0)

    def aggregate(group):
        rows = [group[key] for key in keys if key in group]
        return rates(totals(rows, FIELDS)) if rows else None

    before, after = aggregate(prior), aggregate(current)
    return {"prior": before, "current": after, "change": changes(before, after),
            "contains_unmatched": any(p["match"] != "matched" for p in pairs),
            "messages": sorted(pairs, key=priority)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    args = parser.parse_args()
    currency, periods = load_periods(args.csv, parse)
    if len(periods) != 2:
        raise ValueError("Expected exactly two report periods")
    prior, current = periods
    if prior[1] - prior[0] != current[1] - current[0]:
        raise ValueError("Periods must cover equal numbers of days")
    return {"currency": currency, "prior_dates": prior, "current_dates": current,
            "groups": {kind: compare(kind, periods[prior], periods[current])
                       for kind in KINDS if any(key[0] == kind for p in periods.values() for key in p)}}


if __name__ == "__main__":
    try:
        print(json.dumps(main(), default=json_value, allow_nan=False, indent=2))
    except (OSError, csv.Error, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(2)
