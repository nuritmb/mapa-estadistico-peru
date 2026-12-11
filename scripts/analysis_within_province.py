"""Within-province analysis of the 2021→2026 runoff shift toward Fujimori.

Each district is compared only with the other districts of its own province
(province fixed effects), so everything provincial — regional trend, local
politics, media — is held constant.

  shift_fp = (left − Fujimori margin, 2021 runoff) − (same, 2026 runoff), pp.
             Positive = moved toward Fujimori.

Models, one factor at a time (factor scaled per SD over the sample):
  main     WLS, weights 1/noise², province FE, controls
  ols      unweighted, province FE, controls
  noctrl   WLS, province FE, no controls
  dept     WLS, department FE (not province), controls — for comparison only
  SE clustered by province in all.  Controls = the twins' matching variables:
  2021 margin, poverty, log population, rural %, higher education %, main
  mother tongue.  Chance noise per district as in analysis_twins.py.

Factors: the ten pre-specified twins factors (Chota drops out: it is a whole
province) plus two exploratory ones, added after looking at cases
(Maynas, Concepción, Mariscal Castilla): turnout change and Humala's 2021 vote.
Bonferroni bar over all twelve: p < 0.05/12.

Also: REINFO without the 10 most-registered districts, each factor with its
1% tails trimmed, and every district's gap with the rest of its province
(votes pooled), against chance noise.

Outputs (docs/):
  within_province_factors.csv     one row per factor and model
  within_province_districts.csv   every district: shift, rest-of-province
                                  shift, gap, noise, factors
"""
import sys
import warnings
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
_argv, sys.argv = sys.argv, sys.argv[:1]
import analysis_twins as tw  # noqa: E402  (same variables and noise as the twins)
import app  # noqa: E402
sys.argv = _argv

OUT = ROOT / "docs"
PRESPEC = [f for f in tw.FACTORS if f[0] != "chota"]
EXPLORATORY = [
    ("turnout_change", "Change in runoff turnout 2021→2026 (pp) [exploratory]"),
    ("humala_r1_21",   "Humala, 2021 first round (%) [exploratory]"),
]
FACTORS = PRESPEC + EXPLORATORY
BAR = 0.05 / len(FACTORS)
BINARY = {"reinfo_any", "emergency_1990"}
CTRL = ("r2_margin_2021 + pct_pobreza_total + log_pop + pct_rural"
        " + pct_superior_cualquiera + C(lang)")


def turnout_2021() -> pd.DataFrame:
    """Registered voters and ballots cast per district, 2021 runoff (ONPE)."""
    with zipfile.ZipFile(ROOT / "data" / "Resultados_2da_vuelta_Version_ONPE.zip") as z:
        # rows end with ';' — without index_col=False every column shifts by one
        m = pd.read_csv(z.open(z.namelist()[0]), sep=";", dtype=str,
                        encoding="latin-1", index_col=False)
    for c in ["N_ELEC_HABIL", "N_CVAS"]:
        m[c] = pd.to_numeric(m[c], errors="coerce").fillna(0)
    return m.groupby("UBIGEO")[["N_ELEC_HABIL", "N_CVAS"]].sum()


def build() -> pd.DataFrame:
    d = tw.build()
    d21 = app.load_data()[0]["distrito"]["df"]
    a = d21[["ubigeo", "ubigeo_reniec", "r1_pct_PNP", "r2_castillo", "r2_fujimori"]].rename(
        columns={"r1_pct_PNP": "humala_r1_21", "r2_castillo": "left_21", "r2_fujimori": "fp_21"})
    a["reniec"] = a.ubigeo_reniec.astype(str).str.split(".").str[0].str.zfill(6)
    t = turnout_2021()
    a = a.merge(t, left_on="reniec", right_index=True, how="left")
    d = d.merge(a.drop(columns=["ubigeo_reniec", "reniec"]), on="ubigeo", how="left")
    d["turnout_21"] = d.N_CVAS / d.N_ELEC_HABIL * 100
    d["turnout_26"] = d.r2_emitidos / d.r2_electores * 100
    d["turnout_change"] = d.turnout_26 - d.turnout_21
    d["left_26"], d["fp_26"] = d.r2_sanchez, d.r2_fujimori
    d["prov"], d["dep"] = d.ubigeo.str[:4], d.ubigeo.str[:2]
    return d


def fit(g: pd.DataFrame, f: str, weighted=True, controls=True, fe="prov"):
    g = g.dropna(subset=[f]).copy()
    sd = g[f].std()
    g["z"] = (g[f] - g[f].mean()) / sd
    rhs = "z" + (f" + {CTRL}" if controls else "") + f" + C({fe})"
    mod = (smf.wls(f"r2_shift_fp ~ {rhs}", g, weights=1 / g.noise_sd ** 2) if weighted
           else smf.ols(f"r2_shift_fp ~ {rhs}", g))
    r = mod.fit(cov_type="cluster", cov_kwds={"groups": g[fe].astype("category").cat.codes})
    return r.params["z"], r.pvalues["z"], len(g), sd


