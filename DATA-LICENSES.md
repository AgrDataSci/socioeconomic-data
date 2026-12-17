# Data licenses and credits

socioeconomic-data redistributes data that other people produced. This file says who produced each dataset, under which license, and what was changed here.

## Datasets

| Dataset | Produced by | Source | License | What you must do |
|---|---|---|---|---|
| RHoMIS, version 2.0 | Gorman, L. et al., with the survey projects and the farm households of 33 countries | [Harvard Dataverse, doi:10.7910/DVN/WS38SA](https://doi.org/10.7910/DVN/WS38SA) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | Nothing legally. Citing the authors is good scientific practice and we ask you to do it |
| Trifinio baseline household survey, 2015 | van Etten, J., de Sousa, K., Hammond, J., Suchini, J. G., Mercado, L., van Wijk, M., with CATIE, Bioversity International, ICRAF and ILRI, and the households of Guatemala, Honduras and El Salvador | [Harvard Dataverse, doi:10.7910/DVN/PA2BCY](https://doi.org/10.7910/DVN/PA2BCY) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | Nothing legally. Please cite the authors |
| Trifinio endline household survey, 2018 | the same authors | First released here | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | Nothing legally. Please cite the authors |
| Household surveys of the cassava and potato tricot trials in Rwanda, 2020 to 2021 | Manners, R., Mendes, T., Rukundo, P., Nyirahabimana, H., and the households of the trials | First released here | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | Nothing legally. Please cite the authors |

Each dataset keeps the license its authors chose. The license in this table is the license of the data, in the source and in the tables here.

## Credit

The credit for the data goes to its producers. Cite the source of every value you use.

> Gorman, L. et al. The Rural Household Multiple Indicator Survey (RHoMIS) data of 53,144 farm households in 33 countries, version 2.0 (2026). Harvard Dataverse. https://doi.org/10.7910/DVN/WS38SA. CC0 1.0.

The full citations of the Trifinio and Rwanda surveys are at the end of [`skills/tricot-linked-households/SKILL.md`](skills/tricot-linked-households/SKILL.md). Martina Occelli and co-authors analysed the Trifinio surveys, and their cleaned files are the basis of the endline table.

socioeconomic-data and maniva are the access route. Citing them does not replace the citation of the source.

## Changes made to the data

The RHoMIS team published two CSV files of about 1 GB with about a thousand columns. socioeconomic-data selected the columns that describe a farm population, changed the format to Parquet, mapped part of the crop names to the tricot crop names, removed the coordinates of 107 households that fall far outside their country, and set an indicator to empty where a project did not ask the question. No household was added and no value was estimated. [`docs/SOURCES.md`](docs/SOURCES.md) records every decision, and [`script/build-rhomis.py`](script/build-rhomis.py) applies them.

For the surveys of trial participants in `data/tricot-linked/`, the build selected and renamed columns, rounded coordinates, converted land areas to hectares and removed everything that identifies a person. The endline and the Rwanda surveys were not published before, and their producers release them here.

## Privacy

The source publishes household rows with coordinates rounded to cells of 0.1 degree, about 11 km, and without names. The tables here keep that precision and add nothing that identifies a household.

The surveys in `data/tricot-linked/` come from files with names, phone numbers and exact GPS points. None of these are in the tables. Coordinates are rounded to 0.1 degree, and the ethnic group recorded in the Trifinio baseline is left out. The link to a trial site uses the pseudonymous site id of tricot-data.

## Which licenses may enter

Only data whose license allows redistribution enter this repository, in practice CC0 and CC BY. A dataset under CC BY keeps CC BY here, with its attribution, and never becomes CC0. `data/` holds CC0 tables only, so a CC BY source will get its own folder and license file.

## If you redistribute

Keep the name of the source and its license with any subset you share.

## Code

The code in this repository (`script/`, `skills/*/scripts/`) is under the [MIT license](LICENSE). The documentation is CC BY 4.0.

## Mistakes

The license of each dataset comes from the repository where its authors published it. If you find a dataset here whose license does not allow it, or a credit that is missing, open an issue and it will be corrected.
