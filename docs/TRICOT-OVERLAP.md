# Where RHoMIS and tricot meet

*Written by [`script/check-tricot-overlap.py`](../script/check-tricot-overlap.py) from the tables in `data/` and the public tricot-data release read on 2026-12-19. Do not edit by hand. The full table is [`tricot-overlap.csv`](tricot-overlap.csv).*

This page shows which crops and places the household survey and the tricot trials share. It is the evidence for linking the two datasets. RHoMIS households are not the trial farmers. They describe the farm population around a trial site.

## In short

- tricot-data holds 522 trials and 87,840 sites on 46 crops in 21 countries. 87,260 sites have coordinates.
- RHoMIS holds 53,144 households in 33 countries. 52,627 have coordinates, in 1,886 cells of 0.1 degree.
- The two share 12 countries (CRI, ETH, GHA, GTM, IND, KEN, MLI, NGA, NIC, RWA, TZA, UGA). 80,745 tricot sites (92%) are in one of them. tricot countries without RHoMIS households are BEN, CMR, COL, GLP, HND, LAO, MDG, MOZ, SLV.
- 20,923 sites with coordinates (24%) have RHoMIS households in their own 0.1 degree cell (about 11 km), and 13,573 (16%) have 30 or more, enough for the place medians. The cell is the link rule that every maniva data layer shares, see [`LINKS.md`](../LINKS.md).
- 13,901 sites (16%) have 10 or more households growing the trial crop in their cell.
- 22 of the 46 tricot crop names already match a RHoMIS crop name. 9 more match after a rename, and 4 RHoMIS names are broader than the tricot names. 6 tricot crops have no RHoMIS name.

## The shared keys

maniva connects its data layers through what was tested, where and when.

| Key | tricot-data | RHoMIS tables | State |
|---|---|---|---|
| where | `latitude`, `longitude` per site | `cell_lat`, `cell_lon`, cells of 0.1 degree | Works today, by the cell that holds the site |
| what | `crop`, one key per crop | `crop` in `rhomis_crops`, partly in tricot names | Partly. See the crop names below |
| when | planting and assessment dates | survey `year`, 2015 to 2023 | Loose. A survey describes the population in its year, not the trial season |
| who | pseudonymous site and participant | `id_unique` per household | Exists for 7 trials, through `data/tricot-linked/links.parquet`. Elsewhere the households are not the trial farmers |

## Two groups of linked trials

Every trial site is in [`data/tricot-linked/trial_sites.parquet`](../data/tricot-linked/trial_sites.parquet), with a `link` column.

| group | trials | trial sites | sites with 30 or more households in the cell | crops | countries |
|---|---:|---:|---:|---:|---:|
| linked by household | 7 | 1,378 | 345 | 3 | 4 |
| linked by cell | 314 | 28,011 | 16,044 | 44 | 16 |
| not linked | 699 | 92,183 | 0 | 57 | 29 |

- **Linked by household** (`link` is `id`). The participant's own household answered a survey. The join is exact, through `links.parquet`.
- **Linked by cell** (`link` is `cell`). RHoMIS households were surveyed in the same 0.1 degree cell as the site, about 11 km. The table gives how many, how many grow the trial crop, and, with 30 or more households, the medians of the indicators that describe a place. These households are neighbours of the trial, not its participants.
- **Not linked** (`link` is `none`). No surveyed household in the cell, or the site has no coordinates.

Linked by cell, the ten crop and country pairs with the most sites.

| crop | country | trials | sites linked | with 30 or more households | with the trial crop in the cell |
|---|---|---:|---:|---:|---:|
| breadwheat | IND | 21 | 6,728 | 5,483 | 6,658 |
| rice | IND | 26 | 3,983 | 3,469 | 3,802 |
| maize | RWA | 23 | 3,296 | 1,798 | 2,347 |
| sorghum | KEN | 12 | 1,895 | 406 | 159 |
| barley | ETH | 6 | 777 | 627 | 306 |
| millet | KEN | 1 | 740 | 51 | 0 |
| groundnut | TZA | 16 | 590 | 49 | 37 |
| commonbean | NIC | 7 | 549 | 149 | 0 |
| velvetbean | KEN | 1 | 544 | 48 | 0 |
| sweetpotato | KEN | 1 | 542 | 44 | 0 |

## Households that took part in trials

For 7 trials the participants answered a household survey, so household and trial site join directly. 1,645 households link to 1,378 sites. 268 of them are households of the RHoMIS table, in the Nigeria cassava trials. The others are in `data/tricot-linked/households.parquet`. Read them with the [`tricot-linked-households`](../skills/tricot-linked-households/SKILL.md) skill.

