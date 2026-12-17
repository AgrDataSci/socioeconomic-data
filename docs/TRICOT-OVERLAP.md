# Where RHoMIS and tricot meet

*Written by [`script/check-tricot-overlap.py`](../script/check-tricot-overlap.py) from the tables in `data/` and tricot-data, including the trials of its next release, read on 2026-12-17. Do not edit by hand. The full table is [`tricot-overlap.csv`](tricot-overlap.csv).*

This page shows which crops and places the household survey and the tricot trials share. It is the evidence for linking the two datasets. RHoMIS households are not the trial farmers. They describe the farm population around a trial site.

## In short

- tricot-data holds 714 trials and 120,585 sites on 59 crops in 31 countries. 117,526 sites have coordinates.
- RHoMIS holds 53,144 households in 33 countries. 52,627 have coordinates, in 1,886 cells of 0.1 degree.
- The two share 20 countries (BFA, CIV, COD, CRI, ECU, ETH, GHA, GTM, IND, KEN, MLI, MWI, NER, NGA, NIC, RWA, SEN, TZA, UGA, ZMB). 111,949 tricot sites (93%) are in one of them. tricot countries without RHoMIS households are BEN, CMR, COL, GLP, HND, LAO, MDG, MOZ, SLV, TGO, ZWE.
- 40,068 sites with coordinates (34%) have 30 or more RHoMIS households within 25 km, and 53,365 (45%) within 50 km. That is the rule of the [`rhomis-households`](../skills/rhomis-households/SKILL.md) skill.
- 28,949 sites (25%) have 10 or more households growing the trial crop within 25 km, and 41,345 (35%) within 50 km.
- 29 of the 59 tricot crop names already match a RHoMIS crop name. 11 more match after a rename, and 5 RHoMIS names are broader than the tricot names. 9 tricot crops have no RHoMIS name.

## The shared keys

maniva connects its data layers through what was tested, where and when.

| Key | tricot-data | RHoMIS tables | State |
|---|---|---|---|
| where | `latitude`, `longitude` per site | `cell_lat`, `cell_lon`, cells of 0.1 degree | Works today, by distance. `match.py` takes the trial sites as points |
| what | `crop`, one key per crop | `crop` in `rhomis_crops`, partly in tricot names | Partly. See the crop names below |
| when | planting and assessment dates | survey `year`, 2015 to 2023 | Loose. A survey describes the population in its year, not the trial season |
| who | pseudonymous site and participant | `id_unique` per household | Exists for 7 trials, through `data/tricot-linked/links.parquet`. Elsewhere the households are not the trial farmers |

## Two groups of linked trials

Every trial site is in [`data/tricot-linked/trial_sites.parquet`](../data/tricot-linked/trial_sites.parquet), with a `link` column.

| group | trials | trial sites | sites with 30 or more households nearby | crops | countries |
|---|---:|---:|---:|---:|---:|
| linked by household | 7 | 1,378 | 1,192 | 3 | 5 |
| linked by place | 422 | 60,992 | 52,173 | 49 | 20 |
| not linked | 494 | 58,215 | 0 | 52 | 30 |

- **Linked by household** (`link` is `id`). The participant's own household answered a survey. The join is exact, through `links.parquet`.
- **Linked by place** (`link` is `place`). RHoMIS households were surveyed within 50 km of the site. The table gives how many, how many grow the trial crop, and the medians of the indicators that describe a place. `trial_site_cells.parquet` lists the RHoMIS cells behind each site. These households are neighbours of the trial, not its participants.
- **Not linked** (`link` is `none`). No surveyed household within 50 km, or the site has no coordinates.

Linked by place, the ten crop and country pairs with the most sites.

