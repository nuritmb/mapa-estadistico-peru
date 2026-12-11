# Mapa Estadístico Perú — Methodology & Data Provenance

Last updated: 2026-12-11  
For future agents: read this before touching any data pipeline or app code.

---

## 1. Repo structure

```
app.py                        Main Streamlit app (~2500 lines)
data/                         All CSVs and GeoJSONs loaded at runtime
scripts/                      Reproducible build scripts (run once to regenerate data)
METHODOLOGY.md                This file
TODO.md                       Feature backlog with done/pending status
requirements.txt              Python dependencies
```

---

## 2. Geographic identifiers (critical — read carefully)

Peru has **two parallel ubigeo systems**:

| System | Used by | Format | Example |
|--------|---------|--------|---------|
| **INEI** | Census, official statistics, GeoJSONs | 6-digit numeric | `150101` = Lima district |
| **RENIEC** | Electoral rolls, ONPE | 6-digit numeric | Different codes for Lima/Callao sub-divisions |

They diverge most severely in **Lima Metropolitana and Callao**, where RENIEC created sub-district codes that don't exist in the INEI system. The two systems are fully compatible in the other 23 departments.

**Rule**: the GeoJSON (`peru_distritos.geojson`) uses **INEI codes**. All merges go through INEI ubigeo. The 2021 election CSV originally uses RENIEC codes and is remapped to INEI via `census_master_distrito.csv`'s `reniec` column during `load_data()`.

---

## 3. Data files

### 3a. GeoJSON boundaries

| File | Source | Districts | Vintage |
|------|--------|-----------|---------|
| `data/peru_distritos.geojson` | INEI via SDOT WFS `geoportal:v_distritos_2023` | 1,891 | 2023 |
| `data/peru_provincias.geojson` | Pre-aggregated from district layer | 196 | 2023 |
| `data/peru_departamentos.geojson` | Pre-aggregated from district layer | 25 | 2023 |
| `data/peru_distritos_2017_backup.geojson` | Original app source | 1,874 | ~2017 |

The 2023 GeoJSON is a strict superset of the 2017 one (+17 districts). Downloaded via:
```
https://geosdot.servicios.gob.pe/geoserver/wfs?service=WFS&version=2.0.0
  &request=GetFeature&typeName=geoportal:v_distritos_2023&outputFormat=application/json
```
Simplified with `tolerance=0.005` degrees (geopandas). Properties uppercased to match app expectations (`UBIGEO`, `NOMBDEP`, `NOMBPROV`, `NOMBDIST`, `CAPITAL`).

ñ/accents are fixed post-download via `scripts/fix_enye_encoding.py` (uses `ubigeos-peru` pip package as canonical name source).

### 3b. Census data

`data/census_master_distrito.csv` — INEI Censos 2017, district level.

Key columns: `ubigeo` (INEI), `reniec` (RENIEC code), `departamento`, `provincia`, `distrito`, `total_pop`, `pct_pobreza_total`, `pct_pobreza_extrema`, `idh_2019`, `pct_rural`, `pct_quechua`, `pct_aimara`, `pct_indigenous_total`, `altitude`, `pob_densidad_2020`, `latitude`, `longitude`, and education variables.

**Known DQ issues (resolved)**:
- `total_pop` for Purus (250401) was 29M — corrected to 5,692 in source CSV
- 12 density rows were recomputed as `total_pop / superficie`
- IDH values use INEI district methodology (national avg ~0.43), NOT the PNUD global methodology (Peru national 0.777). Values are correct as published.

### 3c. 2021 election data

`data/election_distrito.csv` — district-level results for all 18 R1 candidates + R2 (Castillo vs Fujimori).

Source: originally provided as a pre-processed CSV (provenance: ONPE official results processed by a third party). Uses **RENIEC ubigeo codes** — remapped to INEI in `load_data()`.

Key columns: `r1_{ABBR}` (raw R1 votes), `r1_pct_{ABBR}` (% of valid), `r2_castillo`, `r2_fujimori`, `r2_pct_castillo`, `r2_pct_fujimori`, `r2_margin`, `r2_winner`.

`swing` is derived at runtime: `r2_pct_castillo − r1_pct_PL`.

2021 R1 party abbreviations:
```
PNP=Humala, FA=Arana, PM=Guzmán, PPS=Santos, VN=Forsyth, AP=Lescano,
AvP=De Soto, PP=Urresti, JP=Mendoza, PPC=Beingolea, FP=Fujimori,
UPP=Vega, RP=López Aliaga, RUNA=Gálvez, SP=Salaverry, PL=Castillo,
DD=Alcántara, APP=Acuña
```

