#!/usr/bin/env python3
"""Compare the non-figure outputs of two runs of the LVDC validation pipeline.

The script compares, file by file, the outputs written by run_all.sh under
out/<DATASET>/<RUN_ID>/ and out/reporting/<RUN_ID>/ for two run identifiers.
Figure files (.pdf, .svg, .png) are skipped. Before comparing:
  - the run identifier of each run is replaced by a common placeholder;
  - the "created_utc" fields of JSON files and columns of CSV files are removed.
Every other difference is reported. Nothing is written or modified.

Usage (from the repository root):
    python3 scripts/tools/compare_runs.py --old <R1_RUN_ID> --new <R2_RUN_ID>
    python3 scripts/tools/compare_runs.py --old <R1_RUN_ID> --new <R2_RUN_ID> --datasets A B

Exit status: 0 if all compared files are identical, 1 otherwise.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path

SKIP_SUFFIXES = {".pdf", ".svg", ".png"}
DROP_KEYS = {"created_utc"}
PLACEHOLDER = "<RUN_ID>"


def collect(out_root: Path, run_id: str, datasets: list[str]) -> dict[str, Path]:
    """Return {relative key: path} for all non-figure files of a run."""
    files: dict[str, Path] = {}
    for group in [*datasets, "reporting"]:
        base = out_root / group / run_id
        if not base.is_dir():
            print(f"WARNING: folder not found: {base}")
            continue
        for path in sorted(base.rglob("*")):
            if path.is_file() and path.suffix.lower() not in SKIP_SUFFIXES:
                files[f"{group}/{path.relative_to(base).as_posix()}"] = path
    return files


def drop_keys(obj):
    """Remove the DROP_KEYS fields from a JSON object, at any depth."""
    if isinstance(obj, dict):
        return {k: drop_keys(v) for k, v in obj.items() if k not in DROP_KEYS}
    if isinstance(obj, list):
        return [drop_keys(v) for v in obj]
    return obj


def drop_csv_columns(text: str) -> str:
    """Remove the DROP_KEYS columns from a CSV table, if its header has them."""
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        return text
    keep = [i for i, name in enumerate(rows[0]) if name not in DROP_KEYS]
    if len(keep) == len(rows[0]):
        return text
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    for row in rows:
        writer.writerow([row[i] for i in keep if i < len(row)])
    return out.getvalue()


def normalised(path: Path, run_id: str) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    suffix = path.suffix.lower()
    if suffix == ".json":
        try:
            text = json.dumps(drop_keys(json.loads(text)), indent=1, sort_keys=True, ensure_ascii=False)
        except json.JSONDecodeError:
            pass
    elif suffix == ".csv":
        text = drop_csv_columns(text)
    return text.replace(run_id, PLACEHOLDER)


def first_difference(a: str, b: str) -> str:
    la, lb = a.splitlines(), b.splitlines()
    for i, (x, y) in enumerate(zip(la, lb), start=1):
        if x != y:
            return f"line {i}:\n      old: {x[:160]}\n      new: {y[:160]}"
    return f"different number of lines ({len(la)} old, {len(lb)} new)"


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare the non-figure outputs of two pipeline runs.")
    parser.add_argument("--old", required=True, help="Run identifier of the reference run (round 1).")
    parser.add_argument("--new", required=True, help="Run identifier of the new run (round 2).")
    parser.add_argument("--datasets", nargs="+", default=["A", "B"], help="Datasets to compare (default: A B).")
    parser.add_argument("--out-root", default="out", help="Output root folder (default: out).")
    args = parser.parse_args()

    out_root = Path(args.out_root)
    old = collect(out_root, args.old, args.datasets)
    new = collect(out_root, args.new, args.datasets)

    only_old = sorted(set(old) - set(new))
    only_new = sorted(set(new) - set(old))
    common = sorted(set(old) & set(new))
    different = []
    for key in common:
        a, b = normalised(old[key], args.old), normalised(new[key], args.new)
        if a != b:
            different.append((key, first_difference(a, b)))

    print(f"Compared files: {len(common)} (figures skipped)")
    print(f"Identical     : {len(common) - len(different)}")
    print(f"Different     : {len(different)}")
    for key, info in different:
        print(f"  * {key}\n    {info}")
    for label, keys in (("Only in the old run", only_old), ("Only in the new run", only_new)):
        if keys:
            print(f"{label}: {len(keys)}")
            for key in keys:
                print(f"  - {key}")

    ok = not (different or only_old or only_new) and len(common) > 0
    print("RESULT:", "all compared outputs are identical" if ok else "differences found")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
