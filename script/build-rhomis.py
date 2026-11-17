# /// script
# requires-python = ">=3.12"
# dependencies = ["duckdb>=1.4"]
# ///
"""Build data/rhomis_households.parquet and data/rhomis_crops.parquet from RHoMIS v2.0 on
Harvard Dataverse. Every decision that changes a value is in docs/SOURCES.md.

    uv run script/build-rhomis.py

Run from the repo root. The first run downloads 1 GB of CSV, checks the MD5s, and keeps a
parquet copy in raw/rhomis/ (ignored by git); later runs start from that copy."""

import hashlib
import urllib.request
from pathlib import Path

import duckdb

DATAVERSE = "https://dataverse.harvard.edu/api/access/datafile"
RAW = Path("raw/rhomis")
SOURCES = {  # name: (file id, md5)
    "full_survey_data": ("14020762", "49cad5f3148232708c1b798c5261acb3"),
    "indicator_data": ("14020760?format=original", "1b8ab539cbf4c990fb9df1b46a31450b"),
}

# Null GPS far outside the labelled country, found by script/check-rhomis.py.
GPS_FIXES = """CASE
  WHEN id_proj = 'srl' AND iso_country_code = 'ET' AND gps_lon_rounded < 10 THEN 'srl ET centroid in Niger'
  WHEN id_proj = 'pra' AND iso_country_code = 'BF' AND gps_lon_rounded > 10 THEN 'pra BF point in Saudi Arabia'
  WHEN id_proj = 'pcs' AND iso_country_code = 'UG' AND gps_lat_rounded > 5 THEN 'pcs UG point in Ethiopia'
  WHEN id_proj = 'gld' AND region = 'zinder' AND iso_country_code <> 'NE' THEN 'gld Zinder labelled BF/ML'
  WHEN id_proj = 'gld' AND region = 'nord' AND iso_country_code = 'NE' THEN 'gld Nord labelled NE'
END"""


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def fetch(con):
    """Download each CSV once, check it, convert to parquet and delete the CSV."""
    RAW.mkdir(parents=True, exist_ok=True)
    for name, (file_id, checksum) in SOURCES.items():
        parquet = RAW / f"{name}.parquet"
        if parquet.exists():
            continue
        csv = RAW / f"{name}.csv"
        print(f"downloading {name} ...")
        urllib.request.urlretrieve(f"{DATAVERSE}/{file_id}", csv)
        if md5(csv) != checksum:
            raise SystemExit(f"{csv}: MD5 does not match Dataverse v2.0")
        # R exports, so "NA" is missing. That would erase Namibia's ISO code, so fail if it appears.
        namibia = f"FROM read_csv('{csv}', all_varchar = true) SELECT count(*) WHERE country ILIKE 'namibia'"
        if con.sql(namibia).fetchall()[0][0]:
            raise SystemExit('Namibia in RHoMIS: "NA" is a real ISO code here')
        src = f"read_csv('{csv}', sample_size = -1, nullstr = ['NA', ''])"
        if name == "full_survey_data":
            src = f"""(FROM (FROM {src} SELECT *, {GPS_FIXES} AS gps_fix) SELECT * REPLACE (
                     CASE WHEN gps_fix IS NULL THEN gps_lat_rounded END AS gps_lat_rounded,
                     CASE WHEN gps_fix IS NULL THEN gps_lon_rounded END AS gps_lon_rounded))"""
        con.execute(f"COPY (FROM {src}) TO '{parquet}' (FORMAT parquet, COMPRESSION zstd)")
        csv.unlink()


