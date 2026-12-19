# /// script
# requires-python = ">=3.12"
# dependencies = ["duckdb", "numpy", "pandas", "pyarrow", "scipy"]
# ///
"""Where the RHoMIS households and the public tricot trial sites meet, by crop, country and
distance. Writes docs/tricot-overlap.csv and docs/TRICOT-OVERLAP.md. Changes nothing in data/.

    uv run script/check-tricot-overlap.py [--sites sites.parquet] [--read-on 2026-12-17]

Sites come from the latest tricot-data release unless --sites names a local parquet with
trial_id, site_id, crop, country_iso3, latitude and longitude. Crop names are joined through
script/tricot-crops.csv, a proposal that the build does not apply yet. The coverage rule is the
link rule that every maniva data layer shares (LINKS.md): households in the same 0.1 degree cell
as the site, 30 or more of them for the place medians."""

import argparse
import datetime as dt
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

SITES = "https://github.com/AgrDataSci/tricot-data/releases/latest/download/sites.parquet"
ISO3 = {
    "BF": "BFA", "BI": "BDI", "BO": "BOL", "CD": "COD", "CI": "CIV", "CR": "CRI", "EC": "ECU",
    "ET": "ETH", "GH": "GHA", "GM": "GMB", "GT": "GTM", "IN": "IND", "KE": "KEN", "KH": "KHM",
    "KM": "COM", "MA": "MAR", "ML": "MLI", "MW": "MWI", "NE": "NER", "NG": "NGA", "NI": "NIC",
    "NP": "NPL", "PE": "PER", "PH": "PHL", "PS": "PSE", "RW": "RWA", "SL": "SLE", "SN": "SEN",
    "TZ": "TZA", "UG": "UGA", "VN": "VNM", "ZA": "ZAF", "ZM": "ZMB",
}  # fmt: skip
MIN_HOUSEHOLDS, MIN_SAME_CROP = 30, 10
# tricot site variable, RHoMIS table.column, what still differs
VARIABLES = [
    ("farmer_gender", "households.respondent_sex", "Same categories. tricot adds \"other or not stated\". One is the trial participant, the other the survey respondent"),
    ("education", "households.head_education", "Labels overlap for primary and secondary school. Participant in tricot, household head in RHoMIS"),
    ("hh_type", "households.household_type", "Different categories. Needs a mapping table"),
    ("land_owned", "households.land_owned_ha", "tricot values are not all in hectares (values such as 5000 and 10000 appear). Convert first"),
    ("crop_share_sold", "crops.sold_share", "tricot records 0 to 100, RHoMIS 0 to 1"),
    ("income_share_crop", "households.crop_income_share", "tricot records 0 to 100 for the trial crop, RHoMIS 0 to 1 for all crops"),
    ("control_sales", "crops.revenue_control", "Man, Woman and Both match. RHoMIS adds Head and a few mixed answers"),
    ("irrigated", "households.irrigates, crops.irrigated", "Trial plot in tricot, household or crop in RHoMIS"),
    ("fertilizer_used", "crops.fertiliser", "Trial plot in tricot, crop in RHoMIS"),
    ("pesticide_used", "crops.pesticides", "Trial plot in tricot, crop in RHoMIS"),
    ("intercropped", "crops.intercropped", "Trial plot in tricot, crop in RHoMIS"),
    ("market_travel_time", "none", "No RHoMIS column in these tables"),
    ("age", "none", "No RHoMIS column in these tables"),
]


def xyz(lat, lon):
    la, lo = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float))
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


def chord(km):
    return 2 * np.sin(km / 6371.0088 / 2)


def n(x):
    return f"{int(x):,}"


def table(df, right=()):
    head = "| " + " | ".join(df.columns) + " |"
    rule = "|" + "|".join("---:" if c in right else "---" for c in df.columns) + "|"
    rows = ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join([head, rule, *rows])


