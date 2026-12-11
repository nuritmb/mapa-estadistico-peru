"""
Matched "twins": districts alike on structure that moved differently in the runoff.

Question: among a set of districts (e.g. those where Castillo won more than
90% of the 2021 runoff, or all districts above a population floor), which look
alike on structure but moved differently between the 2021 and 2026 runoffs,
and what distinguishes the ones that moved more toward Fujimori?

Outcome: shift_fp = runoff margin (left − Fujimori) 2021 minus 2026, in pp.
Positive = moved toward Fujimori. (Left = Castillo 2021, Sánchez 2026.)

Design (fixed before looking at outcomes):
  1. Coarsened exact matching on: 2021 runoff margin (--margin-bin pp bins:
     5 for the Castillo-90% run, 10 for the all-district run), poverty
     (10 pp bins), log population, rurality, higher education (terciles within
     the subset), main mother tongue. Bins were picked for coverage only.
     No region / department / altitude in the matching (by request).
  2. Chance noise per district: treat each runoff as a binomial draw of n
     valid votes; SD(shift) = 200·sqrt(q21(1−q21)/n21 + q26(1−q26)/n26),
     q = left share. A pair's gap is "divergent" if |gap| > 2 × its noise.
  3. Within-set comparison of PRE-SPECIFIED factors (FACTORS below): WLS of
     shift on one factor + matched-set fixed effects, weights 1/noise²,
     SE clustered by set. Bonferroni bar: p < 0.05 / number of factors.
  4. Robustness: nearest-neighbor pairs (same main language, Mahalanobis
     distance on the matching variables), slope of Δshift on Δfactor.

Outputs (docs/), {tag} = castillo90, all_pop10k, ...:
  twins_{tag}_districts.csv  every district in the subset, with set id
  twins_{tag}_pairs.csv      every within-set pair, gap and noise
  twins_{tag}_factors.csv    the within-set factor table

Run from the repo root:
  python scripts/analysis_twins.py 90                                # Castillo > 90%
  python scripts/analysis_twins.py all --min-pop 10000 --margin-bin 10
"""

import argparse
import sys
import warnings
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import app  # noqa: E402  (reuses the app's loaders, so numbers match the app)

ap = argparse.ArgumentParser(description="Matched twins and the 2021→2026 runoff shift")
ap.add_argument("threshold", nargs="?", default="90",
                help="keep districts where Castillo got more than this %% of the 2021 runoff, or 'all'")
ap.add_argument("--min-pop", type=int, default=0, help="keep districts with at least this 2017 population")
ap.add_argument("--margin-bin", type=float, default=5, help="width of the 2021-margin bins, pp")
ARGS = ap.parse_args()
THRESHOLD = None if ARGS.threshold == "all" else float(ARGS.threshold)
TAG = (f"castillo{THRESHOLD:g}" if THRESHOLD is not None else "all") + \
      (f"_pop{ARGS.min_pop // 1000}k" if ARGS.min_pop else "")
OUT = ROOT / "docs"

# Comparison factors, fixed in advance: (column, description)
FACTORS = [
    ("reinfo_log",      "REINFO registrations per 1,000 inh., log(1+x)"),
    ("reinfo_any",      "Any REINFO registration (0/1)"),
    ("cvr_log",         "CVR deaths, log(1+count) [1975 districts]"),
    ("emergency_1990",  "Emergency zone 1990 (0/1)"),
    ("lr_log",          "Land reform per capita (log, calorie-weighted)"),
    ("castillo_r1_21",  "Castillo, 2021 first round (%)"),
    ("sanchez_r1_26",   "Sánchez, 2026 first round (%)"),
    ("votes_change",    "Change in runoff valid votes 2021→2026 (%)"),
    ("blanknull_change", "Change in runoff blank+null share 2021→2026 (pp)"),
    ("altitude",        "Altitude of district capital (m)"),
    # added 2026-12-11, before the all-district run (see docs/TWINS_CASTILLO90.md)
    ("chota",           "Chota province, Castillo's home (0/1)"),
]
MATCH_VARS = ["r2_margin_2021", "pct_pobreza_total", "log_pop", "pct_rural",
              "pct_superior_cualquiera"]