| survey | crop | country | trial | households | sites | in release read |
|---|---|---|---|---:|---:|---|
| rhomis_v2_ng_iit_2020 | cassava | NGA | `3b1a821a175v` | 268 | 268 | yes |
| rhomis_v2_ng_iit_2020 | cassava | NGA | `c45b42e6842v` | 165 | 165 | yes |
| rwanda_cassava_2021a | cassava | RWA | `1e28635f063v` | 149 | 146 | yes |
| rwanda_potato_2021a | potato | RWA | `18b89d9040cd` | 147 | 145 | yes |
| rwanda_potato_2021b | potato | RWA | `c73ea0d9286f` | 145 | 143 | yes |
| trifinio_baseline_2015 | commonbean | GTM | `550bd98960dv` | 404 | 404 | yes |
| trifinio_baseline_2015 | commonbean | HND | `fe9069b4f5dv` | 41 | 41 | yes |
| trifinio_baseline_2015 | commonbean | SLV | `fe9069b4f5dv` | 67 | 66 | yes |
| trifinio_endline_2018 | commonbean | GTM | `550bd98960dv` | 344 | 344 | yes |
| trifinio_endline_2018 | commonbean | HND | `fe9069b4f5dv` | 24 | 24 | yes |
| trifinio_endline_2018 | commonbean | SLV | `fe9069b4f5dv` | 56 | 56 | yes |

This is the strongest link between the two datasets. The sections below cover every other trial, where the link is by cell.

## Crop names

`script/rhomis-crops.csv` maps the RHoMIS crop tokens to tricot names for 15 crops. [`script/tricot-crops.csv`](../script/tricot-crops.csv) proposes the rest. It is a proposal used by this page only. The tables in `data/` are unchanged.

**Same crop, different name.** A rename in the build would align them.

| RHoMIS name | tricot name | RHoMIS households |
|---|---|---:|
| black_gram | blackgram | 455 |
| fava_bean | fababean | 1,561 |
| field_pea | fieldpea | 681 |
| green_gram | mungbean | 636 |
| horse_gram | horsegram | 33 |
| moth_bean | mothbean | 204 |
| mustard_seed | mustard | 228 |
| oats | oat | 67 |
| sweet_potato | sweetpotato | 1,884 |

**Broader in RHoMIS.** The survey does not separate these, so a join describes the wider crop.

| RHoMIS name | tricot names it may stand for | RHoMIS households |
|---|---|---:|
| eggplant | africaneggplant | 178 |
| fodder | forages | 73 |
| millet | pearlmillet, smallmillets, foxtailmillet, kodomillet, littlemillet, barnyardmillet | 11,568 |
| wheat | breadwheat, durumwheat | 5,012 |

**tricot crops with no RHoMIS name.** blackcumin, jutemallow, noug, ricebean, spiderplant, teparybean.

Identical today are amaranth, banana, barley, cassava, chickpea, chilipepper, commonbean, cowpea, fingermillet, forages, groundnut, lablab, lentil, maize, okra, potato, rice, sesame, sorghum, soybean, teff, tomato.

## Crop and country pairs with the strongest link

These pairs have 100 or more tricot sites with 10 or more RHoMIS households growing the same crop in the same cell. Here the survey describes who grows the trial crop around the trial sites, including how much they sell, who controls the revenue and which inputs the crop gets.

| crop | country | trials | sites | sites with households in the cell | with 30 or more | with the crop in the cell | RHoMIS households growing it in the country |
|---|---|---:|---:|---:|---:|---:|---:|
| breadwheat | IND | 23 | 13,230 | 6,592 | 5,359 | 6,522 | 1,155 |
| rice | IND | 35 | 8,911 | 3,896 | 3,389 | 3,717 | 1,446 |
| maize | RWA | 19 | 3,631 | 2,806 | 1,525 | 1,985 | 1,695 |
| barley | ETH | 18 | 1,933 | 626 | 576 | 255 | 2,499 |
| commonbean | GTM | 3 | 716 | 575 | 361 | 361 | 64 |
| commonbean | RWA | 2 | 355 | 246 | 111 | 217 | 2,112 |
| durumwheat | ETH | 13 | 2,113 | 234 | 100 | 100 | 3,660 |
| cassava | NGA | 6 | 1,480 | 270 | 82 | 173 | 1,111 |
| cassava | RWA | 3 | 390 | 182 | 11 | 139 | 986 |

## Pairs where the survey describes the place but not the crop

