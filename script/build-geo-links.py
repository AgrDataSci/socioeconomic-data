# /// script
# requires-python = ">=3.12"
# dependencies = ["duckdb", "numpy", "pandas", "pyarrow", "scipy"]
# ///
"""Links every on-farm trial site of tricot-data to the RHoMIS households, in two groups.

  linked by id     the participant's own household answered a survey (data/tricot-linked/links.parquet)
  linked by place  RHoMIS households surveyed within 50 km of the site

Writes data/tricot-linked/trial_sites.parquet, one row per trial site with its group and the
profile of the households around it, and data/tricot-linked/trial_site_cells.parquet, one row
per site and RHoMIS cell, to fetch the households themselves.

    uv run script/build-geo-links.py [--sites sites.parquet]

Sites come from the latest tricot-data release unless --sites names a local parquet with
trial_id, site_id, crop, country_iso3, latitude and longitude. The rule is the one of
skills/rhomis-households: households within 25 km, widened to 50 km when fewer than 30."""

import argparse
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

SITES = "https://github.com/AgrDataSci/tricot-data/releases/latest/download/sites.parquet"
PLACE = ["harvest_sold_share", "off_farm_income_share", "hh_size", "female_controlled_share", "poverty_likelihood", "livestock_tlu"]
RADIUS, FALLBACK, MIN_HOUSEHOLDS = 25, 50, 30
EARTH = 6371.0088
OUT = Path("data/tricot-linked")


def xyz(lat, lon):
    la, lo = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float))
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


ap = argparse.ArgumentParser()
ap.add_argument("--sites", default=SITES)
ap.add_argument("--datasets", default="https://raw.githubusercontent.com/AgrDataSci/tricot-data/main/datasets.csv")
a = ap.parse_args()
con = duckdb.connect()
if a.sites.startswith("http"):
    con.execute("install httpfs; load httpfs")
sites = con.sql(f"select trial_id, site_id, crop, country_iso3 iso3, latitude lat, longitude lon from '{a.sites}'").df()
hh = pd.read_parquet("data/rhomis_households.parquet")
cr = pd.read_parquet("data/rhomis_crops.parquet")
xw = pd.read_csv("script/tricot-crops.csv")
ids = pd.read_parquet(OUT / "links.parquet")

# households per 0.1 degree cell
hg = hh.dropna(subset=["cell_lat", "cell_lon"]).copy()
cells = hg.groupby(["cell_lat", "cell_lon"]).size().rename("households").reset_index()
cells["cell"] = range(len(cells))
hg = hg.merge(cells[["cell_lat", "cell_lon", "cell"]], on=["cell_lat", "cell_lon"])
tree = cKDTree(xyz(cells.cell_lat, cells.cell_lon))
C = xyz(cells.cell_lat, cells.cell_lon)

# site and cell pairs within 50 km, on the great circle
sg = sites.dropna(subset=["lat", "lon"]).reset_index(drop=True)
P = xyz(sg.lat, sg.lon)
near = tree.query_ball_point(P, 2 * np.sin(FALLBACK / EARTH / 2))
si = np.repeat(np.arange(len(sg)), [len(v) for v in near])
ci = np.fromiter((c for v in near for c in v), int, count=len(si))
km = 2 * EARTH * np.arcsin(np.clip(np.linalg.norm(P[si] - C[ci], axis=1) / 2, 0, 1))
pairs = pd.DataFrame({"s": si, "cell": ci, "km": km, "households": cells.households.values[ci]})
within = pairs[pairs.km <= RADIUS].groupby("s").households.sum().reindex(range(len(sg)), fill_value=0)
sg["radius_km"] = np.where(within >= MIN_HOUSEHOLDS, RADIUS, FALLBACK)
pairs = pairs[pairs.km <= sg.radius_km.values[pairs.s]]
sg["households"] = pairs.groupby("s").households.sum().reindex(range(len(sg)), fill_value=0).values

