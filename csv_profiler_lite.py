#!/usr/bin/env python3
"""csv-profiler-lite: profile a CSV file with zero dependencies.

Reports row/column counts, missing values, inferred types, uniqueness,
top values, duplicate rows, and basic numeric statistics.

Built with AI assistance under Mohamed's supervision and review.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from collections import Counter
from datetime import date, datetime
from pathlib import Path

BOOL_VALUES = {"true", "false", "yes", "no"}


def _is_int(value: str) -> bool:
    try:
        int(value)
        return True
    except ValueError:
        return False


def _is_float(value: str) -> bool:
    try:
        float(value)
        return True
    except ValueError:
        return False


def _is_date(value: str) -> bool:
    for parser in (date.fromisoformat, datetime.fromisoformat):
        try:
            parser(value)
            return True
        except ValueError:
            continue
    return False


def infer_type(values: list[str]) -> str:
    """Infer a column type from its non-empty values."""
    if not values:
        return "empty"
    if all(_is_int(v) for v in values):
        return "integer"
    if all(_is_float(v) for v in values):
        return "float"
    if all(v.lower() in BOOL_VALUES for v in values):
        return "boolean"
    if all(_is_date(v) for v in values):
        return "date"
    return "text"


def profile_rows(header: list[str], rows: list[list[str]], top: int = 5) -> dict:
    """Build a profile dict from a header and data rows (pure, testable)."""
    width = len(header)
    normalized = [(row + [""] * width)[:width] for row in rows]
    columns = []
    for idx, name in enumerate(header):
        raw = [row[idx].strip() for row in normalized]
        present = [v for v in raw if v != ""]
        col_type = infer_type(present)
        column = {
            "name": name,
            "type": col_type,
            "count": len(present),
            "missing": len(raw) - len(present),
            "unique": len(set(present)),
            "top_values": [
                {"value": value, "count": count}
                for value, count in Counter(present).most_common(top)
            ],
        }
        if col_type in ("integer", "float") and present:
            numbers = [float(v) for v in present]
            column["numeric"] = {
                "min": min(numbers),
                "max": max(numbers),
                "mean": round(statistics.fmean(numbers), 6),
                "median": statistics.median(numbers),
            }
        columns.append(column)
    duplicate_rows = len(normalized) - len({tuple(r) for r in normalized})
    return {
        "rows": len(normalized),
        "columns": width,
        "duplicate_rows": duplicate_rows,
        "column_profiles": columns,
    }


def profile_file(path: str | Path, delimiter: str | None = None, top: int = 5) -> dict:
    """Read a CSV file (UTF-8, BOM tolerated) and profile it."""
    text_path = Path(path)
    with text_path.open(newline="", encoding="utf-8-sig") as handle:
        sample = handle.read(8192)
        handle.seek(0)
        if delimiter is None:
            try:
                delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
            except csv.Error:
                delimiter = ","
        reader = csv.reader(handle, delimiter=delimiter)
        all_rows = list(reader)
    if not all_rows:
        return {"file": str(text_path), "rows": 0, "columns": 0,
                "duplicate_rows": 0, "column_profiles": []}
    header = [h.strip() or f"column_{i + 1}" for i, h in enumerate(all_rows[0])]
    profile = profile_rows(header, all_rows[1:], top=top)
    profile["file"] = str(text_path)
    profile["delimiter"] = delimiter
    return profile


def format_text(profile: dict) -> str:
    lines = [
        f"File: {profile.get('file', '-')}",
        f"Rows: {profile['rows']}  Columns: {profile['columns']}  "
        f"Duplicate rows: {profile['duplicate_rows']}",
        "",
    ]
    for col in profile["column_profiles"]:
        line = (
            f"- {col['name']} [{col['type']}] count={col['count']} "
            f"missing={col['missing']} unique={col['unique']}"
        )
        if "numeric" in col:
            n = col["numeric"]
            line += f" min={n['min']} max={n['max']} mean={n['mean']} median={n['median']}"
        lines.append(line)
        if col["top_values"]:
            tops = ", ".join(f"{t['value']}×{t['count']}" for t in col["top_values"])
            lines.append(f"    top: {tops}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Profile a CSV file: types, missing values, uniqueness, "
                    "top values and numeric stats. No dependencies.")
    parser.add_argument("file", help="Path to the CSV file")
    parser.add_argument("--delimiter", default=None,
                        help="Field delimiter (default: auto-detect , ; tab |)")
    parser.add_argument("--top", type=int, default=5,
                        help="How many top values per column (default: 5)")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args(argv)
    if args.top < 0:
        parser.error("--top must be >= 0")
    try:
        profile = profile_file(args.file, delimiter=args.delimiter, top=args.top)
    except FileNotFoundError:
        print(f"error: file not found: {args.file}", file=sys.stderr)
        return 2
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        print(f"error: could not read CSV: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(profile, ensure_ascii=False, indent=2) if args.json
          else format_text(profile))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
