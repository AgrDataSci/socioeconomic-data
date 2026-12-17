# /// script
# requires-python = ">=3.12"
# dependencies = ["pandas", "pyarrow", "openpyxl"]
# ///
"""Builds data/tricot-linked/: household surveys answered by the participants of tricot trials,
and the table that links each household to its trial site.

    uv run script/build-tricot-linked.py --socioeco-tricot ../socioeco-tricot --tricot-data-raw ../tricot-data-raw

Both inputs are private working repositories of the team, so only maintainers can run this.
The sources hold names and exact GPS points. Names are read only to match a survey to its trial
package and are never written. Coordinates are rounded to 0.1 degree. Every decision that changes
a value is in docs/SOURCES.md. An indicator the source did not compute is left empty."""

import argparse
import json
import re
import shutil
import unicodedata
from pathlib import Path

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--socioeco-tricot", required=True)
ap.add_argument("--tricot-data-raw", required=True)
a = ap.parse_args()
S, W = Path(a.socioeco_tricot), Path(a.tricot_data_raw)
OUT = Path("data/tricot-linked")
OUT.mkdir(parents=True, exist_ok=True)

TAREA_HA, MANZANA_HA, ACRE_HA = 0.0402564096, 0.7, 0.40468564  # the first two as in the published baseline
ISO = {"Guatemala": "GT", "El Salvador": "SV", "Honduras": "HN"}
ISO3 = {"GT": "GTM", "SV": "SLV", "HN": "HND", "RW": "RWA", "NG": "NGA"}
TRIFINIO_TRIALS = {"guatemala_negro_2015": "550bd98960dv", "honduras_salvador_rojo_2015": "fe9069b4f5dv"}
COLS = [
    "survey", "round", "id_unique", "household_id", "iso", "year", "cell_lat", "cell_lon", "gps_source",
    "study_arm", "respondent_sex", "respondent_is_head", "household_type", "head_education", "hh_size",
    "land_cultivated_ha", "land_owned_ha", "food_shortage_months", "hfias_score", "hhs_score", "ppi_score",
]  # fmt: skip


def read(p):
    for enc in ("utf-8", "latin1"):
        try:
            d = pd.read_csv(p, low_memory=False, encoding=enc)
            d.columns = [c.split("/")[-1] for c in d.columns]
            return d.loc[:, ~d.columns.duplicated()]
        except UnicodeDecodeError:
            pass


def cell(x):
    return pd.to_numeric(x, errors="coerce").round(1)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return " ".join(sorted(re.sub("[^a-z ]", " ", s).split()))


def sites(trial):
    f = next((W / "data").glob(f"*/*-{trial}.json"))
    return pd.DataFrame(json.load(open(f))["site_data"])


def links(survey, ids, table, trial, package, crop, basis):
    """One row per household with a package number that exists as a site of the trial."""
    known = set(sites(trial).site_id)
    d = pd.DataFrame({"id_unique": list(ids), "site_id": [f"{trial}-{int(p)}" if pd.notna(p) else None for p in package]})
    d = d[d.site_id.isin(known)]
    return d.assign(survey=survey, table=table, trial_id=trial, crop=crop, link_basis=basis)


def months_listed(d):
    """Number of months named, when the survey recorded them at all."""
    c = d.get("foodshortagetime_months_which")
    if c is None or c.notna().sum() == 0:
        return pd.NA
    return c.astype("string").fillna("").str.split(r"[| ]+").map(lambda v: len([x for x in v if x]))


hh, lk = [], []

# --- Trifinio, baseline 2015 (published, doi:10.7910/DVN/PA2BCY) -------------------------------
b = pd.read_excel(S / "data/raw/trifinio_baseline_survey_data_all.xlsx", sheet_name="Household Data")
pk = read(S / "data/Trifinio_data/Matched_survey_end_base/trifinio_baseline_survey_all.csv").set_index("hhid").package_id
head = b.household_position.astype(str).str.startswith("Head of household")
base = pd.DataFrame({
    "survey": "trifinio_baseline_2015", "round": "baseline",
    "id_unique": [f"{ISO[c].lower()}_trifinio_2015_{i}" for c, i in zip(b.country, b.id)],
    "household_id": "trifinio_" + b.id.astype(str), "iso": b.country.map(ISO), "year": 2015,
    "cell_lat": cell(b.lat), "cell_lon": cell(b.lon), "gps_source": "location_centroid",
    "study_arm": b.treatment.map({"CSI": "tricot", "CCI": "tricot", "PVS": "group", "Control": "control"}),
    "respondent_sex": b.gender_interviewed.map({"Male": "Man", "Female": "Woman"}),
    "respondent_is_head": head.astype("boolean"),
    "household_type": b.household_conformation.map({"Married couple": "couple", "Only woman": "woman_single", "Only man": "man_single"}),
    "head_education": b.education_interviewed.where(head).map({
        "Illiterate": "Illiterate", "Literate": "Literate", "Elementary": "Primary School",
        "Secondary": "Secondary School", "Undergraduate": "Post-secondary"}),
    "hh_size": b.hh_persons, "land_cultivated_ha": pd.NA, "land_owned_ha": b.land_own,
    "food_shortage_months": b.foodshortagetime_months_amount.where(b.foodshortagetime != "No", 0),
    "hfias_score": b.HFIAS, "hhs_score": pd.NA, "ppi_score": b.PPI,
})  # fmt: skip
hh.append(base)
pkg = b.id.map(pk)  # the observer id of the farmer in the raw trial export
for code, trial in TRIFINIO_TRIALS.items():
    raw = read(W / f"raw/v2-spreadsheets/blackbean-central-america/{code}/{code}.csv")
    number = raw.set_index("observadores").codigo_paquetes.astype(str).str.extract(r"(\d+)\s*$")[0]
    m = pkg.str.startswith(code + "_", na=False)
    num = pd.to_numeric(pkg[m].map(number), errors="coerce")
    lk.append(links("trifinio_baseline_2015", base.id_unique[m], "tricot-linked/households", trial, num, "commonbean", "farmer id of the trial recorded in the survey"))

