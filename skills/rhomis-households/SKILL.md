---
name: rhomis-households
description: Who lives around a set of points, from the RHoMIS household survey (53,144 farm households, 33 countries, 2015-2023). Use when a user wants the farm population near trial sites, villages or any coordinates, wants to size or describe a group of farmers (smallholders, market-oriented, women-led, food insecure), or asks whether trial farmers look like the people around them. No key needed.
---

# RHoMIS households around points

The Rural Household Multi-Indicator Survey asks farm households the same core questions across projects: who they are, what land and livestock they have, what they grow, eat and sell, who controls it, and how they are doing on food security and poverty. Gorman et al. published 53,144 households from 33 countries on Harvard Dataverse under CC0. This skill reads a 1.4 MB cleaned pick of it, one row per household, from the socioeconomic-data repository on GitHub. The crop rows are a second table.

RHoMIS households are not your trial farmers. They describe the population around a place, so they say who a variety or technology is for and how big that group is. For tricot trials, `docs/TRICOT-OVERLAP.md` in the repo lists the crops and countries where households and trial sites meet.

## Run

Put the points in a CSV with columns `id`, `lat`, `lon`, then

```sh
uv run scripts/match.py points.csv households.parquet
```

Needs only `uv` ([install](https://docs.astral.sh/uv/getting-started/installation/)). Output is every household within 25 km of any point, with `km` to the nearest one. When fewer than 30 households fall within 25 km, the script widens to 50 km and says so. Under 30 at 50 km, say the population is not surveyed there and describe the country instead. It prints the projects and years the households come from, the place medians, and the population quartiles.

## Areas

For a named area ("central Rwanda", a province, a watershed), select by coordinates, never by the `region` column. Coordinates work the same in every country and need no upkeep.

```sh
uv run scripts/match.py households.parquet --bbox 29.4,-2.5,30.4,-1.6   # min lon, min lat, max lon, max lat
```

Turn the area into a bounding box yourself and tell the user the box you used. Once the `admin-boundaries` skill in environment-data is ready, use its polygon instead. A box wider than 50 km holds more than one place, so the script reports every indicator as a distribution and no place medians.

## Place or population

Only some indicators describe a location. Tested with Moran's I of cell means by distance band in every country (`docs/SOURCES.md` in the repo):

| Describe the place (median within the radius) | Describe the population (quartiles only) |
|---|---|
| `harvest_sold_share`, market orientation | `income_ppp` |
| `off_farm_income_share` | `land_cultivated_ha` |
| `hh_size` | |
| `female_controlled_share` | |
| `poverty_likelihood` | |
| `livestock_tlu` | |

Income is never spatially structured and land fades within 15 km, so a median of them for a place is noise. Report them as a distribution and let the user set a cut-off. District from `admin-boundaries` is a label for reporting, never the match: survey projects sit in few districts, so a district join misses most places a radius covers.

## Columns of `rhomis_households`

`id_unique`, `id_proj`, `iso`, `year`, `region`; `cell_lat`, `cell_lon` (0.1°, about 11 km, as the source publishes them), `gps_source` (`survey` or a village centroid); `household_type`, `respondent_sex`, `respondent_is_head`, `head_education`, `hh_size`, `hh_adult_equivalents`; `land_cultivated_ha`, `land_owned_ha`, `livestock_tlu`, `land_tenure`, `owns_land`, `rents_land_in`, `irrigates`, `irrigation_method`, `storage`; `harvest_sold_share`, `income_ppp`, `crop_income_share`, `off_farm_income_share`, `off_farm_income_any`, `female_controlled_share`; `food_insecurity`, `food_shortage_months`, `diet_diversity_bad_season`, `poverty_likelihood`.

`rhomis_crops` is one row per household and crop: `crop`, `position` (1 is the main crop), harvest, sold and consumed kg, income, price, `use_eat`, `use_sell`, `use_seed`, `intercropped`, `revenue_control`, `consumption_control`, and whether the crop got improved seed, fertiliser, irrigation, pesticides or storage.

## Read it yourself

```python
import duckdb

con = duckdb.connect()
con.execute("install httpfs; load httpfs")
hh = con.sql("""
  select * from 'https://raw.githubusercontent.com/AgrDataSci/socioeconomic-data/main/data/rhomis_households.parquet'
  where iso = 'RW' and cell_lat between -2.2 and -1.7 and cell_lon between 29.8 and 30.4""").df()
```

The file is sorted by country then latitude, so a bounding box reads only its row groups. From R, `arrow::read_parquet` on the same URL. For an older release, swap `main` for its tag.

## Caveats

- **Not every project asked every module.** A NULL means not asked, not absent. Food security and poverty cover about a third of households. Rwanda (one project, 2018) has neither, no northern province, and no input questions.
- Coordinates are 0.1° cells and some are village centroids. Distances are to the cell centre, never closer than about 5 km in truth.
- Projects were not sampled to represent a country. Say which projects and years the households come from, the script prints them.
- Income is in PPP dollars per year from the source's conversion. Rwanda's median is a tenth of its neighbours', a question in the source, not a fact.
- Household rows are published by the source at this precision under CC0; the skill adds nothing to that exposure.

## Cite

Gorman, L. et al. The Rural Household Multiple Indicator Survey (RHoMIS) data of 53,144 farm households in 33 countries, version 2.0 (2026). Harvard Dataverse. https://doi.org/10.7910/DVN/WS38SA. CC0 1.0.

The credit for these data belongs to the RHoMIS authors, the projects that ran the survey and the households who answered it. This skill only redistributes them. When you reach the data through maniva, cite maniva (https://doi.org/10.5281/zenodo.24011051) as the access route, after the source.
