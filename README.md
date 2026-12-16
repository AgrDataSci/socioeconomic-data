<!-- badges: start -->
[![ProjStatus](https://www.repostatus.org/badges/latest/wip.svg)](https://www.repostatus.org/#wip)
[![Lifecycle](https://img.shields.io/badge/lifecycle-experimental-orange.svg)](https://lifecycle.r-lib.org/articles/stages.html#experimental)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
<!-- badges: end -->

<a href="https://github.com/AgrDataSci/maniva"><img src="docs/maniva-logo.svg" alt="Part of maniva" height="64" align="right"></a>

# Socioeconomic data for on-farm trials and breeding

> Brayden Youngberg, Kauê de Sousa

Who farms around a place: household size, land, livestock, what they grow and sell, who controls it, food security and poverty, for points such as trial sites and villages. Household surveys cleaned into small tables, and agent skills that match them to points. Built for breeders deciding who a variety is for and how big that group is, and for the Climate Action team, with tricot trials or on their own.

This is the socioeconomic layer of [maniva](https://github.com/AgrDataSci/maniva), the AgrDataSci open commons of evidence, protocols, data and analysis for agricultural research. It works on its own and beside [environment-data](https://github.com/AgrDataSci/environment-data) for the same points.

---

## Sources

| Source | What | Resolution | Access |
|---|---|---|---|
| RHoMIS v2.0 | 53,144 farm households, 33 countries, 2015-2023: who, land, livestock, crops, income, food security, poverty | 0.1° cells | CC0, Harvard Dataverse |

Each source keeps its own licence and terms of use. Every decision that changes a value is in [docs/SOURCES.md](docs/SOURCES.md).

---

## Tables

In [`data/`](data), read with DuckDB or `arrow` straight from the raw GitHub URL. No account or key.

| Table | One row per | Key | Size |
|---|---|---|---|
| `rhomis_households.parquet` | household | `id_unique` | 1.4 MB |
| `rhomis_crops.parquet` | household and crop | `id_unique`, `crop` | 1.2 MB |

The Dataverse download is 1 GB of CSV with a thousand columns. These are the columns a segmentation needs, with the GPS fixes and the not-asked rule applied, sorted so a bounding-box read fetches only what it touches. [`script/build-rhomis.py`](script/build-rhomis.py) rebuilds them from the source.

---

## Skills

One folder per skill under `skills/`. Each has a `SKILL.md` an agent reads and a `scripts/match.py` it runs. Every script takes points as a CSV with `id`, `lat`, `lon` and writes parquet.

| Skill | What it does | Status |
|---|---|---|
| `rhomis-households` | Households within 25 km of points, which indicators describe the place and which the population | ready |

---

## Install

Scripts need only [`uv`](https://docs.astral.sh/uv/getting-started/installation/), which fetches Python and the packages on first run.

**Claude Code.** Symlink or copy the skill folders into `~/.claude/skills/` for every project, or into a project's `.claude/skills/` for that project alone.

```sh
git clone https://github.com/AgrDataSci/socioeconomic-data.git
mkdir -p ~/.claude/skills
ln -s "$PWD"/socioeconomic-data/skills/* ~/.claude/skills/
```

**Codex and Gemini CLI.** Same, into `~/.agents/skills/` or `~/.gemini/skills/`.

**Without an agent.** `uv run skills/rhomis-households/scripts/match.py points.csv households.parquet`.

**R users.** Read the tables or the script output with `nanoparquet::read_parquet()` or `arrow::read_parquet()`.

---

## Cite

Cite with [CITATION.cff](CITATION.cff), and the source named in each skill. For the tables this is a request, not a condition: CC0 asks nothing of users.

## License

Code is released under the [MIT License](LICENSE), with rights held by the International Plant Genetic Resources Institute (Bioversity International). Documentation is CC BY 4.0. The tables in `data/` derive from RHoMIS, CC0 1.0, and are CC0 1.0 ([data/LICENSE](data/LICENSE)).
