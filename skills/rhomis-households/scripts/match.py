# /// script
# requires-python = ">=3.12"
# dependencies = ["duckdb"]
# ///
"""RHoMIS households around a set of points or inside a bounding box. Points: within 25 km of
any point, widened to 50 km when that gives fewer than 30. Writes the households and prints what
the population looks like.

    uv run match.py points.csv households.parquet [--radius 25 --fallback 50 --min-households 30]
    uv run match.py households.parquet --bbox 29.5,-2.3,30.3,-1.7   # min lon, min lat, max lon, max lat

points.csv needs columns id, lat, lon. Households come from GitHub unless --households
names a local parquet."""

import argparse
import math

import duckdb

DATA = "https://raw.githubusercontent.com/AgrDataSci/socioeconomic-data/main/data/rhomis_households.parquet"
PLACE = [
    "harvest_sold_share",
    "off_farm_income_share",
    "hh_size",
    "female_controlled_share",
    "poverty_likelihood",
    "livestock_tlu",
]
POPULATION = ["income_ppp", "land_cultivated_ha"]


def around_points(con, a):
    """Households within the radius of any point, with km to the nearest."""
    con.execute("""create macro km(lat1, lon1, lat2, lon2) as 2 * 6371 * asin(sqrt(
      sin(radians(lat2 - lat1) / 2) ^ 2
      + cos(radians(lat1)) * cos(radians(lat2)) * sin(radians(lon2 - lon1) / 2) ^ 2))""")
    deg = a.fallback / 100  # 1 degree is about 111 km; a loose box before the exact distance
    con.execute(f"""
      create table near as
      select h.*, min(km(h.cell_lat, h.cell_lon, p.lat, p.lon)) as km
      from '{a.households}' h
      join read_csv('{a.points}') p
        on abs(h.cell_lat - p.lat) < {deg}
       and abs(h.cell_lon - p.lon) < {deg} / cos(radians(p.lat))  -- a degree of longitude shrinks away from the equator
      where h.cell_lat is not null
      group by all""")
    n_default = con.sql(f"select count(*) from near where km <= {a.radius}").fetchall()[0][0]
    radius = a.radius if n_default >= a.min_households else a.fallback
    con.execute(
        f"copy (select * from near where km <= {radius} order by km) to '{a.out}' (format parquet)"
    )
    return f"within {radius:g} km", False


def in_bbox(con, a):
    """Households inside the box. Wider than a 25 km circle, place medians would mix places."""
    w, s, e, n = map(float, a.bbox.split(","))
    con.execute(f"""copy (select * from '{a.households}'
      where cell_lat between {s} and {n} and cell_lon between {w} and {e})
      to '{a.out}' (format parquet)""")
    km_wide = max(n - s, (e - w) * math.cos(math.radians((n + s) / 2))) * 111
    return f"in the {km_wide:.0f} km box", km_wide > 2 * a.radius


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("points", nargs="?", help="CSV with id, lat, lon; leave out with --bbox")
    ap.add_argument("out")
    ap.add_argument("--bbox", help="min lon,min lat,max lon,max lat instead of points")
    ap.add_argument("--households", default=DATA)
    ap.add_argument("--radius", type=float, default=25)
    ap.add_argument("--fallback", type=float, default=50)
    ap.add_argument("--min-households", type=int, default=30)
    a = ap.parse_args()
    if bool(a.points) == bool(a.bbox):
        ap.error("give either a points CSV or --bbox")

    con = duckdb.connect()
    where, too_wide = in_bbox(con, a) if a.bbox else around_points(con, a)

    n, projects, years = con.sql(
        f"select count(*), string_agg(distinct id_proj, ', '), min(year) || '-' || max(year) from '{a.out}'"
    ).fetchall()[0]
    print(f"{n} households {where} (projects {projects}, {years})")
    if n < a.min_households:
        print(f"fewer than {a.min_households}: describe the country, not the place")
    quartiles = POPULATION
    if too_wide:
        print("box wider than one place: every indicator as a distribution, no place medians")
        quartiles = PLACE + POPULATION
    else:
        print("\nplace medians:")
        print(
            con.sql(
                f"select {', '.join(f'round(median({c}), 2) as {c}' for c in PLACE)} from '{a.out}'"
            )
        )
    print("population quartiles:")
    print(
        con.sql(
            " union all ".join(
                f"select '{c}' as indicator, round(quantile_cont({c}, 0.25), 2) as q25, "
                f"round(median({c}), 2) as q50, round(quantile_cont({c}, 0.75), 2) as q75 "
                f"from '{a.out}'"
                for c in quartiles
            )
        )
    )


if __name__ == "__main__":
    main()
