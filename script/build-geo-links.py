# /// script
# requires-python = ">=3.12"
# dependencies = ["duckdb", "numpy", "pandas", "pyarrow"]
# ///
"""Links every on-farm trial site of tricot to the household survey data, with the link rules
that every maniva data layer shares (see LINKS.md).

  linked by id    the participant's own household answered a survey (data/tricot-linked/links.parquet)
  linked by cell  RHoMIS households surveyed in the same 0.1 degree cell as the site (about 11 km).
                  RHoMIS publishes household locations only as these cells, so no closer link exists

Writes data/tricot-linked/trial_sites.parquet (and .csv), one row per trial site with its group
and the profile of the households of its cell, and the shared link tables links/rhomis-tricot.csv
and links/participants-tricot.csv.

    uv run script/build-geo-links.py --sites ../tricot-data-raw/docs/trial-xy.csv \\
        --datasets ../tricot-data-raw/datasets.csv

Sites come from docs/trial-xy.csv of tricot-data-raw, the source of tricot-data, using only
trials released or ready for release (status `release`); trials pending the data producer's
approval and embargoed trials are left out. A parquet of the tricot-data release with trial_id,
site_id, crop, country_iso3, latitude and longitude works too. The place medians need 30 or more
households in the cell, as the rhomis-households skill asks."""

import argparse
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

SITES = "https://github.com/AgrDataSci/tricot-data/releases/latest/download/sites.parquet"
PLACE = ["harvest_sold_share", "off_farm_income_share", "hh_size", "female_controlled_share", "poverty_likelihood", "livestock_tlu"]
MIN_HOUSEHOLDS = 30
OUT = Path("data/tricot-linked")
SHARED = Path("links")


def cell_of(lat, lon):
    """The 0.1 degree cell of a point, as RHoMIS publishes household locations."""
    return np.round(np.asarray(lat, float), 1).astype(str) + " " + np.round(np.asarray(lon, float), 1).astype(str)


def read_sites(path, datasets):
    if path.endswith(".csv"):
        t = pd.read_csv(path, dtype={"trial_id": str, "site_id": str})
        t = t[t.status == "release"]
        s = t.rename(columns={"crop_name": "crop", "country": "iso3", "latitude": "lat", "longitude": "lon"})
        types = pd.read_csv(datasets, dtype=str).set_index("trial_id")["type"] if datasets else pd.Series(dtype=str)
        s["trial_type"] = s.trial_id.map(types).fillna(s.data_type)
        return s[["trial_id", "site_id", "crop", "iso3", "lat", "lon", "trial_type"]].reset_index(drop=True)
    con = duckdb.connect()
    if path.startswith("http"):
        con.execute("install httpfs; load httpfs")
    s = con.sql(f"select trial_id, site_id, crop, country_iso3 iso3, latitude lat, longitude lon from '{path}'").df()
    s["trial_type"] = s.trial_id.map(pd.read_csv(datasets).set_index("trial_id")["type"]) if datasets else None
    return s


ap = argparse.ArgumentParser()
ap.add_argument("--sites", default=SITES)
ap.add_argument("--datasets", default="https://raw.githubusercontent.com/AgrDataSci/tricot-data/main/datasets.csv")
a = ap.parse_args()
sites = read_sites(a.sites, a.datasets)
hh = pd.read_parquet("data/rhomis_households.parquet")
cr = pd.read_parquet("data/rhomis_crops.parquet")
xw = pd.read_csv("script/tricot-crops.csv")
ids = pd.read_parquet(OUT / "links.parquet")

# households per 0.1 degree cell
hg = hh.dropna(subset=["cell_lat", "cell_lon"]).copy()
hg["cell"] = cell_of(hg.cell_lat, hg.cell_lon)
sites["cell"] = np.where(sites.lat.notna() & sites.lon.notna(), cell_of(sites.lat.fillna(0), sites.lon.fillna(0)), None)
per_cell = hg.groupby("cell").agg(households=("id_unique", "size"), projects=("id_proj", "nunique"),
                                  first_year=("year", "min"), last_year=("year", "max"))
