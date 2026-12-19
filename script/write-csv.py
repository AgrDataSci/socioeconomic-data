# /// script
# requires-python = ">=3.12"
# dependencies = ["pandas", "pyarrow"]
# ///
"""Writes a CSV beside every Parquet table in data/, for people and tools that do not read
Parquet. UTF-8, comma separated, text quoted where needed. Run after any build script.

    uv run script/write-csv.py"""

from pathlib import Path

import pandas as pd

for p in sorted(Path("data").rglob("*.parquet")):
    d = pd.read_parquet(p)
    out = p.with_suffix(".csv")
    d.to_csv(out, index=False)
    print(f"{out}  {len(d):,} rows  {out.stat().st_size / 1e6:.1f} MB")
