# Twins among Peru's larger districts: who moved toward Keiko, and why?

*Analysis of 2026-12-11. Script: `scripts/analysis_twins.py`. Data: `docs/twins_all_pop10k_*.csv`. Companion to `docs/TWINS_CASTILLO90.md` (same design, run on Castillo's strongholds).*

## Summary

- **Subset.** All 466 districts with at least 10,000 inhabitants (2017 census), whoever won them in 2021. On average they moved **+2.3 points toward Keiko Fujimori** between the 2021 and 2026 runoffs; 64% moved her way.
- **Twins.** Matching on the 2021 margin, poverty, population, rurality, education and main language gives **84 sets of look-alike districts (231 districts)**. Within those sets the shift varies by ±3.9 points, against ±7.1 overall: twins differ about half as much as districts in general.
- **Divergent pairs.** 181 of the 273 within-set pairs differ by more than twice what chance alone would produce. These districts are large, so chance is small (median ±1.1 points) and most real gaps clear it.
- **REINFO is the strongest finding, but it rests on the heaviest-mining districts.** Among twins, the district with more REINFO mining registrations per person moved **less** toward Keiko: about −1.8 points per standard deviation. It's negative in all five versions of the test, clears the multiple-testing bar in four, survives removing each department's average shift, and matches the national pattern. But it's carried by a few districts with very high registration (Quiruvilca, Parcoy, Tayabamba, Vista Alegre, Marcona...), which moved left or barely moved. Without the 3 highest it loses significance (p = 0.07–0.12, similar size); without the 10 highest it shrinks. Read it as "heavy-mining districts moved less toward Keiko than their twins", not as a gradient across all districts.
- **Turnout change points the same way, more weakly.** Twins whose valid votes fell (or grew less) moved more toward Keiko (−1.1 to −1.9 points per SD; p = 0.002–0.03). This describes *how* a shift happened more than *why*.
- **CVR deaths and "any REINFO" look significant at first but are regional.** Both fade once department averages are removed.
- **Chota can't be tested here.** Only one Chota district, Lajas, has a twin, and that twin moved even more (José Sabogal, San Marcos, +29).

## Design

Same as `TWINS_CASTILLO90.md`, with these differences:

| | Castillo-90% run | This run |
|---|---|---|
| Districts | Castillo > 90% in the 2021 runoff (249) | Population ≥ 10,000 (466) |
| 2021 margin bins | 5 points | **10 points** (margins here run from −76 to +94) |
| Coverage (districts with a twin) | 47% | 50% |
| Factors | 10 | 11: the same 10 plus **Chota province** (Castillo's home), added before this run |
| Department check | — | added: see below |

**Matching** (coarsened exact matching): same bin on 2021 runoff margin (10-point bins), poverty (10-point bins), population, rural share and higher education (thirds within the subset), and main mother tongue. Bins were chosen for coverage only, before looking at the outcome: a 5-point margin grid gave 33% coverage, the grid used gives 50%. Region, department and altitude are **not** used for matching.

**Outcome.** Shift toward Fujimori = runoff margin (left − Fujimori) in 2021 minus 2026, in points. The left is Castillo in 2021 and Sánchez in 2026. Negative = moved toward the left.

**Tests.** One factor at a time:
- *Within sets*, weighted by 1/noise² and unweighted: shift on the factor, comparing only districts in the same matched set, standard errors clustered by set.
- *Department-adjusted* (a check added after the first runs, not pre-specified): the same, on the shift minus its department's average shift (all districts in the dataset, unweighted). Region isn't matched, so this removes department-wide trends, e.g. Piura and La Libertad moving left while Cusco and Cajamarca moved right.
- *Nearest neighbor*: every district paired with its closest same-language twin on the matching variables (best-matched 75% of pairs).
- With 11 factors the Bonferroni bar is **p < 0.0045**.

## Results

### Factors

Effect = change in the shift toward Fujimori (points) for one standard deviation more of the factor. **Bold** = clears p < 0.0045.

| Factor | Within sets, weighted (p) | Unweighted (p) | Dept-adjusted, weighted (p) | Dept-adjusted, unweighted (p) | Nearest neighbor (p) |
|---|---|---|---|---|---|
| **REINFO per 1,000 (log)** | −1.77 (0.010) | **−2.06 (0.0006)** | **−1.62 (0.003)** | **−1.92 (0.0002)** | **−1.78 (<0.0001)** |
| Any REINFO | **−0.83 (0.0002)** | −1.06 (0.023) | −0.13 (0.72) | −0.82 (0.094) | −0.96 (0.005) |
| CVR deaths (log) | +1.26 (0.007) | +1.07 (0.023) | +0.87 (0.13) | +0.93 (0.18) | +0.89 (0.058) |
| Emergency zone 1990 | −0.18 (0.62) | −0.12 (0.84) | −0.20 (0.76) | +0.15 (0.82) | −0.12 (0.82) |
| Land reform per capita | −0.28 (0.67) | −0.82 (0.12) | +0.21 (0.84) | −0.83 (0.27) | −0.56 (0.089) |
| Castillo R1 2021 | −0.88 (0.66) | −1.42 (0.62) | +1.86 (0.34) | −0.50 (0.82) | **+3.16 (0.003)** |
| Sánchez R1 2026 | −2.88 (0.21) | −5.76 (0.016) | −0.75 (0.77) | −4.41 (0.077) | −1.73 (0.13) |
| Change in valid votes | −1.46 (0.016) | **−1.94 (0.002)** | −1.42 (0.029) | −1.87 (0.007) | −1.06 (0.022) |
| Change in blank + null | −0.09 (0.86) | +0.96 (0.18) | +0.10 (0.87) | +0.99 (0.18) | **+1.57 (0.0003)** |
| Altitude | +2.13 (0.015) | +0.37 (0.84) | +1.63 (0.15) | −0.04 (0.98) | +2.05 (0.023) |
| Chota province | — | — | — | — | — |

A factor is compared only in sets where it varies: REINFO per 1,000 uses 70 sets, CVR deaths 55, any REINFO 47, land reform 45, emergency zone 28, the rest all 84. Chota varies in only one set, too few to test.

**Reading:**
- **REINFO per 1,000** is the only factor with the same sign and similar size in every version, including after removing department trends. One standard deviation is 0.48 on the log scale, roughly the step from no registrations to 0.6 per 1,000 inhabitants (the median district here has 0.04). The national within-province estimate was about −1 point per log unit (p = 0.001); here it's −3.4 to −4.3 per log unit, with wide uncertainty.
  - *Check (not pre-specified): without the districts with the most REINFO per person.* Dropping the top 3 (Quiruvilca, Paucartambo, Parcoy) keeps the size (−2.0 weighted, −2.2 unweighted per SD) but loses significance (p = 0.07, 0.12). Dropping the top 10 (adding Livitaca, Huarmey, Tayabamba, Vista Alegre, Marcona, Ocongate, La Oroya) gives −1.5 weighted (p = 0.22) and −0.1 unweighted (p = 0.95). The association comes from districts where mining registration is very high; among the rest there's no clear gradient.
- **Any REINFO** (yes/no) is strong within sets but goes away after the department adjustment: districts with any registration are concentrated in departments that moved less toward Keiko. The average shift is +2.3 points both with and without REINFO.
- **CVR deaths** point toward *more* movement to Keiko in conflict-hit districts, but weaken to p = 0.13–0.18 after the department adjustment. They are partly a regional pattern.
- **Change in valid votes** is consistent (p = 0.002–0.03 in all five versions; clears the bar once): twins that lost votes moved toward Keiko. Fewer voters on the left side turning out would produce this, but it's part of the same election, so it's a description, not an explanation.
- **Castillo R1 2021** and **blank + null change** clear the bar only in the nearest-neighbor version and flip or vanish elsewhere. Not robust.

### Department trends

Average shift toward Fujimori by department (all districts in the dataset): Piura −4.7, La Libertad −4.6, Callao −4.1, Tumbes −3.2, Apurímac −1.7, Ayacucho −1.5, Ucayali −1.4, Ica −0.8, Lima +0.7, Loreto +1.1, Arequipa +1.3, Moquegua +1.5, Lambayeque +2.8, San Martín +3.4, Madre de Dios +3.8, Huancavelica +4.0, Puno +4.6, Áncash +5.1, Junín +5.2, Tacna +6.0, Huánuco +7.7, Amazonas +7.9, Cusco +8.4, Cajamarca +8.8, **Pasco +9.3**.

133 of the 181 divergent pairs cross departments. Their departments' averages point the same way 74% of the time but account for only ~2.0 of the 6.5-point mean gap. Subtracting department averages barely changes the spread within sets (±3.9 either way).

### Most divergent twins

Ranked by the gap minus the chance range (twice the pair's combined noise). Population 2017 in parentheses.

| # | Moved more toward Fujimori | Shift | Twin | Shift | Gap | Chance | Beyond chance | Same dept. |
|---|---|---|---|---|---|---|---|---|
| 1 | Mazán · Maynas · Loreto (12K) | +20.1 | Sondorillo · Huancabamba · Piura (10K) | −11.1 | 31.1 | ±5.1 | **26.0** | no |
| 2 | Grocio Prado · Chincha · Ica (25K) | +8.6 | Vista Alegre · Nasca · Ica (20K) | −14.3 | 22.9 | ±3.5 | **19.5** | yes |
| 3 | Mi Perú · Callao (45K) | −2.2 | Sechura · Sechura · Piura (45K) | −20.1 | 17.9 | ±2.6 | **15.3** | no |
| 4 | Chinchao · Huánuco · Huánuco (13K) | +11.2 | Quiruvilca · Santiago de Chuco · La Libertad (12K) | −8.9 | 20.1 | ±5.2 | **14.9** | no |
| 5 | El Porvenir · Trujillo · La Libertad (190K) | −3.3 | Sechura · Sechura · Piura (45K) | −20.1 | 16.8 | ±2.1 | **14.7** | no |
| 6 | Lamas · Lamas · San Martín (14K) | +3.0 | La Huaca · Paita · Piura (13K) | −16.1 | 19.1 | ±4.5 | **14.5** | no |
| 7 | Indiana · Maynas · Loreto (10K) | +11.4 | Quiruvilca · Santiago de Chuco · La Libertad (12K) | −8.9 | 20.3 | ±5.8 | **14.5** | no |
| 8 | Mazán · Maynas · Loreto (12K) | +20.1 | Bellavista · Jaén · Cajamarca (15K) | +1.3 | 18.7 | ±4.6 | **14.2** | no |
| 9 | Masisea · Coronel Portillo · Ucayali (11K) | +7.3 | Tayabamba · Pataz · La Libertad (12K) | −11.4 | 18.7 | ±5.2 | **13.6** | no |
| 10 | Fernando Lores · Maynas · Loreto (14K) | +9.8 | Quiruvilca · Santiago de Chuco · La Libertad (12K) | −8.9 | 18.7 | ±5.4 | **13.4** | no |
| 11 | San Miguel · San Miguel · Cajamarca (13K) | +13.6 | Andoas · Datem del Marañón · Loreto (12K) | −5.9 | 19.5 | ±6.2 | **13.3** | no |
| 12 | Florencia de Mora · Trujillo · La Libertad (37K) | −4.7 | Sechura · Sechura · Piura (45K) | −20.1 | 15.4 | ±2.3 | **13.1** | no |
| 13 | Mollendo · Islay · Arequipa (24K) | +3.2 | Marcona · Nasca · Ica (16K) | −12.3 | 15.5 | ±3.5 | **12.0** | no |
| 14 | Cusco · Cusco · Cusco (115K) | +14.3 | Ilo · Ilo · Moquegua (66K) | +1.1 | 13.2 | ±1.6 | **11.6** | no |
| 15 | San Luis · Cañete · Lima (13K) | −0.1 | La Huaca · Paita · Piura (13K) | −16.1 | 16.0 | ±4.5 | **11.5** | no |
| 16 | Pólvora · Tocache · San Martín (10K) | +9.0 | Bajo Biavo · Bellavista · San Martín (13K) | −5.8 | 14.9 | ±4.8 | **10.0** | yes |
| 17 | Otuzco · Otuzco · La Libertad (24K) | −8.1 | Parcoy · Pataz · La Libertad (19K) | −22.1 | 14.0 | ±4.3 | **9.7** | yes |
| 18 | Virú · Virú · La Libertad (52K) | −2.4 | La Arena · Piura · Piura (39K) | −14.5 | 12.1 | ±2.6 | **9.5** | no |
| 19 | Santiago · Cusco · Cusco (95K) | +18.0 | Moquegua · Mariscal Nieto · Moquegua (66K) | +6.9 | 11.1 | ±1.7 | **9.4** | no |
| 20 | Cusco · Cusco · Cusco (115K) | +14.3 | Cerro Colorado · Arequipa · Arequipa (198K) | +3.7 | 10.6 | ±1.3 | **9.3** | no |

All 273 pairs are in `docs/twins_all_pop10k_pairs.csv`.

### Most divergent twins in the same department

Department-wide trends can't explain these.

| # | Moved more toward Fujimori | Shift | Twin | Shift | Gap | Chance | Beyond chance |
|---|---|---|---|---|---|---|---|
| 1 | Grocio Prado · Chincha · Ica (25K) | +8.6 | Vista Alegre · Nasca · Ica (20K) | −14.3 | 22.9 | ±3.5 | **19.5** |
| 2 | Pólvora · Tocache · San Martín (10K) | +9.0 | Bajo Biavo · Bellavista · San Martín (13K) | −5.8 | 14.9 | ±4.8 | **10.0** |
| 3 | Otuzco · Otuzco · La Libertad (24K) | −8.1 | Parcoy · Pataz · La Libertad (19K) | −22.1 | 14.0 | ±4.3 | **9.7** |
| 4 | Paita · Paita · Piura (88K) | −8.6 | Sechura · Sechura · Piura (45K) | −20.1 | 11.5 | ±2.2 | **9.3** |
| 5 | José Sabogal · San Marcos · Cajamarca (12K) | +29.2 | Lajas · Chota · Cajamarca (11K) | +19.1 | 10.1 | ±4.3 | **5.8** |
| 6 | San Luis · Lima · Lima (52K) | −3.2 | Jesús María · Lima · Lima (75K) | −10.2 | 7.0 | ±1.5 | **5.5** |
| 7 | Julcán · Julcán · La Libertad (12K) | +0.8 | Quiruvilca · Santiago de Chuco · La Libertad (12K) | −8.9 | 9.7 | ±5.4 | **4.4** |
| 8 | Yunguyo · Yunguyo · Puno (25K) | +11.4 | Ácora · Puno · Puno (23K) | +5.5 | 5.9 | ±1.9 | **4.0** |
| 9 | Mochumí · Lambayeque · Lambayeque (18K) | +8.5 | Pitipo · Ferreñafe · Lambayeque (20K) | +1.1 | 7.4 | ±3.7 | **3.6** |
| 10 | Pátapo · Chiclayo · Lambayeque (23K) | +11.2 | Pomalca · Chiclayo · Lambayeque (25K) | +4.5 | 6.7 | ±3.4 | **3.3** |

48 of the 181 divergent pairs are within one department.

### Patterns worth a closer look

These were spotted in the ranked lists, not tested.

- **Sechura (Piura)** moved 20 points toward the left, more than any of its four twins (Paita, Mi Perú, El Porvenir, Florencia de Mora, −2 to −9), and appears in three of the top 12 pairs.
- **Quiruvilca (La Libertad)** moved 9 points left and appears in three of the top 10 pairs. **Parcoy** and **Tayabamba** (both Pataz, La Libertad) moved −22 and −11. All three are among the heaviest REINFO districts here (232, 108 and 32 registrations; 4th, 10th and 16th per person), and they carry much of the REINFO result.
- **Cusco city's districts** (Cusco +14, Santiago +18, San Sebastián +15, San Jerónimo +13) moved far more toward Keiko than their urban twins in Arequipa, Moquegua, Tacna and Madre de Dios (+1 to +7).
- **Loreto's Maynas province**: its rural districts Mazán (+20), Indiana (+11) and Fernando Lores (+10) moved far more than its urban ones (Iquitos +1.5, Belén +4.2, Punchana +5.3) and more than most of their twins elsewhere (Sondorillo −11, Quiruvilca −9, Bellavista +1).
- **Chota.** Chota district (47K, +16.9) and Tacabamba (16K, +22.9) have no twin. Lajas (11K, +19.1) is twinned with José Sabogal (San Marcos, +29.2), which moved even more; so in Cajamarca a big shift isn't unique to Castillo's home province.

## Caveats

- **These are comparisons between places, not between voters.** Matching narrows comparisons; it doesn't make them causal.
- **"Beyond chance" is a weak filter here.** With 10,000+ inhabitants, chance noise is small, so most real gaps clear it. The ranking still orders pairs by how much of the gap is left after chance.
- **Region isn't matched** (by request). Cross-department pairs mix local and regional differences; the department-adjusted check is there for that reason, and it was added after the first runs.
- **Coarse matching.** Twins share bins, not exact values; 10-point margin bins are wider than in the Castillo-90% run.
- **REINFO** counts where a mining operation is declared, not where miners live or vote. The finding is an association between twins, driven by a few heavy-mining districts; those may differ from their twins in other ways the matching doesn't capture.
- **CVR and land-reform values** are on 1975 boundaries and missing where the 1975 district isn't in the source (`METHODOLOGY.md` §3e).
- **Population floor.** Districts under 10,000 people (about three quarters of all districts) are excluded, so this says little about small rural districts; the Castillo-90% run covers many of those.

## Reproduce

```bash
python scripts/analysis_twins.py all --min-pop 10000 --margin-bin 10
```

It writes `docs/twins_all_pop10k_districts.csv` (every district, its matched set and factors), `_pairs.csv` (every within-set pair) and `_factors.csv` (all five versions of the factor table). It uses the app's own loaders, so its numbers match the app.