med = hg.groupby("cell")[PLACE].median().add_prefix("median_")
enough_cells = per_cell.index[per_cell.households >= MIN_HOUSEHOLDS]
med.loc[~med.index.isin(enough_cells)] = np.nan

# households of the cell that report the trial crop, by tricot crop name
crx = pd.concat([
    cr[["id_unique", "crop"]].rename(columns={"crop": "tcrop"}),
    cr.merge(xw, left_on="crop", right_on="rhomis_crop")[["id_unique", "tricot_crop"]].rename(columns={"tricot_crop": "tcrop"}),
]).drop_duplicates()  # fmt: skip
grow = crx.merge(hg[["id_unique", "cell"]], on="id_unique").groupby(["cell", "tcrop"]).id_unique.nunique()

out = sites.join(per_cell, on="cell").join(med, on="cell")
out["households_trial_crop"] = [int(grow.get((c, k), 0)) if c else 0 for c, k in zip(out.cell, out.crop)]
out["site_cell_lat"] = out.lat.round(1)
out["site_cell_lon"] = out.lon.round(1)
by_id = ids.groupby("site_id").id_unique.nunique()
out["households"] = out.households.fillna(0).astype(int)
out["households_by_id"] = out.site_id.map(by_id).fillna(0).astype(int)
out["enough_households"] = out.households >= MIN_HOUSEHOLDS
out["link"] = np.select([out.households_by_id > 0, out.households > 0], ["id", "cell"], "none")
for c in ("projects", "first_year", "last_year"):
    out[c] = out[c].where(out.households > 0).astype("Int64")
out = out[[
    "trial_id", "site_id", "trial_type", "crop", "iso3", "site_cell_lat", "site_cell_lon", "link", "households_by_id", "households",
    "enough_households", "households_trial_crop", "projects", "first_year", "last_year", *[f"median_{c}" for c in PLACE],
]].sort_values(["iso3", "crop", "trial_id", "site_id"])  # fmt: skip
out.to_parquet(OUT / "trial_sites.parquet", index=False, compression="zstd")
out.to_csv(OUT / "trial_sites.csv", index=False)
old = OUT / "trial_site_cells.parquet"
if old.exists():
    old.unlink()

# shared link tables, maniva format (see LINKS.md)
SHARED.mkdir(exist_ok=True)
b = lambda x: x.map({True: "true", False: "false"})
c = out[out.households > 0]
pd.DataFrame({
    "from_layer": "socioeconomic-data", "from_source": "rhomis",
    "from_id": c.site_cell_lat.map("{:.1f}".format) + " " + c.site_cell_lon.map("{:.1f}".format),
    "to_layer": "tricot-data", "to_source": "tricot", "to_id": c.site_id, "to_trial_id": c.trial_id,
    "by_id": "", "within_1km": "", "within_5km": "", "same_cell": "true", "km": "", "deg": "",
    "same_crop": b(c.households_trial_crop > 0), "crop": c.crop, "iso3": c.iso3, "households": c.households,
}).sort_values(["from_id", "to_id"]).to_csv(SHARED / "rhomis-tricot.csv", index=False)
p = ids
pd.DataFrame({
    "from_layer": "socioeconomic-data", "from_source": "tricot-linked", "from_id": p.id_unique,
    "to_layer": "tricot-data", "to_source": "tricot", "to_id": p.site_id, "to_trial_id": p.trial_id,
    "by_id": "true", "within_1km": "", "within_5km": "", "same_cell": "", "km": "", "deg": "",
    "same_crop": "true", "crop": p.crop.fillna(""), "iso3": p.iso3.fillna(""), "households": "",
}).sort_values(["to_trial_id", "to_id", "from_id"]).to_csv(SHARED / "participants-tricot.csv", index=False)

print(f"{sites.trial_id.nunique()} trials, {len(sites):,} sites read")
print(out.link.value_counts().to_string())
print(out.groupby("link").agg(trials=("trial_id", "nunique"), sites=("site_id", "size"), enough=("enough_households", "sum"),
                              crops=("crop", "nunique"), countries=("iso3", "nunique")).to_string())