ap = argparse.ArgumentParser()
ap.add_argument("--sites", default=SITES)
ap.add_argument("--read-on", default=dt.date.today().isoformat())
ap.add_argument("--source", default="the public tricot-data release")
a = ap.parse_args()

con = duckdb.connect()
if a.sites.startswith("http"):
    con.execute("install httpfs; load httpfs")
sites = con.sql(f"select trial_id, site_id, crop, country_iso3 iso3, latitude lat, longitude lon from '{a.sites}'").df()
svars = con.sql(f"select * from '{a.sites}'").df()
hh = pd.read_parquet("data/rhomis_households.parquet")
cr = pd.read_parquet("data/rhomis_crops.parquet")
links = pd.read_parquet("data/tricot-linked/links.parquet")
ts = pd.read_parquet("data/tricot-linked/trial_sites.parquet")
xw = pd.read_csv("script/tricot-crops.csv")
n_mapped = pd.read_csv("script/rhomis-crops.csv").crop.dropna().nunique()
hh["iso3"], cr["iso3"] = hh.iso.map(ISO3), cr.iso.map(ISO3)
assert hh.iso3.notna().all(), "add the new country to ISO3"

# crop names: a RHoMIS name can stand for several tricot keys (wheat), so the join is long
tkeys, rnames = set(sites.crop), set(cr.crop)
crx = pd.concat(
    [
        cr[["id_unique", "iso3", "crop"]].rename(columns={"crop": "tcrop"}),
        cr.merge(xw, left_on="crop", right_on="rhomis_crop")[["id_unique", "iso3", "tricot_crop"]].rename(columns={"tricot_crop": "tcrop"}),
    ]
).drop_duplicates()
identical = sorted(tkeys & rnames)
same = xw[(xw.match == "same") & xw.tricot_crop.isin(tkeys) & xw.rhomis_crop.isin(rnames)]
broader = xw[(xw.match == "broader") & xw.tricot_crop.isin(tkeys) & xw.rhomis_crop.isin(rnames)]
unmatched = sorted(tkeys - set(crx.tcrop))

# households per 0.1 degree cell, and the cell of each site
key = lambda la, lo: np.round(np.asarray(la, float), 1).astype(str) + " " + np.round(np.asarray(lo, float), 1).astype(str)
hg = hh.dropna(subset=["cell_lat", "cell_lon"]).copy()
hg["cell"] = key(hg.cell_lat, hg.cell_lon)
cells = hg.groupby("cell").size().rename("n")
sg = sites.dropna(subset=["lat", "lon"]).reset_index(drop=True)
sg["cell"] = key(sg.lat, sg.lon)
sg["hh_cell"] = sg.cell.map(cells).fillna(0).astype(int)
grow = crx.merge(hg[["id_unique", "cell"]], on="id_unique").groupby(["cell", "tcrop"]).id_unique.nunique()
sg["same_cell"] = [int(grow.get((c, k), 0)) for c, k in zip(sg.cell, sg.crop)]

out = (
    sites.groupby(["crop", "iso3"]).agg(trials=("trial_id", "nunique"), sites=("site_id", "size")).reset_index()
    .merge(
        sg.groupby(["crop", "iso3"]).agg(
            sites_with_coordinates=("site_id", "size"),
            sites_with_households_cell=("hh_cell", lambda s: int((s > 0).sum())),
            sites_covered_cell=("hh_cell", lambda s: int((s >= MIN_HOUSEHOLDS).sum())),
            sites_same_crop_cell=("same_cell", lambda s: int((s >= MIN_SAME_CROP).sum())),
        ).reset_index(),
        how="left",
    )
    .merge(crx.groupby(["tcrop", "iso3"]).id_unique.nunique().rename("rhomis_households_growing_crop").reset_index().rename(columns={"tcrop": "crop"}), how="left")
    .merge(hh.groupby("iso3").size().rename("rhomis_households_in_country").reset_index(), how="left")
    .fillna(0)
)  # fmt: skip
out[out.columns[2:]] = out[out.columns[2:]].astype(int)
out = out.sort_values(["sites_covered_cell", "sites"], ascending=False)
out.to_csv("docs/tricot-overlap.csv", index=False)