# households that report the trial crop, by tricot crop name
crx = pd.concat([
    cr[["id_unique", "crop"]].rename(columns={"crop": "tcrop"}),
    cr.merge(xw, left_on="crop", right_on="rhomis_crop")[["id_unique", "tricot_crop"]].rename(columns={"tricot_crop": "tcrop"}),
]).drop_duplicates()  # fmt: skip
cell_of = hg.set_index("id_unique").cell
sg["households_trial_crop"] = 0
for crop, g in sg.groupby("crop"):
    w = np.zeros(len(cells), int)
    k = cell_of.reindex(crx.loc[crx.tcrop == crop, "id_unique"]).dropna().astype(int).value_counts()
    w[k.index.values] = k.values
    p = pairs[pairs.s.isin(g.index)]
    sg.loc[g.index, "households_trial_crop"] = p.assign(n=w[p.cell.values]).groupby("s").n.sum().reindex(g.index, fill_value=0).values

# profile of the place: medians of the indicators that are spatially structured, and who was surveyed
long = pairs[["s", "cell"]].merge(hg[["cell", "id_proj", "year", *PLACE]], on="cell")
med = long.groupby("s")[PLACE].median().add_prefix("median_")
meta = long.groupby("s").agg(projects=("id_proj", "nunique"), first_year=("year", "min"), last_year=("year", "max"))
sg = sg.join(med).join(meta)
enough = sg.households >= MIN_HOUSEHOLDS
sg.loc[~enough, [c for c in sg.columns if c.startswith("median_")]] = np.nan

by_id = ids.groupby("site_id").id_unique.nunique()
out = sites[["trial_id", "site_id", "crop", "iso3"]].merge(sg.drop(columns=["trial_id", "crop", "iso3", "lat", "lon"]), on="site_id", how="left")
out["trial_type"] = out.trial_id.map(pd.read_csv(a.datasets).set_index("trial_id")["type"])
out["site_cell_lat"] = sites.lat.round(1).values
out["site_cell_lon"] = sites.lon.round(1).values
out["households"] = out.households.fillna(0).astype(int)
out["households_trial_crop"] = out.households_trial_crop.fillna(0).astype(int)
out["households_by_id"] = out.site_id.map(by_id).fillna(0).astype(int)
out["enough_households"] = out.households >= MIN_HOUSEHOLDS
out["link"] = np.select([out.households_by_id > 0, out.households > 0], ["id", "place"], "none")
for c in ("radius_km", "projects", "first_year", "last_year"):
    out[c] = out[c].where(out.households > 0).astype("Int64")
out = out[[
    "trial_id", "site_id", "trial_type", "crop", "iso3", "site_cell_lat", "site_cell_lon", "link", "households_by_id", "radius_km", "households",
    "enough_households", "households_trial_crop", "projects", "first_year", "last_year", *[f"median_{c}" for c in PLACE],
]].sort_values(["iso3", "crop", "trial_id", "site_id"])  # fmt: skip
out.to_parquet(OUT / "trial_sites.parquet", index=False, compression="zstd")

pc = pairs.assign(site_id=sg.site_id.values[pairs.s], trial_id=sg.trial_id.values[pairs.s], cell_lat=cells.cell_lat.values[pairs.cell], cell_lon=cells.cell_lon.values[pairs.cell], km=pairs.km.round(1))
pc = pc[["trial_id", "site_id", "cell_lat", "cell_lon", "km", "households"]].sort_values(["trial_id", "site_id", "km"])
pc.to_parquet(OUT / "trial_site_cells.parquet", index=False, compression="zstd")

print(out.link.value_counts().to_string())
print(out.groupby("link").agg(trials=("trial_id", "nunique"), sites=("site_id", "size"), enough=("enough_households", "sum"), crops=("crop", "nunique"), countries=("iso3", "nunique")).to_string())
print("pairs", len(pc), "| files MB", round((OUT / "trial_sites.parquet").stat().st_size / 1e6, 2), round((OUT / "trial_site_cells.parquet").stat().st_size / 1e6, 2))
