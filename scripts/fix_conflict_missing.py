"""
Mark missing 1975-era conflict data as missing instead of zero.

Source
------
`data/conflict_distrito.csv` holds the CVR / 1972-census / 1980-vote columns
of Albertus's Peru land-reform replication file (Dataverse, `Peru_LR.dta`,
1,571 districts on 1975 boundaries). Its 1,571 directly measured rows match
that file value for value. The other 303 rows were imputed from 1975 "parent"
districts (`parent_ubigeos`, "|"-separated) by a step not in this repo.

What the imputation did (recovered exactly from the data)
---------------------------------------------------------
- One parent: a copy of the parent's values.
- Several parents: a weighted average with weights summing to 1 (continuous
  columns), and that weighted average rounded to 0/1 for the binary columns
  (emergency zone, guerrilla presence, mita).
- A parent with no row in the source counted as all zeros.

Problems fixed here
-------------------
1. 154 imputed rows whose parents all lack source data are all zeros
   (CVR deaths 0, emergency zone 0, illiteracy 0, 1972 population 0, ...).
   They are no data: every value column → NaN.
2. 23 multi-parent rows mix parents with and without data, so their rates are
   diluted by the zeros. Their weights are recovered by least squares on the
   continuous columns (exact to ~1e-12). If parents with data carry at least
   half the weight, rates and indicators are recomputed over those parents
   only; otherwise they → NaN. Counts (deaths, events, 1972 population) are
   left as they were: re-weighting them would inflate totals. They understate.
3. Musga (021308): 1972 illiteracy is 5.19 in the source, impossible for a
   share (likely 0.519; its 1961 value is 0.81) → NaN.
4. Fitzcarrald (170202): 1972 population is 0 in the source, with no 1972
   illiteracy → NaN. Its CVR values come from the CVR and are kept.

Run once from the repo root:  python scripts/fix_conflict_missing.py
It refuses to run again on an already-fixed file.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PATH = ROOT / "data" / "conflict_distrito.csv"

COUNTS = ["cvr_deaths", "cvr_events", "cvr_guerr_8088", "cvr_guerr_8900",
          "cvr_state_8088", "cvr_state_8900", "population_1972_thousands"]
RATES = ["marxist_vote_1980", "illiteracy_1972", "prior_social_movements"]
BINARY = ["emergency_zone_1990", "guerrilla_presence", "colonial_mita_zone"]
VALUES = COUNTS + RATES + BINARY
MIN_COVERAGE = 0.5


def main():
    c = pd.read_csv(PATH, dtype={"ubigeo": str, "parent_ubigeos": str},
                    float_precision="round_trip")  # keep unchanged rows byte-identical
    orig = c.copy()
    no_data = c.imputed & (c.population_1972_thousands == 0)
    if not no_data.any():
        raise SystemExit("Already applied: no imputed rows with a 1972 population of 0.")

    direct = c[~c.imputed].set_index("ubigeo")
    log = []

    # 2. Partial blends (fit on the original values, before anything changes)
    fit_cols = COUNTS + RATES
    for i, r in c[c.imputed & (c.n_parents > 1) & ~no_data].iterrows():
        parents = r.parent_ubigeos.split("|")
        have = [p for p in parents if p in direct.index]
        if len(have) == len(parents):
            continue
        X = direct.loc[have, fit_cols].T.values.astype(float)
        y = r[fit_cols].values.astype(float)
        ok = ~np.isnan(X).any(axis=1) & ~np.isnan(y)
        w, *_ = np.linalg.lstsq(X[ok], y[ok], rcond=None)
        resid = float(np.abs(X[ok] @ w - y[ok]).max())
        if resid > 1e-6:
            raise SystemExit(f"{r.ubigeo}: blend weights not recoverable (residual {resid:g})")
        cover = float(w.sum())
        if cover >= MIN_COVERAGE:
            P = direct.loc[have]
            for col in RATES:
                c.at[i, col] = float(np.dot(w, P[col].astype(float))) / cover
            for col in BINARY:
                c.at[i, col] = float(np.round(np.dot(w, P[col].astype(float)) / cover))
            action = "rates recomputed over parents with data"
        else:
            c.loc[i, RATES + BINARY] = np.nan
            action = "rates and indicators → missing"
        log.append(f"  {r.ubigeo}: parents with data carry {cover:.0%} of the weight; {action}")

    # 1. No-data rows
    c.loc[no_data, VALUES] = np.nan
    # 3. Impossible illiteracy share
    bad_illit = c.illiteracy_1972 > 1
    c.loc[bad_illit, "illiteracy_1972"] = np.nan
    # 4. 1972 population of 0 in a directly measured row
    zero_pop = ~c.imputed & (c.population_1972_thousands == 0)
    c.loc[zero_pop, "population_1972_thousands"] = np.nan

    c.to_csv(PATH, index=False)

    print(f"1. {int(no_data.sum())} rows with no source data → all values missing")
    print(f"2. {len(log)} partial blends:")
    print("\n".join(log))
    print(f"3. illiteracy_1972 > 1 → missing: {c.loc[bad_illit, 'ubigeo'].tolist()}")
    print(f"4. direct rows with 1972 population 0 → missing: {c.loc[zero_pop, 'ubigeo'].tolist()}")
    changed = (orig[VALUES].fillna(-9e9) != c[VALUES].fillna(-9e9)).any(axis=1)
    print(f"Rows changed: {int(changed.sum())} of {len(c)}")
    for col in COUNTS[:2]:
        print(f"  {col} total: {orig[col].sum():,.1f} → {c[col].sum():,.1f}")


if __name__ == "__main__":
    main()
