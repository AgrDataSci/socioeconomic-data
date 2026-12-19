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
th = pd.read_parquet("data/tricot-linked/households.parquet")
tl = pd.read_parquet("data/tricot-linked/links.parquet")
ts = pd.read_parquet("data/tricot-linked/trial_sites.parquet")
SURVEY = {
    "trifinio_baseline_2015": "Trifinio baseline (Guatemala, Honduras, El Salvador)",
    "trifinio_endline_2018": "Trifinio endline (same households)",
    "rwanda_cassava_2021a": "Rwanda cassava trial, season 2021A",
    "rwanda_potato_2021a": "Rwanda potato trial, season 2021A",
    "rwanda_potato_2021b": "Rwanda potato trial, season 2021B",
    "rhomis_v2_ng_iit_2020": "Nigeria cassava trials (households already in the RHoMIS table)",
}
linked = tl.groupby("survey").agg(households=("id_unique", "nunique"), sites=("site_id", "nunique"), trials=("trial_id", lambda s: ", ".join(sorted(set(s)))), crop=("crop", "first")).reset_index()
tsum = th.groupby("survey").agg(households=("id_unique", "size"), year=("year", "first"), coords=("cell_lat", "count")).reindex(list(SURVEY)[:5]).reset_index()
tsum["linked"] = tsum.survey.map(linked.set_index("survey").households).fillna(0).astype(int)
tsum = pd.DataFrame({
    "survey": tsum.survey.map(lambda s: f"`{s}`"), "what": tsum.survey.map(SURVEY), "year": tsum.year, "households": tsum.households.map(n),
    "with coordinates": tsum.coords.map(n), "linked to a trial site": tsum.linked.map(n),
})
ltab = pd.DataFrame({
    "survey": linked.survey.map(lambda s: f"`{s}`"), "crop": linked.crop, "tricot-data trials": linked.trials.map(lambda s: ", ".join(f"`{x}`" for x in s.split(", "))),
    "households linked": linked.households.map(n), "trial sites": linked.sites.map(n),
})
tcols = [c for c in th.columns if c not in ("survey", "round", "id_unique", "household_id", "iso", "year", "gps_source")]
tcover = pd.DataFrame({"column": [f"`{c}`" for c in tcols], **{s.split("_", 1)[0] + " " + s.split("_", 1)[1].replace("_", " "): [n(th.loc[th.survey == s, c].notna().sum()) for c in tcols] for s in list(SURVEY)[:5]}})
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

