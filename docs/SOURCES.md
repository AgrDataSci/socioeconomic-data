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

## Surveys of tricot trial participants (`data/tricot-linked/`)

Built by `script/build-tricot-linked.py` from two private working repositories of the team,
socioeco-tricot and tricot-data-raw. These households took part in tricot trials or were their
controls, so they sit apart from the RHoMIS tables. All are released under CC0 1.0 by decision
of the data manager, 17 Dec 2026.

| Survey | Source | Produced by |
|---|---|---|
| Trifinio baseline, 2015 | Characterisation of rural households: a baseline survey for crowdsourcing crop improvement and climate adaptation in Central America, https://doi.org/10.7910/DVN/PA2BCY | van Etten, J., de Sousa, K., Hammond, J., Suchini, J. G., Mercado, L., van Wijk, M. |
| Trifinio endline, 2018 | RHoMIS core v1.3 with a bean module, the cleaned file matched to the baseline. Not published before | the same authors |
| Rwanda cassava 2021A, potato 2021A and 2021B | RHoMIS minimal v1.6, sent by Rhys Manners (IITA) with the trial reports | Manners, R., Mendes, T., Rukundo, P., Nyirahabimana, H. |
| Nigeria cassava, 2020 | Already in `rhomis_households` as project `iit` | as RHoMIS |

Martina Occelli and co-authors analysed the Trifinio surveys (Agricultural Economics). Their
cleaned endline file and their household hunger scale are used here.

### What the build does

- **Left out.** Names, phone numbers, interviewer and device ids, consent photos, free text and
  the ethnic group recorded in the baseline.
- **Coordinates.** Rounded to 0.1 degree. Trifinio coordinates are the 149 community points of
  the baseline, used for both rounds. Rwanda coordinates are the GPS point of the interview.
- **Trifinio panel.** `household_id` is the baseline household id in both rounds. The endline
  keeps the 1,880 households that were interviewed again, of 2,098 matched. Country and study
  arm come from the baseline.
- **Study arm.** CSI or CCI is `tricot`, PVS is `group`, Control is `control`.
- **Education.** The baseline records the education of the person interviewed, so
  `head_education` is filled only when that person is a household head. Labels follow
  `rhomis_households` where they match.
- **Household size.** In the endline it is the sum of the eight age and sex groups. 36 sums of
  zero or above 30 are set empty, since some groups hold values such as 83.
- **Land.** The baseline gives land owned in hectares and no total cultivated area. The endline
  areas are converted with 0.0402564096 ha per tarea and 0.7 ha per manzana, the factors the
  published baseline implies, and 0.40468564 ha per acre. Other units are set empty. Rwanda land
  is left empty: the unit is recorded as hectare with medians of 1 to 4 and maxima of 30 to 150,
  which is implausible for these farms and needs the producers' check.
- **Food security and poverty.** `hfias_score` and `ppi_score` are the baseline scores, not
  classes or likelihoods. `hhs_score` is the household hunger scale of both Trifinio rounds as
  coded by Occelli et al. (0 to 9). `food_shortage_months` counts the months named. No indicator
  is computed for Rwanda or the endline beyond these.
- **Crops, livestock and income** are not built yet.

### Links to trial sites

`links.parquet` holds a link only when the site exists in the trial file of tricot-data-raw.

| Survey | Basis | Households linked | Check |
|---|---|---|---|
| Trifinio | The survey records the farmer id of the trial export, which gives the package number | 512 of 2,331 at baseline | Community name agrees for 409, country for 508 |
| Rwanda cassava 2021A | Farmer name matched to the package list (decision 35 of tricot-data-raw) | 149 of 150 | Sex agrees with the trial for 148 |
| Rwanda potato 2021A | Package number recorded with the farmer in the survey | 147 of 147 | 144 of 145 within 0.1 degree of the trial site |
| Rwanda potato 2021B | Farmer name matched to the trial report | 145 of 148 | District agrees for 143 |
| Nigeria cassava | Household id recorded in the trial data | 268, of which 165 also in the 2021 trial | Household size agrees for all |

The project `s4n` of 2015 in `rhomis_households` (164 households in Guatemala) covers the same
area and year as the Trifinio baseline and may hold the same households. This is not confirmed,
so do not add the two together.

### Links by cell (`trial_sites.parquet`)

Built by `script/build-geo-links.py` from `docs/trial-xy.csv` of tricot-data-raw, the source of
tricot-data, and the RHoMIS tables. The rule is the one every maniva data layer shares
(`LINKS.md`), set on 19 Dec 2026 to keep links within reach of the same community. It replaces
the earlier rule of 25 km, widened to 50 km, which reached places one or two hours away by road.

- A site takes the RHoMIS households of the 0.1 degree cell that holds it, about 11 km. RHoMIS
  publishes household locations only as these cells, so no closer link exists. tricot coordinates
  are rounded to about 1 km, so a site near a cell edge can fall in the neighbouring cell.
- `link` is `id` when the site has a household in `links.parquet`, `cell` when its cell has at
  least one RHoMIS household, and `none` otherwise. A site linked by id keeps its cell counts as
  well.
- The six medians are the indicators that are spatially structured. They are filled only with 30
  or more households in the cell. Income and land are not summarised per site, since they are not
  structured in space.
- `households_trial_crop` counts households of the cell that report the trial crop, with the crop
  names of `script/tricot-crops.csv`.
- The table holds the site id and the site rounded to 0.1 degree. It holds no other site
  variable, which stay in tricot-data.
- Uses only trials released or ready for release; trials pending the data producer's approval
  and embargoed trials are left out. Rebuild it after each tricot-data release.
- The `rhomis-households` skill keeps its own rule (25 km, widened to 50 km) for points that are
  not trial sites, where the user asks who farms around a place.
