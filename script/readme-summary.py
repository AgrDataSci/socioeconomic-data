# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "numpy", "pandas", "pyarrow"]
# ///
"""Draws docs/coverage-map.png and rewrites the "At a glance" block of README.md from the tables
in data/, so the map and the numbers always match the data.

    uv run script/readme-summary.py

The map is in the Equal Earth projection (EPSG:8857), computed here from its published formula.
Country outlines are Natural Earth 1:50m (public domain), kept in raw/ after the first run."""

import json
import urllib.request
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PolyCollection
from matplotlib.lines import Line2D

BORDERS = Path("raw/ne_50m_countries.geojson")
BORDERS_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson"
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

# ---- map, in the style of the trial map of tricot-data -----------------------------------------
if not BORDERS.exists():
    BORDERS.parent.mkdir(exist_ok=True)
    urllib.request.urlretrieve(BORDERS_URL, BORDERS)
world = json.loads(BORDERS.read_text())
plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.dpi": 200})
fig = plt.figure(figsize=(36 / 2.54, 20 / 2.54))
ax = fig.add_axes([0.01, 0.14, 0.98, 0.85])
lat = np.linspace(-90, 90, 361)
xr, yr = eqearth(np.full(361, 180.0), lat)
xl, yl = eqearth(np.full(361, -180.0), lat[::-1])
ring = np.column_stack([np.r_[xr, xl], np.r_[yr, yl]])
ax.add_patch(plt.Polygon(ring, closed=True, facecolor="white", edgecolor="#4d4d4d", linewidth=0.6, zorder=0))
for lon0 in range(-150, 181, 30):
    x, y = eqearth(np.full(181, lon0), np.linspace(-90, 90, 181))
    ax.plot(x, y, color="#d9d9d9", linewidth=0.3, zorder=1)
for lat0 in range(-60, 61, 30):
    x, y = eqearth(np.linspace(-180, 180, 361), np.full(361, lat0))
    ax.plot(x, y, color="#d9d9d9", linewidth=0.3, zorder=1)
polys = []
for f in world["features"]:
    g = f["geometry"]
    for poly in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
        r = np.array(poly[0])
        polys.append(np.column_stack(eqearth(r[:, 0], r[:, 1])))
ax.add_collection(PolyCollection(polys, facecolor="#f7f7f7", edgecolor="#4d4d4d", linewidth=0.3, zorder=2))


def cells(d, step=0.5):
    d = d.dropna(subset=["cell_lat", "cell_lon"])
    k = d.assign(la=(d.cell_lat / step).round() * step, lo=(d.cell_lon / step).round() * step)
    return k.groupby(["la", "lo"]).size().rename("n").reset_index()


def area(count):
    return 6 + 3.2 * np.sqrt(count)  # marker area in points squared


c = cells(hh)
x, y = eqearth(c.lo, c.la)
ax.scatter(x, y, s=area(c.n), color=BLUE, alpha=0.6, edgecolor="black", linewidth=0.25, zorder=3)
sites = ts.rename(columns={"site_cell_lat": "cell_lat", "site_cell_lon": "cell_lon"})
t = cells(sites[sites.link == "cell"])
x, y = eqearth(t.lo, t.la)
ax.scatter(x, y, s=11, marker="s", facecolor=YELLOW, edgecolor="black", linewidth=0.3, zorder=4)
t = cells(sites[sites.link == "id"])
x, y = eqearth(t.lo, t.la)
ax.scatter(x, y, s=34, marker="D", facecolor=VERMILLION, edgecolor="black", linewidth=0.4, zorder=5)
pad = 0.02
ax.set_xlim(ring[:, 0].min() - pad, ring[:, 0].max() + pad)
ax.set_ylim(ring[:, 1].min() - pad, ring[:, 1].max() + pad)
ax.set_aspect("equal")
ax.axis("off")
handles = [Line2D([], [], marker="o", linestyle="", markerfacecolor=BLUE, alpha=0.6, markeredgecolor="black", markeredgewidth=0.4, markersize=1.6 * np.sqrt(area(k)), label=f"{n(k)} RHoMIS households") for k in (10, 100, 1000)]
handles.append(Line2D([], [], marker="D", linestyle="", markerfacecolor=VERMILLION, markeredgecolor="black", markeredgewidth=0.6, markersize=9, label=f"On-farm trial, linked by household ({n((ts.link == 'id').sum())} sites)"))
handles.append(Line2D([], [], marker="s", linestyle="", markerfacecolor=YELLOW, markeredgecolor="black", markeredgewidth=0.6, markersize=8, label=f"On-farm trial, households in the same 0.1° cell ({n((ts.link == 'cell').sum())} sites)"))
handles.insert(3, Line2D([], [], linestyle="", label=" "))  # keeps the household sizes and the two trial groups in separate columns
fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.05), ncol=3, frameon=False, fontsize=12, handletextpad=0.5, columnspacing=1.8)
fig.text(0.5, 0.02, f"{n(len(hh))} households in {hh.iso.nunique()} countries, and {n((ts.link != 'none').sum())} trial sites linked to them. Each mark is a cell of 0.5 degree. Equal Earth projection.", ha="center", fontsize=11, color="#4d4d4d")
fig.savefig("docs/coverage-map.png", facecolor="white")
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
for key, label, how in (("id", "Linked by household", "The participant's own household answered a survey"), ("cell", "Linked by cell", "RHoMIS households surveyed in the same 0.1 degree cell as the trial site, about 11 km")):
    g = ts[ts.link == key]
    grp.append({
        "group": label, "how": how, "trials": n(g.trial_id.nunique()), "trial sites": n(len(g)), "crops": g.crop.nunique(), "countries": g.iso3.nunique(),
        "sites with 30 or more households in the cell": n(g.enough_households.sum()),
    })  # fmt: skip
grp = pd.DataFrame(grp)
nolink = ts[ts.link == "none"]

block = f"""<!-- summary:start -->
## At a glance

![World map in the Equal Earth projection. Blue circles show where the {n(len(hh))} RHoMIS households were surveyed, in {hh.iso.nunique()} countries of Africa, Asia and Latin America, with larger circles for more households. Vermillion diamonds mark on-farm trials whose participants answered a household survey, in Central America, Nigeria and Rwanda. Small yellow squares mark on-farm trial sites with surveyed households in the same 0.1 degree cell, about 11 km.](docs/coverage-map.png)

**Where.** {n(len(hh))} households in {hh.iso.nunique()} countries, surveyed from {hh.year.min()} to {hh.year.max()} by {hh.id_proj.nunique()} projects. The blue circles are the RHoMIS survey.

**Linked to on-farm trials.** Every trial site of [tricot-data](https://github.com/AgrDataSci/tricot-data) is matched to the households, in two groups, with the link rules that every maniva data layer shares ([`LINKS.md`](LINKS.md)). The trial and site ids are those of tricot-data-raw, the source of tricot-data, for the trials released or ready for release.

{table(grp, list(grp.columns[2:]))}

The vermillion diamonds are the first group and the yellow squares the second. {n(len(nolink))} trial sites have no surveyed household in their cell, or no coordinates. RHoMIS publishes household locations only as 0.1 degree cells, so households are never linked closer than the cell. [`docs/TRICOT-OVERLAP.md`](docs/TRICOT-OVERLAP.md) lists the links by crop and country.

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
