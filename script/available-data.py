# /// script
# requires-python = ">=3.12"
# dependencies = ["pandas", "pyarrow"]
# ///
"""Writes AVAILABLE-DATA.md from the tables in data/, so the page always matches the data.

    uv run script/available-data.py
"""

from pathlib import Path

import pandas as pd

COUNTRY = {
    "BF": "Burkina Faso", "BI": "Burundi", "BO": "Bolivia", "CD": "DR Congo", "CI": "Côte d'Ivoire",
    "CR": "Costa Rica", "EC": "Ecuador", "ET": "Ethiopia", "GH": "Ghana", "GM": "Gambia",
    "GT": "Guatemala", "IN": "India", "KE": "Kenya", "KH": "Cambodia", "KM": "Comoros",
    "MA": "Morocco", "ML": "Mali", "MW": "Malawi", "NE": "Niger", "NG": "Nigeria", "NI": "Nicaragua",
    "NP": "Nepal", "PE": "Peru", "PH": "Philippines", "PS": "Palestine", "RW": "Rwanda",
    "SL": "Sierra Leone", "SN": "Senegal", "TZ": "Tanzania", "UG": "Uganda", "VN": "Vietnam",
    "ZA": "South Africa", "ZM": "Zambia",
}  # fmt: skip
GROUPS = [
    ("Who", ["household_type", "respondent_sex", "respondent_is_head", "head_education", "hh_size", "hh_adult_equivalents"]),
    ("Land, livestock and water", ["land_cultivated_ha", "land_owned_ha", "land_tenure", "owns_land", "rents_land_in", "livestock_tlu", "irrigates", "irrigation_method", "storage"]),
    ("Market and income", ["harvest_sold_share", "income_ppp", "crop_income_share", "off_farm_income_share", "off_farm_income_any", "female_controlled_share"]),
    ("Food security and poverty", ["food_insecurity", "food_shortage_months", "diet_diversity_bad_season", "poverty_likelihood"]),
]  # fmt: skip


def n(x):
    return f"{int(x):,}"


