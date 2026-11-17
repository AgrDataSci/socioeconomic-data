# /// script
# requires-python = ">=3.12"
# dependencies = ["duckdb", "pandas", "pyarrow"]
# ///
"""RHoMIS households around a set of points: within 25 km of any point, widened to 50 km when
that gives fewer than 30. Writes the households with their distance and prints what the
population looks like.

    uv run match.py points.csv households.parquet [--radius 25 --fallback 50 --min-households 30]

points.csv needs columns id, lat, lon. Households come from the GitHub release unless --households
names a local parquet."""

import argparse

import duckdb

# Pinned to a release so results reproduce. Bump with each data release.
DATA = "https://raw.githubusercontent.com/AgrDataSci/socioeconomic-data/v0.1.0/data/rhomis_households.parquet"
PLACE = [
    "harvest_sold_share",
    "off_farm_income_share",
    "hh_size",
    "female_controlled_share",
    "poverty_likelihood",
    "livestock_tlu",
]
POPULATION = ["income_ppp", "land_cultivated_ha"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("points")
    ap.add_argument("out")
    ap.add_argument("--households", default=DATA)
    ap.add_argument("--radius", type=float, default=25)
    ap.add_argument("--fallback", type=float, default=50)
    ap.add_argument("--min-households", type=int, default=30)
    a = ap.parse_args()

    con = duckdb.connect()
    con.execute("install httpfs; load httpfs")
    con.execute("""create macro km(lat1, lon1, lat2, lon2) as 2 * 6371 * asin(sqrt(
      sin(radians(lat2 - lat1) / 2) ^ 2
      + cos(radians(lat1)) * cos(radians(lat2)) * sin(radians(lon2 - lon1) / 2) ^ 2))""")
    deg = a.fallback / 100  # 1 degree is about 111 km; a loose box before the exact distance
    con.execute(f"""
      create table near as
      select h.*, min(km(h.cell_lat, h.cell_lon, p.lat, p.lon)) as km
      from '{a.households}' h
      join read_csv('{a.points}') p
        on abs(h.cell_lat - p.lat) < {deg} and abs(h.cell_lon - p.lon) < {deg}
      where h.cell_lat is not null
      group by all""")
    n_default = con.sql(f"select count(*) from near where km <= {a.radius}").fetchall()[0][0]
    radius = a.radius if n_default >= a.min_households else a.fallback
    con.execute(
        f"copy (select * from near where km <= {radius} order by km) to '{a.out}' (format parquet)"
    )

    n, projects, years = con.sql(
        f"select count(*), string_agg(distinct id_proj, ', '), min(year) || '-' || max(year) from '{a.out}'"
    ).fetchall()[0]
    print(f"{n} households within {radius:g} km (projects {projects}, {years})")
    if n < a.min_households:
        print(f"fewer than {a.min_households}: describe the country, not the place")
    print("\nplace medians:")
    print(
        con.sql(f"select {', '.join(f'median({c}) as {c}' for c in PLACE)} from '{a.out}'")
        .df()
        .round(2)
        .to_string(index=False)
    )
    print("\npopulation quartiles:")
    print(
        con.sql(
            "select * from ("
            + " union all ".join(
                f"select '{c}' as indicator, quantile_cont({c}, 0.25) as q25, median({c}) as q50, quantile_cont({c}, 0.75) as q75 from '{a.out}'"
                for c in POPULATION
            )
            + ")"
        )
        .df()
        .round(2)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