shared = sorted(set(sites.iso3) & set(hh.iso3))
tricot_only = sorted(set(sites.iso3) - set(hh.iso3))
in_country = int(sites.iso3.isin(hh.iso3).sum())
c_any, c_cov = int((sg.hh_cell > 0).sum()), int((sg.hh_cell >= MIN_HOUSEHOLDS).sum())
s_cell = int((sg.same_cell >= MIN_SAME_CROP).sum())
strong = out[out.sites_same_crop_cell >= 100]
place = out[(out.sites_covered_cell >= 100) & (out.sites_same_crop_cell < out.sites_covered_cell / 4)]
show = ["crop", "iso3", "trials", "sites", "sites_with_households_cell", "sites_covered_cell", "sites_same_crop_cell", "rhomis_households_growing_crop"]
names = dict(zip(show, ["crop", "country", "trials", "sites", "sites with households in the cell", "with 30 or more", "with the crop in the cell", "RHoMIS households growing it in the country"]))
right = list(names.values())[2:]


def fmt(df):
    d = df[show].copy()
    for c in show[2:]:
        d[c] = d[c].map(n)
    return table(d.rename(columns=names), right)


cnt = pd.DataFrame(
    [
        (f"`{t}`", f"`{r}`" if r != "none" else "none", n(svars[t].replace("", np.nan).notna().sum()), n(svars.loc[svars[t].replace("", np.nan).notna(), "trial_id"].nunique()), note)
        for t, r, note in VARIABLES
        if t in svars
    ],
    columns=["tricot site variable", "RHoMIS column", "tricot sites with a value", "trials", "What differs"],
)
ren = same.groupby("rhomis_crop").tricot_crop.first().reset_index()
ren["households"] = ren.rhomis_crop.map(lambda c: n(cr.loc[cr.crop == c, "id_unique"].nunique()))
ren = ren.rename(columns={"rhomis_crop": "RHoMIS name", "tricot_crop": "tricot name", "households": "RHoMIS households"})
bro = broader.groupby("rhomis_crop").tricot_crop.agg(", ".join).reset_index()
bro["households"] = bro.rhomis_crop.map(lambda c: n(cr.loc[cr.crop == c, "id_unique"].nunique()))
bro = bro.rename(columns={"rhomis_crop": "RHoMIS name", "tricot_crop": "tricot names it may stand for", "households": "RHoMIS households"})

lt = links.groupby(["survey", "crop", "iso3", "trial_id"]).agg(households=("id_unique", "nunique"), sites=("site_id", "nunique")).reset_index()
lt["in release read"] = lt.trial_id.isin(set(sites.trial_id)).map({True: "yes", False: "no"})
lt["trial_id"] = lt.trial_id.map(lambda s: f"`{s}`")
for c in ("households", "sites"):
    lt[c] = lt[c].map(n)
linked_table = table(lt.rename(columns={"iso3": "country", "trial_id": "trial"}), ["households", "sites"])

gt = ts.groupby("link").agg(trials=("trial_id", "nunique"), sites=("site_id", "size"), enough=("enough_households", "sum"), crops=("crop", "nunique"), countries=("iso3", "nunique")).reindex(["id", "cell", "none"]).fillna(0).astype(int).reset_index()
gt["link"] = gt.link.map({"id": "linked by household", "cell": "linked by cell", "none": "not linked"})
for c in ("trials", "sites", "enough"):
    gt[c] = gt[c].map(n)
groups_table = table(gt.rename(columns={"link": "group", "sites": "trial sites", "enough": "sites with 30 or more households in the cell"}), ["trials", "trial sites", "sites with 30 or more households in the cell", "crops", "countries"])
pt = ts[ts.link == "cell"].groupby(["crop", "iso3"]).agg(trials=("trial_id", "nunique"), sites=("site_id", "size"), enough=("enough_households", "sum"), crop_near=("households_trial_crop", lambda s: int((s >= MIN_SAME_CROP).sum()))).sort_values("sites", ascending=False).head(10).reset_index()
for c in ("sites", "enough", "crop_near"):
    pt[c] = pt[c].map(n)
