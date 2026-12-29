"""Validate a single-currency bill and print its verified settlement."""
import argparse
import json
from pathlib import Path

from . import settle
from .money import CURRENCIES
from .verify import verify


def fields(obj, required, optional=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys() <= set(required) | set(optional):
        raise ValueError("Expected fields: " + ", ".join(required))


def run(bill):
    fields(bill, ("currency", "members", "purchases"), ("payments",))
    if bill["currency"] not in CURRENCIES:
        raise ValueError("Unsupported currency")
    for key, required, optional in (
        ("members", ("user_id",), ()),
        ("purchases", ("payer_id", "amount"), ("beneficiary_id",)),
        ("payments", ("sender_id", "receiver_id", "base_amount"), ()),
    ):
        rows = bill.get(key, [])
        if not isinstance(rows, list):
            raise ValueError(key + " must be a list")
        for row in rows:
            fields(row, required, optional)
            for name, value in row.items():
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(name + " must be a non-empty string")
    result = settle(**bill)
    verify(bill, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bill", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.bill.read_text(encoding="utf-8")))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
