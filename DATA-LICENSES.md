# Data licenses and credits

socioeconomic-data redistributes data that other people produced. This file says who produced each dataset, under which license, and what was changed here.

## Datasets

| Dataset | Produced by | Source | License | What you must do |
|---|---|---|---|---|
| RHoMIS, version 2.0 | Gorman, L. et al., with the survey projects and the farm households of 33 countries | [Harvard Dataverse, doi:10.7910/DVN/WS38SA](https://doi.org/10.7910/DVN/WS38SA) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | Nothing legally. Citing the authors is good scientific practice and we ask you to do it |

Each dataset keeps the license its authors chose. The license in this table is the license of the data, in the source and in the tables here.

## Credit

The credit for the data goes to its producers. Cite the source of every value you use.

> Gorman, L. et al. The Rural Household Multiple Indicator Survey (RHoMIS) data of 53,144 farm households in 33 countries, version 2.0 (2026). Harvard Dataverse. https://doi.org/10.7910/DVN/WS38SA. CC0 1.0.

socioeconomic-data and maniva are the access route. Citing them does not replace the citation of the source.

## Changes made to the data

The RHoMIS team published two CSV files of about 1 GB with about a thousand columns. socioeconomic-data selected the columns that describe a farm population, changed the format to Parquet, mapped part of the crop names to the tricot crop names, removed the coordinates of 107 households that fall far outside their country, and set an indicator to empty where a project did not ask the question. No household was added and no value was estimated. [`docs/SOURCES.md`](docs/SOURCES.md) records every decision, and [`script/build-rhomis.py`](script/build-rhomis.py) applies them.

## Privacy

The source publishes household rows with coordinates rounded to cells of 0.1 degree, about 11 km, and without names. The tables here keep that precision and add nothing that identifies a household.

## Which licenses may enter

Only data whose license allows redistribution enter this repository, in practice CC0 and CC BY. A dataset under CC BY keeps CC BY here, with its attribution, and never becomes CC0. `data/` holds CC0 tables only, so a CC BY source will get its own folder and license file.

## If you redistribute

Keep the name of the source and its license with any subset you share.

## Code

The code in this repository (`script/`, `skills/*/scripts/`) is under the [MIT license](LICENSE). The documentation is CC BY 4.0.

## Mistakes

The license of each dataset comes from the repository where its authors published it. If you find a dataset here whose license does not allow it, or a credit that is missing, open an issue and it will be corrected.
