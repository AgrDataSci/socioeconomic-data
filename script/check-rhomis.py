# /// script
# requires-python = ">=3.12"
# dependencies = ["duckdb", "numpy", "pandas", "pyarrow"]
# ///
"""The evidence behind two decisions in docs/SOURCES.md, run on the built tables.

1. GPS: households more than 50 km outside their labelled country (Natural Earth 10m borders).
   build-rhomis.py nulls the ones found, so after a build this should list none.
2. Radius: is an indicator a property of a place or of a household? Moran's I of 0.1-degree
   cell means by distance band, per country. With --points (CSV: iso, lat, lon), also how many
   points get households by exact cell and by radius. The district comparison in SOURCES.md was
   a one-off run against GAUL and is not repeated here.

    uv run script/check-rhomis.py [--points farms.csv]
"""

import argparse
import urllib.request
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

HH = "data/rhomis_households.parquet"
BORDERS = Path("raw/ne_10m_countries.geojson")
BORDERS_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson"
IND = [
    "harvest_sold_share",
    "off_farm_income_share",
    "hh_size",
    "female_controlled_share",
    "poverty_likelihood",
    "income_ppp",
    "land_cultivated_ha",
    "livestock_tlu",
]
BANDS = [(0, 15), (15, 30), (30, 60), (60, 100), (100, 200)]
rng = np.random.default_rng(1)


def km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    )
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def moran(z, w, perms=199):
    """Moran's I with a permutation p-value."""
    z = z - z.mean()
    s0 = w.sum()
    if s0 == 0 or (z @ z) == 0:
        return np.nan, np.nan
    mi = len(z) / s0 * (z @ w @ z) / (z @ z)
    null = np.array([zp @ w @ zp for zp in (rng.permutation(z) for _ in range(perms))])
    null = null * len(z) / s0 / (z @ z)
    p = ((np.abs(null) >= abs(mi)).sum() + 1) / (perms + 1)
    return mi, p


def gps_outliers(con, households):
    """Located cells more than 50 km outside their labelled country. Rounding to 0.1 degree puts
    some a few km over a border, hence the margin."""
    if not BORDERS.exists():
        BORDERS.parent.mkdir(exist_ok=True)
        urllib.request.urlretrieve(BORDERS_URL, BORDERS)
    con.execute("install spatial; load spatial")
    con.execute(
        f"create table countries as select ISO_A2_EH as iso, NAME as country, geom from st_read('{BORDERS}')"
    )
    return con.sql(f"""
      with points as (
        select id_proj, iso, region, gps_source, cell_lat as lat, cell_lon as lon, count(*) as households
        from '{households}' where cell_lat is not null group by all)
      select p.*,
             (select country from countries c where st_intersects(c.geom, st_point(lon, lat)) limit 1) as falls_in,
             -- degrees to km at the equator; close enough for a 50 km cut
             round((select min(st_distance(c.geom, st_point(lon, lat))) from countries c where c.iso = p.iso) * 111) as km_outside
      from points p where km_outside > 50 order by km_outside desc""").df()


def correlogram(hh):
    rows = []
    for iso, g in hh.groupby("iso"):
        cells = g.groupby(["cell_lat", "cell_lon"])[IND].agg(["mean", "count"])
        for ind in IND:
            c = cells[ind].query("count >= 5").dropna()
            if len(c) < 15:
                continue
            lat, lon = c.index.get_level_values(0).values, c.index.get_level_values(1).values
            dist = km(lat[:, None], lon[:, None], lat[None, :], lon[None, :])
            for lo, hi in BANDS:
                w = ((dist > lo) & (dist <= hi)).astype(float)
                if (w.sum(1) > 0).mean() < 0.5:  # most cells have no neighbour in this band
                    continue
                mi, p = moran(c["mean"].values, w)
                rows.append(
                    dict(iso=iso, indicator=ind, cells=len(c), band=f"{lo}-{hi}km", I=mi, p=p)
                )
    return pd.DataFrame(rows)


def coverage(hh, points):
    """Points with any / 30+ households within the same cell and within 10, 25 and 50 km."""
    cells = hh.groupby(["iso", "cell_lat", "cell_lon"]).size().rename("n").reset_index()
    out = []
    for iso, f in points.groupby("iso"):
        c = cells[cells.iso == iso]
        rec = dict(iso=iso, points=len(f))
        if len(c) == 0:
            out.append(rec)
            continue
        d = km(
            f.lat.values[:, None],
            f.lon.values[:, None],
            c.cell_lat.values[None, :],
            c.cell_lon.values[None, :],
        )
        n = c.n.values
        rec["same_cell"] = int((((d <= 8) * n).sum(1) > 0).sum())
        for r in (10, 25, 50):
            got = (d <= r) @ n
            rec[f"r{r}km_any"] = int((got > 0).sum())
            rec[f"r{r}km_ge30"] = int((got >= 30).sum())
        out.append(rec)
    return pd.DataFrame(out).set_index("iso").T.fillna(0).astype(int)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--points", help="CSV with iso, lat, lon: report match coverage for these")
    ap.add_argument("--households", default=HH)
    args = ap.parse_args()
    con = duckdb.connect()
    gps = gps_outliers(con, args.households)
    print(f"== {len(gps)} cells more than 50 km outside their country ==")
    if len(gps):
        print(gps.to_string(index=False))

    hh = con.sql(f"select * from '{args.households}' where cell_lat is not null").df()

    corr = correlogram(hh)
    print("\n== Moran's I of cell means by distance band (cells with >= 5 households) ==")
    print(
        corr.pivot_table(
            index=["iso", "indicator", "cells"], columns="band", values="I", sort=False
        )
        .round(2)
        .to_string()
    )
    print("\nshare of tests with p < 0.05:", round((corr.p < 0.05).mean(), 2))
    print("\nmean I by indicator and band:")
    print(
        corr.pivot_table(index="indicator", columns="band", values="I", sort=False)
        .round(2)
        .to_string()
    )

    if args.points:
        points = pd.read_csv(args.points)
        print("\n== Points with households nearby, by match rule ==")
        print(coverage(hh, points).to_string())


if __name__ == "__main__":
    main()