# Both tables in one pass. Households are sorted by country and latitude so a bounding-box read prunes row groups.
TABLES = """
CREATE TABLE lookup AS FROM read_csv('script/rhomis-crops.csv', header = true, nullstr = '');
CREATE VIEW survey AS FROM 'raw/rhomis/full_survey_data.parquet';
CREATE VIEW indicators AS FROM 'raw/rhomis/indicator_data.parquet';

-- Who in the household: the trial surveys' labels where they mean the same thing.
CREATE MACRO who(x) AS CASE
  WHEN x IN ('male_adult female_adult', 'female_adult male_adult') THEN 'Both'
  WHEN x = 'male_adult' THEN 'Man' WHEN x = 'female_adult' THEN 'Woman'
  WHEN x = 'head_of_household' THEN 'Head' ELSE x END;

-- Inputs are asked as a list of crop tokens per household ('peanut maize'). A project where
-- no household has a list did not ask, so the flag is NULL there rather than false.
CREATE TABLE input_lists AS
  SELECT id_unique, id_proj, upper(iso_country_code) AS iso, input, list
  FROM (SELECT id_unique, id_proj, iso_country_code,
               unnest(['improved_seed', 'fertiliser', 'irrigation', 'pesticides', 'stored']) AS input,
               unnest([improvedseeds_crops, fertiliser_crops, irrigation_crops, pesticides_crops, crop_storage_crops]) AS list
        FROM survey);

CREATE TABLE inputs AS
  SELECT id_unique, coalesce(lookup.crop, token) AS crop,
         bool_or(input = 'improved_seed') AS improved_seed, bool_or(input = 'fertiliser') AS fertiliser,
         bool_or(input = 'irrigation') AS irrigated, bool_or(input = 'pesticides') AS pesticides,
         bool_or(input = 'stored') AS in_storage
  FROM input_lists, unnest(string_split(list, ' ')) AS t(token)
  LEFT JOIN lookup ON token = lookup.raw
  WHERE list IS NOT NULL GROUP BY ALL;

CREATE TABLE inputs_asked AS
  SELECT id_proj, iso,
         bool_or(input = 'improved_seed' AND list IS NOT NULL) AS improved_seed,
         bool_or(input = 'fertiliser' AND list IS NOT NULL) AS fertiliser,
         bool_or(input = 'irrigation' AND list IS NOT NULL) AS irrigated,
         bool_or(input = 'pesticides' AND list IS NOT NULL) AS pesticides,
         bool_or(input = 'stored' AND list IS NOT NULL) AS in_storage
  FROM input_lists GROUP BY ALL;

-- rhomis-crops.csv maps raw tokens to a crop; an empty crop drops the token (placeholders like
-- "other1"). Unmapped tokens keep their raw name.
COPY (
  WITH long AS (
    SELECT id_unique, id_proj, upper(iso_country_code) AS iso, year,
           unnest(generate_series(1, 8)) AS position,
           unnest([crop_name_1, crop_name_2, crop_name_3, crop_name_4,
                   crop_name_5, crop_name_6, crop_name_7, crop_name_8]) AS crop_raw,
           unnest([crop_use_1, crop_use_2, crop_use_3, crop_use_4,
                   crop_use_5, crop_use_6, crop_use_7, crop_use_8]) AS crop_use,
           unnest([crop_residue_use_1, crop_residue_use_2, crop_residue_use_3, crop_residue_use_4,
                   crop_residue_use_5, crop_residue_use_6, crop_residue_use_7, crop_residue_use_8]) AS residue_use,
           unnest([crop_intercrop_1, crop_intercrop_2, crop_intercrop_3, crop_intercrop_4,
                   crop_intercrop_5, crop_intercrop_6, crop_intercrop_7, crop_intercrop_8]) AS intercrop,
           unnest([crop_land_area_1, crop_land_area_2, crop_land_area_3, crop_land_area_4,
                   crop_land_area_5, crop_land_area_6, crop_land_area_7, crop_land_area_8]) AS land_share,
           unnest([crop_price_1, crop_price_2, crop_price_3, crop_price_4,
                   crop_price_5, crop_price_6, crop_price_7, crop_price_8]) AS price_lcu_per_kg,
           unnest([crop_who_control_revenue_1, crop_who_control_revenue_2, crop_who_control_revenue_3, crop_who_control_revenue_4,
                   crop_who_control_revenue_5, crop_who_control_revenue_6, crop_who_control_revenue_7, crop_who_control_revenue_8]) AS revenue_control,
           unnest([crop_consume_control_1, crop_consume_control_2, crop_consume_control_3, crop_consume_control_4,
                   crop_consume_control_5, crop_consume_control_6, crop_consume_control_7, crop_consume_control_8]) AS consumption_control,
           unnest([crop_harvest_kg_per_year_1, crop_harvest_kg_per_year_2, crop_harvest_kg_per_year_3,
                   crop_harvest_kg_per_year_4, crop_harvest_kg_per_year_5, crop_harvest_kg_per_year_6,
                   crop_harvest_kg_per_year_7, crop_harvest_kg_per_year_8]) AS harvest_kg,
           unnest([crop_sold_kg_per_year_1, crop_sold_kg_per_year_2, crop_sold_kg_per_year_3,
                   crop_sold_kg_per_year_4, crop_sold_kg_per_year_5, crop_sold_kg_per_year_6,
                   crop_sold_kg_per_year_7, crop_sold_kg_per_year_8]) AS sold_kg,
           unnest([crop_consumed_kg_per_year_1, crop_consumed_kg_per_year_2, crop_consumed_kg_per_year_3,
                   crop_consumed_kg_per_year_4, crop_consumed_kg_per_year_5, crop_consumed_kg_per_year_6,
                   crop_consumed_kg_per_year_7, crop_consumed_kg_per_year_8]) AS consumed_kg,
           unnest([crop_income_per_year_1, crop_income_per_year_2, crop_income_per_year_3,
                   crop_income_per_year_4, crop_income_per_year_5, crop_income_per_year_6,
                   crop_income_per_year_7, crop_income_per_year_8]) AS income_lcu,
           unnest([crop_sold_prop_numeric_1, crop_sold_prop_numeric_2, crop_sold_prop_numeric_3,
                   crop_sold_prop_numeric_4, crop_sold_prop_numeric_5, crop_sold_prop_numeric_6,
                   crop_sold_prop_numeric_7, crop_sold_prop_numeric_8]) AS sold_share
    FROM survey
  ),
  mapped AS (
    SELECT long.*, coalesce(lookup.crop, crop_raw) AS crop
    FROM long LEFT JOIN lookup ON crop_raw = lookup.raw
    WHERE crop_raw IS NOT NULL
      AND NOT (lookup.raw IS NOT NULL AND lookup.crop IS NULL))
  SELECT id_unique, id_proj, iso, year, position, crop, crop_raw,
         harvest_kg, sold_kg, consumed_kg, income_lcu, sold_share, price_lcu_per_kg,
         crop_use,                                     -- 'eat', 'sell', 'save_seed', 'feed', in any combination
         list_contains(string_split(crop_use, ' '), 'eat')  AS use_eat,
         list_contains(string_split(crop_use, ' '), 'sell') AS use_sell,
         crop_use LIKE '%seed%'                             AS use_seed,
         residue_use,                                  -- 'feed', 'soil', 'burn', 'compost'
         CASE WHEN intercrop = 'monoculture' THEN false WHEN intercrop IS NOT NULL THEN true END AS intercropped,
         land_share,                                   -- 'all', 'most', 'half', 'little', in words
         who(revenue_control) AS revenue_control, who(consumption_control) AS consumption_control,
         CASE WHEN a.improved_seed THEN coalesce(i.improved_seed, false) END AS improved_seed,
         CASE WHEN a.fertiliser    THEN coalesce(i.fertiliser, false) END    AS fertiliser,
         CASE WHEN a.irrigated     THEN coalesce(i.irrigated, false) END     AS irrigated,
         CASE WHEN a.pesticides    THEN coalesce(i.pesticides, false) END    AS pesticides,
         CASE WHEN a.in_storage    THEN coalesce(i.in_storage, false) END    AS in_storage
  FROM mapped m
  LEFT JOIN inputs i USING (id_unique, crop)
  LEFT JOIN inputs_asked a USING (id_proj, iso)
  ORDER BY id_unique, position
) TO 'data/rhomis_crops.parquet' (FORMAT parquet, COMPRESSION zstd);

-- A project that asked the food security module has at least one insecure household.
-- Where every household is 'food_secure' the module was skipped and the answer is NULL.
CREATE TABLE asked_hfias AS
  SELECT id_proj, iso_country_code FROM indicators
  GROUP BY ALL HAVING count(*) FILTER (hfias_status <> 'food_secure') > 0;

COPY (
  SELECT i.id_unique, i.id_proj, upper(i.iso_country_code) AS iso, i.year,
         s.region, s.gps_lat_rounded AS cell_lat, s.gps_lon_rounded AS cell_lon, s.gps_source,
         -- who
         i.household_type,
         CASE s.respondentsex WHEN 'm' THEN 'Man' WHEN 'f' THEN 'Woman' END AS respondent_sex,
         s.respondent_is_head = 'y' AS respondent_is_head,
         CASE i.head_education_level
           WHEN 'no_school' THEN 'No school' WHEN 'illiterate' THEN 'Illiterate'
           WHEN 'primary' THEN 'Primary School' WHEN 'secondary' THEN 'Secondary School'
           WHEN 'postsecondary' THEN 'Post-secondary' WHEN 'adult_education' THEN 'Adult education, literacy school'
           WHEN 'koranic' THEN 'Koranic school' END AS head_education,
         i.hh_size_members AS hh_size, i.hh_size_mae AS hh_adult_equivalents,
         -- farm
         i.land_cultivated_ha, i.land_owned_ha, i.livestock_tlu,
         s.land_tenure,                                -- 'own_land', 'rent_in_land', 'communal_land', ..., in any combination
         s.land_tenure LIKE '%own_land%' AS owns_land,
         s.land_tenure LIKE '%rent_in%'  AS rents_land_in,
         CASE s.land_irrigated WHEN 'y' THEN true WHEN 'n' THEN false END AS irrigates,
         s.irrigation_method,
         s.crop_storage AS storage,                    -- 'sacks', 'granary', both
         c.harvest_sold_share,
         -- income, in PPP dollars per year (LCU divided by the dataset's conversion factor)
         i.total_income_lcu_per_year / i.currency_conversion_lcu_to_ppp     AS income_ppp,
         i.crop_income_lcu_per_year / nullif(i.total_income_lcu_per_year, 0) AS crop_income_share,
         i.off_farm_income_lcu_per_year / nullif(i.total_income_lcu_per_year, 0) AS off_farm_income_share,
         CASE s.offfarm_incomes_any WHEN 'y' THEN true WHEN 'true' THEN true WHEN 'n' THEN false WHEN 'false' THEN false END AS off_farm_income_any,
         i.proportion_of_value_controlled_female_adult AS female_controlled_share,
         -- welfare, where the project asked
         CASE WHEN a.id_proj IS NOT NULL THEN i.hfias_status END AS food_insecurity,
         i.nr_months_food_shortage AS food_shortage_months,
         i.hdds_bad_season AS diet_diversity_bad_season,
         i.ppi_likelihood AS poverty_likelihood
  FROM indicators i
  JOIN survey s USING (id_unique)
  LEFT JOIN asked_hfias a ON a.id_proj = i.id_proj AND a.iso_country_code = i.iso_country_code
  LEFT JOIN (SELECT id_unique, sum(sold_kg) / nullif(sum(harvest_kg), 0) AS harvest_sold_share
             FROM 'data/rhomis_crops.parquet' GROUP BY 1) c USING (id_unique)
  ORDER BY iso, cell_lat, cell_lon, id_unique
) TO 'data/rhomis_households.parquet' (FORMAT parquet, COMPRESSION zstd);
"""

SUMMARY = """
SELECT (SELECT count(*) || ' households, ' || count(cell_lat) || ' located, '
          || count(food_insecurity) || ' with food security, ' || count(poverty_likelihood) || ' with poverty likelihood'
        FROM 'data/rhomis_households.parquet'),
       (SELECT count(*) || ' household-crops, ' || count(DISTINCT crop) || ' crop names, '
          || count(*) FILTER (crop = crop_raw AND crop NOT IN (SELECT crop FROM lookup)) || ' unmapped'
        FROM 'data/rhomis_crops.parquet')
"""


def main():
    con = duckdb.connect(config={"memory_limit": "4GB", "preserve_insertion_order": False})
    fetch(con)
    Path("data").mkdir(exist_ok=True)
    con.execute(TABLES)
    n, distinct = con.sql(
        "SELECT count(*), count(DISTINCT id_unique) FROM 'data/rhomis_households.parquet'"
    ).fetchall()[0]
    if n != distinct:
        raise SystemExit("id_unique is not unique in rhomis_households")
    print(*con.sql(SUMMARY).fetchall()[0], sep="\n")


if __name__ == "__main__":
    main()
