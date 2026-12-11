# Twins in Castillo's strongholds: who moved toward Keiko, and why?

*Analysis of 2026-12-11. Script: `scripts/analysis_twins.py`. Data: `docs/twins_castillo90_*.csv`.*

## Summary

- **Subset.** 249 districts where Castillo won more than 90% of the 2021 runoff (votes cast in Peru). **95% of them moved toward Keiko Fujimori** in 2026, by +6.4 points on average (runoff margin, left − Fujimori, 2021 minus 2026).
- **Twins.** Matching on the 2021 margin, poverty, population, rurality, education and main language gives **48 sets of look-alike districts (118 districts)**. Within those sets the shift still varies by ±3.3 points, against ±4.4 overall: structure explains only part of it.
- **Divergent pairs.** Of 98 within-set pairs, **28 differ by more than twice what chance alone would produce**, with gaps of up to 23 points.
- **No factor clears the bar.** None of the 10 factors chosen in advance clearly explains which twin moved more. **REINFO** points the same way as nationally (more registration, less movement toward Keiko) but is weak here (best p = 0.012; the bar for 10 tests is p < 0.005). Land reform is significant in only one of two versions, so it's fragile.
- **Department trends matter somewhat.** Half of the divergent pairs cross departments. Their departments' average shifts point the same way 79% of the time but account for only ~3 of the ~11 points of gap.
- **Castillo's home province.** Three of the five largest shifts are in **Chota (Cajamarca)**, Castillo's home province: Anguía +29, Choropampa +24, Tacabamba +23. That looks like a hometown bonus in 2021 that Sánchez didn't inherit. The other two are in **Huari (Áncash)**: Ponto +25, Rapayan +22.

## Question and design

Among Castillo's strongest districts, which ones look alike but moved differently between the 2021 and 2026 runoffs, and what sets apart the ones that moved more toward Fujimori?

**Outcome.** Shift toward Fujimori = runoff margin (left − Fujimori) in 2021 minus 2026, in points. The left is Castillo in 2021 and Sánchez in 2026. Positive = moved toward Fujimori, the same as her share rising.

**Matching** (coarsened exact matching). Districts are twins if they fall in the same bin on all of:

| Variable | Bins |
|---|---|
| 2021 runoff margin | 5-point bins (80–85, 85–90, 90–95, 95–100) |
| Poverty (2017) | 10-point bins |
| Population (2017, log) | terciles within the subset |
| Rural share | terciles |
| Any higher education | terciles |
| Main mother tongue | Quechua / Aimara / Spanish / Amazonian |

Bins were chosen for coverage only, before looking at the outcome. A 5-point poverty grid left just 13% of districts with a twin; this one gives 47%. Region, department and altitude are **not** used for matching.

**Chance noise.** Small districts swing more by chance. Treating each runoff as a binomial draw of its valid votes gives a rough noise level for each district's shift: median 1.5 points in this subset, up to 5.7 in the smallest districts. A pair's gap counts as **divergent** if it exceeds twice the pair's combined noise. This is a heuristic benchmark, not a sampling model of real elections.

**Factors compared**, fixed before looking at results:

1. REINFO registrations per 1,000 inhabitants, log(1+x)
2. Any REINFO registration
3. CVR deaths, log(1+count)
4. Emergency zone in 1990
5. Land reform per capita (log, calorie-weighted)
6. Castillo, 2021 first round (%)
7. Sánchez, 2026 first round (%)
8. Change in runoff valid votes 2021 → 2026 (%)
9. Change in runoff blank + null share (points)
10. Altitude of the district capital

Items 3–5 are on 1975 district boundaries: districts created later carry their parent's values, and are missing when the parent has no data in the source (28 of the 249 districts for CVR deaths; see `METHODOLOGY.md` §3e). Items 7–9 describe the 2026 election itself, so they show *how* a shift happened rather than *why*.

**Tests.**
- *Main:* shift regressed on one factor at a time, comparing only districts within the same matched set (set fixed effects). Weighted by 1/noise² so tiny districts count less; standard errors clustered by set.
- *Check:* the same without weights, and a nearest-neighbor version where every district is paired with its closest same-language twin on the matching variables (keeping the best-matched 75% of pairs).
- With 10 factors, **p < 0.005** (Bonferroni) is the bar.

