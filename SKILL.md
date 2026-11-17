---
name: socioeconomic-data
description: Index of the socioeconomic-data skills. Use when a user wants to know who farms around a place, how big a group of farmers is, or whether trial participants look like the population, to pick the right skill.
---

# Socioeconomic data for points

Who lives and farms around a set of points, from household surveys, as one skill per source. Every skill takes a CSV with `id`, `lat`, `lon` and writes parquet, so outputs sit beside the environment-data skills for the same points.

## Names

Write maniva and tricot in lowercase, always, including headings, table cells and the start of a sentence. tricot stands for triadic comparison of technology options.

## Which skill

| Need | Skill | Source | Status |
|---|---|---|---|
| Farm households around points: who, land, livestock, market orientation, welfare | [rhomis-households](skills/rhomis-households/SKILL.md) | RHoMIS v2.0, 53,144 households, 33 countries, 2015-2022 | ready |

## Points

Build the `id`, `lat`, `lon` table from whatever the user gives. For a tricot-data trial file, take `site_data[]`: `site_id` → `id`, `latitude` → `lat`, `longitude` → `lon`. Tell the user which columns you used.

## Rules

1. Households describe the population around a place, not the people at the points. Say so.
2. Report the radius used, the household count, and the projects and years they come from.
3. Summarise per place only the indicators the skill marks as spatially structured. Report the rest as distributions.
4. A NULL means the project did not ask. Never read it as zero or absent.
5. Run the skill's `scripts/` file with `uv run`. It needs only `uv`.
6. Never invent a DOI, licence or date. Each skill ends with what to cite.