| crop | country | trials | sites linked | with 30 or more households | with the trial crop nearby |
|---|---|---:|---:|---:|---:|
| breadwheat | IND | 16 | 9,863 | 8,715 | 9,863 |
| rice | IND | 21 | 5,787 | 5,672 | 5,778 |
| maize | RWA | 23 | 4,303 | 4,220 | 4,302 |
| sorghum | KEN | 14 | 3,247 | 3,247 | 1,951 |
| commonbean | TZA | 26 | 2,827 | 1,537 | 1,293 |
| groundnut | TZA | 8 | 2,779 | 1,373 | 553 |
| durumwheat | ETH | 9 | 1,973 | 1,799 | 1,799 |
| commonbean | NIC | 7 | 1,502 | 1,502 | 0 |
| sweetpotato | GHA | 14 | 1,313 | 877 | 59 |
| sorghum | TZA | 5 | 1,274 | 475 | 168 |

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

This is the strongest link between the two datasets. The sections below cover every other trial, where the link is by place.

## Crop names

`script/rhomis-crops.csv` maps the RHoMIS crop tokens to tricot names for 15 crops. [`script/tricot-crops.csv`](../script/tricot-crops.csv) proposes the rest. It is a proposal used by this page only. The tables in `data/` are unchanged.

**Same crop, different name.** A rename in the build would align them.

| RHoMIS name | tricot name | RHoMIS households |
|---|---|---:|
| bambara_nut | bambaragroundnut | 159 |
| black_gram | blackgram | 455 |
| fava_bean | fababean | 1,561 |
| field_pea | fieldpea | 681 |
| green_gram | mungbean | 636 |
| horse_gram | horsegram | 33 |
| moth_bean | mothbean | 204 |
| mustard_seed | mustard | 228 |
| oats | oat | 67 |
| pigeon_pea | pigeonpea | 613 |
| sweet_potato | sweetpotato | 1,884 |

**Broader in RHoMIS.** The survey does not separate these, so a join describes the wider crop.

| RHoMIS name | tricot names it may stand for | RHoMIS households |
|---|---|---:|
| eggplant | africaneggplant | 178 |
| fodder | forages | 73 |
| millet | pearlmillet, smallmillets, foxtailmillet, kodomillet, littlemillet, barnyardmillet | 11,568 |
| pepper | sweetpepper | 47 |
| wheat | breadwheat, durumwheat | 5,012 |

**tricot crops with no RHoMIS name.** blackcumin, jutemallow, noug, ricebean, silvopastoral, spiderplant, teparybean, vegetables, velvetbean.

Identical today are amaranth, banana, barley, beetroot, cabbage, carrot, cassava, chickpea, chilipepper, commonbean, cowpea, fingermillet, forages, groundnut, lablab, lentil, maize, millet, okra, onion, plantain, potato, rice, sesame, sorghum, soybean, teff, tomato, yam.

## Crop and country pairs with the strongest link

These pairs have 100 or more tricot sites with 10 or more RHoMIS households growing the same crop within 25 km. Here the survey describes who grows the trial crop around the trial sites, including how much they sell, who controls the revenue and which inputs the crop gets.

