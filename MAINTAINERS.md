# Guide for maintainers

Users and their AI assistants should follow `SKILL.md` and `AGENTS.md`, which treat `data/` as read-only. This guide is for rebuilding and releasing the tables.

## Rebuild

Run from the repo root. Needs only `uv`.

```sh
uv run script/build-rhomis.py   # downloads 1 GB once (MD5-checked), writes data/*.parquet
uv run script/check-rhomis.py   # GPS outliers (should be none) and the Moran's I behind the 25 km rule
```

The first build keeps a parquet copy of the source in `raw/` (ignored by git), so later builds take seconds. Never edit `data/` by hand. Record any change that alters a value in `docs/SOURCES.md`.

`data/` is CC0 1.0 (`data/LICENSE`). Only build it from CC0 or public-domain sources: a table derived from a CC BY source cannot be released as CC0.

## Release

1. Update `version` and `date-released` in `CITATION.cff`.
2. Commit, tag the same version, and make a GitHub release. Zenodo archives it, tables included.
3. Never invent a DOI, ORCID, licence or date.