## Results

### Factors

Effect = change in the shift toward Fujimori (points) for one standard deviation more of the factor.

| Factor | Matched sets, weighted | p | Unweighted | p | Nearest neighbor | p |
|---|---|---|---|---|---|---|
| REINFO per 1,000 (log) | −0.42 | 0.30 | −0.77 | 0.25 | −0.77 | 0.012 |
| Any REINFO | −0.19 | 0.60 | −0.03 | 0.97 | −0.24 | 0.47 |
| CVR deaths (log) | −0.07 | 0.89 | −0.30 | 0.60 | −0.54 | 0.11 |
| Emergency zone 1990 | −0.37 | 0.49 | −1.21 | 0.22 | −0.33 | 0.38 |
| Land reform per capita | +0.26 | 0.37 | +0.40 | <0.001 | +0.06 | 0.37 |
| Castillo R1 2021 | −0.46 | 0.62 | −1.50 | 0.24 | −0.32 | 0.40 |
| Sánchez R1 2026 | −0.48 | 0.46 | −0.84 | 0.53 | +0.05 | 0.90 |
| Change in valid votes | −0.13 | 0.69 | +0.12 | 0.85 | −0.05 | 0.88 |
| Change in blank + null | +0.49 | 0.47 | −0.03 | 0.97 | +0.22 | 0.50 |
| Altitude | +0.25 | 0.75 | +0.98 | 0.38 | +0.15 | 0.72 |

A factor can only be compared in sets where it varies: REINFO per 1,000 uses 39 sets, CVR deaths 31, any REINFO 27, land reform 24, emergency zone 17; the rest use all 48.

**Reading:**
- **REINFO** has the same sign in all three versions and matches the national pattern (within provinces nationally: about −1 point per log unit, p = 0.001). It is small here, and only the nearest-neighbor version gets close to the bar. The national association doesn't clearly hold up *inside* Castillo's strongholds.
- **Land reform** is significant only unweighted, and goes away once small, noisy districts are down-weighted or in nearest-neighbor pairs. Treat it as a lead, not a finding.
- Nothing else is distinguishable from zero.

### Most divergent twins

| Set | Moved more toward Fujimori | Shift | Moved less | Shift | Gap | × noise | Same dept. |
|---|---|---|---|---|---|---|---|
| 42 | Huasmín · Celendín · Cajamarca | +11.6 | Sallique · Jaén · Cajamarca | −0.6 | 12.2 | 6.9 | yes |
| 4 | Rapayan · Huari · Áncash | +22.0 | Yanahuaya · Sandia · Puno | +0.5 | 21.4 | 5.3 | no |
| 41 | Vinchos · Huamanga · Ayacucho | +12.7 | Colquepata · Paucartambo · Cusco | +5.9 | 6.8 | 5.2 | no |
| 12 | Ponto · Huari · Áncash | +24.7 | Pampamarca · Yarowilca · Huánuco | +4.8 | 19.9 | 5.0 | no |
| 18 | Santa Rosa · Melgar · Puno | +9.5 | Putina · San Antonio de Putina · Puno | +1.3 | 8.2 | 4.9 | yes |
| 12 | Ponto · Huari · Áncash | +24.7 | Santa Rosa · Grau · Apurímac | +1.5 | 23.3 | 4.9 | no |
| 8 | Cabanillas · San Román · Puno | +12.6 | José Domingo Choquehuanca · Azángaro · Puno | +2.0 | 10.6 | 4.7 | yes |
| 8 | Cabanillas · San Román · Puno | +12.6 | Chuquibambilla · Grau · Apurímac | +1.8 | 10.8 | 4.6 | no |
| 6 | Paccaritambo · Paruro · Cusco | +14.8 | Pampamarca · La Unión · Arequipa | −1.3 | 16.1 | 4.0 | no |
| 4 | Rapayan · Huari · Áncash | +22.0 | Acos · Acomayo · Cusco | +5.2 | 16.7 | 4.0 | no |
| 18 | Santa Rosa · Melgar · Puno | +9.5 | Crucero · Carabaya · Puno | +2.1 | 7.4 | 4.0 | yes |
| 19 | Chuschi · Cangallo · Ayacucho | +7.5 | Paucartambo · Paucartambo · Cusco | +1.0 | 6.5 | 3.7 | no |

