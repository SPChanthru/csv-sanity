#!/usr/bin/env python3
"""Quick sanity check for messy CSV files before loading into SQL or Power BI."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def inspect_csv(path: Path) -> None:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        if not headers:
            print("No header row found.")
            return

        null_counts = {h: 0 for h in headers}
        row_count = 0

        for row in reader:
            row_count += 1
            for h in headers:
                val = row.get(h)
                if val is None or val.strip() == "":
                    null_counts[h] += 1

    print(f"File: {path.name}")
    print(f"Rows: {row_count:,} | Columns: {len(headers)}\n")
    print(f"{'Column':30s} {'Nulls':>8s} {'Null %':>8s}")
    print("-" * 48)
    for h in headers:
        n = null_counts[h]
        pct = (n / row_count * 100.0) if row_count else 0.0
        print(f"{h[:30]:30s} {n:8d} {pct:7.1f}%")


def main() -> int:
    parser = argparse.ArgumentParser(description="Basic CSV sanity checker (v0.1)")
    parser.add_argument("csv_file", type=Path, help="Path to CSV file")
    args = parser.parse_args()

    if not args.csv_file.exists():
        print(f"File not found: {args.csv_file}", file=sys.stderr)
        return 1

    inspect_csv(args.csv_file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