| crop | country | trials | sites | sites covered at 25 km | at 50 km | sites with the crop at 25 km | RHoMIS households growing it in the country |
|---|---|---:|---:|---:|---:|---:|---:|
| breadwheat | IND | 23 | 13,230 | 8,014 | 8,715 | 8,528 | 1,155 |
| rice | IND | 35 | 8,911 | 5,264 | 5,672 | 5,595 | 1,446 |
| maize | RWA | 23 | 4,303 | 3,473 | 4,220 | 3,473 | 1,695 |
| sorghum | KEN | 14 | 3,790 | 2,801 | 3,247 | 1,569 | 366 |
| millet | KEN | 1 | 1,500 | 1,051 | 1,105 | 406 | 228 |
| barley | ETH | 20 | 2,202 | 942 | 1,061 | 621 | 2,499 |
| maize | KEN | 4 | 1,979 | 826 | 854 | 836 | 3,289 |
| durumwheat | ETH | 18 | 4,407 | 757 | 1,799 | 795 | 3,660 |
| groundnut | TZA | 8 | 3,821 | 667 | 1,373 | 182 | 246 |
| fababean | ETH | 21 | 2,629 | 633 | 830 | 584 | 1,560 |
| commonbean | GTM | 3 | 716 | 559 | 575 | 559 | 64 |
| potato | RWA | 7 | 944 | 502 | 846 | 534 | 260 |
| teff | ETH | 45 | 4,948 | 492 | 868 | 372 | 1,512 |
| cassava | NGA | 8 | 2,340 | 477 | 884 | 614 | 1,111 |
| breadwheat | ETH | 30 | 4,224 | 405 | 803 | 405 | 3,660 |
| sweetpotato | UGA | 5 | 1,198 | 387 | 614 | 362 | 445 |
| cowpea | NGA | 11 | 3,033 | 376 | 1,137 | 158 | 103 |
| cassava | RWA | 3 | 390 | 371 | 380 | 343 | 986 |
| cowpea | GHA | 6 | 922 | 285 | 473 | 172 | 186 |
| commonbean | RWA | 2 | 355 | 256 | 344 | 256 | 2,112 |
| sorghum | RWA | 2 | 339 | 252 | 322 | 178 | 391 |
| groundnut | GHA | 5 | 924 | 245 | 460 | 195 | 787 |
| commonbean | TZA | 26 | 3,111 | 237 | 1,537 | 163 | 637 |
| commonbean | UGA | 4 | 295 | 225 | 247 | 237 | 873 |
| soybean | MWI | 4 | 913 | 224 | 368 | 154 | 18 |
| sorghum | TZA | 5 | 1,931 | 219 | 475 | 153 | 124 |
| cassava | COD | 2 | 430 | 160 | 160 | 160 | 954 |
| pearlmillet | GHA | 3 | 141 | 119 | 141 | 130 | 647 |
| groundnut | SEN | 1 | 250 | 38 | 200 | 111 | 160 |

## Pairs where the survey describes the place but not the crop

These pairs have 100 or more sites covered at 25 km, but fewer than a quarter of those sites have households nearby that report the trial crop. The household indicators still describe the population around the sites.

| crop | country | trials | sites | sites covered at 25 km | at 50 km | sites with the crop at 25 km | RHoMIS households growing it in the country |
|---|---|---:|---:|---:|---:|---:|---:|
| commonbean | NIC | 8 | 1,581 | 1,175 | 1,502 | 0 | 0 |
| commonbean | ETH | 41 | 3,038 | 776 | 1,059 | 0 | 528 |
| velvetbean | KEN | 2 | 954 | 700 | 700 | 0 | 0 |
| sweetpotato | KEN | 2 | 951 | 700 | 700 | 0 | 98 |
| sweetpotato | GHA | 29 | 3,709 | 559 | 877 | 59 | 24 |
| amaranth | TZA | 3 | 784 | 545 | 733 | 52 | 48 |
| africaneggplant | TZA | 2 | 600 | 395 | 524 | 0 | 4 |
| tomato | RWA | 2 | 344 | 299 | 329 | 0 | 1 |
| forages | RWA | 1 | 347 | 257 | 327 | 0 | 0 |
| soybean | ZMB | 4 | 962 | 210 | 304 | 0 | 116 |
| vegetables | KEN | 1 | 370 | 209 | 209 | 0 | 0 |
| fingermillet | UGA | 2 | 540 | 201 | 203 | 0 | 0 |
| forages | ETH | 3 | 737 | 180 | 347 | 0 | 11 |
| spiderplant | TZA | 1 | 300 | 175 | 250 | 0 | 0 |
| cabbage | RWA | 2 | 236 | 175 | 226 | 0 | 0 |
| amaranth | MLI | 4 | 1,487 | 162 | 165 | 0 | 0 |
| onion | RWA | 3 | 213 | 158 | 205 | 0 | 2 |
| fingermillet | TZA | 1 | 550 | 149 | 266 | 0 | 0 |
| fingermillet | KEN | 2 | 409 | 138 | 138 | 0 | 0 |
| mustard | IND | 4 | 168 | 125 | 125 | 0 | 228 |
| sweetpepper | RWA | 1 | 135 | 121 | 126 | 0 | 0 |
| chickpea | IND | 5 | 215 | 115 | 115 | 0 | 51 |
| jutemallow | MLI | 2 | 380 | 112 | 112 | 0 | 0 |
| beetroot | RWA | 3 | 167 | 110 | 151 | 0 | 0 |