# --- Trifinio, endline 2018 (RHoMIS core v1.3) ---------------------------------------------------
e = pd.read_excel(S / "data/Trifinio_data/Matched_survey_end_base/trifinio_endline_survey_matched_cleaned.xlsx", sheet_name="Household")
f = pd.read_excel(S / "data/Trifinio_data/!Final data cleaned for analysis/trifinio_foodinsecurity.xlsx", sheet_name="HFIAS and HHS").set_index("hhid")
e.columns = [str(c).split("/")[-1] for c in e.columns]
e = e.loc[:, ~e.columns.duplicated()]
e = e[e.gender.notna()].reset_index(drop=True)  # households of the baseline that were interviewed again
bb = base.set_index(b.id)
size = e[["children_under_4", "children_4to10", "males11to24", "females11to24", "males25to50", "females25to50", "malesover50", "femalesover50"]].sum(axis=1)
unit = {"tareas": TAREA_HA, "manzanas": MANZANA_HA, "acres": ACRE_HA, "hectare": 1.0}
months = e.foodshortagetime_months_which.fillna("").astype(str).str.split().str.len().where(e.foodshortagetime.notna())
end = pd.DataFrame({
    "survey": "trifinio_endline_2018", "round": "endline",
    "id_unique": [f"{i}_trifinio_2018_{h}" for i, h in zip(e.hhid.map(bb.iso).str.lower(), e.hhid)],
    "household_id": "trifinio_" + e.hhid.astype(str), "iso": e.hhid.map(bb.iso).values, "year": 2018,
    "cell_lat": e.hhid.map(bb.cell_lat).values, "cell_lon": e.hhid.map(bb.cell_lon).values, "gps_source": "location_centroid",
    "study_arm": e.hhid.map(bb.study_arm).values,
    "respondent_sex": e.gender.map({"M": "Man", "F": "Woman"}), "respondent_is_head": e.respondent_head.map({"Y": True, "N": False}).astype("boolean"),
    "household_type": e.hh_type,
    "head_education": e.education_level.map({
        "No_school": "No school", "primary": "Primary School", "secondary": "Secondary School",
        "adult_education": "Adult education, literacy school", "postsecondary": "Post-secondary"}),
    "hh_size": size.where((size > 0) & (size <= 30)),
    "land_cultivated_ha": pd.to_numeric(e.landcultivated, errors="coerce") * e.unit_landcultivated.map(unit),
    "land_owned_ha": pd.to_numeric(e.landowned, errors="coerce") * e.unitland_owned.map(unit),
    "food_shortage_months": months, "hfias_score": pd.NA, "hhs_score": e.hhid.map(f.HHS_END).values, "ppi_score": pd.NA,
})  # fmt: skip
base["hhs_score"] = b.id.map(f.HHS_BASE).values
hh.append(end)
t = pd.concat(lk)
back = dict(zip(base.id_unique, base.household_id))
t2 = t.assign(household_id=t.id_unique.map(back)).merge(end[["household_id", "id_unique"]], on="household_id", suffixes=("_b", ""))
lk.append(t2.drop(columns=["household_id", "id_unique_b"]).assign(survey="trifinio_endline_2018"))

