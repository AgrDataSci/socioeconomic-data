---
name: tricot-linked-households
description: Household surveys answered by the participants of tricot trials, with the table that links each household to its trial site in tricot-data. Use when a user wants the socioeconomic profile of the farmers who ran a trial (common bean in Trifinio, Central America; cassava and potato in Rwanda; cassava in Nigeria), a baseline against endline comparison of trial participants and controls, or trial results split by household characteristics. No key needed.
---

# Households of tricot trial participants

Most household data in this repository describe the population around a place. These tables are different. The households here took part in a tricot trial, or were the comparison group of one, and a link table says which trial site belongs to which household.

| Survey | Households | Trials in tricot-data | Crop |
|---|---|---|---|
| `trifinio_baseline_2015` | 2,331 in Guatemala, Honduras and El Salvador | `550bd98960dv`, `fe9069b4f5dv` | commonbean |
| `trifinio_endline_2018` | 1,880 of the same households | same | commonbean |
| `rwanda_cassava_2021a` | 150 | `1e28635f063v` | cassava |
| `rwanda_potato_2021a` | 147 | `18b89d9040cd` | potato |
| `rwanda_potato_2021b` | 148 | `c73ea0d9286f` | potato |
| `rhomis_v2_ng_iit_2020` | 268, held in `rhomis_households` | `3b1a821a175v`, `c45b42e6842v` | cassava |

## Read

```python
import duckdb

con = duckdb.connect()
con.execute("install httpfs; load httpfs")
base = "https://raw.githubusercontent.com/AgrDataSci/socioeconomic-data/main/data"
hh = con.sql(f"select * from '{base}/tricot-linked/households.parquet'").df()
links = con.sql(f"select * from '{base}/tricot-linked/links.parquet'").df()
```

From R, `arrow::read_parquet` on the same URLs.

## Join to the trials

`links` has one row per household and trial site, with `id_unique`, `trial_id` and `site_id`. Join `site_id` to the sites and plots tables of tricot-data, as its `SKILL.md` shows.

```python
sites = con.sql("select * from 'https://github.com/AgrDataSci/tricot-data/releases/latest/download/sites.parquet'").df()
farmers = links.merge(hh, on="id_unique").merge(sites, on=["trial_id", "site_id"])
```

For Nigeria the `table` column says `rhomis_households`, so join `id_unique` to `rhomis_households.parquet` instead. A returning farmer links to both Nigerian trials.

## Columns of `households`

`survey`, `round` (baseline, endline or single), `id_unique`, `household_id` (the same in both Trifinio rounds), `iso`, `year`; `cell_lat`, `cell_lon` (0.1 degree, about 11 km), `gps_source`; `study_arm` (tricot, group or control); `respondent_sex`, `respondent_is_head`, `household_type`, `head_education`, `hh_size`; `land_cultivated_ha`, `land_owned_ha`; `food_shortage_months`, `hfias_score` (0 to 27), `hhs_score` (household hunger scale, 0 to 9 as coded by the source), `ppi_score` (0 to 100).

## Rules

1. These households are trial participants or their controls. Say which, from `study_arm`. They do not represent the population of a country or district.
2. Not every household links to a site. In Trifinio only households that returned trial results have a site. Report how many linked.
3. An empty value means the survey did not ask or the source did not compute the indicator. Never read it as zero, and never estimate it.
4. `hfias_score` and `ppi_score` are scores, not classes or likelihoods. Do not compare them with `food_insecurity` or `poverty_likelihood` of `rhomis_households` without the official conversion tables.
5. Compare baseline and endline only on columns both rounds hold: household size, land owned, months of food shortage and the hunger scale.
6. For group differences in trial rankings, follow the use case `do-user-groups-prefer-different-varieties` of tricot-analysis-workflows.
7. The data are read-only.

## Caveats

- The Trifinio study assigned communities to tricot, group variety selection or control. The design is in Occelli et al., "Group-based and citizen science on-farm variety selection approaches for bean growers in Central America", Agricultural Economics.
- Trifinio coordinates are community points rounded to 0.1 degree. Rwanda coordinates are household points rounded to 0.1 degree.
- The Rwanda surveys are the minimal RHoMIS form. Income, poverty and food security indicators were not computed, and land area is left empty because the recorded units give implausible values.
- In the endline, 36 household sizes are empty because the recorded members add to zero or to more than 30.

## Cite

Trifinio baseline. van Etten, J., de Sousa, K., Hammond, J., Suchini, J. G., Mercado, L., van Wijk, M. Characterisation of rural households: a baseline survey for crowdsourcing crop improvement and climate adaptation in Central America. Harvard Dataverse. https://doi.org/10.7910/DVN/PA2BCY. CC0 1.0.

Trifinio endline. van Etten, J., de Sousa, K., Hammond, J., Suchini, J. G., Mercado, L., van Wijk, M. Endline household survey (RHoMIS) of the project "Crowdsourcing crop improvement: evidence base and outscaling model", Trifinio, 2018. First released in socioeconomic-data. CC0 1.0.

Rwanda. Manners, R., Mendes, T., Rukundo, P., Nyirahabimana, H. RHoMIS household surveys of the cassava and potato tricot trials in Rwanda, seasons 2021A and 2021B. First released in socioeconomic-data. CC0 1.0.

Nigeria. Cite RHoMIS as in the `rhomis-households` skill, and the cassava trials through tricot-data (https://doi.org/10.5281/zenodo.17112491).

The credit for these data belongs to their producers and to the households who answered. When you reach the data through maniva, cite maniva (https://doi.org/10.5281/zenodo.24011051) as the access route, after the source.
