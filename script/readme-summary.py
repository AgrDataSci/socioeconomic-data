# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "numpy", "pandas", "pyarrow"]
# ///
"""Draws docs/coverage-map.png and rewrites the "At a glance" block of README.md from the tables
in data/, so the map and the numbers always match the data.

    uv run script/readme-summary.py

The map is in the Equal Earth projection (EPSG:8857), computed here from its published formula.
Country outlines are Natural Earth 1:110m (public domain), kept in raw/ after the first run."""

import json
import urllib.request
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

BORDERS = Path("raw/ne_110m_countries.geojson")
BORDERS_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson"
BLUE, VERMILLION, YELLOW, GREY = "#0072b2", "#d55e00", "#f0e442", "#6B6B6B"  # Okabe-Ito, safe for colour-blind readers; each group also has its own shape
REGION = {
    "West Africa": ["BF", "CI", "GH", "GM", "ML", "NE", "NG", "SL", "SN"],
    "East Africa": ["BI", "ET", "KE", "KM", "RW", "TZ", "UG"],
    "Central and Southern Africa": ["CD", "MW", "ZA", "ZM"],
    "South Asia": ["IN", "NP"],
    "Southeast Asia": ["KH", "PH", "VN"],
    "Latin America": ["BO", "CR", "EC", "GT", "NI", "PE"],
    "North Africa and Middle East": ["MA", "PS"],
}
ISO3 = {
    "BF": "BFA", "BI": "BDI", "BO": "BOL", "CD": "COD", "CI": "CIV", "CR": "CRI", "EC": "ECU", "ET": "ETH",
    "GH": "GHA", "GM": "GMB", "GT": "GTM", "IN": "IND", "KE": "KEN", "KH": "KHM", "KM": "COM", "MA": "MAR",
    "ML": "MLI", "MW": "MWI", "NE": "NER", "NG": "NGA", "NI": "NIC", "NP": "NPL", "PE": "PER", "PH": "PHL",
    "PS": "PSE", "RW": "RWA", "SL": "SLE", "SN": "SEN", "TZ": "TZA", "UG": "UGA", "VN": "VNM", "ZA": "ZAF",
    "ZM": "ZMB", "SV": "SLV", "HN": "HND",
}  # fmt: skip


def eqearth(lon, lat):
    """Equal Earth forward projection, unit sphere (Savric, Patterson and Jenny 2018)."""
    a1, a2, a3, a4, m = 1.340264, -0.081106, 0.000893, 0.003796, np.sqrt(3) / 2
    lam, phi = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float))
    t = np.arcsin(m * np.sin(phi))
    x = lam * np.cos(t) / (m * (a1 + 3 * a2 * t**2 + t**6 * (7 * a3 + 9 * a4 * t**2)))
    return x, t * (a1 + a2 * t**2 + t**6 * (a3 + a4 * t**2))


def n(x):
    return f"{int(x):,}"


