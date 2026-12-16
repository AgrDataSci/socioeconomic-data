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
        with open(csv, "rb") as f:
            digest = hashlib.file_digest(f, "md5").hexdigest()
        if digest != checksum:
            raise SystemExit(f"{csv}: MD5 does not match Dataverse v2.0")
        # R exports, so "NA" is missing. That would erase Namibia's ISO code, so fail if it appears.
        namibia = f"FROM read_csv('{csv}', all_varchar = true) SELECT count(*) WHERE country ILIKE 'namibia'"
        if con.sql(namibia).fetchall()[0][0]:
            raise SystemExit('Namibia in RHoMIS: "NA" is a real ISO code here')
        src = f"read_csv('{csv}', sample_size = -1, nullstr = ['NA', ''])"
        con.execute(f"COPY (FROM {src}) TO '{parquet}' (FORMAT parquet, COMPRESSION zstd)")
        csv.unlink()


# Per-crop answers sit in eight numbered columns each, e.g. crop_name_1 .. crop_name_8.
CROP_COLUMNS = {
    "crop_raw": "crop_name",
    "crop_use": "crop_use",
    "residue_use": "crop_residue_use",
    "intercrop": "crop_intercrop",
    "land_share": "crop_land_area",
    "price_lcu_per_kg": "crop_price",
    "revenue_control": "crop_who_control_revenue",
    "consumption_control": "crop_consume_control",
    "harvest_kg": "crop_harvest_kg_per_year",
    "sold_kg": "crop_sold_kg_per_year",
    "consumed_kg": "crop_consumed_kg_per_year",
    "income_lcu": "crop_income_per_year",
    "sold_share": "crop_sold_prop_numeric",
}
CROP_SLOTS = ",\n".join(
    f"unnest([{', '.join(f'{prefix}_{i}' for i in range(1, 9))}]) AS {alias}"
    for alias, prefix in CROP_COLUMNS.items()
)

# Both tables in one pass. Households are sorted by country and latitude so a bounding-box read prunes row groups.
TABLES = """
CREATE TABLE lookup AS FROM read_csv('script/rhomis-crops.csv', header = true, nullstr = '');
CREATE VIEW survey AS
  FROM (FROM 'raw/rhomis/full_survey_data.parquet' SELECT *, GPS_FIXES AS gps_fix)
  SELECT * REPLACE (CASE WHEN gps_fix IS NULL THEN gps_lat_rounded END AS gps_lat_rounded,
                    CASE WHEN gps_fix IS NULL THEN gps_lon_rounded END AS gps_lon_rounded);
CREATE VIEW indicators AS FROM 'raw/rhomis/indicator_data.parquet';

-- Who in the household: the trial surveys' labels where they mean the same thing.
CREATE MACRO who(x) AS CASE
  WHEN x IN ('male_adult female_adult', 'female_adult male_adult') THEN 'Both'
  WHEN x = 'male_adult' THEN 'Man' WHEN x = 'female_adult' THEN 'Woman'
  WHEN x = 'head_of_household' THEN 'Head' ELSE x END;

-- Inputs are asked as a list of crop tokens per household ('peanut maize'). A project where
-- no household has a list did not ask, so the flag is NULL there rather than false.
CREATE TABLE input_lists AS
  SELECT id_unique, id_proj, upper(iso_country_code) AS iso,
         unnest(['improved_seed', 'fertiliser', 'irrigation', 'pesticides', 'stored']) AS input,
         unnest([improvedseeds_crops, fertiliser_crops, irrigation_crops, pesticides_crops, crop_storage_crops]) AS list
  FROM survey;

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
           CROP_SLOTS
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
) TO 'data/rhomis_crops.parquet' (FORMAT parquet, COMPRESSION zstd,
  KV_METADATA {license: 'CC0-1.0', source: 'https://doi.org/10.7910/DVN/WS38SA'});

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
) TO 'data/rhomis_households.parquet' (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 4096,
  KV_METADATA {license: 'CC0-1.0', source: 'https://doi.org/10.7910/DVN/WS38SA'});
"""

SUMMARY = """
SELECT (SELECT count(*) || ' households, ' || count(cell_lat) || ' located, '
          || count(food_insecurity) || ' with food security, ' || count(poverty_likelihood) || ' with poverty likelihood'
        FROM 'data/rhomis_households.parquet'),
       (SELECT count(*) || ' household-crops, ' || count(DISTINCT crop) || ' crop names, '
          || count(*) FILTER (crop = crop_raw AND crop NOT IN (SELECT crop FROM lookup WHERE crop IS NOT NULL)) || ' unmapped'
        FROM 'data/rhomis_crops.parquet')
"""


def main():
    con = duckdb.connect(config={"memory_limit": "4GB", "preserve_insertion_order": False})
    fetch(con)
    con.execute(TABLES.replace("GPS_FIXES", GPS_FIXES).replace("CROP_SLOTS", CROP_SLOTS))
    n, distinct = con.sql(
        "SELECT count(*), count(DISTINCT id_unique) FROM 'data/rhomis_households.parquet'"
    ).fetchall()[0]
    if n != distinct:
        raise SystemExit("id_unique is not unique in rhomis_households")
    print(*con.sql(SUMMARY).fetchall()[0], sep="\n")


if __name__ == "__main__":
    main()