These pairs have 100 or more sites with 30 or more households in the cell, but fewer than a quarter of those sites have households in the cell that report the trial crop. The household indicators still describe the population around the sites.

| crop | country | trials | sites | sites with households in the cell | with 30 or more | with the crop in the cell | RHoMIS households growing it in the country |
|---|---|---:|---:|---:|---:|---:|---:|
| sweetpotato | GHA | 29 | 3,709 | 199 | 184 | 7 | 24 |
| commonbean | NIC | 8 | 1,581 | 549 | 149 | 0 | 0 |
| forages | RWA | 1 | 347 | 245 | 135 | 0 | 0 |
| commonbean | ETH | 36 | 2,714 | 124 | 124 | 0 | 528 |
| sorghum | KEN | 4 | 879 | 550 | 119 | 0 | 366 |
| soybean | RWA | 1 | 150 | 149 | 118 | 0 | 142 |
| mustard | IND | 4 | 168 | 100 | 100 | 0 | 228 |

In all, 86 crop and country pairs exist in tricot-data. 51 have at least one site with households in its cell and 26 at least one site with the crop in the cell.

## Variables both datasets record

tricot-data keeps socioeconomic variables of the participants beside the trial data. These pair with RHoMIS columns. A pair allows a comparison between trial participants and the surrounding population, after the difference in the last column is handled.

| tricot site variable | RHoMIS column | tricot sites with a value | trials | What differs |
|---|---|---:|---:|---|
| `farmer_gender` | `households.respondent_sex` | 60,220 | 424 | Same categories. tricot adds "other or not stated". One is the trial participant, the other the survey respondent |
| `education` | `households.head_education` | 15,308 | 81 | Labels overlap for primary and secondary school. Participant in tricot, household head in RHoMIS |
| `hh_type` | `households.household_type` | 12,205 | 55 | Different categories. Needs a mapping table |
| `land_owned` | `households.land_owned_ha` | 11,951 | 48 | tricot values are not all in hectares (values such as 5000 and 10000 appear). Convert first |
| `crop_share_sold` | `crops.sold_share` | 13,060 | 61 | tricot records 0 to 100, RHoMIS 0 to 1 |
| `income_share_crop` | `households.crop_income_share` | 12,820 | 59 | tricot records 0 to 100 for the trial crop, RHoMIS 0 to 1 for all crops |
| `control_sales` | `crops.revenue_control` | 11,954 | 55 | Man, Woman and Both match. RHoMIS adds Head and a few mixed answers |
| `irrigated` | `households.irrigates, crops.irrigated` | 21,031 | 127 | Trial plot in tricot, household or crop in RHoMIS |
| `fertilizer_used` | `crops.fertiliser` | 14,218 | 132 | Trial plot in tricot, crop in RHoMIS |
| `pesticide_used` | `crops.pesticides` | 8,180 | 51 | Trial plot in tricot, crop in RHoMIS |
| `intercropped` | `crops.intercropped` | 2,627 | 14 | Trial plot in tricot, crop in RHoMIS |
| `market_travel_time` | none | 12,820 | 59 | No RHoMIS column in these tables |
| `age` | none | 50,906 | 388 | No RHoMIS column in these tables |

## What would make the link stronger

1. Apply the renames of `script/tricot-crops.csv` in `script/build-rhomis.py`, so `rhomis_crops.crop` uses the tricot name wherever the crop is the same.
2. Keep `wheat`, `millet`, `eggplant`, `pepper` and `fodder` as they are and document them as broader names, since the survey does not separate the species.
3. Check the Nicaragua crop rows with the RHoMIS team. 165 of 220 households there report `field_pea` and none reports common bean, the main crop of the tricot trials in the same area.
4. Build crop, livestock and income tables for the surveys of trial participants, and confirm whether the Guatemala project `s4n` of the RHoMIS table holds households of the Trifinio baseline.
5. Add a mapping table for household type and education labels, in both directions.
6. Add a use case to [tricot-analysis-workflows](https://github.com/AgrDataSci/tricot-analysis-workflows) that compares trial participants with the population around them, starting with the trials whose participants were surveyed.

## How this was computed

Each tricot site with coordinates is matched to the RHoMIS households of the 0.1 degree cell that holds it, the link rule that every maniva data layer shares. RHoMIS publishes household locations only as these cells, so no closer match exists. A site is covered when 30 or more households share its cell. It has the crop in the cell when 10 or more of them report the trial crop, by the names above. tricot coordinates are rounded to about 1 km to protect participants, so a site near a cell edge can fall in the neighbouring cell. Run `uv run script/check-tricot-overlap.py` to rebuild this page.