def table(df, right=()):
    head = "| " + " | ".join(df.columns) + " |"
    rule = "|" + "|".join("---:" if c in right else "---" for c in df.columns) + "|"
    return "\n".join([head, rule, *["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]])


hh = pd.read_parquet("data/rhomis_households.parquet")
cr = pd.read_parquet("data/rhomis_crops.parquet")
th = pd.read_parquet("data/tricot-linked/households.parquet")
ts = pd.read_parquet("data/tricot-linked/trial_sites.parquet")
assert set(hh.iso) == {i for v in REGION.values() for i in v}, "put every country in one REGION"

# ---- map ------------------------------------------------------------------------------------
if not BORDERS.exists():
    BORDERS.parent.mkdir(exist_ok=True)
    urllib.request.urlretrieve(BORDERS_URL, BORDERS)
world = json.loads(BORDERS.read_text())
surveyed = {ISO3[i] for i in hh.iso.unique()}
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "savefig.dpi": 300})
fig, ax = plt.subplots(figsize=(7.2, 2.75))
for f in world["features"]:
    code = f["properties"].get("ADM0_A3")
    g = f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    for poly in polys:
        ring = np.array(poly[0])
        x, y = eqearth(ring[:, 0], ring[:, 1])
        ax.fill(x, y, facecolor="#dcdcdc" if code in surveyed else "#f2f2f2", edgecolor="white", linewidth=0.4, zorder=1)


def cells(d, step=0.5):
    d = d.dropna(subset=["cell_lat", "cell_lon"])
    k = d.assign(la=(d.cell_lat / step).round() * step, lo=(d.cell_lon / step).round() * step)
    return k.groupby(["la", "lo"]).size().rename("n").reset_index()


def area(count):
    return 2 + 2.4 * np.sqrt(count)  # marker area in points squared


c = cells(hh)
x, y = eqearth(c.lo, c.la)
ax.scatter(x, y, s=area(c.n), color=BLUE, alpha=0.55, linewidth=0, zorder=3)
sites = ts.rename(columns={"site_cell_lat": "cell_lat", "site_cell_lon": "cell_lon"})
t = cells(sites[sites.link == "place"])
x, y = eqearth(t.lo, t.la)
ax.scatter(x, y, s=9, marker="s", facecolor=YELLOW, edgecolor="black", linewidth=0.35, zorder=4)
t = cells(sites[sites.link == "id"])
x, y = eqearth(t.lo, t.la)
ax.scatter(x, y, s=46, marker="D", facecolor="none", edgecolor="white", linewidth=2.4, zorder=5)
ax.scatter(x, y, s=46, marker="D", facecolor="none", edgecolor=VERMILLION, linewidth=1.3, zorder=6)
x0, _ = eqearth(-104, 0)
x1, _ = eqearth(130, 0)
_, y0 = eqearth(0, -37)
_, y1 = eqearth(0, 39)
ax.set_xlim(x0, x1)
ax.set_ylim(y0, y1)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Household surveys and the on-farm trials they link to", loc="left", fontsize=9, pad=6)
handles = [Line2D([], [], marker="o", linestyle="", color=BLUE, alpha=0.55, markeredgewidth=0, markersize=np.sqrt(area(k)), label=f"{n(k)} RHoMIS households") for k in (10, 100, 1000)]
handles.append(Line2D([], [], marker="D", linestyle="", markerfacecolor="none", markeredgecolor=VERMILLION, markeredgewidth=1.3, markersize=5.5, label="on-farm trial, linked by household"))
handles.append(Line2D([], [], marker="s", linestyle="", markerfacecolor=YELLOW, markeredgecolor="black", markeredgewidth=0.4, markersize=3.6, label="on-farm trial, linked by place"))
ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.635, 0.0), frameon=False, fontsize=8, labelspacing=0.8, borderpad=0.2, handletextpad=0.9)
fig.text(0.008, 0.012, "Each mark is a cell of 0.5 degree. Equal Earth projection.", ha="left", va="bottom", fontsize=7, color=GREY)
fig.subplots_adjust(left=0.005, right=0.995, top=0.93, bottom=0.03)
fig.savefig("docs/coverage-map.png")
plt.close(fig)

# ---- tables ---------------------------------------------------------------------------------
reg = {i: r for r, v in REGION.items() for i in v}
hh["region"] = hh.iso.map(reg)
fi = hh.food_insecurity.isin(["moderately_fi", "severely_fi"]).where(hh.food_insecurity.notna())
rows = []
for r, g in list(hh.groupby("region", sort=False)) + [("All", hh)]:
    rows.append({
        "region": r, "countries": g.iso.nunique(), "households": n(len(g)),
        "household size": f"{g.hh_size.where(g.hh_size > 0).median():.0f}", "land cultivated (ha)": f"{g.land_cultivated_ha.median():.1f}",
        "livestock (TLU)": f"{g.livestock_tlu.median():.1f}", "harvest sold": f"{g.harvest_sold_share.median():.0%}",
        "value controlled by women": f"{g.female_controlled_share.median():.0%}",
        "food insecure": f"{fi[g.index].mean():.0%}" if fi[g.index].notna().sum() >= 100 else "n.a.",
        "poverty likelihood": f"{g.poverty_likelihood.median():.0f}%" if g.poverty_likelihood.notna().sum() >= 100 else "n.a.",
    })  # fmt: skip
idx = pd.DataFrame(rows)
order = {r: i for i, r in enumerate(list(REGION) + ["All"])}
idx = idx.sort_values("region", key=lambda s: s.map(order))

