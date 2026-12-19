# Available data

*Written by [`script/available-data.py`](script/available-data.py) from the tables in `data/`. Do not edit by hand.*

This page says what socioeconomic-data holds, so you can judge whether it fits your question before loading anything. The data are redistributed. Their authors and license are in [DATA-LICENSES.md](DATA-LICENSES.md).

## In short

- **Two kinds of data.** The global RHoMIS survey describes the farm population around a place. The tricot-linked surveys were answered by the participants of tricot trials and link to their trial sites.
- **Global survey.** The Rural Household Multiple Indicator Survey (RHoMIS), version 2.0, [doi:10.7910/DVN/WS38SA](https://doi.org/10.7910/DVN/WS38SA), CC0 1.0.
- **53,144 farm households** in **33 countries**, from **80 projects**, surveyed from 2015 to 2023.
- 52,627 households have coordinates, rounded by the source to cells of 0.1 degree, about 11 km.
- 49,114 households have crop rows, 110,957 rows on 191 crop names.
- The data are uneven. Projects were not sampled to represent a country, and not every project asked every question. Food security covers 31% of households and poverty likelihood 37%. An empty value means the project did not ask.
- The RHoMIS households are the farm population around a place, not the farmers of a trial, with one exception listed below.
- **tricot-linked surveys.** 4,656 survey records from 2,776 households in Guatemala, Honduras, El Salvador and Rwanda, CC0 1.0. 1,645 households link to 1,378 trial sites of 7 tricot-data trials, including 268 Nigerian households of the RHoMIS table.

## Datasets

| Dataset | Source and version | Authors | License | Tables here | Skill |
|---|---|---|---|---|---|
| RHoMIS households | [Harvard Dataverse](https://doi.org/10.7910/DVN/WS38SA), version 2.0, released 2026-06-23 | Gorman, L. et al. | CC0 1.0 | `rhomis_households.parquet`, `rhomis_crops.parquet` | [`rhomis-households`](skills/rhomis-households/SKILL.md) |
| Trifinio baseline, 2015 | [Harvard Dataverse](https://doi.org/10.7910/DVN/PA2BCY) | van Etten, J., de Sousa, K., Hammond, J., Suchini, J. G., Mercado, L., van Wijk, M. | CC0 1.0 | `tricot-linked/households.parquet`, `tricot-linked/links.parquet` | [`tricot-linked-households`](skills/tricot-linked-households/SKILL.md) |
| Trifinio endline, 2018 | First released here | van Etten, J., de Sousa, K., Hammond, J., Suchini, J. G., Mercado, L., van Wijk, M. | CC0 1.0 | same | same |
| Rwanda cassava and potato trial surveys, 2020 to 2021 | First released here | Manners, R., Mendes, T., Rukundo, P., Nyirahabimana, H. | CC0 1.0 | same | same |

## Files

| File | One row per | Rows | Columns | Size |
|---|---|---:|---:|---:|
| [`data/rhomis_households.parquet`](data/rhomis_households.parquet) | household | 53,144 | 33 | 1.4 MB |
| [`data/rhomis_crops.parquet`](data/rhomis_crops.parquet) | household and crop | 110,957 | 27 | 1.2 MB |

| [`data/tricot-linked/households.parquet`](data/tricot-linked/households.parquet) | household and survey round | 4,656 | 21 | 0.06 MB |
| [`data/tricot-linked/links.parquet`](data/tricot-linked/links.parquet) | household and trial site | 1,810 | 8 | 0.02 MB |
| [`data/tricot-linked/trial_sites.parquet`](data/tricot-linked/trial_sites.parquet) | trial site of tricot-data | 121,572 | 21 | 0.49 MB |
| [`links/rhomis-tricot.csv`](links/rhomis-tricot.csv), [`links/participants-tricot.csv`](links/participants-tricot.csv) | link, in the shared maniva format | 28,663, 1,810 | 17 | CSV, see [`LINKS.md`](LINKS.md) |

The household tables are keyed by `id_unique` and the trial site tables by `site_id`. Every decision that changes a value is in [docs/SOURCES.md](docs/SOURCES.md).

## By country

| country | code | households | with coordinates | projects | years | with crop rows | with food security | with poverty likelihood |
|---|---|---:|---:|---:|---|---:|---:|---:|
| Burkina Faso | BF | 6,643 | 6,640 | 9 | 2015 to 2022 | 6,277 | 3,057 | 3,361 |
| Ethiopia | ET | 6,105 | 6,003 | 12 | 2016 to 2023 | 5,833 | 2,726 | 3,829 |
| Niger | NE | 4,232 | 4,230 | 5 | 2018 to 2022 | 4,092 | 0 | 0 |
| Kenya | KE | 4,025 | 3,898 | 11 | 2016 to 2022 | 3,854 | 1,390 | 1,367 |
| Tanzania | TZ | 3,593 | 3,593 | 5 | 2015 to 2021 | 3,444 | 2,880 | 2,879 |
| Mali | ML | 3,229 | 3,228 | 7 | 2015 to 2022 | 2,984 | 948 | 1,151 |
| Rwanda | RW | 2,713 | 2,713 | 1 | 2018 | 2,685 | 0 | 0 |
| Philippines | PH | 2,552 | 2,552 | 1 | 2022 | 1,755 | 0 | 0 |
| India | IN | 2,455 | 2,455 | 3 | 2016 to 2019 | 2,361 | 757 | 757 |
| Ghana | GH | 2,220 | 2,220 | 7 | 2017 to 2021 | 2,194 | 997 | 614 |
| Vietnam | VN | 2,200 | 2,199 | 5 | 2019 to 2022 | 1,585 | 220 | 638 |
| Burundi | BI | 1,984 | 1,982 | 3 | 2018 to 2022 | 1,961 | 333 | 0 |
| Nigeria | NG | 1,791 | 1,791 | 2 | 2019 to 2020 | 1,729 | 0 | 1,232 |
| DR Congo | CD | 1,376 | 1,376 | 3 | 2017 to 2019 | 1,364 | 438 | 0 |
| Uganda | UG | 1,315 | 1,313 | 5 | 2017 to 2020 | 1,231 | 318 | 1,315 |
| Zambia | ZM | 1,193 | 1,193 | 3 | 2017 to 2019 | 1,166 | 740 | 740 |
| Malawi | MW | 628 | 628 | 2 | 2015 to 2019 | 623 | 157 | 156 |
| Gambia | GM | 614 | 614 | 1 | 2021 | 576 | 0 | 0 |
| Cambodia | KH | 589 | 589 | 1 | 2018 | 263 | 589 | 589 |
| Comoros | KM | 560 | 283 | 1 | 2019 to 2021 | 519 | 0 | 0 |
| Sierra Leone | SL | 470 | 470 | 1 | 2018 | 421 | 0 | 0 |
| Côte d'Ivoire | CI | 422 | 422 | 1 | 2018 | 399 | 422 | 0 |
| Nepal | NP | 327 | 327 | 1 | 2022 | 297 | 0 | 0 |
| Guatemala | GT | 267 | 267 | 2 | 2015 to 2022 | 240 | 164 | 164 |
| Ecuador | EC | 266 | 266 | 1 | 2018 | 117 | 0 | 169 |
| Palestine | PS | 248 | 248 | 1 | 2018 | 204 | 0 | 248 |
| Nicaragua | NI | 220 | 220 | 1 | 2018 | 215 | 220 | 0 |
| Costa Rica | CR | 204 | 204 | 1 | 2017 | 188 | 204 | 0 |
| Peru | PE | 171 | 171 | 1 | 2018 | 123 | 0 | 171 |
| Senegal | SN | 165 | 165 | 1 | 2018 | 165 | 165 | 165 |
| Bolivia | BO | 134 | 134 | 1 | 2018 | 70 | 0 | 0 |
| South Africa | ZA | 132 | 132 | 1 | 2020 | 88 | 0 | 132 |
| Morocco | MA | 101 | 101 | 1 | 2019 | 91 | 0 | 96 |

## By crop

The 40 crop names with the most households, of 191. A household lists up to eight crops. Names follow the tricot crop names where the build maps them, and keep the survey's own name elsewhere. [docs/TRICOT-OVERLAP.md](docs/TRICOT-OVERLAP.md) lists the names that still differ.

| crop | households | countries |
|---|---:|---:|
| maize | 22,740 | 31 |
| millet | 11,568 | 16 |
| commonbean | 9,513 | 23 |
| rice | 7,226 | 21 |
| cassava | 6,451 | 22 |
| sorghum | 6,377 | 19 |
| groundnut | 6,284 | 21 |
| wheat | 5,012 | 8 |
| cowpea | 3,114 | 15 |
| barley | 2,842 | 5 |
| banana | 2,037 | 16 |
| sweet_potato | 1,884 | 12 |
| fava_bean | 1,561 | 2 |
| sesame | 1,518 | 10 |
| teff | 1,512 | 1 |
| coffee | 1,321 | 11 |
| plantain | 1,184 | 9 |
| soybean | 1,029 | 15 |
| potato | 899 | 15 |
| yam | 886 | 13 |
| cashew | 814 | 7 |
| cotton | 773 | 10 |
| tomato | 703 | 21 |
| field_pea | 681 | 6 |
| green_gram | 636 | 4 |
| pigeon_pea | 613 | 5 |
| onion | 583 | 20 |
| sugarcane | 580 | 15 |
| tea | 472 | 6 |
| black_gram | 455 | 2 |
| sunflower | 413 | 7 |
| fingermillet | 357 | 2 |
| mango | 317 | 8 |
| fonio | 316 | 4 |
| cacao | 315 | 9 |
| kale | 312 | 4 |
| coconut | 307 | 7 |
| lentil | 275 | 3 |
| taro | 269 | 8 |
| cabbage | 268 | 12 |

## What each household row holds

| group | column | households with a value | share | countries |
|---|---|---:|---:|---:|
| Who | `household_type` | 51,763 | 97% | 32 |
| Who | `respondent_sex` | 47,897 | 90% | 32 |
| Who | `respondent_is_head` | 46,698 | 88% | 32 |
| Who | `head_education` | 39,439 | 74% | 29 |
| Who | `hh_size` | 53,144 | 100% | 33 |
| Who | `hh_adult_equivalents` | 53,144 | 100% | 33 |
| Land, livestock and water | `land_cultivated_ha` | 52,007 | 98% | 32 |
| Land, livestock and water | `land_owned_ha` | 33,607 | 63% | 29 |
| Land, livestock and water | `land_tenure` | 49,196 | 93% | 30 |
| Land, livestock and water | `owns_land` | 49,196 | 93% | 30 |
| Land, livestock and water | `rents_land_in` | 49,196 | 93% | 30 |
| Land, livestock and water | `livestock_tlu` | 50,937 | 96% | 33 |
| Land, livestock and water | `irrigates` | 49,619 | 93% | 32 |
| Land, livestock and water | `irrigation_method` | 9,036 | 17% | 30 |
| Land, livestock and water | `storage` | 39,360 | 74% | 28 |
| Market and income | `harvest_sold_share` | 47,647 | 90% | 33 |
| Market and income | `income_ppp` | 50,205 | 94% | 33 |
| Market and income | `crop_income_share` | 37,729 | 71% | 33 |
| Market and income | `off_farm_income_share` | 36,499 | 69% | 33 |
| Market and income | `off_farm_income_any` | 50,469 | 95% | 32 |
| Market and income | `female_controlled_share` | 41,807 | 79% | 32 |
| Food security and poverty | `food_insecurity` | 16,725 | 31% | 19 |
| Food security and poverty | `food_shortage_months` | 28,082 | 53% | 31 |
| Food security and poverty | `diet_diversity_bad_season` | 33,406 | 63% | 31 |
| Food security and poverty | `poverty_likelihood` | 19,773 | 37% | 20 |

Each crop row holds the harvest, the amounts sold and eaten, income and price, what the crop is used for, who controls its revenue and consumption, and whether it got improved seed, fertiliser, irrigation, pesticides or storage.

## On-farm trials linked to households

`trial_sites.parquet` holds every trial site of tricot-data, 121,572 sites of 764 trials, in two linked groups.

| group | `link` | trials | trial sites | with 30 or more households in the cell |
|---|---|---:|---:|---:|
| Linked by household. The participant's own household answered a survey | `id` | 7 | 1,378 | 345 |
| Linked by cell. RHoMIS households surveyed in the same 0.1 degree cell as the site, about 11 km | `cell` | 314 | 28,011 | 16,044 |
| Not linked | `none` | 699 | 92,183 | 0 |

For a site linked by cell the table gives the number of households in the cell, how many grow the trial crop, the projects and years they come from, and the medians of the six indicators that describe a place. The medians are filled only with 30 or more households. `site_cell_lat` and `site_cell_lon` match the `cell_lat` and `cell_lon` of `rhomis_households`, to fetch the households themselves. The cell is the link rule that every maniva data layer shares, see [`LINKS.md`](LINKS.md). Every table is also a CSV of the same name.

## tricot-linked surveys

These households took part in tricot trials, or were the comparison group of one. Read them with the [`tricot-linked-households`](skills/tricot-linked-households/SKILL.md) skill.

| survey | what | year | households | with coordinates | linked to a trial site |
|---|---|---:|---:|---:|---:|
| `trifinio_baseline_2015` | Trifinio baseline (Guatemala, Honduras, El Salvador) | 2015 | 2,331 | 2,331 | 512 |
| `trifinio_endline_2018` | Trifinio endline (same households) | 2018 | 1,880 | 1,880 | 424 |
| `rwanda_cassava_2021a` | Rwanda cassava trial, season 2021A | 2021 | 150 | 148 | 149 |
| `rwanda_potato_2021a` | Rwanda potato trial, season 2021A | 2020 | 147 | 145 | 147 |
| `rwanda_potato_2021b` | Rwanda potato trial, season 2021B | 2021 | 148 | 145 | 145 |

The Trifinio surveys are a panel. `household_id` is the same in both rounds, and `study_arm` says whether the household received tricot packages, joined a group variety selection, or was a control.

`links.parquet` joins a household to its site in [tricot-data](https://github.com/AgrDataSci/tricot-data) through `trial_id` and `site_id`.

| survey | crop | tricot-data trials | households linked | trial sites |
|---|---|---|---:|---:|
| `rhomis_v2_ng_iit_2020` | cassava | `3b1a821a175v`, `c45b42e6842v` | 268 | 433 |
| `rwanda_cassava_2021a` | cassava | `1e28635f063v` | 149 | 146 |
| `rwanda_potato_2021a` | potato | `18b89d9040cd` | 147 | 145 |
| `rwanda_potato_2021b` | potato | `c73ea0d9286f` | 145 | 143 |
| `trifinio_baseline_2015` | commonbean | `550bd98960dv`, `fe9069b4f5dv` | 512 | 511 |
| `trifinio_endline_2018` | commonbean | `550bd98960dv`, `fe9069b4f5dv` | 424 | 424 |

Households with a value, per column and survey. An empty cell in the data means the survey did not ask or the source did not compute it.

| column | trifinio baseline 2015 | trifinio endline 2018 | rwanda cassava 2021a | rwanda potato 2021a | rwanda potato 2021b |
|---|---:|---:|---:|---:|---:|
| `cell_lat` | 2,331 | 1,880 | 148 | 145 | 145 |
| `cell_lon` | 2,331 | 1,880 | 148 | 145 | 145 |
| `study_arm` | 2,331 | 1,880 | 150 | 147 | 148 |
| `respondent_sex` | 2,331 | 1,880 | 150 | 147 | 148 |
| `respondent_is_head` | 2,331 | 1,880 | 150 | 147 | 148 |
| `household_type` | 2,273 | 1,880 | 150 | 147 | 148 |
| `head_education` | 2,041 | 1,846 | 150 | 147 | 148 |
| `hh_size` | 2,331 | 1,844 | 150 | 147 | 148 |
| `land_cultivated_ha` | 0 | 1,809 | 0 | 0 | 0 |
| `land_owned_ha` | 1,479 | 1,139 | 0 | 0 | 0 |
| `food_shortage_months` | 2,331 | 1,880 | 0 | 147 | 0 |
| `hfias_score` | 2,331 | 0 | 0 | 0 | 0 |
| `hhs_score` | 2,098 | 1,880 | 0 | 0 | 0 |
| `ppi_score` | 2,331 | 0 | 0 | 0 | 0 |

## Links to other maniva layers

- [docs/TRICOT-OVERLAP.md](docs/TRICOT-OVERLAP.md) shows the crops and places these households share with the trials of [tricot-data](https://github.com/AgrDataSci/tricot-data).
- [environment-data](https://github.com/AgrDataSci/environment-data) gives weather, elevation and soil for the same points.

## Under development

Further household surveys and richer socioeconomic indicators will join as sources with an open license are prepared. Each will keep its own authors and license.
