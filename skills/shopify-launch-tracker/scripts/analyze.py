#!/usr/bin/env python3
"""Check one launch snapshot against variant-level unit goals."""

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


COLUMNS = ("cutoff_date market variant_key planned_date verified_live_date readiness "
           "exception sellable_units goal_units window_days units_sold_in_window")
READINESS = ("pass", "fail", "unknown")


def parse(row):
    cutoff, plan = day(row, "cutoff_date"), day(row, "planned_date")
    live = day(row, "verified_live_date") if row["verified_live_date"] else None
    if live and live > cutoff:
        raise ValueError("A verified launch cannot occur after the cutoff")
    status = required(row, "readiness", READINESS)
    if status == "fail" and not row["exception"]:
        raise ValueError("Describe the failed readiness check in exception")
    if status == "pass" and row["exception"]:
        raise ValueError("Resolve the exception before marking readiness pass")
    window = number(row, "window_days", integer=True)
    if not window or (live and live.toordinal() + window - 1 > date.max.toordinal()):
        raise ValueError("Invalid reporting window")
    return {"market": required(row, "market"), "variant_key": required(row, "variant_key"),
            "cutoff_date": cutoff, "planned_date": plan, "verified_live_date": live,
            "readiness": status, "exception": row["exception"] or None,
            "window_days": window,
            **{key: number(row, key, integer=True, optional=True)
               for key in ("sellable_units", "goal_units", "units_sold_in_window")}}


def evaluate(row, linear):
    cutoff, plan, live = row["cutoff_date"], row["planned_date"], row["verified_live_date"]
    window, stock = row["window_days"], row["sellable_units"]
    sold, goal = row["units_sold_in_window"], row["goal_units"]
    result = {**row, "stock_state": "unknown" if stock is None else
              ("no_sellable_units" if stock == 0 else "positive")}
    if live is None:
        result.update({"launch_status": "unconfirmed", "days_since_planned": (cutoff - plan).days,
                       "performance": None, "sales_without_verified_date": sold is not None})
        return result

    elapsed = min(window, (cutoff - live).days + 1)
    left = window - elapsed
    result.update({"launch_status": "verified", "launch_delay_days": (live - plan).days,
                   "window_end": date.fromordinal(live.toordinal() + window - 1),
                   "elapsed_days": elapsed, "remaining_days": left,
                   "window_status": "open" if left else "closed"})
    if not goal or sold is None:
        result.update({"performance": None, "missing_or_zero_goal": not goal,
                       "missing_units_sold": sold is None})
        return result

    metrics = {"goal_completion": Decimal(sold) / goal}
    if left:
        needed = max(0, goal - sold)
        metrics.update({"remaining_units_needed": needed,
                        "required_units_per_day": Decimal(needed) / left,
                        "stock_shortfall_without_inbound": max(0, needed - stock)
                        if stock is not None else None})
        if linear:
            expected = Decimal(goal) * elapsed / window
            metrics.update({"linear_plan_to_date": expected,
                            "variance_to_linear_plan": sold - expected})
    else:
        metrics["final_variance_units"] = sold - goal
    result["performance"] = metrics
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--linear-plan", action="store_true",
                        help="Compare open windows with an even daily plan")
    args = parser.parse_args()
    seen, releases = set(), []
    cutoff = None
    for row in records(args.csv, parse):
        if cutoff and row["cutoff_date"] != cutoff:
            raise ValueError("Use one cutoff date per file")
        cutoff = row["cutoff_date"]
        key = (row["market"], row["variant_key"])
        if key in seen:
            raise ValueError("Duplicate market and variant_key. Separate repeat releases.")
        seen.add(key)
        releases.append(evaluate(row, args.linear_plan))
    return {"cutoff_date": cutoff, "linear_plan": args.linear_plan, "releases": releases}


if __name__ == "__main__":
    try:
        print(json.dumps(main(), default=json_value, allow_nan=False, indent=2))
    except (OSError, csv.Error, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(2)