main = cr[cr.position == 1].groupby("crop").id_unique.nunique()
top = cr.groupby("crop").agg(households=("id_unique", "nunique"), countries=("iso", "nunique"), sell=("use_sell", "mean"), seed=("improved_seed", "mean")).sort_values("households", ascending=False).head(12).reset_index()
crops = pd.DataFrame({
    "crop": top.crop.str.replace("_", " "), "households growing it": top.households.map(n), "countries": top.countries,
    "their main crop": top.crop.map(main).fillna(0).map(n), "sell some of it": top.sell.map("{:.0%}".format),
    "use improved seed": top.seed.map("{:.0%}".format),
})  # fmt: skip
tri = th[th.survey.str.startswith("trifinio")]
grp = []
for key, label, how in (("id", "Linked by household", "The participant's own household answered a survey"), ("place", "Linked by place", "RHoMIS households surveyed within 50 km of the trial site")):
    g = ts[ts.link == key]
    grp.append({
        "group": label, "how": how, "trials": n(g.trial_id.nunique()), "trial sites": n(len(g)), "crops": g.crop.nunique(), "countries": g.iso3.nunique(),
        "sites with 30 or more households nearby": n(g.enough_households.sum()),
    })  # fmt: skip
grp = pd.DataFrame(grp)
nolink = ts[ts.link == "none"]

block = f"""<!-- summary:start -->
## At a glance

![Map of the tropics in the Equal Earth projection. Blue circles show where the {n(len(hh))} RHoMIS households were surveyed, in {hh.iso.nunique()} countries of Africa, Asia and Latin America, with larger circles for more households. Open vermillion diamonds mark on-farm trials whose participants answered a household survey, in Central America, Nigeria and Rwanda. Small yellow squares mark on-farm trial sites with surveyed households within 50 km.](docs/coverage-map.png)

**Where.** {n(len(hh))} households in {hh.iso.nunique()} countries, surveyed from {hh.year.min()} to {hh.year.max()} by {hh.id_proj.nunique()} projects. The blue circles are the RHoMIS survey.

**Linked to on-farm trials.** Every trial site of [tricot-data](https://github.com/AgrDataSci/tricot-data) is matched to the households, in two groups.

{table(grp, list(grp.columns[2:]))}

The open diamonds are the first group and the small yellow squares the second. {n(len(nolink))} trial sites have no surveyed household within 50 km, or no coordinates. [`docs/TRICOT-OVERLAP.md`](docs/TRICOT-OVERLAP.md) lists the links by crop and country.

**What they grow.** The 12 crops most households report, of {cr.crop.nunique()} crop names. A household lists up to eight crops.

{table(crops, list(crops.columns[1:]))}

**How they live.** The typical household of each region, as the median across its surveyed households. Food insecure is the share of households in moderate or severe food insecurity (HFIAS), and poverty likelihood is the chance of living below the poverty line (PPI). Both come only from the projects that asked.

{table(idx, list(idx.columns[1:]))}

Read these as a description of the households surveyed, not of the countries. Projects chose their own areas and did not sample to represent a country. "n.a." means fewer than 100 households were asked. Household sizes of zero, which the source records for {n((hh.hh_size == 0).sum())} households, are left out of the median. [`AVAILABLE-DATA.md`](AVAILABLE-DATA.md) has the numbers by country.

**Households of trial participants.** In the Trifinio region of Guatemala, Honduras and El Salvador, {n(tri.household_id.nunique())} households were surveyed in 2015 and {n((tri.groupby("household_id").size() == 2).sum())} of them again in 2018, around common bean trials. In Rwanda, {n((th.iso == "RW").sum())} households of cassava and potato trials were surveyed in 2020 and 2021. Each links to its trial site in tricot-data.
<!-- summary:end -->"""

readme = Path("README.md").read_text()
if "<!-- summary:start -->" in readme:
    a, b = readme.index("<!-- summary:start -->"), readme.index("<!-- summary:end -->") + len("<!-- summary:end -->")
    readme = readme[:a] + block + readme[b:]
else:
    mark = "\n---\n\n*The rest of this page"
    assert mark in readme
    readme = readme.replace(mark, "\n" + block + "\n" + mark, 1)
Path("README.md").write_text(readme)
print(block)
