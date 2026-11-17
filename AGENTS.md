# Instructions for AI agents

This repository holds skills that describe the farm population around points such as trial sites and villages, from household surveys. If a user shares it with you, use it as follows.

1. Read `SKILL.md` first. It says which skill answers which need and the rules every skill shares.
2. Open only the skill folder the question needs, under `skills/`. Each `SKILL.md` is self-contained and its `scripts/` file does the match.
3. Run scripts with `uv run`. Do not install anything else without the user's agreement.
4. Households are the population around a place, never the user's own farmers. Keep that caveat with every number.
5. Never invent a DOI, licence or date. Each skill ends with what to cite.
6. Write maniva and tricot in lowercase, always, including headings, table cells and the start of a sentence. Never write "Maniva" or "Tricot". tricot stands for triadic comparison of technology options.
7. Draw every map in the Equal Earth projection (EPSG:8857). Keep coordinates in WGS84 (EPSG:4326) for storage and calculations, and project only to draw.

The tables in `data/` are built by `script/` and are read-only. Rebuilding them is for maintainers; see `MAINTAINERS.md`.

This is the socioeconomic layer of [maniva](https://github.com/AgrDataSci/maniva), the AgrDataSci open commons of evidence, protocols, data and analysis for agricultural research. It works on its own and with the tricot and environment layers of maniva.