All 98 pairs are in `docs/twins_castillo90_pairs.csv`.

### Castillo's home province

The five largest shifts in the subset are Anguía (+29.0), Ponto (+24.7), Choropampa (+24.4), Tacabamba (+22.9) and Rapayan (+22.0). Anguía, Choropampa and Tacabamba are in **Chota province, Cajamarca**, where Castillo is from (Puña, in Tacabamba district). Losing a native son from the ballot is a straightforward explanation for those three, and it accounts for much of Cajamarca's high department average below. It isn't one of the pre-specified factors; it was spotted afterwards.

### Department trends

Region isn't matched, so cross-department pairs mix local differences with regional ones. Average shift in the subset by department (departments with 5+ districts): Moquegua +3.6, Apurímac +3.8, Ayacucho +4.8, Puno +5.2, Arequipa +6.3, Cusco +6.5, Tacna +8.4, Huancavelica +9.1, Huánuco +9.8, **Cajamarca +15.2**. Among the 14 cross-department divergent pairs, the department averages point the same way in 79% of cases, but explain only ~3.2 of the 11.1-point mean gap.

### Profiles of the top pairs

\* = 1975-boundary data (copied from the parent district where imputed; "no data" where the parent has none).

**Huasmín vs. Sallique (Cajamarca)**: near-identical, poor (76%), rural, Spanish-speaking, both 86.5-point Castillo margins in 2021.

| | Huasmín | Sallique |
|---|---|---|
| Shift toward Fujimori | +11.6 | −0.6 |
| Left margin 2021 → 2026 | 86.7 → 75.1 | 86.4 → 87.0 |
| Valid votes 2021 / 2026 | 5,166 / 4,767 | 2,874 / 2,857 |
| Castillo R1 2021 / Sánchez R1 2026 | 64.8% / 73.8% | 56.7% / 74.6% |
| REINFO registrations | 4 | 2 |
| Land reform pc (log)\* | 2.20 | 0.00 |
| Altitude | 2,543 m | 1,701 m |

Huasmín lost 8% of its valid votes; Sallique held steady.

**Rapayan (Huari, Áncash) vs. Yanahuaya (Sandia, Puno)**: small Quechua districts, ~33% poverty, ~83-point margins in 2021.

| | Rapayan | Yanahuaya |
|---|---|---|
| Shift toward Fujimori | +22.0 | +0.5 |
| Left margin 2021 → 2026 | 84.3 → 62.3 | 82.3 → 81.8 |
| Valid votes 2021 / 2026 | 801 / 769 | 1,303 / 1,429 |
| Castillo R1 2021 / Sánchez R1 2026 | 47.1% / 53.9% | 60.4% / 36.8% |
| REINFO registrations (per 1,000) | 2 (1.4) | 118 (61.0) |
| Altitude | 3,233 m | 1,419 m |

The heavy-mining district barely moved; the one with almost no mining moved 22 points.

**Vinchos (Ayacucho) vs. Colquepata (Cusco)**: large, poor, rural, ~97% Quechua, ~88-point margins.

| | Vinchos | Colquepata |
|---|---|---|
| Shift toward Fujimori | +12.7 | +5.9 |
| Valid votes 2026 | 9,944 | 5,453 |
| CVR deaths\* / emergency zone 1990\* | 238 / yes | no data |
| Castillo R1 2021 / Sánchez R1 2026 | 66.4% / 50.0% | 62.9% / 50.5% |
| REINFO registrations | 1 | 5 |

Vinchos was hit hard by the armed conflict; Colquepata's 1975 parent district has no conflict data, so the pair can't be compared on it. Across all sets CVR deaths show no consistent pattern.

**Ponto (Huari, Áncash) vs. Pampamarca (Huánuco) and Santa Rosa (Grau, Apurímac)**:

