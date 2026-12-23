"""Audit transparent reported-to-adjusted earnings bridges with explicit tax effects."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation


def number(value, label):
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{label}: expected a finite number")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{label}: expected a finite number") from None
    if not result.is_finite():
        raise ValueError(f"{label}: expected a finite number")
    return result


def nonnegative(value, label):
    result = number(value, label)
    if result < 0:
        raise ValueError(f"{label}: cannot be negative")
    return result


def iso(value):
    if not isinstance(value, str):
        raise ValueError("date must be YYYY-MM-DD")
    parsed = date.fromisoformat(value)
    if str(parsed) != value:
        raise ValueError("date must be YYYY-MM-DD")
    return parsed


def identifier(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: nonempty text required")
    return value.strip()


def analyze(data):
    pre_tax = number(data["reported_pre_tax"],"reported_pre_tax")
    tax = number(data["reported_tax"],"reported_tax")
    reported_net = number(data["reported_net"],"reported_net")
    tolerance = nonnegative(data.get("tolerance","0.01"),"tolerance")
    reported_residual = reported_net - (pre_tax-tax)
    names, lines = set(), []
    adjusted_pre_tax, adjusted_tax = pre_tax, tax
    for item in data["adjustments"]:
        name=identifier(item["name"], "item name")
        if name in names:
            raise ValueError("duplicate adjustment")
        names.add(name)
        source=identifier(item["source"],"source")
        change=number(item["pre_tax_change"],"pre_tax_change")
        has_rate="tax_rate" in item
        has_effect="tax_expense_change" in item
        if has_rate==has_effect:
            raise ValueError("provide exactly one tax_rate or tax_expense_change")
        if has_rate:
            rate=number(item["tax_rate"],"tax_rate")
            if not 0<=rate<=1:
                raise ValueError("tax_rate must be in [0,1]")
            tax_change=change*rate
        else:
            tax_change=number(item["tax_expense_change"],"tax_expense_change")
        adjusted_pre_tax += change
        adjusted_tax += tax_change
        lines.append({"name":name,"source":source,"pre_tax_change":change,
                      "tax_expense_change":tax_change,"after_tax_change":change-tax_change})
    result={"reported_net":reported_net,"reported_net_reconciliation_residual":reported_residual,
            "bridge_reconciled":abs(reported_residual)<=tolerance,
            "adjusted_pre_tax":adjusted_pre_tax,"adjusted_tax":adjusted_tax,
            "adjusted_net_from_components":adjusted_pre_tax-adjusted_tax,
            "adjusted_net_from_reported":reported_net+sum((x["after_tax_change"] for x in lines),Decimal(0)),
            "adjustments":lines}
    return result

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON input file, or - for stdin")
    args = parser.parse_args(argv)
    try:
        if args.input == "-":
            data = json.load(sys.stdin, parse_float=Decimal)
        else:
            with open(args.input, encoding="utf-8") as stream:
                data = json.load(stream, parse_float=Decimal)
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        report = analyze(data)
        print(json.dumps(report, default=str, indent=2, sort_keys=True))
    except (OSError, KeyError, TypeError, ValueError, ArithmeticError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
