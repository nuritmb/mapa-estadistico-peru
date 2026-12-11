# Realignment (2021→2026) — Design Report

Status: design proposal. Author: architecture pass, 2026-06-05.
Scope: how to fix and re-home the "Cambio de bloque / Bloc shift" feature, and
whether to extend it into a correlational analysis of *what predicts switching*.

---

## 1. Confirmed root cause of the "Sin datos" choropleth

The bloc-shift map mode is all-NaN. The color column is built in three identical
branches of `main()` (`app.py` lines 2904-2918, 2968-2982, 3004-3018):

```python
color_col = f"_bloc_shift_{bloc_key}"
plot_df[color_col] = (
    plot_df.get(f"r1_2026_{bloc_key}_pct", pd.Series(np.nan, index=plot_df.index))
    - plot_df.get(f"r1_2021_{bloc_key}_pct", pd.Series(np.nan, index=plot_df.index))
)
```

The subtraction needs **both** `r1_2026_{bloc}_pct` and `r1_2021_{bloc}_pct` on the
same row. But the two loaders each attach only one era's bloc columns:

- `load_data()` (line 1126): `df = _add_bloc_columns(df, BLOCS_2021, "r1_2021")`
  — produces only `r1_2021_*` columns.
- `load_data_2026()` (line 1237): `df = _add_bloc_columns(df, BLOCS_2026, "r1_2026")`
  — produces only `r1_2026_*` columns.

`main()` selects exactly one of these dataframes by year (lines 2618-2619). So
whichever df is active, `plot_df.get(...)` for the *other* era returns the
all-NaN fallback Series, and the difference is NaN everywhere → every district
renders as `NODATA_COLOR` / "Sin datos".

The Sankey is unaffected because `show_bloc_sankey()` (line 2470) independently
calls **both** `load_data()` and `load_data_2026()` and merges them on INEI
`ubigeo` (lines 2478-2507). That merge is the missing piece the choropleth never
got. Note `_SUM_COLS_BLOCS` (lines 1315-1319) already anticipates both eras'
bloc-vote columns coexisting at province/dept aggregation — but no code path
ever produces a df where they do.

**Conclusion: the defect is exactly as described.** The bloc-shift choropleth
cannot work inside the single-election Map tab without a merged dataframe.

---

## 2. Recommendation: phased A, then optionally B

**Do Option A first (separate "Realineamiento / Realignment" tab), then treat
Option B as an incremental add-on inside that same tab.**

Reasoning grounded in the code:

- Realignment is intrinsically a two-election object. The Map tab's controls
  (`election_year`, `vuelta`/round, `candidate`, `bivariate`, `single_layer`)
  are all single-election concepts wired through `main()`. Bolting a two-era
  diff onto that tab forces awkward special-casing in three separate color
  branches (which is exactly where the bug lives today). A dedicated tab with
  its own merged dataframe removes all that conditional cruft.
- The merge already exists and is proven inside `show_bloc_sankey()`. Promoting
  it to a cached `load_realignment_data()` is cheap and low-risk — it reuses the
  same RENIEC→INEI remap and dedup logic both loaders already contain.
- The correlational analysis (B) is *also* a two-election object (its dependent
  variable is the swing), so it naturally belongs in the same tab on top of the
  same merged df. Building A first gives B its data substrate for free.
- B reuses `show_scatter`'s FWL/partial-regression machinery almost verbatim;
  the only new work is registering swing columns as Y-options and passing the
  merged df. So B is a small marginal cost *after* A — but it is not free
  (statsmodels/logit, caveats), so phasing keeps A shippable on its own.

---

## 3. Implementation plan — Option A

### 3.1 New cached loader `load_realignment_data()`

Add a `@st.cache_data` function that produces one district-level dataframe with
both eras' bloc columns plus all covariates. Mirror the existing pattern:

1. Call `load_data()` and `load_data_2026()` (both cached — no extra IO). Take
   `levels21["distrito"]["df"]` and `levels26["distrito"]["df"]`. These already
   carry the RENIEC→INEI remap (lines 1028, 1181) and, for 2026, the dedup on
   INEI ubigeo (lines 1185-1188). **The merge must key on INEI `ubigeo`** so it
   inherits both.
2. From df21 keep: `ubigeo`, `_label`, `DEPARTAMENTO/PROVINCIA/DISTRITO`,
   `total_pop`, all covariate columns (census/conflict/LR — they live on df21
   already), `r1_winner` (2021), and every `r1_2021_{bloc}_pct` /
   `r1_2021_{bloc}_votes` / `r1_2021_total_valid`.
3. From df26 keep: `ubigeo`, `r1_winner` (2026), and every `r1_2026_{bloc}_pct`
   / `r1_2026_{bloc}_votes` / `r1_2026_total_valid`. Do **not** re-pull covariates
   from df26 (identical census join) to avoid `_x/_y` suffix collisions —
   covariates come from df21 only.
4. Merge `how="inner"` on `ubigeo` (inner = only districts present in both eras,
   matching the Sankey's `dropna` semantics; ~1,100 matched districts per the
   METHODOLOGY Lima/Callao coverage caveat).
