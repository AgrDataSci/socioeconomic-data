# Data sources

One section per source: where it comes from, which version, the licence, and what we do to it.
All of it is applied by `script/build-rhomis.py`; the checks are in `script/check-rhomis.py`.

## RHoMIS (household survey)

| | |
|---|---|
| Title | The Rural Household Multiple Indicator Survey (RHoMIS) data of 53,144 farm households in 33 countries |
| Author | Gorman, L. et al. |
| DOI | https://doi.org/10.7910/DVN/WS38SA (Harvard Dataverse) |
| Version we use | 2.0, released 2026-06-23 |
| Files | `full_survey_data.csv` (file id 14020762), `indicator_data.csv` (14020760); MD5s in `script/build-rhomis.py` |
| Licence | CC0 1.0 |
| Fetched | 2026-09-23 |

`script/build-rhomis.py` downloads both files, checks the MD5s and converts them to parquet. The CSVs are R exports, so
`"NA"` is read as missing. Coordinates are rounded to 0.1° (about 11 km); `gps_source` says
whether they came from the survey or a location centroid.

`script/check-rhomis.py` lists points more than 50 km outside their labelled country, using
Natural Earth 10m borders. It found 107 households (mostly one bad `srl` centroid in Ethiopia
that sits in Niger). The build nulls their coordinates; `GPS_FIXES` says why for each.
Points a few km over a border are left alone, since they come from the rounding. The Palestine
points in the Jordan Valley are correct; some basemaps draw the West Bank as Israel.

### What the build makes

`rhomis_households`, one row per household with the columns a segmentation needs. The full
files have about a thousand columns across two files; these are the picks and what they mean.

| Column | From | Note |
|---|---|---|
| `cell_lat`, `cell_lon`, `gps_source` | `gps_*_rounded` | 0.1° cells; `location_centroid` means a village centre, not the house |
| `household_type`, `respondent_sex`, `respondent_is_head` | survey | |
| `head_education` | `head_education_level` | codes mapped to the trial surveys' labels where they match; `No school`, `Koranic school` and `Post-secondary` have no trial equivalent |
| `hh_size`, `hh_adult_equivalents` | `hh_size_members`, `hh_size_mae` | |
| `land_cultivated_ha`, `land_owned_ha`, `livestock_tlu` | indicators | the raw `landcultivated` is in local units and is not used |
| `land_tenure`, `owns_land`, `rents_land_in` | survey | tenure is a list of tokens; the two flags read it |
| `irrigates`, `irrigation_method`, `storage` | survey | household level; per-crop irrigation and storage are in `rhomis_crops` |
| `harvest_sold_share` | `rhomis_crops` | kg sold over kg harvested across all crops; a proxy for market orientation |
| `income_ppp` | `total_income_lcu_per_year / currency_conversion_lcu_to_ppp` | PPP dollars per year. Rwanda's median (119) is a tenth of its neighbours'; that is in the source, probably a cash-only question in that project |
| `crop_income_share`, `off_farm_income_share`, `off_farm_income_any` | indicators, survey | the any-flag is coded `y`/`n` and `true`/`false` in different projects |
| `female_controlled_share` | `proportion_of_value_controlled_female_adult` | |
| `food_insecurity`, `food_shortage_months`, `diet_diversity_bad_season`, `poverty_likelihood` | indicators | only where the project asked, see below |

**Not every project asked every module.** `hfias_status` is `food_secure` for every household
in projects that skipped the food security module, which is indistinguishable from a project
where everyone was secure. We treat a project with no insecure household as not asked and set
`food_insecurity` NULL there. Rwanda (one project, 2018, One Acre Fund) has no food security
or poverty likelihood, and covers the eastern, southern and western provinces only.

`rhomis_crops` unpivots the eight crop slots into one row per household and crop, with names
mapped to tricot crop names through `script/rhomis-crops.csv`. An empty mapping drops
placeholder tokens like `other1`; unmapped tokens keep their raw name so they can be reviewed.
`position` is the order the farmer listed the crops, so slot 1 is the main crop. Per crop:
harvest, sold and consumed kg, income, price, what it is for (`crop_use`: eat, sell, save seed, feed,
with `use_eat`, `use_sell`, `use_seed` reading it), residue use, whether intercropped, the share
of land in words, who controls its revenue and consumption (the trial labels Man, Woman, Both,
plus Head), and whether it got improved seed, fertiliser, irrigation, pesticides, or was
stored. The inputs are asked as a list of crop tokens per household and matched to the crop
through the same name map. A project where no household has a list did not ask, and the flag
is NULL there: Rwanda has none of the input questions.

RHoMIS households are not the trial farmers. They describe the population around the trials:
who lives there, how a segment is defined, and how big it is. The match is by distance, not
by cell or district. `script/check-rhomis.py` is the evidence. Run 3 Nov 2026 on
every country, with tricot trial farms as the points for the coverage test (ET, ML,
NG, RW, TZ):

- Moran's I of cell means, averaged over the 18 countries with 15 or more cells, by band:

  | Indicator | 0-15 km | 15-30 km | 30-60 km | 60-100 km |
  |---|---|---|---|---|
  | `harvest_sold_share` | 0.49 | 0.35 | 0.28 | 0.10 |
  | `poverty_likelihood` | 0.43 | 0.34 | 0.09 | 0.02 |
  | `female_controlled_share` | 0.40 | 0.27 | 0.13 | 0.06 |
  | `off_farm_income_share` | 0.33 | 0.22 | 0.07 | 0.07 |
  | `livestock_tlu` | 0.33 | 0.30 | 0.19 | 0.03 |
  | `hh_size` | 0.30 | 0.24 | 0.19 | 0.09 |
  | `land_cultivated_ha` | 0.23 | 0.12 | 0.06 | 0.01 |
  | `income_ppp` | 0.07 | 0.04 | 0.00 | -0.01 |

  Past 100 km every indicator is at zero. 45% of country-indicator-band tests are significant
  at 5% with 199 permutations. The first six hold at 0.2 or more out to 30 km, so a median
  within 25 km describes the place. Land fades by 15 km and income is never structured, so
  those two are population distributions.
- Exact-cell matching reaches most trial farms only in Rwanda (49 of 2,092 in Nigeria). A
  25 km radius with 30 or more households covers more farms than the GAUL district everywhere
  but Tanzania, because RHoMIS projects sit in few districts (8 of 81 trial districts in
  Nigeria). The district comparison was a one-off run against GAUL 2025 and is not in the
  script; the cell and radius coverage is.

So the rule is 25 km, widened to 50 km when fewer than 30 households, and the structured
indicators are the only ones summarised per place. The rest are population distributions.
`skills/rhomis-households/scripts/match.py` applies it.

The household table is sorted by country then latitude, so a bounding-box read over HTTP
fetches only the row groups it needs.
