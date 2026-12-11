# Within-province analysis of the 2021 → 2026 runoff shift

Script: `scripts/analysis_within_province.py` (run 2026-12-11).
Outputs: `docs/within_province_factors.csv`, `docs/within_province_districts.csv`.

## Question

Which district traits go with moving toward Fujimori (or away from her) **compared
with the other districts of the same province**? Comparing within provinces holds
constant everything provincial: the regional trend, local politics, candidates, media.
This is the systematic version of the Maynas and Concepción tables.

## Design (fixed before running)

- **Outcome:** `shift_fp` = left − Fujimori runoff margin in 2021 (Castillo) minus the
  same in 2026 (Sánchez), in points. Positive = moved toward Fujimori.
- **Units:** 1,873 districts in 195 provinces (Purús, the only single-district province,
  drops out).
- **Models,** one factor at a time, factor scaled per SD over all districts:

  | Model | Weights | Fixed effects | Controls |
  |---|---|---|---|
  | main | 1/noise² | province | yes |
  | ols | none | province | yes |
  | noctrl | 1/noise² | province | no |
  | dept (comparison) | 1/noise² | department | yes |
  | trim 1% | as main, dropping the factor's 1% tails on each side | | |

  Controls are the twins' matching variables: 2021 margin, poverty, log population,
  rural %, higher education %, main mother tongue. SE clustered by province. Chance
  noise per district is the binomial noise from `analysis_twins.py`.
- **Factors:** the ten pre-specified twins factors (Chota drops out, since it is a whole
  province) plus two **exploratory** ones chosen after looking at cases: turnout change
  and Humala's 2021 first-round vote. Bonferroni bar over the twelve: p < 0.0042.
- **Pre-announced check:** REINFO without the 10 most-registered districts.

Data check: the app's 2021 runoff votes match the raw ONPE file in all 1,874 districts.
2021 registered voters and ballots cast come from that file (read with
`index_col=False`, because its rows end with `;`).

## How much of the shift is provincial

- Shift SD 8.7 points across districts; 6.2 points within provinces.
- Province explains 73% of the (vote-weighted) variance; department alone, 51%.
- Still, 648 of 1,873 districts (35%) differ from the rest of their province by more
  than 2× chance noise, against about 5% expected from chance. There is a lot of
  local variation that the factors below don't capture.

## Factors (pp of shift per SD; p in parentheses; * clears p < 0.0042)

| Factor | SD | main | ols | noctrl | dept FE | trim 1% |
|---|---|---|---|---|---|---|
| REINFO per 1k, log | 0.99 | **−0.75 (.003)\*** | −0.93 (.002)\* | −0.73 (.005) | −1.33 (.002)\* | −0.53 (.028) |
| Any REINFO | 0.50 | −0.17 (.090) | −0.14 (.49) | +0.39 (.16) | −0.42 (.001)\* | — |
| CVR deaths, log | 1.55 | −0.13 (.49) | −0.15 (.61) | +0.62 (.19) | −0.15 (.58) | −0.12 (.50) |
| Emergency zone 1990 | 0.50 | −0.80 (.41) | −0.11 (.86) | −1.52 (.20) | −1.12 (.11) | — |
| Land reform, log | 11.44 | −0.16 (.45) | −0.23 (.41) | −0.45 (.10) | +0.11 (.72) | −0.20 (.44) |
| Castillo R1 2021 % | 19.7 | −1.22 (.024) | −1.70 (.005) | +2.32 (.12) | −0.25 (.86) | −1.31 (.009) |
| Sánchez R1 2026 % | 17.4 | −4.98 (<.001)\* | −7.19 (<.001)\* | −0.83 (.16) | −5.45 (<.001)\* | −5.09 (<.001)\* |
| Valid-vote change % | 15.0 | −0.50 (.003)\* | −0.57 (.026) | −0.33 (.15) | −0.81 (<.001)\* | −0.39 (.014) |
| Blank+null change, pp | 1.65 | +0.56 (.009) | +0.76 (.005) | −0.16 (.85) | +1.05 (<.001)\* | +0.53 (.002)\* |
| Altitude, m | 1,387 | +0.34 (.53) | −0.07 (.93) | +0.65 (.49) | +1.88 (.008) | +0.24 (.66) |
| *Turnout change, pp* | 4.73 | +0.43 (.20) | +0.36 (.24) | −0.16 (.85) | +0.08 (.88) | +0.54 (.098) |
| *Humala R1 2021 %* | 5.85 | −0.23 (.59) | −0.67 (.15) | +0.38 (.51) | −0.53 (.12) | +0.05 (.87) |

Italics: exploratory.

**REINFO without the most-registered districts** (main / ols):
top 0: −0.75 (.003) / −0.93 (.002); top 3: −0.73 (.004) / −0.89 (.002);
top 10: −0.63 (.012) / −0.89 (.003).

## Follow-ups (exploratory, added after the table above)

Valid votes 2026/2021 = registered voters × turnout × valid share of ballots, so the log
of the change splits exactly into three parts:

| Part | SD (log ×100) | main | ols | noctrl | trim 1% |
|---|---|---|---|---|---|
| Registered-voter growth | 11.8 | −0.52 (.003) | −0.57 (.040) | −0.34 (.046) | −0.58 (<.001) |
| Turnout | 8.7 | +0.46 (.15) | +0.19 (.58) | +0.15 (.83) | +0.52 (.11) |
| Valid share of ballots | 1.8 | −0.56 (.009) | −0.76 (.006) | +0.15 (.86) | −0.52 (.003) |
| Amazonian mother tongue % | 7.3 | −0.91 (.032) | −0.73 (.10) | −0.77 (.011) | −0.33 (.12) |
| Registered voters per 2017 resident | 1.04 | −0.02 (.46) | −0.01 (.73) | −0.17 (.43) | −0.36 (.067) |