def build() -> pd.DataFrame:
    d26 = app.with_runoff_shift(app.load_data_2026()[0]["distrito"]["df"], "distrito")
    d21 = app.load_data()[0]["distrito"]["df"]
    a = d21[["ubigeo", "r2_pct_castillo", "r1_pct_PL", "r2_total_valid", "r2_blank",
             "r2_null"]].rename(columns=lambda c: c if c == "ubigeo" else f"{c}_21")
    d = d26.merge(a, on="ubigeo", how="inner")
    num = ["pct_pobreza_total", "total_pop", "pct_rural", "pct_superior_cualquiera",
           "pct_quechua", "pct_aimara", "pct_castellano", "pct_indigenous_total",
           "altitude", "cvr_deaths", "emergency_zone_1990", "LRpercap_calweighted_log"]
    for c in num:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["log_pop"] = np.log(d["total_pop"])
    other = (d.pct_indigenous_total - d.pct_quechua - d.pct_aimara).clip(lower=0)
    d["lang"] = (pd.concat([d.pct_quechua, d.pct_aimara, d.pct_castellano, other], axis=1,
                           keys=["Quechua", "Aimara", "Spanish", "Amazonian"])
                 .idxmax(axis=1))
    # factors
    d["reinfo_log"] = np.log1p(d.reinfo_per_1k)
    d["reinfo_any"] = (d.reinfo_n > 0).astype(int)
    d["cvr_log"] = np.log1p(d.cvr_deaths)
    d["emergency_1990"] = d.emergency_zone_1990
    d["lr_log"] = d.LRpercap_calweighted_log
    d["castillo_r1_21"] = d.r1_pct_PL_21
    d["sanchez_r1_26"] = d.r1_pct_JxP
    d["votes_change"] = (d.r2_total_valid / d.r2_total_valid_21 - 1) * 100
    bn21 = (d.r2_blank_21 + d.r2_null_21) / (d.r2_total_valid_21 + d.r2_blank_21 + d.r2_null_21)
    bn26 = (d.r2_blank + d.r2_null) / (d.r2_total_valid + d.r2_blank + d.r2_null)
    d["blanknull_change"] = (bn26 - bn21) * 100
    d["chota"] = (d.ubigeo.str[:4] == "0604").astype(int)
    # chance noise in the shift
    q21, q26 = d.r2_pct_castillo_21 / 100, d.r2_pct_sanchez / 100
    d["noise_sd"] = 200 * np.sqrt(q21 * (1 - q21) / d.r2_total_valid_21
                                  + q26 * (1 - q26) / d.r2_total_valid)
    return d


