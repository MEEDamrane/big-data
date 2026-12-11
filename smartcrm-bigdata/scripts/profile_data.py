#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path
import pandas as pd


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path, nargs="?", default=Path("data/raw/olist"))
    args = parser.parse_args()
    report = {}
    for path in sorted(args.path.rglob("*.csv")):
        frame = pd.read_csv(path, low_memory=False)
        report[path.name] = {"rows": len(frame), "columns": list(frame.columns), "nulls": {key: int(value) for key, value in frame.isna().sum().items()}, "duplicate_rows": int(frame.duplicated().sum()), "bytes": path.stat().st_size}
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report else 1


if __name__ == "__main__":
    raise SystemExit(main())