## Findings

1. **REINFO holds within provinces.** About −0.75 points of shift per log unit of
   registrations per 1,000 (a district with ~20 per 1,000 vs none: about 2.3 points less
   toward Fujimori). It clears the bar in the main and unweighted models and survives
   dropping the top 3; it weakens without the top 10 (main p .012, ols .003) or with the
   1% tails trimmed (p .028). Smaller than in the 10K+ twins run, but less dependent on
   the heaviest-mining districts.
2. **Humala's 2021 vote does not hold within provinces** (−0.23, p .59). The national
   pattern found from Mariscal Castilla came from where Humala voters live (region,
   poverty, language), not from Humala voting as such.
3. **Turnout change does not predict the shift within provinces** (+0.43, p .20). The
   Maynas pattern (turnout fell and the district moved toward Fujimori) is not general
   among neighboring districts.
4. **Valid-vote change does, through registration and blank/null votes, not turnout.**
   Districts whose registered voters grew faster than their neighbors' moved left
   relative to them; districts where blank and null votes rose moved toward Fujimori.
   Both are measured in the same elections, so they describe how the shift happened,
   not its causes. The registration result could reflect new young voters, people moving
   in, or people re-registering; the data can't tell. The migration proxy (registered
   voters per 2017 resident) shows no link.
5. **Sánchez's own first-round vote is the strongest correlate** (−5.0 per SD), but it is
   from the same election: with the same 2021 margin, districts where Sánchez had his
   own first-round vote kept the runoff. Castillo's 2021 first-round vote points the same
   way (−1.22, p .024) but doesn't clear the bar and vanishes with department instead of
   province fixed effects.
6. **Amazonian mother tongue is suggestive, not established** (−0.91 per SD, p .032; only
   13 majority-Amazonian districts, which on average moved 7.6 points left of the rest of
   their province).
7. **No within-province link** for CVR deaths, the 1990 emergency zone, land reform or
   altitude. Altitude has a link with department fixed effects (+1.88, p .008) that
   disappears within provinces, so it is a between-province pattern.

## Districts that broke most with the rest of their province

Gap = district shift minus the shift of the rest of its province (votes pooled); ranked
by |gap| − 2× noise. Full list in `docs/within_province_districts.csv`.

**Toward the left**

| District | Province (dept.) | Valid votes 2026 | Shift | Rest of province | Gap ± noise |
|---|---|---|---|---|---|
| Yaquerana | Requena (Loreto) | 740 | −45.1 | −2.9 | −42.2 ± 4.6 |
| Puerto Bermúdez | Oxapampa (Pasco) | 7,285 | −29.1 | +4.7 | −33.8 ± 1.8 |
| Pataz | Pataz (La Libertad) | 3,079 | −41.2 | −12.9 | −28.3 ± 2.6 |
| El Porvenir | Chincheros (Apurímac) | 901 | −27.3 | −0.2 | −27.1 ± 4.0 |
| Santa María de Chicmo | Andahuaylas (Apurímac) | 5,201 | −22.4 | −0.4 | −22.0 ± 1.7 |
| Mariscal Castilla | Concepción (Junín) | 913 | −17.1 | +9.6 | −26.7 ± 4.7 |
| Torres Causana | Maynas (Loreto) | 1,524 | −18.7 | +4.7 | −23.4 ± 3.2 |
| Sayapullo | Gran Chimú (La Libertad) | 2,678 | −21.6 | +1.1 | −22.7 ± 2.9 |
| San Gregorio | San Miguel (Cajamarca) | 1,353 | −11.3 | +13.2 | −24.5 ± 4.0 |
| Pullo | Parinacochas (Ayacucho) | 1,828 | −24.3 | −1.8 | −22.5 ± 3.1 |

**Toward Fujimori**

| District | Province (dept.) | Valid votes 2026 | Shift | Rest of province | Gap ± noise |
|---|---|---|---|---|---|
| Ongón | Pataz (La Libertad) | 445 | +30.1 | −16.3 | +46.4 ± 6.1 |
| Alto Tapiche | Requena (Loreto) | 471 | +26.2 | −5.0 | +31.2 ± 4.5 |
| Ilo | Ilo (Moquegua) | 44,360 | +1.1 | −23.5 | +24.6 ± 2.0 |
| Cascas | Gran Chimú (La Libertad) | 8,069 | +4.4 | −14.4 | +18.7 ± 2.3 |
| San Silvestre de Cochán | San Miguel (Cajamarca) | 2,423 | +29.2 | +10.5 | +18.7 ± 2.7 |
| Mazán | Maynas (Loreto) | 4,741 | +20.0 | +4.0 | +16.0 ± 1.9 |
| Tumbadén | San Pablo (Cajamarca) | 2,464 | +26.6 | +9.9 | +16.8 ± 2.8 |
| Socota | Cutervo (Cajamarca) | 4,571 | +20.6 | +5.5 | +15.1 ± 2.0 |
| Coracora | Parinacochas (Ayacucho) | 5,363 | +1.9 | −13.0 | +14.9 ± 2.0 |
| Santiago de Challas | Pataz (La Libertad) | 943 | +3.3 | −16.1 | +19.5 ± 4.5 |

## Caveats

- Observational; one factor at a time. The follow-ups are not corrected for multiple
  testing.
- Provinces with a dominant capital make "rest of province" mostly the capital.
- CVR and land-reform data are on 1975 districts (blended for newer ones), which limits
  their variation within provinces.