### 3d. 2026 election data (R1 + R2)

| File | Election | Built by | Source |
|---|---|---|---|
| `data/election_2026_r1_distrito.csv` | 1st round, April 12 2026 | `scripts/build_election_2026_r1_distrito.py` | `oscarzamora/onpeescraper` (GitHub): mesa-level scrape of ONPE's results API, 92,766 / 92,766 mesas *Contabilizada* |
| `data/election_2026_r2_distrito.csv` | Runoff, June 7 2026 | `scripts/build_election_2026_r2_distrito.py` | `oscarzamora/onpe-scraper-2026-2` (GitHub, MIT), pinned to its final commit `f8c62fe`: 92,766 / 92,766 mesas *Contabilizada*, closed 2026-06-29 |

ONPE's official results sites are gone (`resultadosegundavuelta.onpe.gob.pe` no longer resolves) or behind a bot challenge, and ONPE had not published 2026 mesa-level files on datosabiertos.gob.pe as of 2026-12-11. Both scrapers are the same author's; the R1 CSV was re-checked on 2026-12-11 and matches its source vote for vote.

**Codes and names.** Both CSVs keep **ONPE's own ubigeos (RENIEC codes)**; `load_data_2026()` remaps them to INEI (see §8). Place names come from ONPE's own place list (`output/ubicaciones.txt` in the runoff repo, via `scripts/onpe_places.py`), keyed by ONPE code. Before 2026-12-11 the R1 script looked names up by RENIEC code in the INEI-keyed census, which mislabeled 1,176 of 1,892 domestic districts (e.g. Callao's votes as "Tumbes"); numbers were unaffected.

R1 key columns: `r1_{ABBR}` (raw votes), `r1_pct_{ABBR}` (% of valid), `r1_total_valid`, `r1_blank`, `r1_null`, `r1_winner`. Verified national totals: FP 17.18%, JxP 12.03%, RP 11.90%.

R2 key columns: `r2_fujimori`, `r2_sanchez`, `r2_total_valid`, `r2_blank`, `r2_null`, `r2_electores`, `r2_emitidos`, `r2_n_mesas`, `r2_pct_fujimori`, `r2_pct_sanchez`, `r2_margin` (**Sánchez − Fujimori**, pp, same orientation as 2021's Castillo − Fujimori), `r2_winner`. The app adds `swing` = Sánchez R2% − Sánchez's R1% (`r1_pct_JxP`).

R2 verification against ONPE's national totals (incl. abroad): Fujimori 9,223,397 (ONPE 9,223,396), Sánchez 9,173,739 (ONPE 9,173,755); 50.135% vs 49.865%, matching ONPE to 3 decimals. **Domestic-only** (what the app shows, since it maps districts): Sánchez 50.09%, Fujimori 49.91%, i.e. Fujimori's win came from votes cast abroad. The app's headline strip says so in a caption.

2026 R1 party abbreviations (main; `CANDIDATES_2026_R1` in `app.py` is the source of truth):
```
FP=Fujimori, JxP=Sánchez, RP=López Aliaga, APP=Acuña,
AN=López-Chau, Obras=Belmont, PBG=Nieto
```

### 3e. Conflict data

`data/conflict_distrito.csv` — CVR (Comisión de la Verdad y Reconciliación) armed conflict data, 1980–2000.

Key columns: `cvr_deaths`, `cvr_events`, `cvr_guerr_8088`, `cvr_guerr_8900`, `cvr_state_8088`, `cvr_state_8900`, `emergency_zone_1990`, `guerrilla_presence`, `marxist_vote_1980`, `illiteracy_1972`. No build script for this file is in the repo.

**Source.** The columns come from the same Dataverse replication file as the land-reform data (`Peru_LR.dta`, 1,571 districts on 1975 boundaries; codebook in `dataverse_files/Codebook for Peru_LR.pdf`): `deaths`, `totalevents`, `per1guerrdeaths`, `ez1990`, `marxistleft`, `illiterate_pc_1972`, `population_1972ths`, `inside_mita`, etc. Every directly measured row that matches a source code (1,455 of 1,571; the rest carry different codes) is identical to the source.

**Units.** `cvr_deaths` and `cvr_events` are **counts**, not per-capita rates (integers in every directly measured row; Huanta has 1,981 deaths). Until 2026-12-11 the app labeled deaths "per cápita" and averaged them by population at province/department level. `cvr_guerr_*` / `cvr_state_*` are inferred to be **deaths attributed to guerrillas / to state agents** by period: they are integer counts, in every direct row they sum to ≤ `cvr_deaths`, and nationally they total 19,739, more than the 12,283 events.

**Imputation.** Districts that don't match a 1975 district get values from their 1975 parent(s) (`conflict_imputed`, `conflict_n_parents`, `conflict_parent_ubigeos`, "|"-separated). With one parent the row is an exact **copy** of the parent's values, so a count shows up in full both in the parent's successor and in every district split from it (e.g. San Pedro de Putina Punco carries San Juan del Oro's 1 death / 10 events). Rows with 2–4 parents (46 rows, 2,566 deaths) are **weighted averages** of their parents, with weights summing to 1; the binary columns (emergency zone, guerrilla presence, mita) are that average rounded to 0/1. Recovered exactly from the data (least squares, residual ~1e-12); the weights are probably area shares, but the step that made them isn't in the repo.

**Missing data** (fixed 2026-12-11 by `scripts/fix_conflict_missing.py`, a one-off). The imputation counted a parent with no source row as all zeros. As a result:
- **154 districts whose parents all lack source data were all zeros**: 0 deaths, not in the emergency zone, 0% illiteracy, 1972 population 0. They are now missing on every column. Two provinces have no data in any district, Condorcanqui (Amazonas) and Yunguyo (Puno), and now show no data instead of 0 deaths.
- **23 blends mixed parents with and without data**, so their rates were diluted (e.g. Aramango, 6% illiteracy in 1972). Where parents with data carry at least half the weight (9 rows), rates and indicators are recomputed over those parents; below half (14 rows), they are missing. Counts are left as they were, so they understate.
- **Musga** (021308): 1972 illiteracy is 5.19 in the source, impossible for a share (likely 0.519; its 1961 value is 0.81). Now missing.
- **Fitzcarrald** (170202): 1972 population is 0 in the source. Now missing; its CVR values are kept.
- The 18 directly measured districts with a 1980 Marxist vote of exactly 0 are zeros in the source and were left as they are.

Totals didn't change (the zeros added nothing), but averages, correlations and maps of these columns did. Sums over a province or department where every district is missing are now missing, not 0 (`aggregate_to_level`).

**Totals count each 1975 district once** (`_add_count_weights()` in `app.py`): an imputed row whose values come from a district already in the frame gets weight 0 in province/department sums. That covers single-parent copies and multi-parent blends alike, since blends are weighted averages of parents that are counted (e.g. Santillana's 1,175 deaths are 59% of Huanta district's 1,981). National totals: **22,044 deaths and 12,283 events**, equal to the source. History: the raw district sum is 36,473 / 22,725; a first fix (2026-12-11) weighted only the copies and gave 24,610 / 13,972, still double counting 2,566 blended deaths. District-level values are unchanged and still flagged as imputed.

**Not the CVR's total.** These are deaths in the CVR's case database that could be placed in a district. The CVR received reports of 23,969 dead or disappeared and estimated the true toll at **69,280** (95% CI 61,007–77,552) by multiple systems estimation, about 2.9 times the reported figure (CVR, *Informe Final*, Conclusiones generales). The source's 22,044 is about 1,900 below the 23,969 reported, probably victims who couldn't be placed in a district; the codebook doesn't say. The app shows this in a caption (`cvr_note`) under maps of CVR counts and in the detail panel.

### 3f. Land reform data

`data/land_reform_distrito.csv` — Velasco land reform (1969–), hectares redistributed.

Source: Dataverse `Peru_LR.dta`. Built by `scripts/build_land_reform_distrito.py`.

Coverage: 1,571 direct + 135 spatially-imputed = 1,706 / 1,874 (91%). The ~168 missing districts fall inside 1975 polygons that have no row in the LR source.

Imputation uses point-in-polygon against `districts_1975_remake.shp` — see `scripts/impute_land_reform_coverage.py`.

Key columns: `landredist_pc`, `landredist_pcprivate`, `landdist_uncult_pc`, `D_LRSurfaceArea50th`, `LRpercap_calweighted_log`, `prop_ha_ths`.

Imputed rows are copies of their 1975 parent (`lr_parent_ubigeo`); all 135 parents are also in the frame, so province/department sums give the copies weight 0 (`lr_count_w`). National `prop_ha_ths` total: 19,188 (thousand ha, i.e. ~19.2M ha). **Open question:** that is about twice the ~9M ha usually cited for the Velasco reform, so `prop_ha_ths` may measure something broader (e.g. total area of affected properties). Check the upstream codebook before reading it as hectares redistributed.

### 3g. Mining formalization register (REINFO)

`data/reinfo_distrito.csv`: registrations in REINFO (*Registro Integral de Formalización Minera*), MINEM's register of small-scale and artisanal miners going through formalization, counted by district.

Built by `scripts/build_reinfo_distrito.py`. Source: INGEMMET's public map service, which republishes MINEM's register: `https://geocatmin.ingemmet.gob.pe/arcgis/rest/services/SERV_REINFO/MapServer/0` (one point per registration). Snapshot: **22,599 active registrations, all dated 2026-11-06** (the `reinfo_snapshot` column). The register changes as MINEM suspends or excludes registrations, so re-running the script gives a newer snapshot.

**What the location means.** Each registration is placed where the **mining operation is declared** (department / province / district fields of the register), **not where the miner lives or votes**. The app says so in a caption wherever a REINFO variable is shown.

**Privacy.** The source layer also lists miners' names and RUCs. The script never requests them: it asks the server only for counts grouped by place × activity type × person type.

**Matching.** REINFO's place names are matched to the INEI 2023 district layer (`peru_distritos.geojson`) on normalized (department, province, district) names. REINFO stores Ñ as a literal `?` (e.g. `OCO?A`), which the normalizer reads as N. With that, **all 22,599 registrations match on the full name triple**; department totals and the type splits equal REINFO's own. The script keeps a fallback (point-in-polygon on the declared coordinates) for names that stop matching in future snapshots; it reports how many it used.

Columns (all districts in the GeoJSON; 0 where none): `reinfo_n`, `reinfo_explotacion` (extraction, 18,842), `reinfo_beneficio` (ore processing, 3,757), `reinfo_natural` (individuals, 10,915), `reinfo_juridica` (legal entities, 11,684).

In the app (`_merge_reinfo()`): merged on INEI ubigeo; districts without a REINFO row get 0. `reinfo_per_1k` = `reinfo_n` / 2017 census population × 1,000 (0 where there are no registrations, NaN otherwise if population is unknown). Exposed as the "Minería (REINFO)" dataset: single layer, bivariate secondary, Correlación X, Realineamiento X, detail panel and Datos. The single-layer color scale is capped at the 97th percentile because the counts are extremely skewed (median district 1, max 972).

---

## 4. Aggregation methodology

`aggregate_to_level(df, level)` in `app.py` aggregates district→province or district→department.

**Three aggregation rules** — never simple averaging:

| Type | Applied to | Rationale |
|------|-----------|-----------|
| **SUM** | Raw vote counts, `total_pop`, CVR deaths/events, REINFO counts | Additive quantities. Imputed copies of 1975 counts (CVR, land-reform hectares) are summed once per 1975 district, see §3e |
| **RECOMPUTE** | All percentages, margins, winners | Avoids Simpson's paradox — always divide summed numerator by summed denominator |
| **POP-WEIGHTED MEAN** | Rates (poverty %, IDH, altitude, etc.) | Province % poor = Σ(district_poor_people) / Σ(district_pop) |

Land-reform hectares (`prop_ha_ths`) use SUM (additive count, not rate).
REINFO registration counts use SUM; `reinfo_per_1k` is RECOMPUTED from summed counts and summed population.

**Bivariate terciles** (`compute_bivariate_classes`, "Cuantiles" mode) cut by value at the 33rd/67th percentiles, so tied values share a class and the legend's cutoffs (≤ lo · lo–hi · > hi) are exact. When over a third of units tie at the low edge (zero-inflated counts such as REINFO), Low is that tied mass and the rest is split at its median. Classes are then unequal in size. Until 2026-12-11 this split ties by row order instead.

---

## 5. i18n (bilingual ES/EN)

All UI strings go through `t(key)` which reads `st.session_state["lang"]` (set by a sidebar toggle). The `STRINGS` dict (top of `app.py`) holds `{"es": ..., "en": ...}` pairs.

Variable label dicts have bilingual versions: `CENSUS_VARS` / `_CENSUS_VARS_EN`, etc. Use `census_labels()`, `conflict_labels()`, `lr_labels()`, `all_context_labels()`, `election_labels()` — never access the raw dicts directly in UI code.

---

## 6. Build scripts (run order for full rebuild)

```bash
# 1. Fix name encoding in all data files (run after any CSV/GeoJSON change)
python scripts/fix_enye_encoding.py

# 2. Build land reform district CSV from Dataverse .dta
python scripts/build_land_reform_distrito.py

# 3. Impute land reform for post-1975 districts
python scripts/impute_land_reform_coverage.py

# 4. Audit census data quality
python scripts/audit_census.py   # → data/audit_report.csv

# 5. Build province/department GeoJSONs from district GeoJSON
python scripts/build_aggregated_geojsons.py

# 6. Build 2026 R1 election CSV from ONPE scraper
python scripts/build_election_2026_r1_distrito.py

# 7. Build 2026 R2 (runoff) election CSV from ONPE scraper
python scripts/build_election_2026_r2_distrito.py

# 8. REINFO counts by district (needs `requests`, `truststore`: INGEMMET's
#    server omits its intermediate certificate; truststore verifies via the OS)
python scripts/build_reinfo_distrito.py

# One-off, already applied to data/conflict_distrito.csv (refuses to rerun):
# python scripts/fix_conflict_missing.py
```

---

## 7. Ideological bloc classification

Each presidential candidate is assigned to one of **5 buckets** — `left`,
`center_left`, `center`, `center_right`, `right` — in the `BLOCS_2021` and
`BLOCS_2026` dicts in `app.py`. **`app.py` is the single source of truth**;
this table is documentation, keep it in sync if the dicts change.

For the Sankeys, the tilt map, and the realignment deltas, the 5 buckets are
**collapsed to 3**: `center_left` + `center` + `center_right` → **center**; the
`left` and `right` buckets stay as-is. So in 3-bloc terms, **left** = only the
`left` bucket, **right** = only the `right` bucket.

Sources: academic consensus, Ipsos / El Comercio 2021 voter-perception survey,
and the Intervención y Coyuntura 2026 left/right classification, plus the
user's own corrections (logged below).

### 2021 R1

| Bloc | Parties (abbr — candidate) |
|------|---------------------------|
| **left** | PL — Castillo · JP — Mendoza · FA — Arana |
| **center_left** | PNP — Humala · RUNA — Gálvez |
| **center** | AP — Lescano · PM — Guzmán · SP — Salaverry · DD — Alcántara · UPP — Vega · PPS — Santos |
| **center_right** | PPC — Beingolea · VN — Forsyth · APP — Acuña |
| **right** | FP — Fujimori · RP — López Aliaga · AvP — De Soto · **PP — Urresti** |

### 2026 R1

| Bloc | Parties (abbr — candidate) |
|------|---------------------------|
| **left** | JxP — Sánchez · PL — Cerrón · AEV — Atencio · **AN — López-Chau** |
| **center_left** | FE21 — Olivera |
| **center** | CoopP — Lescano · Obras — Belmont · PBG — Nieto · PxT — Álvarez · PLG — Pérez Tello · SICREO — Espá · SP20 — Forsyth · Morado — Guevara · PP1 — Vizcarra · PDV — González · PDU · UCD — Fernández |
| **center_right** | Podemos — Luna · APRA — Valderrama · APP — Acuña · PPP — Caller · UN — Chiabra · PID — Grozo |
| **right** | FP — Fujimori · RP — López Aliaga · AvP — Williams · FyL — Molinelli |

### Judgment calls / user overrides (revisit if challenged)

- **PP / Urresti (2021) → right** (user override, was center): Podemos Perú,
  right-populist law-and-order platform. ~5.5% nationally; moving it lifts the
  2021 right base from ~35% to ~41% pop-weighted.
- **AN / López-Chau (2026) → left** (user override; some sources call Ahora
  Nación "center" / "center-left"). Materially affects the right→left flow
  count in the winner-based Sankey (López-Chau won several Lima/Callao
  districts De Soto won in 2021).
- **AvP → right** both years, though it ran different candidates (De Soto 2021,
  Williams 2026).
- **APP / Acuña → center_right** both years (some would call it right-populist).
- **AEV (2026)**: Ronald Atencio for the Venceremos alliance — *not* Antauro
  Humala (common misattribution). Left.

### Caveats baked into the analysis

- **Winner-by-party vs winner-by-bloc-sum diverge.** The Sankey uses the single
  top *party* mapped to its bloc; the tilt map and realignment deltas use the
  *summed* bloc vote share. A district where FP leads as the single largest
  party but the center parties out-total the right will read "right" in the
  Sankey and "center" in the bloc-sum views. This is real, not a bug — see the
  REALIGNMENT_DESIGN.md note.
- **Fragmented R1 winners.** Many 2021 R1 district "winners" took only ~15% in a
  split field, so winner-based classification is noisy; the bloc-sum measures
  (tilt, deltas) are more robust. The ">10pp margin in both rounds" Sankey
  filter exists to isolate the unambiguous cases.

### Runoff comparison 2021 → 2026 (Realineamiento tab, "2ª vuelta" view)

`load_runoff_shift(level)` / `show_runoff_shift()` in `app.py`. Compares the runoff margin **left − Fujimori** (pp; Castillo in 2021, Sánchez in 2026), domestic votes only, for units present in both elections (matched on INEI ubigeo). Works at district, province and department level and follows the sidebar's department filter.

- `shift_fp` = margin 2021 − margin 2026. **Positive = moved toward Fujimori**, which is the same as her two-candidate share rising.
- Six categories, from most pro-Fujimori to most pro-left: flipped left → Fujimori; Fujimori won both, by more; left won both, by less (these three = "toward Fujimori"); Fujimori won both, by less; left won both, by more; flipped Fujimori → left.
- **Exact ties** (margin 0) go with the direction of the shift, in the closest category, and the view names them. Only case so far: Lahuaytambo (Huarochirí) 2026, 181–181.
- District level compares 1,874 districts. Districts created since 2021 are excluded, and the districts they split from lost territory, so their shift partly reflects a boundary change. Province and department totals include every vote, so they are unaffected as long as a new district stayed inside its original province (the usual case).
- Results (district): 1,287 of 1,874 (68.7%) moved toward Fujimori, with 52.7% of 2026 valid votes. Province: 140 of 196. Department: 19 of 25.
- **Correlación tab:** `with_runoff_shift()` adds `r2_shift_fp` as a Y variable ("Giro hacia Fujimori, 2ª v. 2021→2026") for either election year and level, plus `r2_margin_2021` as a control. Controlling for the 2021 margin matters: the shift correlates +0.35 with it (more room to fall where the left won big).
- Example (district, 2026-12-11): log(1 + REINFO per 1,000) vs. shift, controlling for the 2021 margin: −2.2 pp per log unit; with department fixed effects −1.5, with province fixed effects −1.0 (province-clustered p = 0.001). That is, more REINFO registration goes with a *smaller* move toward Fujimori. Ecological and not causal; REINFO counts where mining is declared, not where voters live.

---

## 8. Known open issues

- **Lima/Callao RENIEC codes — RESOLVED**: both `load_data()` and `load_data_2026()` remap election ubigeos RENIEC→INEI via the census `reniec` column, so ~1,874 districts (29.4M people) match the GeoJSON.
- **2026 codes the census can't place — RESOLVED 2026-12-11**: `_complete_crosswalk()` in `app.py` matches them by ONPE name against the INEI 2023 GeoJSON (Alto Trujillo → 130112; San Antonio, Moquegua → 180107), or, with no polygon, parks them in their INEI province as `<prov>99` (Santa Rosa de Loreto → 160499: counts in province/department totals, not drawn at district level). Before this, Alto Trujillo's RENIEC code 120113 collided with Cullhuas (INEI 120113) and the dedupe overwrote Cullhuas with Alto Trujillo's results. All 1,892 domestic 2026 districts now have distinct INEI codes. Also fixed the census row for San Antonio (Moquegua), whose INEI `ubigeo` was stored as `000nan`.
- **New 2026 domestic districts** (~15 genuinely new districts created between 2021 and 2026): no 2021 election data. Imputation via point-in-polygon against the 2021 district layer would assign each new district's results to its parent.
- **Province/dept GeoJSONs**: still use 2017-era aggregation. Rebuilding from the 2023 district layer would pick up the 17 new districts.

---

## 9. Deployment

Streamlit Community Cloud, repo: `nuritmb/mapa-estadistico-peru`.  
Password-gated via `st.secrets["app_password"]` (set in Streamlit Cloud dashboard, not in repo).  
Push to `main` → auto-deploys.  
GitHub auth: use `gh auth login` (browser-based OAuth), then `git push origin main`.
