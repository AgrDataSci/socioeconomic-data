<!-- badges: start -->
[![ProjStatus](https://www.repostatus.org/badges/latest/wip.svg)](https://www.repostatus.org/#wip)
[![Lifecycle](https://img.shields.io/badge/lifecycle-experimental-orange.svg)](https://lifecycle.r-lib.org/articles/stages.html#experimental)
[![Code license](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Data license](https://img.shields.io/badge/data-CC0%201.0-blue.svg)](DATA-LICENSES.md)
<!-- badges: end -->

<a href="https://github.com/AgrDataSci/maniva"><img src="docs/maniva-logo.svg" alt="Part of maniva" height="64" align="right"></a>

# Socioeconomic data for research. AI-ready access to household survey data

> Brayden Youngberg, Kauê de Sousa

Who farms around a place. Household size, land, livestock, the crops people grow and sell, who controls the income, food security and poverty, for the area around trial sites, villages or any other points. Built for breeders and product teams deciding who a variety is for and how large that group is, and for anyone who needs to know the farm population of a place.

We did not collect these data. This repository redistributes published household surveys in small tables that people and AI assistants can read fast. The credit belongs to the people who produced the data, named under [Credits](#credits), and each dataset keeps the license its authors gave it.

The first source is the [Rural Household Multiple Indicator Survey (RHoMIS)](https://doi.org/10.7910/DVN/WS38SA), with 53,144 farm households in 33 countries, surveyed from 2015 to 2023. It describes the population around a place.

A second set holds the households of tricot trial participants in Guatemala, Honduras, El Salvador, Rwanda and Nigeria, each linked to its trial site in [tricot-data](https://github.com/AgrDataSci/tricot-data).

This is the socioeconomic data layer of [maniva](https://github.com/AgrDataSci/maniva), the AgrDataSci open commons for agricultural research. It works on its own and with the other layers.

**AI assistants.** Read [`AGENTS.md`](AGENTS.md), then [`AVAILABLE-DATA.md`](AVAILABLE-DATA.md) and [`SKILL.md`](SKILL.md).

## Use it

You ask your AI assistant in your own words. It finds the households around your places, describes them and tells you which survey projects and years they come from and how to cite them. You do not need to write or read any code. The [glossary](https://github.com/AgrDataSci/maniva/blob/main/GLOSSARY.md) explains words such as skill and layer.

1. Copy this link.
   ```text
   https://github.com/AgrDataSci/maniva
   ```
2. Paste it into Claude or ChatGPT, on the website or the phone app. maniva is tested with these two. Gemini and Copilot give weaker answers for now, and others such as DeepSeek are untested.
3. Ask your question, for example "Who farms around my bean trial sites in northern Tanzania, and how much of their harvest do they sell?"

The maniva link reaches every layer, including this one. To use the household data alone, paste `https://github.com/AgrDataSci/socioeconomic-data` instead. Tell us how it went in the [feedback form](https://forms.gle/iJqjqCWhWVify6mH6).

Before you ask, look at [what is available](AVAILABLE-DATA.md). The surveys cover some countries and districts well and others not at all, and not every project asked every question.

One caution holds for the RHoMIS survey. Its households are the farm population around a place. They are not the farmers who took part in your trial. The surveys of trial participants are the exception, and they say so.

| If you use | What happens |
|---|---|
| Claude or ChatGPT, on the website or the phone app | Paste the link. The assistant reads the instructions and loads the tables it needs |
| An assistant installed on your computer for programming, such as Claude Code or Codex | The same, and it can run the helper script directly ([Install](#install)) |
| No AI assistant | Run the helper script, or read the Parquet files in Python or R ([Install](#install)) |

---

*The rest of this page is for people who work with the files and code directly.*

## Sources

| Source | What it holds | License | Status |
|---|---|---|---|
| [RHoMIS v2.0](https://doi.org/10.7910/DVN/WS38SA) | 53,144 farm households, 33 countries, 2015 to 2023. Who they are, land, livestock, crops, income, food security and poverty, at cells of 0.1 degree | CC0 1.0 | ready |
| Trifinio baseline 2015 and endline 2018 | 2,331 households in Guatemala, Honduras and El Salvador, surveyed before and after common bean trials. tricot participants, group variety selection and controls. 512 link to a trial site | CC0 1.0 | ready |
| Rwanda cassava and potato trial surveys, 2020 to 2021 | 445 households of three tricot trials, RHoMIS minimal form. 441 link to a trial site | CC0 1.0 | ready |
| Nigeria cassava trial households, 2020 | 268 households of the RHoMIS table linked to the NextGen cassava trials | CC0 1.0 | ready |
| Further household surveys and indicators | To be added as sources with an open license are prepared | each keeps its own | under development |

[`AVAILABLE-DATA.md`](AVAILABLE-DATA.md) lists the datasets and what they cover, by country, crop and indicator. It is written from the tables, so it always matches the data. Every decision that changes a value is in [`docs/SOURCES.md`](docs/SOURCES.md).

## Files

In [`data/`](data), read with DuckDB or `arrow` straight from the raw GitHub URL. No account or key.

| File | What it holds |
|---|---|
| [`AVAILABLE-DATA.md`](AVAILABLE-DATA.md) | The datasets and what they cover, for people and agents |
| [`DATA-LICENSES.md`](DATA-LICENSES.md) | The license of each dataset, who produced it and what was changed |
| `data/rhomis_households.parquet` | One row per household, key `id_unique`, 1.4 MB |
| `data/rhomis_crops.parquet` | One row per household and crop, keys `id_unique` and `crop`, 1.2 MB |
| `data/tricot-linked/households.parquet` | One row per household and survey round for trial participants, key `id_unique` |
| `data/tricot-linked/links.parquet` | Household to tricot-data `trial_id` and `site_id` |
| [`docs/SOURCES.md`](docs/SOURCES.md) | Where each source comes from and every decision that changes a value |
| [`docs/TRICOT-OVERLAP.md`](docs/TRICOT-OVERLAP.md) | The crops and places the households share with the tricot trials |

The Dataverse download is 1 GB of CSV with a thousand columns. The tables keep the columns a description of farmers needs, with the GPS fixes and the not-asked rule applied, sorted so a bounding-box read fetches only what it touches. [`script/build-rhomis.py`](script/build-rhomis.py) rebuilds them from the source.

## Skills

One folder per skill under `skills/`. Each has a `SKILL.md` an agent reads and a `scripts/match.py` it runs. Every script takes points as a CSV with `id`, `lat`, `lon` and writes Parquet.

| Skill | What it does | Status |
|---|---|---|
| [`rhomis-households`](skills/rhomis-households/SKILL.md) | Households within 25 km of points, which indicators describe the place and which the population | ready |
| [`tricot-linked-households`](skills/tricot-linked-households/SKILL.md) | Households of trial participants, joined to their trial sites in tricot-data | ready |

## Works with the other layers

The household tables connect to the rest of maniva through the same keys, where and what.

- **[tricot-data](https://github.com/AgrDataSci/tricot-data), by household.** For seven trials the participants answered a household survey. `links.parquet` joins 1,645 households to 1,378 trial sites, so rankings can be read with the household behind them.
- **[tricot-data](https://github.com/AgrDataSci/tricot-data), by place.** Trial sites are points, so the skill describes the population around any trial. A third of the public tricot sites have 30 or more surveyed households within 25 km. [`docs/TRICOT-OVERLAP.md`](docs/TRICOT-OVERLAP.md) lists the crop and country pairs where the link is strongest, the crop names that still differ and the variables both datasets record.
- **[environment-data](https://github.com/AgrDataSci/environment-data).** Its skills take the same `id`, `lat`, `lon` table, so weather, soil and households for the same points sit side by side.
- **[tricot-analysis-workflows](https://github.com/AgrDataSci/tricot-analysis-workflows).** Holds the methods for analysing trial data. Household data add who a result applies to.

## Install

Scripts need only [`uv`](https://docs.astral.sh/uv/getting-started/installation/), which fetches Python and the packages on first run.

```sh
uv run skills/rhomis-households/scripts/match.py points.csv households.parquet
```

**Claude Code.** Symlink or copy the skill folders into `~/.claude/skills/` for every project, or into a project's `.claude/skills/` for that project alone.

```sh
git clone https://github.com/AgrDataSci/socioeconomic-data.git
mkdir -p ~/.claude/skills
ln -s "$PWD"/socioeconomic-data/skills/* ~/.claude/skills/
```

**Codex and Gemini CLI.** Same, into `~/.agents/skills/` or `~/.gemini/skills/`.

**R users.** Read the tables or the script output with `nanoparquet::read_parquet()` or `arrow::read_parquet()`.

## Credits

The data belong to the people who produced them. For RHoMIS these are the farm households who answered the survey, the projects and enumerators who ran it in 33 countries, and the RHoMIS team who harmonised and published it.

> Gorman, L. et al. The Rural Household Multiple Indicator Survey (RHoMIS) data of 53,144 farm households in 33 countries, version 2.0 (2026). Harvard Dataverse. https://doi.org/10.7910/DVN/WS38SA. CC0 1.0.

The surveys of trial participants belong to the teams who ran them and to the households who answered.

> van Etten, J., de Sousa, K., Hammond, J., Suchini, J. G., Mercado, L., van Wijk, M. Characterisation of rural households: a baseline survey for crowdsourcing crop improvement and climate adaptation in Central America. Harvard Dataverse. https://doi.org/10.7910/DVN/PA2BCY. CC0 1.0. The endline survey of 2018 has the same authors and is first released here.

> Manners, R., Mendes, T., Rukundo, P., Nyirahabimana, H. RHoMIS household surveys of the cassava and potato tricot trials in Rwanda, seasons 2021A and 2021B. First released in socioeconomic-data. CC0 1.0.

Cite the source for every value you use. Each skill ends with the citation of its source.

## Licenses

The license of the data is the license of each source. RHoMIS is published under CC0 1.0, and the tables built from it in `data/` stay CC0 1.0 ([`data/LICENSE`](data/LICENSE)). The surveys of trial participants in `data/tricot-linked/` are released under CC0 1.0 by their producers. Sources added later keep their own license, which [`DATA-LICENSES.md`](DATA-LICENSES.md) and [`AVAILABLE-DATA.md`](AVAILABLE-DATA.md) will state per dataset. Read [`DATA-LICENSES.md`](DATA-LICENSES.md) before you reuse or redistribute anything.

The code is under the [MIT license](LICENSE), with rights held by the International Plant Genetic Resources Institute (Bioversity International). The documentation is CC BY 4.0.

## Cite

Cite the data source first, as under [Credits](#credits). socioeconomic-data is the access route and does not replace that citation. To cite this repository, use [`CITATION.cff`](CITATION.cff).

When you use socioeconomic-data through maniva, cite maniva too.

> de Sousa K, Laporte MA, Youngberg B, Cremaschi A, Chase R, Rouard M, Guignon V, van Etten J (2026). maniva. An open commons for agricultural research. https://doi.org/10.5281/zenodo.24011051
