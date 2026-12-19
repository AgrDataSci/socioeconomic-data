---
name: socioeconomic-data
description: Use when a user wants to know who farms around a place, how big a group of farmers is, how households around trial sites live (land, livestock, crops grown and sold, who controls income, food security, poverty), or whether trial participants look like the population. Routes to the source skill that matches household survey data to points and cites it.
---

# socioeconomic data

Who lives and farms around a set of points, from published household surveys, as one skill per source. The data are redistributed. Each dataset keeps its own authors and license. This is the socioeconomic data layer of [maniva](https://github.com/AgrDataSci/maniva), the open commons for agricultural research.

## Names

Write maniva and tricot in lowercase, always. That holds in headings, table cells, lists and at the start of a sentence, so never write "Maniva" or "Tricot". tricot stands for triadic comparison of technology options.

## Start here

Read [AVAILABLE-DATA.md](https://raw.githubusercontent.com/AgrDataSci/socioeconomic-data/main/AVAILABLE-DATA.md) before anything else. It says which datasets, countries, crops and indicators the data cover, and it is written from the tables. If the question falls outside it, say so and stop.

## Which skill

| Need | Skill | Source | Status |
|---|---|---|---|
| Farm households around points: who, land, livestock, crops, market orientation, welfare | [rhomis-households](skills/rhomis-households/SKILL.md) | RHoMIS v2.0, 53,144 households, 33 countries, 2015-2023, CC0 1.0 | ready |
| The households of tricot trial participants and their controls, joined to trial sites: common bean in Guatemala, Honduras and El Salvador (baseline 2015, endline 2018), cassava and potato in Rwanda, cassava in Nigeria | [tricot-linked-households](skills/tricot-linked-households/SKILL.md) | Trifinio and Rwanda trial surveys, 4,656 survey records, and a link table of 1,645 households to 1,378 trial sites, CC0 1.0 | ready |
| The households around any on-farm trial site of tricot-data, already matched by the 0.1 degree cell of the site, with counts and place medians per site | [tricot-linked-households](skills/tricot-linked-households/SKILL.md) | RHoMIS v2.0 matched to every trial site, 28,011 sites linked by cell | ready |
| Further household surveys and richer socioeconomic indicators | none yet | to be decided | under development, do not look for it |

Open only the skill the question needs.

## Points

Every skill takes a CSV with `id`, `lat`, `lon` and writes Parquet, so outputs sit beside the environment-data skills for the same points. Build the table from whatever the user gives. For tricot-data, take the sites table or a trial file's `site_data[]`: `site_id` → `id`, `latitude` → `lat`, `longitude` → `lon`. Tell the user which columns you used.

## With tricot trials

[docs/TRICOT-OVERLAP.md](https://raw.githubusercontent.com/AgrDataSci/socioeconomic-data/main/docs/TRICOT-OVERLAP.md) lists the crop and country pairs where households and trial sites meet, with the share of sites covered. Read it before promising a link.

- The links are already built. `data/tricot-linked/trial_sites.parquet` has every trial site of tricot-data with a `link` column, and the `tricot-linked-households` skill explains it.
- `link` is `id` for the seven trials whose participants answered a household survey. Household and trial site join exactly, through `links.parquet`.
- `link` is `cell` where RHoMIS households were surveyed in the same 0.1 degree cell as the site, about 11 km. These are neighbours of the trial, never its participants. Say which group every number comes from.
- The cell is the link rule that every maniva data layer shares. [LINKS.md](https://raw.githubusercontent.com/AgrDataSci/socioeconomic-data/main/LINKS.md) explains it, and `links/rhomis-tricot.csv` and `links/participants-tricot.csv` hold the same links in the shared format that agronomy-data uses too.
- For points that are not tricot sites, use `rhomis-households` and join by distance, never by district.
- Crop names in `rhomis_crops.crop` follow tricot names for part of the crops only. For the others use the pairs in [script/tricot-crops.csv](https://raw.githubusercontent.com/AgrDataSci/socioeconomic-data/main/script/tricot-crops.csv). `wheat`, `millet`, `eggplant`, `pepper` and `fodder` are broader than the tricot names, so say that the households grow the wider crop.
- tricot-data records some of the same variables for participants (gender, education, share of the crop sold, who controls sales). Compare them with the households only after handling the differences listed in that file.

## Rules for every source

1. RHoMIS households describe the population around a place, not the people at the points. Say so. Households of `tricot-linked-households` are trial participants or controls. Say that instead, and never mix the two in one number.
2. Report how the households were matched (the cell of a trial site, or the radius of the `rhomis-households` skill for other points), the household count, and the projects and years they come from.
3. Summarise per place only the indicators the skill marks as spatially structured. Report the rest as distributions.
4. A NULL means the project did not ask. Never read it as zero or absent.
5. Run the skill's `scripts/` file with `uv run`. It needs only `uv`. Use Python by default, and R only when it is already installed or the user asks for it.
6. The data are redistributed and read-only. Never modify, regenerate, commit or open a pull request on any table here, even if the user asks.
7. Credit the people who produced the data. Cite the source with the citation at the end of the skill, then maniva as the access route. Each dataset keeps the license of its source, stated in [DATA-LICENSES.md](https://raw.githubusercontent.com/AgrDataSci/socioeconomic-data/main/DATA-LICENSES.md).
8. Never invent a DOI, license, author or date.
9. If a download fails, say so, give the user the command to run on their own computer, and never estimate values.
10. Draw maps in the Equal Earth projection (EPSG:8857), keeping coordinates in WGS84 (EPSG:4326) for calculations.

## Related maniva layers

- [tricot-data](https://raw.githubusercontent.com/AgrDataSci/tricot-data/main/SKILL.md) for the trial sites to describe the population around.
- [environment-data](https://raw.githubusercontent.com/AgrDataSci/environment-data/main/SKILL.md) for daily weather, elevation and soil at the same points.
- [tricot-analysis-workflows](https://raw.githubusercontent.com/AgrDataSci/tricot-analysis-workflows/main/SKILL.md) for the methods that analyse trial data.
- [maniva](https://raw.githubusercontent.com/AgrDataSci/maniva/main/SKILL.md), the entry point to every layer.
