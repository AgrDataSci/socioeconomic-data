# Guide for maintainers

Users and their AI assistants should follow `SKILL.md` and `AGENTS.md`, which treat `data/` as read-only. This guide is for rebuilding and releasing the tables.

## Rebuild

Run from the repo root. Needs only `uv`.

```sh
uv run script/build-rhomis.py   # downloads 1 GB once (MD5-checked), writes data/*.parquet
uv run script/check-rhomis.py   # GPS outliers (should be none) and the Moran's I behind the 25 km rule
```

The surveys of trial participants are built from two private repositories of the team, so only the team can run this step. The sources hold names and exact GPS points. Never copy them here.

```sh
uv run script/build-tricot-linked.py --socioeco-tricot ../socioeco-tricot --tricot-data-raw ../tricot-data-raw
```

Then match the trial sites of tricot-data to the households. Run it again after every tricot-data release.

```sh
uv run script/build-geo-links.py --sites ../tricot-data-raw/docs/trial-xy.csv --datasets ../tricot-data-raw/datasets.csv
                                        # writes data/tricot-linked/trial_sites.parquet and links/*.csv
```

Then rewrite the pages that are generated from the tables.

```sh
uv run script/available-data.py         # writes AVAILABLE-DATA.md
uv run script/readme-summary.py         # draws docs/coverage-map.png and rewrites "At a glance" in README.md
uv run script/check-tricot-overlap.py   # writes docs/TRICOT-OVERLAP.md and docs/tricot-overlap.csv from the latest tricot-data release
uv run script/write-csv.py              # a CSV beside every Parquet table in data/
uv run script/links-md.py               # writes LINKS.md from links/, the same script in every maniva layer
```

The first build keeps a parquet copy of the source in `raw/` (ignored by git), so later builds take seconds. Never edit `data/` by hand. Record any change that alters a value in `docs/SOURCES.md`.

`data/` is CC0 1.0 (`data/LICENSE`). Only build it from CC0 or public-domain sources: a table derived from a CC BY source cannot be released as CC0.

## Adding a source

This repository redistributes data. Before a source enters, check that its license allows redistribution (CC0 or CC BY), and record who produced it.

1. Add a section to `docs/SOURCES.md` with the title, authors, DOI, version, license and the date fetched.
2. Add a row to `DATA-LICENSES.md` and to the Sources table of `README.md`, with the citation of the producers.
3. Keep the license of the source. A CC BY source gets its own folder and license file, outside `data/`.
4. Add its skill under `skills/`, ending with what to cite, and a row in `SKILL.md` and `llms.txt`.
5. Run `script/available-data.py`, after adding the source to it.

`script/tricot-crops.csv` pairs RHoMIS crop names with tricot crop names. It is a proposal used by `check-tricot-overlap.py` only. To apply a rename to the tables, move it to `script/rhomis-crops.csv` and rebuild.

## Release

1. Update `version` and `date-released` in `CITATION.cff`.
2. Commit, tag the same version, and make a GitHub release. Zenodo archives it, tables included.
3. Never invent a DOI, ORCID, licence or date.