# --- Rwanda, cassava and potato trials (RHoMIS minimal) -----------------------------------------
P = W / "raw/cassava-potato-rwanda"
rw = {
    "rwanda_cassava_2021a": (read(W / "raw/v2-spreadsheets/cassava-rwanda-21a/rhomis-cass21a.csv"), "1e28635f063v", "cassava", 2021),
    "rwanda_potato_2021a": (read(P / "Potato 21A/Tricot RHoMis Potato b21A RHoMIS_Minimal_v1_6 (3).csv"), "18b89d9040cd", "potato", 2020),
    "rwanda_potato_2021b": (read(P / "Potato 21B/RHoMIS_21BPot.csv"), "c73ea0d9286f", "potato", 2021),
}
for survey, (d, trial, crop, year) in rw.items():
    d = d.reset_index(drop=True)
    d.columns = [c.lower() for c in d.columns]
    d = d.loc[:, ~d.columns.duplicated()]
    short = survey.replace("rwanda_", "")
    out = pd.DataFrame({
        "survey": survey, "round": "single",
        "id_unique": [f"rw_{short}_{i + 1}" for i in d.index], "iso": "RW", "year": year,
        "cell_lat": cell(d["_latitude"]), "cell_lon": cell(d["_longitude"]), "gps_source": "survey", "study_arm": "tricot",
        "respondent_sex": d.respondentsex.map({"M": "Man", "F": "Woman"}), "respondent_is_head": d.respondent_is_head.map({"Y": True, "N": False}).astype("boolean"),
        "household_type": d.household_type,
        "head_education": d.education_level.map({"No_school": "No school", "primary": "Primary School", "secondary": "Secondary School", "postsecondary": "Post-secondary"}),
        "hh_size": d.count_people, "land_cultivated_ha": pd.NA, "land_owned_ha": pd.NA,
        "food_shortage_months": months_listed(d),
        "hfias_score": pd.NA, "hhs_score": pd.NA, "ppi_score": pd.NA,
    })  # fmt: skip
    out["household_id"] = out.id_unique
    out.loc[out.cell_lat.isna(), "gps_source"] = None
    hh.append(out)
    if survey == "rwanda_cassava_2021a":
        package, basis = pd.to_numeric(d.package_code, errors="coerce"), "farmer name matched to the trial package"
    elif survey == "rwanda_potato_2021a":
        package = pd.to_numeric(d.name_of_farmer.astype(str).str.extract(r"(\d+)\s*-")[0], errors="coerce")
        basis = "package number recorded with the farmer in the survey"
    else:
        rep = read(P / "Potato 21B/Report_data_POT21B.csv")
        package = d.name_of_farmer.map(norm).map(dict(zip(rep["Farmer name"].map(norm), rep["Package code"])))
        basis = "farmer name matched to the trial package"
    lk.append(links(survey, out.id_unique, "tricot-linked/households", trial, package, crop, basis))

# --- Nigeria, NextGen cassava: the households are already in rhomis_households -----------------
ng = read(W / "raw/v2-spreadsheets/nextgen-cassava-nigeria/tricot-data-nextgen-cassava.csv")
ng = ng[ng.id_hh.notna()]
known = set(pd.read_parquet("data/rhomis_households.parquet", columns=["id_unique"]).id_unique)
key = ng.id_hh.str.lower().str.replace(r"^ng_2020_iit_", "ng_iit_2020_", regex=True)
assert key.isin(known).all(), "a Nigeria household is missing from rhomis_households"
for yr, trial in ((1, "3b1a821a175v"), (2, "c45b42e6842v")):
    m = ng.year.astype(int) == yr
    lk.append(links("rhomis_v2_ng_iit_2020", key[m], "rhomis_households", trial, ng.farmerpackage[m], "cassava", "household id recorded in the trial data"))

H = pd.concat(hh, ignore_index=True)[COLS]
for c in ("hh_size", "food_shortage_months", "hfias_score", "hhs_score", "ppi_score", "year"):
    H[c] = pd.to_numeric(H[c], errors="coerce").astype("Int64")
for c in ("land_cultivated_ha", "land_owned_ha", "cell_lat", "cell_lon"):
    H[c] = pd.to_numeric(H[c], errors="coerce").astype(float)
assert H.id_unique.is_unique
L = pd.concat(lk, ignore_index=True)
L["iso3"] = L.id_unique.str[:2].str.upper().map(ISO3)
L = L[["survey", "table", "id_unique", "trial_id", "site_id", "crop", "iso3", "link_basis"]].drop_duplicates()
H.sort_values(["iso", "survey", "cell_lat", "id_unique"]).to_parquet(OUT / "households.parquet", index=False, compression="zstd")
L.sort_values(["survey", "trial_id", "id_unique"]).to_parquet(OUT / "links.parquet", index=False, compression="zstd")
shutil.copy("data/LICENSE", OUT / "LICENSE")

print(H.groupby(["survey", "iso"]).agg(n=("id_unique", "size"), coords=("cell_lat", "count")).to_string())
print(H.notna().sum().to_string())
print(L.groupby(["survey", "trial_id"]).agg(households=("id_unique", "nunique"), sites=("site_id", "nunique")).to_string())