def rest_of_province(S: pd.DataFrame) -> pd.DataFrame:
    """Each district against the pooled votes of the rest of its province."""
    tot = S.groupby("prov")[["left_21", "fp_21", "left_26", "fp_26"]].transform("sum")
    L21, F21 = tot.left_21 - S.left_21, tot.fp_21 - S.fp_21
    L26, F26 = tot.left_26 - S.left_26, tot.fp_26 - S.fp_26
    V21, V26 = L21 + F21, L26 + F26
    out = pd.DataFrame(index=S.index)
    out["shift_rest"] = (L21 - F21) / V21 * 100 - (L26 - F26) / V26 * 100
    q21, q26 = L21 / V21, L26 / V26
    out["noise_rest"] = 200 * np.sqrt(q21 * (1 - q21) / V21 + q26 * (1 - q26) / V26)
    out["gap"] = S.r2_shift_fp - out.shift_rest
    out["gap_noise"] = np.hypot(S.noise_sd, out.noise_rest)
    out["gap_over_noise"] = out.gap / out.gap_noise
    out["beyond_2noise"] = out.gap.abs() - 2 * out.gap_noise
    return out


def main():
    d = build()
    S = d.dropna(subset=tw.MATCH_VARS + ["r2_shift_fp", "lang"]).copy()
    S = S[S.groupby("prov").ubigeo.transform("size") > 1]
    print(f"Sample: {len(S)} districts in {S.prov.nunique()} provinces "
          f"(turnout 2021 missing for {S.turnout_21.isna().sum()})")

    # sanity: own-votes shift equals the app's shift (2021 margins are stored rounded to 0.01)
    own = ((S.left_21 - S.fp_21) / (S.left_21 + S.fp_21)
           - (S.left_26 - S.fp_26) / (S.left_26 + S.fp_26)) * 100
    assert (own - S.r2_shift_fp).abs().max() < 0.02, "shift does not match the app"

    # how much of the shift is provincial?
    w = 1 / S.noise_sd ** 2
    r2_prov = smf.wls("r2_shift_fp ~ C(prov)", S, weights=w).fit().rsquared
    r2_dep = smf.wls("r2_shift_fp ~ C(dep)", S, weights=w).fit().rsquared
    within = S.r2_shift_fp - S.groupby("prov").r2_shift_fp.transform("mean")
    print(f"  shift SD {S.r2_shift_fp.std():.1f} pp; within provinces {within.std():.1f} pp; "
          f"variance explained (WLS): department {r2_dep:.0%}, province {r2_prov:.0%}")
    t = S.dropna(subset=["turnout_change"])
    print(f"  turnout 2021→2026: national (summed) "
          f"{t.N_CVAS.sum()/t.N_ELEC_HABIL.sum()*100:.1f}% → "
          f"{t.r2_emitidos.sum()/t.r2_electores.sum()*100:.1f}%; "
          f"district median change {t.turnout_change.median():+.1f} pp")

    # factors
    rows = []
    print(f"\nOne factor at a time, effect in pp of shift per SD of the factor "
          f"(Bonferroni bar p < {BAR:.4f})")
    print(f"  {'factor':18s} {'SD':>7s} {'main':>14s} {'ols':>14s} {'noctrl':>14s} "
          f"{'dept FE':>14s} {'trim 1%':>14s}")
    for f, desc in FACTORS:
        res = {"factor": f, "description": desc, "prespecified": f not in dict(EXPLORATORY)}
        for name, kw in [("main", {}), ("ols", {"weighted": False}),
                         ("noctrl", {"controls": False}), ("dept", {"fe": "dep"})]:
            b, p, n, sd = fit(S, f, **kw)
            res.update({f"pp_per_SD_{name}": b, f"p_{name}": p})
        res.update({"n": n, "sd": sd, "sd_within_prov":
                    (S[f] - S.groupby("prov")[f].transform("mean")).std()})
        if f not in BINARY:
            lo, hi = S[f].quantile([0.01, 0.99])
            b, p, _, _ = fit(S[(S[f] >= lo) & (S[f] <= hi)], f)
            res.update({"pp_per_SD_trim": b, "p_trim": p})
        rows.append(res)
        cell = lambda k: (f"{res[f'pp_per_SD_{k}']:+6.2f} ({res[f'p_{k}']:.3f})"
                          f"{'*' if res[f'p_{k}'] < BAR else ' '}"
                          if f"p_{k}" in res else f"{'—':>15s}")
        print(f"  {f:18s} {sd:7.2f} {cell('main')} {cell('ols')} {cell('noctrl')} "
              f"{cell('dept')} {cell('trim')}")
    F = pd.DataFrame(rows)

    # pre-announced: REINFO without the 10 most-registered districts
    top = S.nlargest(10, "reinfo_per_1k")
    print("\nREINFO per 1k (log) without the 10 most-registered districts "
          f"({', '.join(top.DISTRITO.str.title())}):")
    for k in [0, 3, 10]:
        g = S.drop(S.nlargest(k, "reinfo_per_1k").index)
        b, p, n, _ = fit(g, "reinfo_log")
        b2, p2, _, _ = fit(g, "reinfo_log", weighted=False)
        print(f"  drop top {k:2d}: main {b:+.2f} (p {p:.3f}) | ols {b2:+.2f} (p {p2:.3f})")

    # follow-ups, added after seeing the results above (exploratory):
    # valid votes 2026/2021 = registered voters × turnout × valid share of ballots,
    # so log(votes ratio) splits exactly into three parts; plus Amazonian mother
    # tongue (Maynas cases) and registered voters per 2017 resident (migration proxy)
    S["log_elect"] = np.log(S.r2_electores / S.N_ELEC_HABIL) * 100
    S["log_turnout"] = np.log(S.turnout_26 / S.turnout_21) * 100
    S["log_validshare"] = np.log((S.r2_total_valid / S.r2_emitidos)
                                 / (S.r2_total_valid_21 / S.N_CVAS)) * 100
    S["pct_amazonian"] = (S.pct_indigenous_total - S.pct_quechua - S.pct_aimara).clip(lower=0)
    S["elect_per_pop"] = S.r2_electores / S.total_pop
    print("\nFollow-ups (exploratory), same models:")
    for f in ["log_elect", "log_turnout", "log_validshare", "pct_amazonian", "elect_per_pop"]:
        out = []
        for name, kw in [("main", {}), ("ols", {"weighted": False}), ("noctrl", {"controls": False})]:
            b, p, n, sd = fit(S, f, **kw)
            out.append(f"{name} {b:+5.2f} ({p:.3f})")
        lo, hi = S[f].quantile([0.01, 0.99])
        b, p, _, _ = fit(S[(S[f] >= lo) & (S[f] <= hi)], f)
        print(f"  {f:15s} SD {sd:6.2f} | " + " | ".join(out) + f" | trim 1% {b:+5.2f} ({p:.3f})")

    # every district against the rest of its province
    R = rest_of_province(S)
    S = S.join(R)
    n2 = (S.gap_over_noise.abs() > 2).sum()
    print(f"\nDistricts whose gap with the rest of their province exceeds 2× noise: "
          f"{n2} of {len(S)} ({n2/len(S):.0%}; chance alone ≈ 5%)")
    cols = ["DISTRITO", "PROVINCIA", "DEPARTAMENTO", "total_pop", "r2_total_valid",
            "r2_shift_fp", "shift_rest", "gap", "gap_noise", "gap_over_noise",
            "turnout_change", "humala_r1_21", "lang"]
    for label, sign in [("toward the LEFT", -1), ("toward FUJIMORI", 1)]:
        x = S[np.sign(S.gap) == sign].nlargest(15, "beyond_2noise")
        print(f"\n  Broke most with their province {label} (by |gap| − 2×noise):")
        for _, r in x.iterrows():
            print(f"    {r.DISTRITO.title():24s} {r.PROVINCIA.title():20s} {r.DEPARTAMENTO.title():13s} "
                  f"pop {r.total_pop:7,.0f} valid {r.r2_total_valid:6,.0f} | shift {r.r2_shift_fp:+6.1f} "
                  f"rest {r.shift_rest:+6.1f} gap {r.gap:+6.1f} ±{r.gap_noise:4.1f} | "
                  f"turnout {r.turnout_change:+5.1f} | Humala {r.humala_r1_21:4.1f} | {r.lang}")

    OUT.mkdir(exist_ok=True)
    F.round(4).to_csv(OUT / "within_province_factors.csv", index=False)
    keep = ["ubigeo"] + cols + ["noise_sd", "shift_rest", "noise_rest", "r2_margin_2021",
                                "r2_margin", "turnout_21", "turnout_26"] + [f for f, _ in FACTORS]
    S[list(dict.fromkeys(keep))].sort_values("gap_over_noise").round(3).to_csv(
        OUT / "within_province_districts.csv", index=False)
    print(f"\nWrote {OUT / 'within_province_factors.csv'} and within_province_districts.csv")


if __name__ == "__main__":
    main()