def table(df, right=()):
    head = "| " + " | ".join(df.columns) + " |"
    rule = "|" + "|".join("---:" if c in right else "---" for c in df.columns) + "|"
    return "\n".join([head, rule, *["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]])


hh = pd.read_parquet("data/rhomis_households.parquet")
cr = pd.read_parquet("data/rhomis_crops.parquet")
assert set(hh.iso) <= set(COUNTRY), "add the new country to COUNTRY"
size = {f.name: f.stat().st_size / 1e6 for f in Path("data").glob("*.parquet")}

by = hh.groupby("iso").agg(
    households=("id_unique", "size"), coords=("cell_lat", "count"), projects=("id_proj", "nunique"),
    first=("year", "min"), last=("year", "max"), food=("food_insecurity", "count"), poverty=("poverty_likelihood", "count"),
).reset_index().sort_values("households", ascending=False)  # fmt: skip
by["crops"] = by.iso.map(cr.groupby("iso").id_unique.nunique()).fillna(0)
countries = pd.DataFrame({
    "country": by.iso.map(COUNTRY), "code": by.iso, "households": by.households.map(n), "with coordinates": by.coords.map(n),
    "projects": by.projects, "years": [f"{a}" if a == b else f"{a} to {b}" for a, b in zip(by["first"], by["last"])],
    "with crop rows": by.crops.map(n), "with food security": by.food.map(n), "with poverty likelihood": by.poverty.map(n),
})  # fmt: skip
right = ["households", "with coordinates", "projects", "with crop rows", "with food security", "with poverty likelihood"]

top = cr.groupby("crop").agg(households=("id_unique", "nunique"), countries=("iso", "nunique")).sort_values("households", ascending=False).head(40).reset_index()
top["households"] = top.households.map(n)

cover = []
for g, cols in GROUPS:
    for c in cols:
        cover.append((g, f"`{c}`", n(hh[c].notna().sum()), f"{hh[c].notna().mean():.0%}", hh.loc[hh[c].notna(), "iso"].nunique()))
cover = pd.DataFrame(cover, columns=["group", "column", "households with a value", "share", "countries"])

md = f"""# Available data

*Written by [`script/available-data.py`](script/available-data.py) from the tables in `data/`. Do not edit by hand.*

This page says what socioeconomic-data holds, so you can judge whether it fits your question before loading anything. The data are redistributed. Their authors and license are in [DATA-LICENSES.md](DATA-LICENSES.md).

## In short

- **One source so far**, the Rural Household Multiple Indicator Survey (RHoMIS), version 2.0, [doi:10.7910/DVN/WS38SA](https://doi.org/10.7910/DVN/WS38SA), CC0 1.0.
- **{n(len(hh))} farm households** in **{hh.iso.nunique()} countries**, from **{hh.id_proj.nunique()} projects**, surveyed from {hh.year.min()} to {hh.year.max()}.
- {n(hh.cell_lat.notna().sum())} households have coordinates, rounded by the source to cells of 0.1 degree, about 11 km.
- {n(cr.id_unique.nunique())} households have crop rows, {n(len(cr))} rows on {cr.crop.nunique()} crop names.
- The data are uneven. Projects were not sampled to represent a country, and not every project asked every question. Food security covers {hh.food_insecurity.notna().mean():.0%} of households and poverty likelihood {hh.poverty_likelihood.notna().mean():.0%}. An empty value means the project did not ask.
- The households are the farm population around a place. They are never the farmers of a trial.

## Datasets

| Dataset | Source and version | Authors | License | Tables here | Skill |
|---|---|---|---|---|---|
| RHoMIS households | [Harvard Dataverse](https://doi.org/10.7910/DVN/WS38SA), version 2.0, released 2026-06-23 | Gorman, L. et al. | CC0 1.0 | `rhomis_households.parquet`, `rhomis_crops.parquet` | [`rhomis-households`](skills/rhomis-households/SKILL.md) |

## Files

| File | One row per | Rows | Columns | Size |
|---|---|---:|---:|---:|
| [`data/rhomis_households.parquet`](data/rhomis_households.parquet) | household | {n(len(hh))} | {hh.shape[1]} | {size["rhomis_households.parquet"]:.1f} MB |
| [`data/rhomis_crops.parquet`](data/rhomis_crops.parquet) | household and crop | {n(len(cr))} | {cr.shape[1]} | {size["rhomis_crops.parquet"]:.1f} MB |

Both are keyed by `id_unique`. Every decision that changes a value is in [docs/SOURCES.md](docs/SOURCES.md).

## By country

{table(countries, right)}

## By crop

The 40 crop names with the most households, of {cr.crop.nunique()}. A household lists up to eight crops. Names follow the tricot crop names where the build maps them, and keep the survey's own name elsewhere. [docs/TRICOT-OVERLAP.md](docs/TRICOT-OVERLAP.md) lists the names that still differ.

{table(top, ["households", "countries"])}

## What each household row holds

{table(cover, ["households with a value", "share", "countries"])}

Each crop row holds the harvest, the amounts sold and eaten, income and price, what the crop is used for, who controls its revenue and consumption, and whether it got improved seed, fertiliser, irrigation, pesticides or storage.

## Links to other maniva layers

- [docs/TRICOT-OVERLAP.md](docs/TRICOT-OVERLAP.md) shows the crops and places these households share with the trials of [tricot-data](https://github.com/AgrDataSci/tricot-data).
- [environment-data](https://github.com/AgrDataSci/environment-data) gives weather, elevation and soil for the same points.

## Under development

Further household surveys and richer socioeconomic indicators will join as sources with an open license are prepared. Each will keep its own authors and license.
"""
Path("AVAILABLE-DATA.md").write_text(md)
print(md)