def main():
    d = build()
    S = d.dropna(subset=MATCH_VARS + ["r2_shift_fp"]).copy()
    desc = []
    if THRESHOLD is not None:
        S = S[S.r2_pct_castillo_21 > THRESHOLD]
        desc.append(f"Castillo > {THRESHOLD:g}% in the 2021 runoff")
    if ARGS.min_pop:
        S = S[S.total_pop >= ARGS.min_pop]
        desc.append(f"population ≥ {ARGS.min_pop:,}")
    print(f"Subset: {', '.join(desc) or 'all districts'} → {len(S)} districts")
    print(f"  shift toward Fujimori: mean {S.r2_shift_fp.mean():+.1f} pp, SD {S.r2_shift_fp.std():.1f}, "
          f"moved toward Fujimori {(S.r2_shift_fp > 0).mean()*100:.0f}%; "
          f"median chance noise {S.noise_sd.median():.1f} pp")

    # ── 1. Coarsened exact matching ──────────────────────────────────────────
    q3 = lambda s: pd.qcut(s, 3, labels=False, duplicates="drop")
    S["b_margin"] = (S.r2_margin_2021 // ARGS.margin_bin).astype(int)
    S["b_pov"] = (S.pct_pobreza_total // 10).astype(int)
    S["b_pop"], S["b_rur"], S["b_edu"] = q3(S.log_pop), q3(S.pct_rural), q3(S.pct_superior_cualquiera)
    key = S[["b_margin", "b_pov", "b_pop", "b_rur", "b_edu", "lang"]].astype(str).agg("|".join, axis=1)
    sizes = key.map(key.value_counts())
    S["set_id"] = np.where(sizes >= 2, key, None)
    M = S[S.set_id.notna()].copy()
    codes = {k: i + 1 for i, k in enumerate(sorted(M.set_id.unique()))}
    M["set_no"] = M.set_id.map(codes)
    S["set_no"] = S.set_id.map(codes)
    print(f"  matched: {len(M)} districts in {M.set_no.nunique()} sets "
          f"(sizes {M.set_no.value_counts().value_counts().sort_index().to_dict()})")
    within_sd = M.groupby("set_no").r2_shift_fp.transform(lambda x: x - x.mean()).std()
    print(f"  shift SD overall {M.r2_shift_fp.std():.1f} pp → within matched sets {within_sd:.1f} pp")

    # ── 2. Pairs within sets ─────────────────────────────────────────────────
    rows = []
    for s_no, g in M.groupby("set_no"):
        for i, j in combinations(g.index, 2):
            a, b = (i, j) if M.at[i, "r2_shift_fp"] >= M.at[j, "r2_shift_fp"] else (j, i)
            gap = M.at[a, "r2_shift_fp"] - M.at[b, "r2_shift_fp"]
            noise = np.hypot(M.at[a, "noise_sd"], M.at[b, "noise_sd"])
            rows.append({"set_no": s_no,
                         "more_to_fp": M.at[a, "_label"], "ubigeo_a": M.at[a, "ubigeo"],
                         "less_to_fp": M.at[b, "_label"], "ubigeo_b": M.at[b, "ubigeo"],
                         "shift_a": round(M.at[a, "r2_shift_fp"], 2),
                         "shift_b": round(M.at[b, "r2_shift_fp"], 2),
                         "gap_pp": round(gap, 2), "noise_pp": round(noise, 2),
                         "gap_over_noise": round(gap / noise, 2)})
    P = pd.DataFrame(rows).sort_values("gap_over_noise", ascending=False)
    print(f"  within-set pairs: {len(P)}; divergent (gap > 2× noise): {(P.gap_over_noise > 2).sum()}")

    # ── 3. Within-set comparison of pre-specified factors ────────────────────
    print(f"\nWithin matched sets (set fixed effects, WLS 1/noise², SE clustered by set; "
          f"Bonferroni bar p < {0.05 / len(FACTORS):.4f}):")
    # Check added after the first runs (not pre-specified): region isn't matched,
    # so also test the shift minus its department's average shift (all districts
    # in the dataset, unweighted), which removes department-wide trends.
    tide = d.dropna(subset=["r2_shift_fp"]).groupby(d.ubigeo.str[:2]).r2_shift_fp.mean()
    M["shift_adj"] = M.r2_shift_fp - M.ubigeo.str[:2].map(tide)
    res = []
    for f, desc in FACTORS:
        g = M.dropna(subset=[f])
        g = g[g.groupby("set_no")[f].transform("nunique") > 1]   # sets where the factor varies
        if g.set_no.nunique() < 5:
            res.append((f, desc, np.nan, np.nan, np.nan, g.set_no.nunique(), np.nan,
                        np.nan, np.nan, np.nan, np.nan))
            continue
        sd_f = M[f].std()
        fits = []
        for y in ("r2_shift_fp", "shift_adj"):
            r = smf.wls(f"{y} ~ {f} + C(set_no)", g, weights=1 / g.noise_sd ** 2).fit(
                cov_type="cluster", cov_kwds={"groups": g.set_no})
            ru = smf.ols(f"{y} ~ {f} + C(set_no)", g).fit(
                cov_type="cluster", cov_kwds={"groups": g.set_no})
            fits.append((r, ru))
        (r, ru), (ra, rua) = fits
        res.append((f, desc, r.params[f] * sd_f, r.pvalues[f], ru.params[f] * sd_f,
                    g.set_no.nunique(), ru.pvalues[f],
                    ra.params[f] * sd_f, ra.pvalues[f], rua.params[f] * sd_f, rua.pvalues[f]))
    R = pd.DataFrame(res, columns=["factor", "description", "pp_per_SD_wls", "p_wls",
                                   "pp_per_SD_ols", "sets_used", "p_ols",
                                   "pp_per_SD_adj_wls", "p_adj_wls", "pp_per_SD_adj_ols", "p_adj_ols"])
    print(R[["description", "pp_per_SD_wls", "p_wls", "pp_per_SD_ols", "p_ols", "sets_used"]]
          .round(3).to_string(index=False))
    print("\nCheck (not pre-specified): shift minus its department's average shift:")
    print(R[["description", "pp_per_SD_adj_wls", "p_adj_wls", "pp_per_SD_adj_ols", "p_adj_ols"]]
          .round(3).to_string(index=False))

    # Check added after the first runs: does the REINFO result rest on the
    # few districts with the most registrations per person?
    print("\nCheck (not pre-specified): REINFO per 1,000 without the top-k districts by REINFO per person:")
    sd_r = M.reinfo_log.std()
    for k in (0, 3, 10):
        top = M.dropna(subset=["reinfo_log"]).nlargest(k, "reinfo_log")
        g = M[~M.ubigeo.isin(top.ubigeo)].dropna(subset=["reinfo_log"])
        g = g[g.groupby("set_no").reinfo_log.transform("nunique") > 1]
        if g.set_no.nunique() < 5:
            print(f"  k={k:2d}: too few sets"); continue
        rw = smf.wls("r2_shift_fp ~ reinfo_log + C(set_no)", g, weights=1 / g.noise_sd ** 2).fit(
            cov_type="cluster", cov_kwds={"groups": g.set_no})
        ro = smf.ols("r2_shift_fp ~ reinfo_log + C(set_no)", g).fit(
            cov_type="cluster", cov_kwds={"groups": g.set_no})
        print(f"  k={k:2d}: sets {g.set_no.nunique():3d} | weighted {rw.params.reinfo_log * sd_r:+.2f} "
              f"(p {rw.pvalues.reinfo_log:.4f}) | unweighted {ro.params.reinfo_log * sd_r:+.2f} "
              f"(p {ro.pvalues.reinfo_log:.4f})"
              + (f" | dropped: {', '.join(top._label)}" if k else ""))

    # ── 4. Robustness: nearest-neighbor pairs ────────────────────────────────
    Z = S[MATCH_VARS].astype(float)
    Zs = (Z - Z.mean()) / Z.std()
    VI = np.linalg.pinv(np.cov(Zs.T))
    nn = set()
    for i in S.index:
        cand = S.index[(S.lang == S.at[i, "lang"]) & (S.index != i)]
        if len(cand) == 0:
            continue
        diff = Zs.loc[cand].values - Zs.loc[i].values
        dist = np.sqrt(np.einsum("ij,jk,ik->i", diff, VI, diff))
        j = cand[int(np.argmin(dist))]
        nn.add(tuple(sorted((i, j))) + (float(dist.min()),))
    NN = pd.DataFrame(list(nn), columns=["i", "j", "dist"])
    NN = NN[NN.dist <= NN.dist.quantile(0.75)]          # drop the worst-matched quarter
    print(f"\nNearest-neighbor pairs (same language, best 75% by distance): {len(NN)}")
    nres = []
    for f, desc in FACTORS:
        dy = S.loc[NN.i, "r2_shift_fp"].values - S.loc[NN.j, "r2_shift_fp"].values
        dx = S.loc[NN.i, f].values - S.loc[NN.j, f].values
        ok = ~np.isnan(dx) & (dx != 0)
        if ok.sum() < 10:
            nres.append((desc, np.nan, np.nan, int(ok.sum())))
            continue
        r = smf.ols("dy ~ dx - 1", pd.DataFrame({"dy": dy[ok], "dx": dx[ok]})).fit(cov_type="HC1")
        nres.append((desc, r.params["dx"] * S[f].std(), r.pvalues["dx"], int(ok.sum())))
    NR = pd.DataFrame(nres, columns=["description", "pp_per_SD", "p", "pairs_used"])
    print(NR.round(3).to_string(index=False))
    R[["pp_per_SD_nn", "p_nn", "pairs_nn"]] = NR[["pp_per_SD", "p", "pairs_used"]].values

    # ── 5. Save ──────────────────────────────────────────────────────────────
    tag = TAG
    keep = (["ubigeo", "DEPARTAMENTO", "PROVINCIA", "DISTRITO", "set_no", "r2_shift_fp",
             "noise_sd", "r2_margin_2021", "r2_margin", "r2_pct_fujimori", "r2_total_valid",
             "r2_total_valid_21", "lang"] + MATCH_VARS[1:] + ["total_pop"]
            + [f for f, _ in FACTORS])
    S[keep].sort_values(["set_no", "r2_shift_fp"]).to_csv(OUT / f"twins_{tag}_districts.csv", index=False)
    P.to_csv(OUT / f"twins_{tag}_pairs.csv", index=False)
    R.to_csv(OUT / f"twins_{tag}_factors.csv", index=False)
    print(f"\nSaved docs/twins_{tag}_districts.csv, _pairs.csv, _factors.csv")
    print("\nTop divergent pairs:")
    print(P.head(12).to_string(index=False))


if __name__ == "__main__":
    main()
