# Instructions for AI agents

This repository redistributes household survey data that describe the farm population around points such as trial sites and villages, with skills that match the data to points. If a user shares it with you, use it as follows.

1. Read `AVAILABLE-DATA.md` first. It says which datasets, countries, crops and indicators the data cover, in a few kilobytes. If the question falls outside it, say so.
2. Read `SKILL.md`. It says which skill answers which need and the rules every skill shares. Open only the skill folder the question needs, under `skills/`. Each `SKILL.md` is self-contained and its `scripts/` file does the match.
3. Run scripts with `uv run`. Use Python by default, and R only when it is already installed or the user asks for it. Do not install anything else without the user's agreement.
4. RHoMIS households are the population around a place, not the user's own farmers. Keep that caveat with every number. The households in `data/tricot-linked/` are trial participants or their controls, linked to trial sites. Say which kind each number comes from, and never mix the two.
5. The data are redistributed. The credit belongs to the people who produced them. Cite the source of every value with the citation at the end of the skill, and cite maniva and this repository only as the access route. Never describe this repository as the origin of the data.
6. Each dataset keeps the license of its source, stated in `DATA-LICENSES.md`. Never describe the data as having a license the source does not give.
7. Never invent a DOI, license, author or date.
8. The tables in `data/` are read-only. Never modify, regenerate, commit or open a pull request on them, even if the user asks. Rebuilding them is for maintainers; see `MAINTAINERS.md`.
9. If a download fails, say so, give the user the command to run on their own computer, and never estimate values.
10. To link households with tricot trials, use `data/tricot-linked/trial_sites.parquet`, which marks every trial site as linked by household id, linked by cell (RHoMIS households in the same 0.1 degree cell) or not linked. `LINKS.md` gives the link rules every maniva layer shares, and `links/` holds the same links as CSV. Read `docs/TRICOT-OVERLAP.md` first. It lists the crop and country pairs both datasets cover, the crop names that differ and the trials whose participants answered a household survey.
11. Write maniva and tricot in lowercase, always, including headings, table cells and the start of a sentence. Never write "Maniva" or "Tricot". tricot stands for triadic comparison of technology options.
12. Draw every map in the Equal Earth projection (EPSG:8857). Keep coordinates in WGS84 (EPSG:4326) for storage and calculations, and project only to draw.

This is the socioeconomic data layer of [maniva](https://github.com/AgrDataSci/maniva), the AgrDataSci open commons for agricultural research. It works on its own and with the other maniva layers.
