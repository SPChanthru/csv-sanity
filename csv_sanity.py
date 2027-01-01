#!/usr/bin/env python3
"""Quick sanity check for messy CSV files before loading into SQL or Power BI."""

from __future__ import annotations

import argparse
from collections import Counter
import csv
import sys
from pathlib import Path


MAX_SAMPLE_KEYS = 5


def inspect_csv(path: Path, key_col: str | None = None) -> int:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        if not headers:
            print("No header row found.")
            return 0

        if key_col is not None and key_col not in headers:
            available = ", ".join(headers)
            print(
                f"Key column '{key_col}' not found. Available columns: {available}",
                file=sys.stderr,
            )
            return 1

        null_counts = {h: 0 for h in headers}
        row_count = 0
        seen_rows: set[tuple[tuple[str | None, ...], tuple[str, ...]]] = set()
        duplicate_rows = 0

        key_counts: Counter[str] = Counter()
        null_keys = 0

        for row in reader:
            row_count += 1
            extra_cells = tuple(row.get(None) or ())
            row_sig = (tuple(row.get(h) for h in headers), extra_cells)
            if row_sig in seen_rows:
                duplicate_rows += 1
            else:
                seen_rows.add(row_sig)

            for h in headers:
                val = row.get(h)
                if val is None or val.strip() == "":
                    null_counts[h] += 1

            if key_col is not None:
                kval = row.get(key_col)
                if kval is None or kval.strip() == "":
                    null_keys += 1
                else:
                    key_counts[kval] += 1

    print(f"File: {path.name}")
    print(
        f"Rows: {row_count:,} | Columns: {len(headers)} | "
        f"Exact duplicate rows: {duplicate_rows:,}"
    )

    if key_col is not None:
        dupes = [(k, c) for k, c in key_counts.most_common() if c > 1]
        extra_key_rows = sum(c - 1 for _, c in dupes)
        print()
        if not dupes and null_keys == 0:
            print(
                f"Key check ({key_col}): OK "
                f"({len(key_counts):,} unique values, 0 nulls)"
            )
        else:
            print(f"Key check ({key_col}):")
            print(
                f"  Duplicate key values: {len(dupes):,} "
                f"({extra_key_rows:,} extra rows)"
            )
            if null_keys > 0:
                print(f"  Null/blank keys: {null_keys:,}")
            if dupes:
                samples = ", ".join(
                    f"{k!r} ({c}x)" for k, c in dupes[:MAX_SAMPLE_KEYS]
                )
                remaining = len(dupes) - MAX_SAMPLE_KEYS
                if remaining > 0:
                    samples += f", +{remaining} more"
                print(f"  Sample offending keys: {samples}")

    print()
    print(f"{'Column':30s} {'Nulls':>8s} {'Null %':>8s}")
    print("-" * 48)
    for h in headers:
        n = null_counts[h]
        pct = (n / row_count * 100.0) if row_count else 0.0
        print(f"{h[:30]:30s} {n:8d} {pct:7.1f}%")

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Basic CSV sanity checker (v0.1)")
    parser.add_argument("csv_file", type=Path, help="Path to CSV file")
    parser.add_argument(
        "-k",
        "--key",
        help="Optional key column to check for duplicate values",
    )
    args = parser.parse_args()

    if not args.csv_file.exists():
        print(f"File not found: {args.csv_file}", file=sys.stderr)
        return 1

    return inspect_csv(args.csv_file, key_col=args.key)


if __name__ == "__main__":
    raise SystemExit(main())
