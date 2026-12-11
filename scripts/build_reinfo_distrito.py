"""
Build reinfo_distrito.csv — REINFO registrations by district.

REINFO (Registro Integral de Formalización Minera) is MINEM's register of
small-scale and artisanal miners in the formalization process. Source:
INGEMMET's public map service, which republishes the register MINEM's
Dirección General de Formalización Minera sends it:
  https://geocatmin.ingemmet.gob.pe/arcgis/rest/services/SERV_REINFO/MapServer/0
One point per registration, with the department / province / district the
operation is declared in, activity type (EXPLOTACION / BENEFICIO), and
person type (NATURAL / JURIDICA).

Privacy: the layer also carries miners' names and RUCs. This script never
requests them. It asks the server for counts only (grouped by place,
activity and person type), and, for the few place names that don't match
the INEI district list, fetches bare point geometry to place them.

The district is where the mining operation is declared, not where the
miner lives.

Output (one row per district in data/peru_distritos.geojson, INEI codes):
  ubigeo, DEPARTAMENTO, PROVINCIA, DISTRITO,
  reinfo_n, reinfo_explotacion, reinfo_beneficio,
  reinfo_natural, reinfo_juridica, reinfo_snapshot (date of the data)
Districts with no registrations get 0.

Run from the repo root:
    python scripts/build_reinfo_distrito.py
"""

import json
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
from shapely.geometry import Point, shape
from shapely.strtree import STRtree

# geocatmin.ingemmet.gob.pe sends its own certificate but not Sectigo's
# intermediate, so Python's bundled CA list can't verify it. truststore makes
# Python verify through the OS trust store instead, which fetches the missing
# intermediate itself. Verification stays on. (pip install truststore)
try:
    import truststore
    truststore.inject_into_ssl()
except ImportError:
    print("WARNING: truststore not installed; INGEMMET's TLS check may fail")

LAYER = "https://geocatmin.ingemmet.gob.pe/arcgis/rest/services/SERV_REINFO/MapServer/0/query"
DATA = Path(__file__).resolve().parent.parent / "data"
BASE_WHERE = "PUBLICAR = 'SI'"


def norm(s) -> str:
    """Upper-case, strip accents and punctuation, collapse spaces.
    REINFO stores Ñ as a literal '?' (e.g. 'OCO?A' for Ocoña), so '?' → N."""
    s = str(s).replace("?", "N")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def query(params: dict) -> dict:
    p = {"f": "json", "returnGeometry": "false", **params}
    r = requests.get(LAYER, params=p, timeout=120)
    r.raise_for_status()
    d = r.json()
    if "error" in d:
        raise RuntimeError(d["error"])
    return d


def count_stat() -> str:
    return json.dumps([{"statisticType": "count", "onStatisticField": "OBJECTID",
                        "outStatisticFieldName": "n"}])


# ── 1. Grouped counts, one department at a time (stays under maxRecordCount) ──
print("=== Querying REINFO counts (no names or RUCs) ===")
total = query({"where": BASE_WHERE, "returnCountOnly": "true"})["count"]
stamp = query({"where": BASE_WHERE, "outStatistics": json.dumps(
    [{"statisticType": "max", "onStatisticField": "FECHA_ACTUALIZACION",
      "outStatisticFieldName": "mx"}])})["features"][0]["attributes"]
snapshot = datetime.fromtimestamp(list(stamp.values())[0] / 1000, tz=timezone.utc).date()
print(f"  {total:,} registrations, last updated {snapshot}")

depts = [f["attributes"]["DEPARTAMENTO"] for f in query({
    "where": BASE_WHERE, "groupByFieldsForStatistics": "DEPARTAMENTO",
    "outStatistics": count_stat()})["features"]]

rows = []
for dep in sorted(depts):
    d = query({
        "where": f"{BASE_WHERE} AND DEPARTAMENTO = '{dep}'",
        "groupByFieldsForStatistics": "DEPARTAMENTO,PROVINCIA,DISTRITO,TIPO_ACT,M_TIPO_PERSONA",
        "outStatistics": count_stat(),
    })
    if d.get("exceededTransferLimit"):
        raise SystemExit(f"Too many groups for {dep}; split the query further")
    rows += [{k.lower(): v for k, v in f["attributes"].items()} for f in d["features"]]

g = pd.DataFrame(rows)
assert g["n"].sum() == total, f"grouped counts {g['n'].sum()} != total {total}"
print(f"  {len(g):,} (district × activity × person type) groups, {g['n'].sum():,} registrations")