- **Two kinds of data.** The global RHoMIS survey describes the farm population around a place. The tricot-linked surveys were answered by the participants of tricot trials and link to their trial sites.
- **Global survey.** The Rural Household Multiple Indicator Survey (RHoMIS), version 2.0, [doi:10.7910/DVN/WS38SA](https://doi.org/10.7910/DVN/WS38SA), CC0 1.0.
- **{n(len(hh))} farm households** in **{hh.iso.nunique()} countries**, from **{hh.id_proj.nunique()} projects**, surveyed from {hh.year.min()} to {hh.year.max()}.
- {n(hh.cell_lat.notna().sum())} households have coordinates, rounded by the source to cells of 0.1 degree, about 11 km.
- {n(cr.id_unique.nunique())} households have crop rows, {n(len(cr))} rows on {cr.crop.nunique()} crop names.
- The data are uneven. Projects were not sampled to represent a country, and not every project asked every question. Food security covers {hh.food_insecurity.notna().mean():.0%} of households and poverty likelihood {hh.poverty_likelihood.notna().mean():.0%}. An empty value means the project did not ask.
- The RHoMIS households are the farm population around a place, not the farmers of a trial, with one exception listed below.
- **tricot-linked surveys.** {n(len(th))} survey records from {n(th.household_id.nunique())} households in Guatemala, Honduras, El Salvador and Rwanda, CC0 1.0. {n(tl.id_unique.nunique())} households link to {n(tl.site_id.nunique())} trial sites of {tl.trial_id.nunique()} tricot-data trials, including {n(tl[tl.table == "rhomis_households"].id_unique.nunique())} Nigerian households of the RHoMIS table.

## Datasets

| Dataset | Source and version | Authors | License | Tables here | Skill |
|---|---|---|---|---|---|
| RHoMIS households | [Harvard Dataverse](https://doi.org/10.7910/DVN/WS38SA), version 2.0, released 2026-06-23 | Gorman, L. et al. | CC0 1.0 | `rhomis_households.parquet`, `rhomis_crops.parquet` | [`rhomis-households`](skills/rhomis-households/SKILL.md) |
| Trifinio baseline, 2015 | [Harvard Dataverse](https://doi.org/10.7910/DVN/PA2BCY) | van Etten, J., de Sousa, K., Hammond, J., Suchini, J. G., Mercado, L., van Wijk, M. | CC0 1.0 | `tricot-linked/households.parquet`, `tricot-linked/links.parquet` | [`tricot-linked-households`](skills/tricot-linked-households/SKILL.md) |
| Trifinio endline, 2018 | First released here | van Etten, J., de Sousa, K., Hammond, J., Suchini, J. G., Mercado, L., van Wijk, M. | CC0 1.0 | same | same |
| Rwanda cassava and potato trial surveys, 2020 to 2021 | First released here | Manners, R., Mendes, T., Rukundo, P., Nyirahabimana, H. | CC0 1.0 | same | same |

## Files

| File | One row per | Rows | Columns | Size |
|---|---|---:|---:|---:|
| [`data/rhomis_households.parquet`](data/rhomis_households.parquet) | household | {n(len(hh))} | {hh.shape[1]} | {size["rhomis_households.parquet"]:.1f} MB |
| [`data/rhomis_crops.parquet`](data/rhomis_crops.parquet) | household and crop | {n(len(cr))} | {cr.shape[1]} | {size["rhomis_crops.parquet"]:.1f} MB |

| [`data/tricot-linked/households.parquet`](data/tricot-linked/households.parquet) | household and survey round | {n(len(th))} | {th.shape[1]} | {Path("data/tricot-linked/households.parquet").stat().st_size / 1e6:.2f} MB |
| [`data/tricot-linked/links.parquet`](data/tricot-linked/links.parquet) | household and trial site | {n(len(tl))} | {tl.shape[1]} | {Path("data/tricot-linked/links.parquet").stat().st_size / 1e6:.2f} MB |
| [`data/tricot-linked/trial_sites.parquet`](data/tricot-linked/trial_sites.parquet) | trial site of tricot-data | {n(len(ts))} | {ts.shape[1]} | {Path("data/tricot-linked/trial_sites.parquet").stat().st_size / 1e6:.2f} MB |
| [`links/rhomis-tricot.csv`](links/rhomis-tricot.csv), [`links/participants-tricot.csv`](links/participants-tricot.csv) | link, in the shared maniva format | {n(sum(1 for _ in open("links/rhomis-tricot.csv")) - 1)}, {n(sum(1 for _ in open("links/participants-tricot.csv")) - 1)} | 17 | CSV, see [`LINKS.md`](LINKS.md) |

The household tables are keyed by `id_unique` and the trial site tables by `site_id`. Every decision that changes a value is in [docs/SOURCES.md](docs/SOURCES.md).

## By country

{table(countries, right)}

## By crop

The 40 crop names with the most households, of {cr.crop.nunique()}. A household lists up to eight crops. Names follow the tricot crop names where the build maps them, and keep the survey's own name elsewhere. [docs/TRICOT-OVERLAP.md](docs/TRICOT-OVERLAP.md) lists the names that still differ.

{table(top, ["households", "countries"])}

## What each household row holds

{table(cover, ["households with a value", "share", "countries"])}

Each crop row holds the harvest, the amounts sold and eaten, income and price, what the crop is used for, who controls its revenue and consumption, and whether it got improved seed, fertiliser, irrigation, pesticides or storage.

## On-farm trials linked to households

`trial_sites.parquet` holds every trial site of tricot-data, {n(len(ts))} sites of {n(ts.trial_id.nunique())} trials, in two linked groups.

| group | `link` | trials | trial sites | with 30 or more households in the cell |
|---|---|---:|---:|---:|
| Linked by household. The participant's own household answered a survey | `id` | {n(ts[ts.link == "id"].trial_id.nunique())} | {n((ts.link == "id").sum())} | {n(ts[ts.link == "id"].enough_households.sum())} |
| Linked by cell. RHoMIS households surveyed in the same 0.1 degree cell as the site, about 11 km | `cell` | {n(ts[ts.link == "cell"].trial_id.nunique())} | {n((ts.link == "cell").sum())} | {n(ts[ts.link == "cell"].enough_households.sum())} |
| Not linked | `none` | {n(ts[ts.link == "none"].trial_id.nunique())} | {n((ts.link == "none").sum())} | 0 |

For a site linked by cell the table gives the number of households in the cell, how many grow the trial crop, the projects and years they come from, and the medians of the six indicators that describe a place. The medians are filled only with 30 or more households. `site_cell_lat` and `site_cell_lon` match the `cell_lat` and `cell_lon` of `rhomis_households`, to fetch the households themselves. The cell is the link rule that every maniva data layer shares, see [`LINKS.md`](LINKS.md). Every table is also a CSV of the same name.

## tricot-linked surveys

These households took part in tricot trials, or were the comparison group of one. Read them with the [`tricot-linked-households`](skills/tricot-linked-households/SKILL.md) skill.

{table(tsum, ["year", "households", "with coordinates", "linked to a trial site"])}

The Trifinio surveys are a panel. `household_id` is the same in both rounds, and `study_arm` says whether the household received tricot packages, joined a group variety selection, or was a control.

`links.parquet` joins a household to its site in [tricot-data](https://github.com/AgrDataSci/tricot-data) through `trial_id` and `site_id`.

{table(ltab, ["households linked", "trial sites"])}

Households with a value, per column and survey. An empty cell in the data means the survey did not ask or the source did not compute it.

{table(tcover, list(tcover.columns[1:]))}

## Links to other maniva layers

- [docs/TRICOT-OVERLAP.md](docs/TRICOT-OVERLAP.md) shows the crops and places these households share with the trials of [tricot-data](https://github.com/AgrDataSci/tricot-data).
- [environment-data](https://github.com/AgrDataSci/environment-data) gives weather, elevation and soil for the same points.

## Under development

Further household surveys and richer socioeconomic indicators will join as sources with an open license are prepared. Each will keep its own authors and license.
"""
Path("AVAILABLE-DATA.md").write_text(md)
print(md)
