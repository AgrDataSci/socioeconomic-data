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

<!-- summary:start -->
## At a glance

![Map of the tropics in the Equal Earth projection. Blue circles show where the 53,144 RHoMIS households were surveyed, in 33 countries of Africa, Asia and Latin America, with larger circles for more households. Open vermillion diamonds mark on-farm trials whose participants answered a household survey, in Central America, Nigeria and Rwanda. Small yellow squares mark on-farm trial sites with surveyed households within 50 km.](docs/coverage-map.png)

**Where.** 53,144 households in 33 countries, surveyed from 2015 to 2023 by 80 projects. The blue circles are the RHoMIS survey.

**Linked to on-farm trials.** Every trial site of [tricot-data](https://github.com/AgrDataSci/tricot-data) is matched to the households, in two groups.

| group | how | trials | trial sites | crops | countries | sites with 30 or more households nearby |
|---|---|---:|---:|---:|---:|---:|
| Linked by household | The participant's own household answered a survey | 7 | 1,378 | 3 | 5 | 1,192 |
| Linked by place | RHoMIS households surveyed within 50 km of the trial site | 422 | 60,992 | 49 | 20 | 52,173 |

The open diamonds are the first group and the small yellow squares the second. 58,215 trial sites have no surveyed household within 50 km, or no coordinates. [`docs/TRICOT-OVERLAP.md`](docs/TRICOT-OVERLAP.md) lists the links by crop and country.

**What they grow.** The 12 crops most households report, of 191 crop names. A household lists up to eight crops.

| crop | households growing it | countries | their main crop | sell some of it | use improved seed |
|---|---:|---:|---:|---:|---:|
| maize | 22,740 | 31 | 13,696 | 39% | 23% |
| millet | 11,568 | 16 | 7,499 | 16% | 2% |
| commonbean | 9,513 | 23 | 2,901 | 32% | 7% |
| rice | 7,226 | 21 | 3,843 | 48% | 13% |
| cassava | 6,451 | 22 | 3,257 | 48% | 2% |
| sorghum | 6,377 | 19 | 1,692 | 28% | 5% |
| groundnut | 6,284 | 21 | 1,478 | 68% | 2% |
| wheat | 5,012 | 8 | 2,715 | 46% | 49% |
| cowpea | 3,114 | 15 | 698 | 49% | 8% |
| barley | 2,842 | 5 | 1,564 | 21% | 16% |
| banana | 2,037 | 16 | 936 | 69% | 2% |
| sweet potato | 1,884 | 12 | 235 | 31% | 0% |

**How they live.** The typical household of each region, as the median across its surveyed households. Food insecure is the share of households in moderate or severe food insecurity (HFIAS), and poverty likelihood is the chance of living below the poverty line (PPI). Both come only from the projects that asked.

| region | countries | households | household size | land cultivated (ha) | livestock (TLU) | harvest sold | value controlled by women | food insecure | poverty likelihood |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| West Africa | 9 | 19,786 | 9 | 3.0 | 0.8 | 5% | 15% | 77% | 30% |
| East Africa | 7 | 20,295 | 5 | 1.2 | 1.5 | 11% | 50% | 51% | 24% |
| Central and Southern Africa | 4 | 3,329 | 6 | 1.0 | 0.3 | 10% | 50% | 77% | 83% |
| South Asia | 2 | 2,782 | 6 | 0.8 | 1.4 | 11% | 36% | 26% | 21% |
| Southeast Asia | 3 | 5,341 | 4 | 1.3 | 0.1 | 100% | 50% | 37% | 11% |
| Latin America | 6 | 1,262 | 4 | 2.0 | 0.6 | 32% | 50% | 23% | 2% |
| North Africa and Middle East | 2 | 349 | 6 | 1.0 | 0.0 | 90% | 0% | n.a. | 0% |
| All | 33 | 53,144 | 6 | 2.0 | 0.9 | 12% | 50% | 59% | 25% |

Read these as a description of the households surveyed, not of the countries. Projects chose their own areas and did not sample to represent a country. "n.a." means fewer than 100 households were asked. Household sizes of zero, which the source records for 2,926 households, are left out of the median. [`AVAILABLE-DATA.md`](AVAILABLE-DATA.md) has the numbers by country.

**Households of trial participants.** In the Trifinio region of Guatemala, Honduras and El Salvador, 2,331 households were surveyed in 2015 and 1,880 of them again in 2018, around common bean trials. In Rwanda, 445 households of cassava and potato trials were surveyed in 2020 and 2021. Each links to its trial site in tricot-data.
<!-- summary:end -->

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
| `data/tricot-linked/trial_sites.parquet` | Every trial site of tricot-data, linked by household id, linked by place or not linked, with the households around it |
| `data/tricot-linked/trial_site_cells.parquet` | Trial site to the RHoMIS cells within its radius |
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
- **[tricot-data](https://github.com/AgrDataSci/tricot-data), by place.** Every trial site is already matched to the RHoMIS households within 50 km, in `trial_sites.parquet`. 60,992 sites of 422 trials are linked this way, and 52,173 of them have 30 or more households nearby. [`docs/TRICOT-OVERLAP.md`](docs/TRICOT-OVERLAP.md) lists the crop and country pairs where the link is strongest, the crop names that still differ and the variables both datasets record.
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