# ── 2. Match place names to INEI districts ───────────────────────────────────
geo = json.loads((DATA / "peru_distritos.geojson").read_text(encoding="utf-8"))
props = pd.DataFrame([f["properties"] for f in geo["features"]])
props["k3"] = list(zip(props.NOMBDEP.map(norm), props.NOMBPROV.map(norm), props.NOMBDIST.map(norm)))
props["k2"] = list(zip(props.NOMBDEP.map(norm), props.NOMBDIST.map(norm)))
by3 = dict(zip(props.k3, props.UBIGEO))
k2_counts = props.k2.value_counts()
by2 = {k: u for k, u in zip(props.k2, props.UBIGEO) if k2_counts[k] == 1}

g["k3"] = list(zip(g.departamento.map(norm), g.provincia.map(norm), g.distrito.map(norm)))
g["k2"] = list(zip(g.departamento.map(norm), g.distrito.map(norm)))
g["ubigeo"] = g.k3.map(by3)
g.loc[g.ubigeo.isna(), "ubigeo"] = g.loc[g.ubigeo.isna(), "k2"].map(by2)  # province spelled differently
g["how"] = g.ubigeo.notna().map({True: "name", False: None})

# ── 3. Unmatched names: place their points by coordinates ────────────────────
unmatched = g[g.ubigeo.isna()].drop_duplicates(["departamento", "provincia", "distrito"])
if len(unmatched):
    print(f"  {len(unmatched)} place names not in the INEI list — placing by coordinates:")
    polys = [shape(f["geometry"]) for f in geo["features"]]
    codes = [f["properties"]["UBIGEO"] for f in geo["features"]]
    tree = STRtree(polys)
    placed = []
    for _, u in unmatched.iterrows():
        where = (f"{BASE_WHERE} AND DEPARTAMENTO = '{u.departamento}' AND "
                 f"PROVINCIA = '{u.provincia}' AND DISTRITO = '{u.distrito}'")
        d = query({"where": where, "outFields": "TIPO_ACT,M_TIPO_PERSONA",
                   "returnGeometry": "true", "outSR": "4326"})
        hits = 0
        for f in d["features"]:
            pt = Point(f["geometry"]["x"], f["geometry"]["y"])
            idx = [i for i in tree.query(pt) if polys[i].contains(pt)]
            if idx:
                hits += 1
                placed.append({"ubigeo": codes[idx[0]], "n": 1,
                               "tipo_act": f["attributes"]["TIPO_ACT"],
                               "m_tipo_persona": f["attributes"]["M_TIPO_PERSONA"],
                               "how": "coords"})
        print(f"    {u.departamento} / {u.provincia} / {u.distrito}: "
              f"{hits} of {len(d['features'])} points inside a district")
    g = pd.concat([g[g.ubigeo.notna()], pd.DataFrame(placed)], ignore_index=True)

lost = total - g["n"].sum()
print(f"  By name: {g.loc[g.how == 'name', 'n'].sum():,} · by coordinates: "
      f"{g.loc[g.how == 'coords', 'n'].sum():,} · unplaced: {lost:,}")

# ── 4. Wide table, one row per INEI district (0 where none) ──────────────────
def pivot(col, mapping):
    w = g.pivot_table(index="ubigeo", columns=col, values="n", aggfunc="sum", fill_value=0)
    return w.rename(columns=mapping).reindex(columns=list(mapping.values()), fill_value=0)

wide = pd.concat([
    g.groupby("ubigeo")["n"].sum().rename("reinfo_n"),
    pivot("tipo_act", {"EXPLOTACION": "reinfo_explotacion", "BENEFICIO": "reinfo_beneficio"}),
    pivot("m_tipo_persona", {"NATURAL": "reinfo_natural", "JURIDICA": "reinfo_juridica"}),
], axis=1)

out = props[["UBIGEO", "NOMBDEP", "NOMBPROV", "NOMBDIST"]].rename(columns={
    "UBIGEO": "ubigeo", "NOMBDEP": "DEPARTAMENTO", "NOMBPROV": "PROVINCIA", "NOMBDIST": "DISTRITO"})
out = out.merge(wide, left_on="ubigeo", right_index=True, how="left")
cnt = ["reinfo_n", "reinfo_explotacion", "reinfo_beneficio", "reinfo_natural", "reinfo_juridica"]
out[cnt] = out[cnt].fillna(0).astype("int64")
out = out.sort_values("ubigeo").reset_index(drop=True)
out["reinfo_snapshot"] = snapshot.isoformat()   # latest FECHA_ACTUALIZACION

out_path = DATA / "reinfo_distrito.csv"
out.to_csv(out_path, index=False)
print(f"\n✓ Saved {len(out):,} districts ({(out.reinfo_n > 0).sum():,} with registrations, "
      f"{out.reinfo_n.sum():,} registrations; snapshot {snapshot}) → {out_path}")
print(out.nlargest(5, "reinfo_n")[["ubigeo", "DEPARTAMENTO", "PROVINCIA", "DISTRITO", "reinfo_n"]]
      .to_string(index=False))