In all, 154 crop and country pairs exist in tricot-data. 104 have at least one site covered at 25 km and 62 at least one site with the crop nearby.

## Variables both datasets record

tricot-data keeps socioeconomic variables of the participants beside the trial data. These pair with RHoMIS columns. A pair allows a comparison between trial participants and the surrounding population, after the difference in the last column is handled.

| tricot site variable | RHoMIS column | tricot sites with a value | trials | What differs |
|---|---|---:|---:|---|
| `farmer_gender` | `households.respondent_sex` | 87,724 | 605 | Same categories. tricot adds "other or not stated". One is the trial participant, the other the survey respondent |
| `education` | `households.head_education` | 35,268 | 197 | Labels overlap for primary and secondary school. Participant in tricot, household head in RHoMIS |
| `hh_type` | `households.household_type` | 16,466 | 96 | Different categories. Needs a mapping table |
| `land_owned` | `households.land_owned_ha` | 13,677 | 59 | tricot values are not all in hectares (values such as 5000 and 10000 appear). Convert first |
| `crop_share_sold` | `crops.sold_share` | 18,819 | 119 | tricot records 0 to 100, RHoMIS 0 to 1 |
| `income_share_crop` | `households.crop_income_share` | 18,429 | 115 | tricot records 0 to 100 for the trial crop, RHoMIS 0 to 1 for all crops |
| `control_sales` | `crops.revenue_control` | 16,838 | 106 | Man, Woman and Both match. RHoMIS adds Head and a few mixed answers |
| `irrigated` | `households.irrigates, crops.irrigated` | 27,329 | 194 | Trial plot in tricot, household or crop in RHoMIS |
| `fertilizer_used` | `crops.fertiliser` | 21,761 | 195 | Trial plot in tricot, crop in RHoMIS |
| `pesticide_used` | `crops.pesticides` | 15,234 | 116 | Trial plot in tricot, crop in RHoMIS |
| `intercropped` | `crops.intercropped` | 4,326 | 21 | Trial plot in tricot, crop in RHoMIS |
| `market_travel_time` | none | 18,429 | 115 | No RHoMIS column in these tables |
| `age` | none | 75,430 | 548 | No RHoMIS column in these tables |

## What would make the link stronger

1. Apply the renames of `script/tricot-crops.csv` in `script/build-rhomis.py`, so `rhomis_crops.crop` uses the tricot name wherever the crop is the same.
2. Keep `wheat`, `millet`, `eggplant`, `pepper` and `fodder` as they are and document them as broader names, since the survey does not separate the species.
3. Check the Nicaragua crop rows with the RHoMIS team. 165 of 220 households there report `field_pea` and none reports common bean, the main crop of the tricot trials in the same area.
4. Build crop, livestock and income tables for the surveys of trial participants, and confirm whether the Guatemala project `s4n` of the RHoMIS table holds households of the Trifinio baseline.
5. Add a mapping table for household type and education labels, in both directions.
6. Add a use case to [tricot-analysis-workflows](https://github.com/AgrDataSci/tricot-analysis-workflows) that compares trial participants with the population around them, starting with the trials whose participants were surveyed.

## How this was computed

Each tricot site with coordinates is matched to the RHoMIS cells whose centre lies within 25 km and within 50 km, on the great circle. A site is covered when 30 or more households fall inside the radius. It has the crop nearby when 10 or more of them report the trial crop, by the names above. tricot coordinates are shifted or rounded to protect participants and RHoMIS cells are about 11 km wide, so distances are approximate. Run `uv run script/check-tricot-overlap.py` to rebuild this page.