place_table = table(pt.rename(columns={"iso3": "country", "sites": "sites linked", "enough": "with 30 or more households", "crop_near": "with the trial crop in the cell"}), ["trials", "sites linked", "with 30 or more households", "with the trial crop in the cell"])

md = f"""# Where RHoMIS and tricot meet

*Written by [`script/check-tricot-overlap.py`](../script/check-tricot-overlap.py) from the tables in `data/` and {a.source} read on {a.read_on}. Do not edit by hand. The full table is [`tricot-overlap.csv`](tricot-overlap.csv).*

This page shows which crops and places the household survey and the tricot trials share. It is the evidence for linking the two datasets. RHoMIS households are not the trial farmers. They describe the farm population around a trial site.

## In short

- tricot-data holds {n(sites.trial_id.nunique())} trials and {n(len(sites))} sites on {sites.crop.nunique()} crops in {sites.iso3.nunique()} countries. {n(len(sg))} sites have coordinates.
- RHoMIS holds {n(len(hh))} households in {hh.iso3.nunique()} countries. {n(len(hg))} have coordinates, in {n(len(cells))} cells of 0.1 degree.
- The two share {len(shared)} countries ({", ".join(shared)}). {n(in_country)} tricot sites ({in_country / len(sites):.0%}) are in one of them. tricot countries without RHoMIS households are {", ".join(tricot_only)}.
- {n(c_any)} sites with coordinates ({c_any / len(sg):.0%}) have RHoMIS households in their own 0.1 degree cell (about 11 km), and {n(c_cov)} ({c_cov / len(sg):.0%}) have {MIN_HOUSEHOLDS} or more, enough for the place medians. The cell is the link rule that every maniva data layer shares, see [`LINKS.md`](../LINKS.md).
- {n(s_cell)} sites ({s_cell / len(sg):.0%}) have {MIN_SAME_CROP} or more households growing the trial crop in their cell.
- {len(identical)} of the {len(tkeys)} tricot crop names already match a RHoMIS crop name. {len(ren)} more match after a rename, and {len(bro)} RHoMIS names are broader than the tricot names. {len(unmatched)} tricot crops have no RHoMIS name.

## The shared keys

maniva connects its data layers through what was tested, where and when.

| Key | tricot-data | RHoMIS tables | State |
|---|---|---|---|
| where | `latitude`, `longitude` per site | `cell_lat`, `cell_lon`, cells of 0.1 degree | Works today, by the cell that holds the site |
| what | `crop`, one key per crop | `crop` in `rhomis_crops`, partly in tricot names | Partly. See the crop names below |
| when | planting and assessment dates | survey `year`, 2015 to 2023 | Loose. A survey describes the population in its year, not the trial season |
| who | pseudonymous site and participant | `id_unique` per household | Exists for {links.trial_id.nunique()} trials, through `data/tricot-linked/links.parquet`. Elsewhere the households are not the trial farmers |

## Two groups of linked trials

Every trial site is in [`data/tricot-linked/trial_sites.parquet`](../data/tricot-linked/trial_sites.parquet), with a `link` column.

{groups_table}

- **Linked by household** (`link` is `id`). The participant's own household answered a survey. The join is exact, through `links.parquet`.
- **Linked by cell** (`link` is `cell`). RHoMIS households were surveyed in the same 0.1 degree cell as the site, about 11 km. The table gives how many, how many grow the trial crop, and, with 30 or more households, the medians of the indicators that describe a place. These households are neighbours of the trial, not its participants.
- **Not linked** (`link` is `none`). No surveyed household in the cell, or the site has no coordinates.

Linked by cell, the ten crop and country pairs with the most sites.

{place_table}

## Households that took part in trials

For {links.trial_id.nunique()} trials the participants answered a household survey, so household and trial site join directly. {n(links.id_unique.nunique())} households link to {n(links.site_id.nunique())} sites. {n(links[links.table == "rhomis_households"].id_unique.nunique())} of them are households of the RHoMIS table, in the Nigeria cassava trials. The others are in `data/tricot-linked/households.parquet`. Read them with the [`tricot-linked-households`](../skills/tricot-linked-households/SKILL.md) skill.

{linked_table}

This is the strongest link between the two datasets. The sections below cover every other trial, where the link is by cell.

## Crop names

`script/rhomis-crops.csv` maps the RHoMIS crop tokens to tricot names for {n_mapped} crops. [`script/tricot-crops.csv`](../script/tricot-crops.csv) proposes the rest. It is a proposal used by this page only. The tables in `data/` are unchanged.

**Same crop, different name.** A rename in the build would align them.

{table(ren, ["RHoMIS households"])}

**Broader in RHoMIS.** The survey does not separate these, so a join describes the wider crop.

{table(bro, ["RHoMIS households"])}

**tricot crops with no RHoMIS name.** {", ".join(unmatched)}.

Identical today are {", ".join(identical)}.

## Crop and country pairs with the strongest link

These pairs have 100 or more tricot sites with {MIN_SAME_CROP} or more RHoMIS households growing the same crop in the same cell. Here the survey describes who grows the trial crop around the trial sites, including how much they sell, who controls the revenue and which inputs the crop gets.

{fmt(strong)}

## Pairs where the survey describes the place but not the crop

These pairs have 100 or more sites with {MIN_HOUSEHOLDS} or more households in the cell, but fewer than a quarter of those sites have households in the cell that report the trial crop. The household indicators still describe the population around the sites.

{fmt(place)}

In all, {n(len(out))} crop and country pairs exist in tricot-data. {n((out.sites_with_households_cell > 0).sum())} have at least one site with households in its cell and {n((out.sites_same_crop_cell > 0).sum())} at least one site with the crop in the cell.

## Variables both datasets record

tricot-data keeps socioeconomic variables of the participants beside the trial data. These pair with RHoMIS columns. A pair allows a comparison between trial participants and the surrounding population, after the difference in the last column is handled.

{table(cnt, ["tricot sites with a value", "trials"])}

## What would make the link stronger

1. Apply the renames of `script/tricot-crops.csv` in `script/build-rhomis.py`, so `rhomis_crops.crop` uses the tricot name wherever the crop is the same.
2. Keep `wheat`, `millet`, `eggplant`, `pepper` and `fodder` as they are and document them as broader names, since the survey does not separate the species.
3. Check the Nicaragua crop rows with the RHoMIS team. {n(cr[(cr.iso3 == "NIC") & (cr.crop == "field_pea")].id_unique.nunique())} of {n((hh.iso3 == "NIC").sum())} households there report `field_pea` and none reports common bean, the main crop of the tricot trials in the same area.
4. Build crop, livestock and income tables for the surveys of trial participants, and confirm whether the Guatemala project `s4n` of the RHoMIS table holds households of the Trifinio baseline.
5. Add a mapping table for household type and education labels, in both directions.
6. Add a use case to [tricot-analysis-workflows](https://github.com/AgrDataSci/tricot-analysis-workflows) that compares trial participants with the population around them, starting with the trials whose participants were surveyed.

## How this was computed

Each tricot site with coordinates is matched to the RHoMIS households of the 0.1 degree cell that holds it, the link rule that every maniva data layer shares. RHoMIS publishes household locations only as these cells, so no closer match exists. A site is covered when {MIN_HOUSEHOLDS} or more households share its cell. It has the crop in the cell when {MIN_SAME_CROP} or more of them report the trial crop, by the names above. tricot coordinates are rounded to about 1 km to protect participants, so a site near a cell edge can fall in the neighbouring cell. Run `uv run script/check-tricot-overlap.py` to rebuild this page.
"""
Path("docs/TRICOT-OVERLAP.md").write_text(md)
print(md[:1500])
