"""
Build election_2026_r2_distrito.csv — runoff (June 7, 2026) results by district.

Source: oscarzamora/onpe-scraper-2026-2 (GitHub, MIT), pinned to its final
commit. A mesa-level scrape of ONPE's results API, closed at 100% of actas
contabilizadas (92,766 / 92,766) on 2026-06-29.
  - output/mesas_data.txt : one row per mesa (ONPE ubigeo, electores, emitidos)
  - output/votos.txt      : one row per (mesa, party) — 8 = Fuerza Popular,
                            10 = Juntos por el Perú, 80 = blank, 81 = null,
                            82 = impugnados

Output columns (ubigeo = ONPE/RENIEC code, remapped to INEI by the app):
  ubigeo, DEPARTAMENTO, PROVINCIA, DISTRITO,
  r2_fujimori, r2_sanchez, r2_total_valid, r2_blank, r2_null,
  r2_electores, r2_emitidos, r2_n_mesas,
  r2_pct_fujimori, r2_pct_sanchez (% of valid votes),
  r2_margin (Sánchez − Fujimori, pp), r2_winner ("Sánchez" / "Fujimori")

Run from the repo root:
    python scripts/build_election_2026_r2_distrito.py
"""

import io
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from onpe_places import ONPE_2026_R2_RAW, load_onpe_places

PARTY_FP, PARTY_JP, BLANK, NULL = 8, 10, 80, 81

# ONPE's own national totals for the runoff (resumen/resumen_nacional.txt,
# 2026-06-29T20:00Z). Used only as a sanity check below.
ONPE_NATIONAL = {"fujimori": 9_223_396, "sanchez": 9_173_755}


def fetch_tsv(path: str, **kw) -> pd.DataFrame:
    url = f"{ONPE_2026_R2_RAW}/{path}"
    print(f"  Downloading {path} …", end=" ", flush=True)
    r = requests.get(url, timeout=300)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text), sep="\t", **kw)
    print(f"{len(df):,} rows")
    return df


print("=== Downloading source files ===")
mesas = fetch_tsv("output/mesas_data.txt", dtype=str)
votos = fetch_tsv("output/votos.txt", dtype={"codigo_mesa": str})

bad_state = (mesas["codigo_estado_acta"] != "C").sum()
if bad_state:
    raise SystemExit(f"{bad_state} mesas are not 'Contabilizada' — source is not final")

mesas["ubigeo"] = mesas["id_ubigeo"].str.zfill(6)
for c in ["electores_habiles", "votos_emitidos", "votos_validos"]:
    mesas[c] = pd.to_numeric(mesas[c], errors="coerce").fillna(0)
votos["votos"] = pd.to_numeric(votos["votos"], errors="coerce").fillna(0)

# ── Votes per mesa → wide (one column per party/blank/null) ──────────────────
wide = (votos.pivot_table(index="codigo_mesa", columns="partido_id",
                          values="votos", aggfunc="sum", fill_value=0)
             .rename(columns={PARTY_FP: "r2_fujimori", PARTY_JP: "r2_sanchez",
                              BLANK: "r2_blank", NULL: "r2_null"}))
keep = ["r2_fujimori", "r2_sanchez", "r2_blank", "r2_null"]
wide = wide.reindex(columns=keep, fill_value=0)

m = mesas[["codigo_mesa", "ubigeo", "electores_habiles", "votos_emitidos",
           "votos_validos"]].merge(wide, left_on="codigo_mesa",
                                   right_index=True, how="left")
m[keep] = m[keep].fillna(0)  # mesas with no vote rows (not installed) → 0
m["r2_total_valid"] = m["r2_fujimori"] + m["r2_sanchez"]

drift = (m["r2_total_valid"] - m["votos_validos"]).abs().sum()
print(f"  |party sum − ONPE votos_validos| summed over mesas: {drift:,.0f}")

# ── Aggregate by district ─────────────────────────────────────────────────────
out = (m.groupby("ubigeo")
        .agg(r2_fujimori=("r2_fujimori", "sum"),
             r2_sanchez=("r2_sanchez", "sum"),
             r2_total_valid=("r2_total_valid", "sum"),
             r2_blank=("r2_blank", "sum"),
             r2_null=("r2_null", "sum"),
             r2_electores=("electores_habiles", "sum"),
             r2_emitidos=("votos_emitidos", "sum"),
             r2_n_mesas=("codigo_mesa", "count"))
        .reset_index())

denom = out["r2_total_valid"].replace(0, np.nan)
out["r2_pct_fujimori"] = (out["r2_fujimori"] / denom * 100).round(4)
out["r2_pct_sanchez"]  = (out["r2_sanchez"]  / denom * 100).round(4)
out["r2_margin"] = (out["r2_pct_sanchez"] - out["r2_pct_fujimori"]).round(4)
out["r2_winner"] = np.where(out["r2_margin"] > 0, "Sánchez", "Fujimori")

# ── Place names from ONPE (keyed by ONPE's own code) ─────────────────────────
places = load_onpe_places()
out = places.merge(out, on="ubigeo", how="right")
unnamed = out["DISTRITO"].isna().sum()
print(f"  Named {len(out) - unnamed:,} / {len(out):,} districts from ONPE's place list")

int_cols = ["r2_fujimori", "r2_sanchez", "r2_total_valid", "r2_blank", "r2_null",
            "r2_electores", "r2_emitidos", "r2_n_mesas"]
out[int_cols] = out[int_cols].astype("int64")
out = out.sort_values("ubigeo").reset_index(drop=True)

out_path = Path(__file__).resolve().parent.parent / "data" / "election_2026_r2_distrito.csv"
out.to_csv(out_path, index=False)
print(f"\n✓ Saved {len(out):,} districts → {out_path}")

# ── Sanity check against ONPE's national totals ──────────────────────────────
print("\n=== National totals vs ONPE ===")
for key, col in [("fujimori", "r2_fujimori"), ("sanchez", "r2_sanchez")]:
    ours = int(out[col].sum())
    print(f"  {key:9s}: {ours:>11,}  (ONPE {ONPE_NATIONAL[key]:,}, diff {ours - ONPE_NATIONAL[key]:+,})")
tv = out["r2_total_valid"].sum()
print(f"  Fujimori {out['r2_fujimori'].sum() / tv * 100:.3f}% · "
      f"Sánchez {out['r2_sanchez'].sum() / tv * 100:.3f}% of {tv:,} valid votes")
dom = out[out["ubigeo"].str[:2].astype(int) < 90]
print(f"  Domestic districts: {len(dom):,} — winners {dom['r2_winner'].value_counts().to_dict()}")