5. Compute deltas for every bloc: `delta_{bloc} = r1_2026_{bloc}_pct − r1_2021_{bloc}_pct`.
   Also compute convenience aggregates: `delta_right` (its headline), and a
   `swing_lr = (r1_2026_right_pct − r1_2026_left_pct) − (r1_2021_right_pct − r1_2021_left_pct)`
   net left↔right swing. Optionally a binary `flipped_to_right` (winner bloc
   2021 in {left,center_left} and 2026 winner bloc in {center_right,right}).
6. Return the single df (optionally with province/dept aggregations built via
   `aggregate_to_level`, which already knows the bloc-vote sum columns through
   `_SUM_COLS_BLOCS` — recompute the pct/deltas after aggregation to avoid
   Simpson's paradox, consistent with METHODOLOGY §4).

Effort: **small-to-medium.** It is mostly a lift of the Sankey's merge plus the
delta arithmetic.

### 3.2 Tab wiring into the radio navigator + i18n

The navigator is a keyed `st.radio` over `TAB_LABELS` (line 3052). Add a fourth
label and branch:

```python
TAB_LABELS = [t("tab_map"), t("tab_realign"), t("tab_corr"), t("tab_data")]
...
elif active_view == t("tab_realign"):
    show_realignment(...)
```

Important: the realignment tab must NOT depend on the year-selected `df`/`levels`
that `main()` computed at the top. It loads its own merged df. Place the tab so
it works regardless of `election_year`.

New `STRINGS` keys needed:
- `tab_realign` — "🔀 Realineamiento" / "🔀 Realignment"
- `realign_title`, `realign_intro` (explain 2021→2026, two-era nature)
- `realign_bloc_select` (reuse existing `bloc_select` / `bloc_note` if suitable)
- `realign_delta_label` — reuse `bloc_shift_of` ("Cambio en {bloc} (pp)")
- `realign_net_swing` — "Swing neto izquierda↔derecha (pp)"
- For B (§4): `realign_corr_title`, `realign_outcome`, `realign_method`,
  `flipped_to_right`, plus small-n/ecological caveat strings.

Most map/legend/colorbar strings already exist and can be reused.

### 3.3 Choropleth inside the new tab

- **Color column:** a per-bloc delta selector (reuse the `BLOC_ORDER` selectbox
  from lines 2695-2705) coloring by `delta_{bloc_key}`; default to `delta_right`
  as the headline "realignment to the right" view. Offer `swing_lr` as an
  alternative net measure.
- **Colorscale:** keep the existing diverging scale the bug-branch already
  defines: `[[0.0,"#C1121F"],[0.5,"#f5f5f5"],[1.0,"#2A9D8F"]]` with
  `range_color = [-abs_max, abs_max]`, `abs_max = delta.abs().quantile(0.97)`.
  Symmetric around zero so green=grew, red=shrank, white=no change.
- **Reuse `build_map(...)`** (line 1625) unchanged — it is colorscale-agnostic.
  Bubbles work too (`total_pop` is carried).
- **Click-to-detail:** the Map tab uses `st.plotly_chart(..., on_select="rerun",
  selection_mode="points")` (lines 3151, 3189) wired to a detail panel that is
  deeply 2021-R2-specific (Castillo/Fujimori, census panel). I recommend
  **dropping click-detail in v1 of the realignment tab** and relying on hover
  (show both eras' bloc pct + delta in `hover_extra`). A realignment-specific
  detail panel (showing the full 5-bloc 2021 vs 2026 breakdown for a district)
  is a nice v2 but not required. Dropping it avoids re-plumbing the selection
  state machinery (`clear_selection_*` counter, lines 1908-1929).
- **Sankeys:** move the existing `show_bloc_sankey()` call here (it already
  renders both Sankeys, including the >10pp clean-winner one). It currently
  loads its own data; it can keep doing so, or be refactored to take the merged
  df. Low priority.

Effort A total: **medium.** New loader (small) + new `show_realignment` view that
is largely copy-reuse of one color branch + `build_map` + the existing Sankey.

---

## 4. Implementation plan — Option B (correlates of switching)

### 4.1 Covariate columns available (verified from CSV headers)

Census (`census_master_distrito.csv`): `altitude`, `pob_densidad_2020`,
`pct_pobreza_total`, `pct_pobreza_extrema`, `idh_2019`,
`indice_vulnerabilidad_alimentaria`, `pct_quechua`, `pct_aimara`,
`pct_indigenous_total`, `pct_castellano`, `pct_rural`, `pct_urbano`,
`pct_sin_nivel`, `pct_primaria_o_menos`, `pct_secundaria`,
`pct_superior_cualquiera`, `pct_univ_completa` (+ derived `pct_superior`,
`pct_hasta_secundaria`).

Conflict (`conflict_distrito.csv`): `cvr_deaths`, `cvr_events`,
`cvr_guerr_8088`, `cvr_guerr_8900`, `cvr_state_8088`, `cvr_state_8900`,
`emergency_zone_1990`, `guerrilla_presence`, `marxist_vote_1980`,
`illiteracy_1972`, `population_1972_thousands`, `colonial_mita_zone`,
`prior_social_movements`.

Land reform (`land_reform_distrito.csv`): `landredist_pc`,
`landredist_pcprivate`, `landredist_pc_2`, `landdist_uncult_pc`,
`D_LRSurfaceArea50th`, `LRpercap_calweighted_log`, `prop_ha_ths`.

These are exactly the keys surfaced by `all_context_labels()` — so the existing
X-axis selector machinery already covers every covariate.

### 4.2 Outcome variable(s)

Primary (continuous): `delta_right` = right-bloc pct change 2021→2026 (pp). Also
expose `delta_left`, the per-bloc deltas, and the net `swing_lr`. Optional
binary: `flipped_to_right` (left/center-left winner in 2021 → center-right/right
winner in 2026) for a logistic view.

### 4.3 Method and presentation — reuse `show_scatter`'s FWL machinery

`show_scatter(df, level_key)` (line 2046) already provides: X = `all_context_labels()`,
Y = `election_labels()`, Pearson/Spearman, trimming, log1p, and Frisch-Waugh-Lovell
partial regression (the added-variable plot, lines 2086-2102, gated on
`statsmodels`). The cheapest B is:

1. Add the swing columns to a realignment-scoped Y-label dict (a parallel
   `REALIGN_VARS` mirroring `ELECTION_VARS`), and either (a) generalize
   `show_scatter` to accept an injected `df` + `y_labels` dict, or (b) clone it
   as `show_realignment_scatter(merged_df)`. Option (b) is safer — `show_scatter`
   has 2021-R2-specific bits (`r2_winner` as a color option, line 2105) that
   don't apply.
2. The FWL partial-regression view directly answers "what predicts swinging,
   holding rurality/poverty/etc. constant" — it is the OLS-coefficient view the
   user asked for, already implemented. Bivariate Pearson/Spearman of
   `delta_right` vs each covariate is also free.
3. A logistic regression on `flipped_to_right` is the only genuinely new
   statistical method. It needs statsmodels `Logit`. Defer to a v2 of B — the
   continuous-swing OLS/FWL view answers the same substantive question with code
   that already exists.

Effort B: **small** for the continuous-swing scatter reuse; **medium** if adding
a dedicated logistic-regression panel and presentation.

### 4.4 Methodological caveats to surface in the UI

- **Fragmented R1 winners (already-known issue).** A 2021 R1 "winner" that took
  ~15% in a split field is a weak label; the binary `flipped_to_right` inherits
  that noise. This is the exact problem the second Sankey (>10pp margin,
  `show_bloc_sankey` lines 2545-2566) was built to mitigate. For B, prefer the
  **continuous** bloc-pct deltas (no winner-take-all thresholding) as the main
  outcome, and offer a margin filter (>10pp in both eras) as a robustness toggle
  for any winner-based/binary analysis.
- **Small n / coverage.** Only ~1,100 districts match across eras (Lima/Callao
  RENIEC sub-codes drop out — METHODOLOGY §3d, §7). Reuse the existing
  `corr_few_warning` pattern; warn that province/dept levels have small n.
- **Ecological inference.** District-level covariate-to-swing correlations
  describe *places*, not voters; do not read them as individual behavior. The
  existing `quick_guide_body` already states "correlation ≠ causation"; add one
  ecological-fallacy sentence.

---

## 5. Effort summary

| Piece | Effort |
|---|---|
| `load_realignment_data()` (merge + deltas) | Small |
| Realignment tab wiring + i18n keys | Small |
| Bloc-delta choropleth (reuse build_map + diverging scale) | Small-Medium |
| Move/keep both Sankeys in the tab | Small |
| (B) Continuous-swing scatter via FWL reuse | Small |
| (B) Logistic `flipped_to_right` + presentation | Medium |
| Realignment-specific click-detail panel (optional v2) | Medium |

Option A alone: **medium**. A + continuous-swing B: **medium**. Full B with
logistic regression and detail panel: **large**.

---

## 6. Open questions for the user

1. **Inner vs left join.** Restrict to the ~1,100 districts present in both eras
   (clean) or attempt the RENIEC→INEI Lima/Callao crosswalk (METHODOLOGY §7) to
   recover ~980 more? The latter is a separate data-pipeline project.
2. **Headline outcome.** Is the primary story "right-bloc growth" (`delta_right`),
   net left↔right swing (`swing_lr`), or per-bloc selectable? Default proposed:
   selectable, defaulting to `delta_right`.
3. **5-bloc vs 3-bloc.** The choropleth can use all 5 `BLOC_ORDER` buckets; the
   Sankeys collapse to 3 (`_to3`). Keep that asymmetry or unify?
4. **Binary flip analysis.** Include the logistic `flipped_to_right` view in v1,
   or ship continuous-swing only and defer logit?
5. **Click-detail.** Acceptable to drop click-to-detail on the realignment map
   (hover only) for v1?
6. **Year selector interaction.** Should selecting the Realignment tab hide/ignore
   the sidebar `election_year` control, since it spans both? (Recommended: yes,
   visually disable single-election sidebar controls while this tab is active.)
