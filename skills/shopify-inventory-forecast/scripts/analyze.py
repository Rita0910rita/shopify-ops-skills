#!/usr/bin/env python3
"""Estimate replenishment with backorders and up to one confirmed receipt per SKU and location."""

import argparse
import csv
import json
import re
from math import ceil
from fractions import Fraction

FIELDS = (
    "location sku history_days in_stock_days eligible_units_ordered available_units "
    "confirmed_inbound_units receipt_day lead_days review_days safety_days "
    "minimum_order_units pack_size"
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


def forecast(line, row):
    def count(key, minimum=0):
        value = row[key]
        if not re.fullmatch(r"[0-9]{1,12}", value) or int(value) < minimum:
            raise ValueError(f"line {line}: {key} must be an integer >= {minimum}")
        return int(value)

    history = count("history_days", 1)
    days = count("in_stock_days")
    stock = count("available_units")
    incoming = count("confirmed_inbound_units")
    lead = count("lead_days")
    horizon = lead + count("review_days", 1)
    safety = count("safety_days")
    minimum = count("minimum_order_units")
    pack = count("pack_size", 1)
    receipt = count("receipt_day", 1) if incoming else None
    if not incoming and row["receipt_day"]:
        raise ValueError(f"line {line}: receipt_day must be blank without inbound units")
    if days > history:
        raise ValueError(f"line {line}: in_stock_days exceeds history_days")
    result = {
        "location": row["location"], "sku": row["sku"],
        "eligible_days": days, "history_days": history,
        "receipt_day": receipt, "new_order_arrival_day": lead + 1,
        "horizon_days": horizon, "first_shortage_day": None, "order_units": None,
    }
    if days == 0:
        if row["eligible_units_ordered"] and count("eligible_units_ordered") != 0:
            raise ValueError(f"line {line}: units without eligible days")
        result["status"] = "insufficient_history"
        return result
    rate = Fraction(count("eligible_units_ordered"), days)

    def balance(day):
        received = incoming if receipt and receipt <= day else 0
        return stock + received - rate * day

    # The balance declines between receipts. Test each segment's final day.
    def deficit(start, end):
        if start > end:
            return 0
        worst = balance(end)
        if receipt and start < receipt <= end:
            worst = min(worst, balance(receipt - 1))
        return max(0, -worst)

    if rate:
        first = stock // rate + 1
        if receipt and receipt <= first:
            first = (stock + incoming) // rate + 1
        if first <= horizon:
            result["first_shortage_day"] = first
    early = deficit(1, lead)
    need = max(deficit(lead + 1, horizon), safety * rate - balance(horizon))
    order = ceil(Fraction(max(minimum, need), pack)) * pack if need > 0 else 0
    result.update({
        "status": "expedite_review" if early else "order_review" if order else "no_order",
        "daily_units": rate,
        "cover_days": stock / rate if rate else None,
        "inbound_in_horizon": incoming if receipt and receipt <= horizon else 0,
        "pre_delivery_deficit": early,
        "raw_requirement": need,
        "order_units": order,
    })
    return result


def analyze(rows):
    seen = set()
    items = []
    for line, row in rows:
        key = row["location"], row["sku"]
        if not all(key) or key in seen:
            raise ValueError(f"line {line}: missing or duplicate location and SKU")
        seen.add(key)
        items.append(forecast(line, row))
    items.sort(key=lambda item: (
        item["first_shortage_day"] is None, item["first_shortage_day"] or 0,
        item["location"], item["sku"],
    ))
    return {"policy": "backorders", "items": items}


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