| | Ponto | Pampamarca | Santa Rosa (Grau) |
|---|---|---|---|
| Shift toward Fujimori | +24.7 | +4.8 | +1.5 |
| Left margin 2021 → 2026 | 80.9 → 56.2 | 82.4 → 77.6 | 83.8 → 82.3 |
| Castillo R1 2021 | 39.7% | 62.5% | 67.7% |
| Sánchez R1 2026 | 36.8% | 59.1% | 71.8% |
| REINFO registrations | 0 | 4 | 3 |

Ponto and Rapayan are both in **Huari province (Áncash)** and are among the five largest shifts in the subset (+25 and +22). Something local in Huari looks worth checking.

**Santa Rosa (Melgar) vs. Putina (San Antonio de Putina), both Puno**: Quechua highland districts at ~4,000 m with ~84-point margins.

| | Santa Rosa | Putina |
|---|---|---|
| Shift toward Fujimori | +9.5 | +1.3 |
| Rural / higher education | 50% / 14.9% | 27% / 11.5% |
| Castillo R1 2021 / Sánchez R1 2026 | 53.6% / 22.3% | 63.2% / 32.7% |
| Blank + null change | +1.9 pts | +0.1 pts |

**No consistent pattern across these pairs.** In 3 of the 5 profiles the district that moved more toward Fujimori had a weaker Castillo first round in 2021 (Ponto 40% vs. 63–68%; Rapayan 47% vs. 60%; Santa Rosa 54% vs. 63%), but in the other 2 it was stronger (Huasmín 65% vs. 57%; Vinchos 66% vs. 63%). Across all 48 sets the Castillo-R1 effect is not significant (p = 0.24–0.62).

## Caveats

- **These are comparisons between places, not between voters.** Nothing here shows why individual voters changed. Matching narrows comparisons; it doesn't make them causal.
- **Small sample.** 118 matched districts in 48 sets; effects of ~1 point per SD can't be detected reliably at this size.
- **Coarse matching.** Twins share bins, not exact values (e.g. poverty 40% and 49.9% can be twins).
- **REINFO** counts where a mining operation is declared, not where miners live or vote.
- **CVR and land-reform values** are on 1975 boundaries; for districts created later they're the parent's values, or missing where the parent isn't in the source. An earlier version of this report (same day) counted those as zeros; correcting it changed the CVR and emergency-zone rows above but none of the conclusions.
- **Noise** uses a binomial benchmark; real vote counts don't come from random sampling, so treat "× noise" as a yardstick.

### Later checks (added after the all-district run, not pre-specified)

- **Chota** (Castillo's home province, added as an 11th factor before the all-district run): no Chota district has a twin in this subset, so it can't be tested here.
- **Department-adjusted** (shift minus its department's average): nothing clears the bar. REINFO per 1,000 is −0.63 weighted (p = 0.44) and −0.68 unweighted (p = 0.33). Land reform's unweighted result flips sign (−0.25, p = 0.005), more evidence that it's fragile.
- **Without the most-REINFO districts**: REINFO stays near zero (−0.05 to −0.35 per SD without the top 3 or top 10).

The factors file `docs/twins_castillo90_factors.csv` has all versions.

## Possible next steps

1. ~~Run the same design on **all districts**~~: done for districts with 10,000+ people, see `docs/TWINS_POP10K.md`. Other strongholds (e.g. Castillo 70–90%) remain.
2. A **within-department** version (match + same department), to separate local from regional dynamics.
3. **Huari (Áncash)** as a case study, and **Chota (Cajamarca)** as a check on the hometown explanation (e.g. compare Chota with neighboring provinces).
4. ~~Add a **Chota / hometown** indicator~~: added, but only one Chota district has a twin in either run, so it can't be tested this way.

## Reproduce

```bash
python scripts/analysis_twins.py 90
```

The argument is Castillo's 2021 runoff threshold (%). It writes `docs/twins_castillo{T}_districts.csv` (every district, its matched set and factors), `_pairs.csv` (every within-set pair) and `_factors.csv` (the factor table). It uses the app's own loaders, so its numbers match the app.
