# How Weather and Disasters Affect State Employment

> **Before the final release:** run `grep -n "TODO" README.md` and make sure nothing is left. Every `TODO` has an owner in parentheses. Delete these instruction blockquotes as you finish each section. Word limits are in HTML comments at the top of each section (invisible on GitHub).

## Contributors

- Helen Tur ([@turhelen](https://github.com/turhelen)) — NOAA acquisition, raw quality assessment, cleaning, integration, integrated quality assessment
- Sam Wessel ([@Sam-Wessel](https://github.com/Sam-Wessel)) — FRED and OpenFEMA acquisition, licensing and ethics
- Lucas Chung ([@Luxinglucca](https://github.com/Luxinglucca)) — workflow automation, reproducibility, releases
- Yash Ghai ([@ghaiyash](https://github.com/ghaiyash)) — analysis, documentation, project management


## Summary

We know that severe weather has the power to disrupt economies across a wide breadth of regions; however, it is somewhat unclear how jobs are affected by severe weather, how long these effects can last, and whether it differs by season or region in the United States. The purpose of this project is to determine whether extreme temperatures and weather disasters as declared by FEMA are associated with changes in state unemployment and nonfarm employment figures. 

**Research questions**

1. Are months with extreme temperature in a state associated with changes in that state's unemployment rate and nonfarm employment in the following 1 to 6 months?
2. Are FEMA-declared weather-related disasters (hurricanes, floods, severe storms, etc.) associated with changes in state employment compared with months without disasters?
3. Do these associations differ by season or by region?

**Approach.** This project is centered around data curation, so the bulk of the work went into the chain that fed our analysis. Acquisition / integrity checks, pre-integration quality assessments, data cleaning, integration of data, and post-integration assessments were all paramount before conducting a thorough analysis of the data. We combined three public sources that share state, year, and month keys:

- **FRED** (Federal Reserve Bank of St. Louis): monthly unemployment rate and total nonfarm employment for the 50 states and DC, originally produced by the U.S. Bureau of Labor Statistics (102 series).
- **NOAA NCEI nClimDiv:** monthly statewide average temperature, 1895 to present.
- **OpenFEMA:** Disaster Declarations Summaries, one row per declared county or area.

All of the stages and scripts are tied together using a Snakemake file, so the whole project can be run with one command. Raw data is committed unmodified with SHA-256 checksums and download dates, and every later stage writes to a separate folder. 

**Integrated dataset.** The integrated panel (`data/integrated/state_month_panel.csv`) has one row per state per month from January 1990 to September 2026 (51 jurisdictions x 441 months = 22,491 rows). Its columns are the following: state, year-month, unemployment rate, nonfarm employment, average temperature (in Fahrenheit), and two counts of FEMA-declared disasters that began in that state / month. FEMA rows consist of all incident types constrained only to weather related events, and all the rows containing counties were collapsed to state / months by counting unique disaster numbers. The post-integration quality report found that there were no duplicate keys across the integrated set, all months were covered, and plausible values were all in domain. Additionally, the post-integration quality report documents any gaps that came from the sources (i.e. DC has no NOAA temperatures).

**Findings.** Our analysis found that extreme cold temperatures and weather-related natural disasters were generally associated with weaker employment growth, with nonfarm growth declining by 0.057 percentage points following extreme cold and 0.063 percentage point during disaster months relative to "normal" months. Conversely, extreme heat led to employment growth improvement up to 0.099 percentage points and unemployment reductions of up to 0.101 percentage points. Findings greatly varied across regions and seasons, and aggregation at the state level causes limitations in the analysis. The primary limitation is the inability to isolate extreme weather from broad macro conditions, meaning our results only show a correlation instead of causation. A detailed look at the findings is below. 

## Data profile
All three datasets are stored in the repository under [`data/`](data/). The [Storage and organization](#storage-and-organization) section below describes the folder layout and naming conventions. Licenses and required citations for each source are also documented in [`docs/data_sources_and_licenses.md`](docs/data_sources_and_licenses.md).

### 1. FRED: state unemployment rate and total nonfarm employment

- **Source:** [FRED](https://fred.stlouisfed.org), Federal Reserve Bank of St. Louis, republishing data from the U.S. Bureau of Labor Statistics (LAUS and CES programs).
- **What we used:** two monthly series for each of the 50 states and DC, 102 series in total. Series IDs encode the state: the first two letters are the state postal code, and the suffix identifies the measure (`UR` = unemployment rate, `NA` = total nonfarm employment).
- **Location:** raw files are in [`data/raw/`](data/raw/) as one CSV per series (for example [`fred_ilur_raw.csv`](data/raw/fred_ilur_raw.csv) and [`fred_ilna_raw.csv`](data/raw/fred_ilna_raw.csv)), with download metadata in [`fred_raw.meta.json`](data/raw/fred_raw.meta.json). The cleaned file is [`data/cleaned/fred_state_monthly_cleaned.csv`](data/cleaned/fred_state_monthly_cleaned.csv).
- **Download:** 2026-11-19 (22:34–22:37 UTC) by `scripts/acquire_fred.py`; per-series URLs, timestamps, and SHA-256 checksums are in `fred_raw.meta.json`.
- **Raw structure:** 53,550 rows across 102 files. Each file has two columns: observation_date (first day of the month) and the series ID (for example ILUR), as exported by FRED.
- **Cleaned structure:** long format, 53,499 rows, with columns `series_id`, `measure`, `seasonal_adjustment`, `year_month`, `value`. All series are seasonally adjusted. Unemployment rate is in percent and nonfarm employment is in thousands of persons.
- **Coverage:** unemployment rate from 1976-01 and nonfarm employment from 1990-01, through 2026-09. The analysis window starts in January 1990, when both measures are available.
- **Legal and ethical constraints:** FRED's own terms restrict redistributing FRED content, but the BLS series we use are labeled public domain on FRED, so committing them is permitted. Citation is requested ("Source: U.S. Bureau of Labor Statistics, retrieved from FRED, Federal Reserve Bank of St. Louis"). Any series that was not public domain would be downloaded at run time instead of committed. All 102 series come from the same BLS release (State Employment and Unemployment). We checked the FRED series pages for ILUR, CANA, TXUR, and NYNA, and each is tagged "Public Domain: Citation Requested." FRED blocked our download script at first because of how the script identified itself; see [Challenges](#challenges).
- **Relation to the questions:** provides the outcome variables (unemployment and employment) for all three questions.

### 2. NOAA NCEI: statewide average temperature (nClimDiv)

- **Source:** NOAA National Centers for Environmental Information, [U.S. Climate Divisional Database (nClimDiv)](https://www.ncei.noaa.gov/pub/data/cirs/climdiv/), file `climdiv-tmpcst` (statewide monthly average temperature). Citation: Vose, R. S., et al. (2014), doi:10.7289/V5M32STR.
- **Location:** raw file [`data/raw/noaa_climdiv_tmpcst_raw.txt`](data/raw/noaa_climdiv_tmpcst_raw.txt) with metadata in [`noaa_climdiv_tmpcst_raw.meta.json`](data/raw/noaa_climdiv_tmpcst_raw.meta.json); cleaned file [`data/cleaned/noaa_state_monthly_temperature_cleaned.csv`](data/cleaned/noaa_state_monthly_temperature_cleaned.csv).
- **Raw structure:** a fixed-width text file. Each line is one state and one year, with 12 monthly values in degrees Fahrenheit.
- **Cleaned structure:** one row per state-month with columns `noaa_state_code`, `year`, `month`, `year_month`, `avg_temp_f`. The cleaned file has 77,588 rows covering 50 NOAA state codes from 1895-01 to 2026-10.
- **State codes:** NOAA uses its own numeric codes, 1 (Alabama) through 48 (Wyoming) alphabetically, plus 49 (Hawaii) and 50 (Alaska). They are mapped to postal codes in [`scripts/integrate_data.py`](scripts/integrate_data.py). DC is not covered.
- **Coverage notes:** Alaska's record starts in 1925 and Hawaii's in 1991-01; the other 48 states start in 1895. The file also contains 48 regional, national, and special-region codes, which cleaning removes. Missing months are flagged with -99.90 and treated as missing (100 values, all in months not yet observed in the latest year). DC is not covered.
- **Legal and ethical constraints:** U.S. government data, free to use. NOAA gives no warranty on accuracy, and users are responsible for judging fitness for use. We cite the dataset DOI.
- **Relation to the questions:** provides the weather exposure (temperature) for questions 1 and 3.

### 3. OpenFEMA: Disaster Declarations Summaries (v2)

- **Source:** [OpenFEMA Disaster Declarations Summaries v2](https://www.fema.gov/openfema-data-page/disaster-declarations-summaries-v2), Federal Emergency Management Agency.
- **Location:** raw file [`data/raw/fema_declarations_raw.csv`](data/raw/fema_declarations_raw.csv) with metadata in [`fema_declarations_raw.meta.json`](data/raw/fema_declarations_raw.meta.json); cleaned file [`data/cleaned/fema_declarations_cleaned.csv`](data/cleaned/fema_declarations_cleaned.csv).
- **Download:** 2026-11-19 at 22:27 UTC by `scripts/acquire_fema.py` (FEMA's last refresh before download: 2026-11-13). SHA-256: `2e26fef2c6c975bcc138fd0241cced637785055e473ba7781b0d0c9fe93f3776`
- **Structure:** one row per declared county or area within a disaster, not one row per disaster. About 70,599 rows covering about 5,286 disasters at the time of our download. Columns include `disaster_number`, `declaration_type`, `state`, `fips_state_code`, `fips_county_code`, `designated_area`, `incident_type`, `declaration_date`, `incident_begin_date`, `incident_end_date`, and flags for the Individual, Public Assistance, and Hazard Mitigation programs (`ih_`, `ia_`, `pa_`, `hm_program_declared`), plus a derived `year_month`.
- **Coverage:** declarations from May 1953 through October 2026.
- **Legal and ethical constraints:** public data under the OpenFEMA Terms and Conditions. We cite the dataset URL and our download date, do not use FEMA logos, and include this required statement: *This product uses the Federal Emergency Management Agency's OpenFEMA API, but is not endorsed by FEMA.* The data is updated continuously, so we committed the exact file we used and recorded its checksum.
- **Relation to the questions:** provides the disaster exposure for questions 2 and 3.
- **Handling in integration:** territories are dropped because FRED and NOAA do not cover them, and county rows are collapsed to unique disasters per state-month using the month of `incident_begin_date`. Two counts are produced: all incident types, and weather-related types only (used for research question 2).

### Integrated dataset

- **File:** [`data/integrated/state_month_panel.csv`](data/integrated/state_month_panel.csv), built by [`scripts/integrate_data.py`](scripts/integrate_data.py).
- **Linkage key:** state postal code + `year_month` (`YYYY-MM`). FRED is the base table (one row per state-month), and NOAA and FEMA are left-joined onto it with a one-to-one validation, so any duplicate key stops the script.
- **Columns:** `state`, `year_month`, `nonfarm_employment_thousands`, `unemployment_rate`, `avg_temp_f`, `fema_declarations` (distinct disasters that began in the state-month, all incident types), and `fema_weather_declarations` (the same count restricted to weather-related incident types).
- **Size:** 22,491 rows (51 jurisdictions x 441 months, 1990-01 to 2026-09).

### Storage and organization

The data are tabular files (CSV, plus one fixed-width text file for NOAA). Raw files are never modified, and each workflow stage writes to its own folder. File names are lowercase and descriptive.

```
data/raw/          unmodified downloads, .meta.json files, checksums.sha256
data/cleaned/      cleaned per-source files
data/integrated/   joined state-month panel
scripts/           one script per workflow stage (plus shared common.py)
results/           quality reports, cleaning logs, analysis tables, figures
docs/              licenses, data dictionary, metadata
Snakefile, requirements.txt, LICENSE, README.md
```

### Data lifecycle
Our project closely aligns with the Data Science Lifecycle Model, as we worked and closely followed the stages of problem definition, data acquisition, preparation, analysis, interpretation, and dissemination.

| Lifecycle Stage | Application to Our Project |
|---|---|
| **Problem Definition** | Established research questions surrounding the relationship between extreme weather, natural disasters, and employment outcomes. |
| **Data Acquisition** | Collected employment, weather, and natural disaster data from FRED, NOAA, and FEMA while reviewing licensing and redistribution restrictions. |
| **Data Cleaning and Preparation** | Standardized geographic identifiers, addressed inconsistencies, assessed missing values, and integrated datasets into a state-month panel. |
| **Data Analysis** | Examined employment and unemployment outcomes across extreme weather events, seasons, geographic regions, and disaster months. |
| **Interpretation and Evaluation** | Evaluated findings, identified regional and seasonal differences, and acknowledged limitations surrounding confounding economic variables and geographic granularity. |
| **Dissemination and Preservation** | Developed visualizations, exported analytical tables as CSV files, documented our methodology, and maintained a reproducible GitHub repository with pinned dependencies and data integrity checks. |

## Data quality

Two assessments were run, one before integration and one after. Reports are in [`results/`](results/).

### Pre-integration assessment

Script: [`scripts/assess_raw_quality.py`](scripts/assess_raw_quality.py). Outputs: [`results/raw_quality_report.md`](results/raw_quality_report.md) and [`results/raw_quality_checks.csv`](results/raw_quality_checks.csv).

The assessment ran on all three sources (generated 2026-12-06): 39 checks passed, 3 returned warnings, none failed, and 5 were informational. All 104 raw files (102 FRED series files, the NOAA file, and the FEMA file) matched their recorded SHA-256 checksums, and every raw file has a checksum and vice versa.

**Accuracy.** For FRED, all values in the dataset were numeric, nonfarm employment was positive in every series, and unemployment rates ranged from 1.7% to 30.5%. Based on these checks, the FRED data satisfied domain restrictions. Additionally, the 30.5% unemployment value was from Nevada in April 2020 (the beginning of the COVID-19 pandemic) and was confirmed to be accurate and retained after further investigation. For NOAA, none of the 12,810 lines were malformed, and temperatures ranged from -14.1°F to 89.2°F, falling within the domain restrictions reported by NOAA. Additionally, July was warmer than January in all 6,474 state-years. Finally, the FEMA data contained incidents between 1953 and 2026, and declaration types were limited to (i) DR, a major weather disaster declaration; (ii) EM, an emergency declaration for incidents requiring federal help; and (iii) FM, declarations for fast-moving wildfires that could quickly become major disasters. Only two FEMA rows had end dates before their beginning dates, and these end dates were set to missing during the cleaning process. Additionally, 153 disasters were declared before the incidents began, which is normal in situations where anticipation can save lives.

**Completeness.** In FRED, all 50 states and DC (51) have series that cover the start of the analysis period. The only gaps are 51 missing-value placeholders, one in each unemployment series, all in October 2025. For NOAA, all 50 state codes were present with no missing years, and Alaska's data begins in 1925 (this raised an expected warning). The 100 missing-value flags were all in the latest year. For FEMA, key analysis columns were fully populated, and every state and DC had at least one declaration. The file contains 70,599 rows that encompass 5,286 disasters.

**Timeliness.** FRED's latest observation is 2026-09 in every series. NOAA's latest month is 2026-10 for every state, and the file version and download date are recorded. FEMA's latest declaration is 2026-10-27, and its last refresh was 2026-11-13. The sources end in different months, so the integrated panel is cut off at the earliest end month (2026-09).

**Consistency.** For FRED, there are no duplicate dates or gaps in any month-to-month sequence, and all dates are valid. For NOAA, there are 0 duplicate state-years, the same latest month for every state, and 48 regional and national codes that can be removed during cleaning. For FEMA, there are no duplicate IDs, and one FIPS code exists per state, but there are 2,488 territory rows and one row per county rather than per disaster. This created a unique integration challenge that required collapsing rows. Across sources, state identifiers differ: FRED encodes the state in the series ID, NOAA uses numeric codes, and FEMA uses postal codes.

**Why integration is feasible.** Fortunately, all three sources can be easily linked by state and month. After mapping each source’s state identifier to a postal code, we were able to establish overlap across the sources, with all 50 states and DC present in FRED and FEMA. The discrepancies outlined above could easily be handled through the data cleaning and aggregation processes.

### Post-integration assessment

Script: [`scripts/assess_integrated_quality.py`](scripts/assess_integrated_quality.py). Outputs: [`results/integrated_quality_report.md`](results/integrated_quality_report.md) and [`results/integrated_quality_checks.csv`](results/integrated_quality_checks.csv).

The assessment ran 21 checks on the integrated panel (run on 2026-12-06), and all 21 passed. The panel has 22,491 rows: 51 jurisdictions (50 states plus DC) x 441 months, January 1990 to September 2026.

- **Accuracy:** unemployment rates range from 1.7% to 30.5%, which is the Nevada peak of April 2020 and a real value. Nonfarm employment is positive in every row (195.7 to 18,163.0 thousand), monthly mean temperatures range from -12.8°F to 89.2°F, and FEMA declaration counts are non-negative (maximum 38 distinct disasters in one state-month). Summer months average 71.7°F and winter months 33.3°F, which confirms that months line up correctly across sources.
- **Completeness:** all 50 states and DC are present with exactly 51 x 441 rows, and nonfarm employment has no missing values. Unemployment rate is missing for 0.23% of rows: October 2025 for every jurisdiction, because BLS could not collect the household survey during the 43-day federal shutdown. Temperature is missing for 2.01% of rows (453): all of DC, which NOAA does not cover, and Hawaii's 12 months of 1990, before its NOAA record begins in January 1991. We left these gaps unfilled rather than imputing them.
- **Timeliness:** the monthly sequence has no gaps (441 of 441 months). The panel ends in September 2026 because FRED ends then, even though NOAA and FEMA run through October, and the most recent FRED and NOAA values are provisional and may be revised.
- **Consistency:** there are no duplicate state-month keys, every `year_month` is in `YYYY-MM` format, all state codes are valid postal codes, and every jurisdiction has the same 441 months. The join-coverage checks confirm that 99.95% of non-DC state-months matched a NOAA temperature record, and that at least one FEMA-declared disaster began in 12.2% of state-months, a plausible share given that most state-months have no disaster.

**Why this shows the integration worked:** the one-to-one join validation would have stopped the script on any duplicate key, and none occurred. 99.95% of non-DC state-months matched a NOAA temperature record, which would not happen if the state mapping or month alignment were wrong, and the summer-vs-winter check (71.7°F vs 33.3°F) confirms that months line up. Every remaining gap traces to a documented source limitation (DC, Hawaii's later start, October 2025) rather than a failed join, and the gaps stay visible as missing values.

## Data cleaning

Cleaning scripts: [`clean_fred.py`](scripts/clean_fred.py), [`clean_noaa.py`](scripts/clean_noaa.py), [`clean_fema.py`](scripts/clean_fema.py), with shared helpers in [`common.py`](scripts/common.py). Each writes a cleaning log to [`results/`](results/): [FRED](results/cleaning_log_fred.csv), [NOAA](results/cleaning_log_noaa.csv), [FEMA](results/cleaning_log_fema.csv).

All three cleaning scripts read only from `data/raw/`, never modify it, and write a cleaned file to `data/cleaned/` plus a step-by-step log to `results/` that records how many rows each operation affected. The integration script then applies the remaining steps that depend on more than one source. Each operation below targets an issue found in the pre-integration assessment.

| Source | Operation | Issue addressed | Result |
|---|---|---|---|
| FRED | Read all 102 series files and stack them into one long table with `series_id`, `measure`, `seasonal_adjustment`, `year_month`, `value` | Data split across 102 files | 53,550 raw rows |
| FRED | Drop rows with a missing value (`.` or blank) | Missing observations (October 2025 unemployment) | 51 rows dropped |
| FRED | Drop non-numeric values and unparseable dates | Syntactic errors | 0 dropped |
| FRED | Drop impossible values (rate outside 0 to 100%, employment ≤ 0) | Accuracy | 0 dropped |
| FRED | Drop duplicate series-months | Consistency | 0 dropped; 53,499 rows written (1976-01 to 2026-09) |
| NOAA | Parse 94-character fixed-width lines into state-year records | Fixed-width format, 12 months per line | 12,810 records, 0 malformed |
| NOAA | Drop regional, national, and special-region codes | Non-state rows | 6,336 records dropped |
| NOAA | Reshape the 12 monthly columns into one row per state-month | Wide format | 77,688 state-months |
| NOAA | Drop the -99.90 missing-value flag | Missing-value sentinel | 100 dropped (months not yet observed in the latest year) |
| NOAA | Check documented range (-50 to 140°F) and duplicate state-months | Accuracy, consistency | 0 dropped; 77,588 rows written (50 state codes, 1895-01 to 2026-10) |
| FEMA | Check duplicate IDs and missing disaster number, state, or incident begin date | Consistency, completeness | 0 dropped |
| FEMA | Drop rows outside the 50 states + DC | Territories have no FRED or NOAA data | 2,488 dropped (PR 2,116; MP 97; VI 87; AS 76; MH 53; FM 31; GU 27; PW 1) |
| FEMA | Set an incident end date to missing when it is before the begin date | Accuracy | 2 values changed |
| FEMA | Check unparseable dates and dates in the future or before 1948 | Accuracy | 0 dropped; 68,111 rows written (5,098 disasters, 1953-05 to 2026-10) |
| Integration | Map NOAA numeric state codes and FRED series IDs to postal codes | Different state identifiers in each source | 51 jurisdictions linked |
| Integration | Collapse FEMA county rows to unique disasters per state-month, using the month of the incident begin date | One row per county; many rows per disaster | `fema_declarations` and `fema_weather_declarations` |
| Integration | Cut the panel to the earliest common end month | Sources end in different months | 1990-01 to 2026-09 |

**Decisions a reader might question.**

- *Missing values were not imputed.* DC has no NOAA temperature record, Hawaii's starts in January 1991, and October 2025 unemployment rates were never collected. These are real gaps in the sources, and the integrated quality report documents them rather than hiding them.
- *Extreme but real values were kept.* The unemployment peak of 30.5% (Nevada, April 2020) is a genuine pandemic value, so cleaning removes only impossible values.
- *Non-weather disasters were kept in the cleaned FEMA file.* Cleaning removed territories but not incident types, so the cleaned file still includes categories such as Biological (COVID-19, 7,674 rows), Fire, and Earthquake. Dropping them early would lose information other analyses might want. Instead, the integrated panel carries two counts: `fema_declarations` (every incident type) and `fema_weather_declarations`, which counts only weather-related types (Severe Storm, Hurricane, Flood, Snowstorm, Severe Ice Storm, Tornado, Winter Storm, Tropical Storm, Coastal Storm, Freezing, Straight-Line Winds, Mud/Landslide, Drought, and Typhoon). The weather count answers research question 2. Fire is excluded because wildfires are only partly weather-driven, and the definition is a single editable set in `scripts/integrate_data.py`.
- *FEMA months follow the incident start.* A declaration is assigned to the month the incident began, not the month it was declared, because the question is about the effect of the event on employment, and declarations can come weeks later (or, for anticipatory emergencies, earlier).

## Findings
Script: [`findings.py`](scripts/findings.py)

To evaluate the relationship between extreme weather conditions / natural disasters and state labor markets, we examined changes in unemployment and nonfarm employment over a one- to six-month period following such conditions. To accomplish this, extreme temperatures were defined as temperatures in the upper or lower 10% quantiles of historical temperatures for a given state-month combination. The results tables are listed as follows, and all are expressed in percentage-point differences relative to comparable months with "normal" weather (middle 80% or no natural disaster): ([`region_employment_results.csv`](results/region_employment_results.csv)), ([`region_unemployment_results.csv`](results/region_unemployment_results.csv)), ([`season_employment_results.csv`](results/season_employment_results.csv)), ([`season_unemployment_results.csv`](results/season_unemployment_results.csv)), ([`season_region_results.csv`](results/season_region_results.csv)), ([`unemployment_results.csv`](results/unemployment_results.csv)). Changes are also measured cumulatively from the month preceding the event to each subsequent month, rather than as month-to-month changes.

**Research Question 1: Extreme Temperatures and Employment**
The overall unemployment and nonfarm employment tables linked above suggest that extreme temperatures (extreme cold and heat) have small and inconsistent associations with the labor market. One month after an extreme cold event, unemployment increased by 0.017% relative to normal months, while nonfarm employment was -0.057. This negative association did not persist in the following months, as relative employment growth reached positive 0.098% after four months before declining to -0.022% after six months.

More interestingly, the findings indicate that extreme heat was associated with stronger labor market performance across all 6 months following the month in question. Unemployment ranged from -0.011% to -1.01%, while nonfarm employment growth ranged from 0.034% to 0.099%. These results contradict the assumption that extreme heat would negatively affect employment, though the results seem to be relatively small in magnitude, and other confounding variables may exist.

**Research Question 2: FEMA-Declared Weather Disasters**
The FEMA disaster table indicates that weather disasters are associated with weaker short-term employment growth. During the disaster month, relative nonfarm employment growth was -0.063% on average, while unemployment increased by 0.11%. Employment growth also remained weaker one, two, and three months after a disaster, with differences of -0.035%, -0.059%, and -0.035%, respectively. However, the association flips to positive during months four and five, likely reflecting economic recovery and reconstruction following disasters such as hurricanes, tornadoes, and floods.

![Figure 1: Extreme Weather Effects on Employment in Months 0-6](results/weather_employment.png)

The figure above visualizes these overall relationships over time. The dashed horizontal line represents no difference between an event month and the comparison months. Positive values in the unemployment panel indicate a weaker labor market, while positive values in the employment panel indicate a stronger labor market. The frequent fluctuations around zero illustrate the lack of a consistent, sustained negative association.

**Research Question 3: Seasonal and Regional Differences**
The regional and seasonal employment / unemployment tables reveal considerably more variation than the aggregate results. One month following extreme heat, employment growth in the South was lower by 0.148%, while unemployment grew by 0.11%. Conversely, employment growth in the Midwest and West was relatively higher by 0.135% and 0.12%, respectively. Extreme cold had its largest negative regional employment association in the Northeast region, at -0.199%. Subdividing the data by region indicates that the analysis is considerably strengthened by greater granularity, highlighting a direct limitation of our current approach of aggregating at the state level rather than the county level.

Extreme cold had its strongest negative employment association during the winter months, at -0.137%, validating our assumptions prior to the analysis. FEMA disasters were negatively associated with one-month employment growth across all four seasons, with summer experiencing the largest swing at -0.049%.

**Limitations**
The primary limitation is that this analysis is descriptive rather than causal or proved statistically significant. Macro conditions, recessions, pandemics, etc., are not controlled for in our analysis, so those variables almost certainly confound our analysis. Additionally, as mentioned above, state-level aggregation may obscure local economic disruptions (i.e. a hurricane wiping out a county instead of the whole state) or even short extreme weather events / disasters. FEMA declarations are treated equally by the analysis, regardless of the type or severity of the disaster, which may influence analysis as well. Finally, the temperature thresholds of our analysis are somewhat arbitrary. Equally weighting state-month comparisons does not account for differences in population or employment levels over time as well. These limitations are further addressed in the future work section.

## Future work
While we believe this project establishes a strong foundation for understanding the relationship that exists between extreme weather and employment, there are a number of opportunities to expand the scope of our analysis, improve granularity, and implement more statistical methods.

The most apparent limitation of our analysis is the difficulty we had in isolating the effects of weather from other broad economic conditions (i.e., the 2008 GFC and the COVID pandemic). Our dataset spans 36 years of recessions, expansions, etc. While our methodology accounts for differences across states and months, it does not control for these types of conditions. Future work could integrate additional economic indicators, such as GDP growth, interest rates, and national unemployment figures, to adjust our findings and arrive at more robust conclusions.

Another major limitation that leaves room for future work is geographic granularity. Natural disasters can devastate particular counties rather than entire states, meaning that major events can have negligible effects on state-level employment figures. FEMA data contains county-level identifiers, so future work could focus on integrating county-level employment data from FRED and county-level weather data. This may cause additional challenges in the acquisition stage, though, as county-level data is more often missing / misreported.

Another opportunity is determining which industries are most sensitive to extreme weather. Currently, our analysis focuses on total nonfarm employment figures without differentiating by industry. Industries such as construction, farming, transportation, etc., could all be disproportionately affected by extreme weather compared to others. Additionally, there could be increased employment in construction following disasters due to rebuilding efforts.

Additionally, our current methods treat any month with a weather-related FEMA declaration as a disaster month, regardless of the type, frequency, duration, or severity of the disaster. Future analysis could differentiate between types of disasters (i.e., hurricanes, floods, tornadoes, storms, etc.) to generate a more robust understanding of which types of weather events cause the most economic turmoil. Additionally, incorporating factors such as economic damages and the number of counties affected could help add color to the picture of which types of weather events generate the most damage.

Our analysis mostly relies on differences in average employment outcomes. In the future, an opportunity exists to conduct more rigorous statistical analysis by incorporating confidence intervals, statistical significance testing (p-values), and other checks to determine whether differences are attributable to chance / variation. Extending the analysis beyond a six-month lag and examining employment trends before weather events could provide greater insight into this as well.

Furthermore, seeing as most of this project was centered around data curation (see above), future work could focus on automating the acquisition of updated source data. This could also involve identifying revisions to historical observations and subsequently regenerating the downstream outputs. AI could be paramount in automating the workflow and maintaining strong version control of the integrated dataset to evaluate how revisions can affect our findings. Additionally, this would improve reproducibility immensely.

**Lessons learned.**

- **Yash.** An important lesson I learned from this project was how to work within the GitHub workspace, including how to commit files, changes, and edit things within Git itself. Working in this collaborative environment with limited experience created many hurdles for me, but enabled me to become far more familiar with the tool. Additionally another lesson I learned was getting into the habit of commenting on code aggressively. Sometimes I would get lost in my own scrips / coding because I didn't know where to find certain statements. This immensely improves reproducibility and allows for peace of mind working through the project.
- **Helen.** I learned to rerun our data quality checks every time the project changes. Our first quality report was made before the FRED data was downloaded, so it skipped FRED without telling us. I also learned to test the project on a clean copy early, and to check our assumptions against the actual data. We assumed NOAA had no Hawaii data, but it does, and small differences between our computers (Python versions, file paths, and line endings) caused problems that only showed up on someone else's machine.
- **Lucas.** I had never used Snakemake before this project, so I learned how a workflow works where each step lists the files it needs and the files it makes, and Snakemake figures out the order from that. One thing that surprised me was that after a fresh clone Snakemake skipped some steps because all the files had about the same timestamp, so I had to set it up to rerun every step. I also learned how much Windows and Mac can differ. Git changed the line endings on Windows and that broke our checksums, and the default Python on Mac was too old to install our packages. The biggest lesson was that a project can work fine on your own laptop and still break on someone else's, so testing on a fresh clone is the only way to really know it works.
-  **Sam.** A big thing that I learned from the project was the importance of rerunning everything after a raw file changes. Many projects in data are like a chain, where each link relies on the previous on. Similarly, each step only knows about the files that existed when it ran, and changing an earlier file often does not automatically update the later ones by itself. In our project, the cleaned FEMA file was still built from the old download for weeks after I replaced it, so next time I would rerun the full pipeline right after any raw file changes.

## Challenges

- **FRED blocked our download script.** FRED blocked our download script because it identified itself as a web browser. Having it identify itself as a script instead fixed it, and all 102 series downloaded. (Sam)
- **FRED's terms restrict redistribution.** We confirmed that the BLS series we use are labeled public domain, which allows committing them. Any series that is not public domain would be downloaded at run time instead. (Sam)
- **Checksums failed on a fresh Windows clone.** Git was changing line endings in the raw files. Adding a [`.gitattributes`](.gitattributes) file fixed this, and the workflow cannot delete or re-download raw data that already exists. (Lucas)
- **Python and package versions.** `requirements.txt` pins package versions that need a recent Python, and a default macOS Python (3.9) could not install them. We document the Python version we tested (see [Reproducing](#reproducing)). (Helen)
- **NOAA's state codes are numeric, and older documentation is out of date.** Older NOAA documents list code 49 as unused, while NOAA's current readme lists Hawaii as 49 and Alaska as 50. We confirmed the current mapping against the readme and the temperature values. (Helen)
- **Gaps that come from the sources.** DC has no NOAA data, Alaska and Hawaii start later, and one month of unemployment rates is missing for every state. We report these in the quality assessment rather than filling them. (Helen)
- **Scheduling.** Exams and recruiting made it hard to align schedules, so we moved the code deadlines to after Thanksgiving break and relied on video calls and group chat. (Yash)
- **Learning GitHub.** Most of us were new to pull requests and pushing from VS Code, so experienced members took over repository management. We also hit authentication and upload-timeout errors on the first large push. (Yash)
- **Ethics and citation.** This was our first project requiring full source citation and license review, so we documented licenses and citations early in [`docs/data_sources_and_licenses.md`](docs/data_sources_and_licenses.md). (Sam)
- **Analysis.** This project required us to do display results to our 3 research questions in a clean, readable, and understandable manner. This required leveraging outside sources and example work to find a strong solution. (Yash)
- **Snakemake.** Ensuring that the Git repository could be cloned and all scripts could be run. This was a difficult process and we leveraged external documentation on how to ensure our success. (Lucas)

#### Reflecting on Challenges
Through this project, we encountered a number of challenges related to the entire data lifecycle of acquisition, integration, reproducibility, and analysis. Additionally, we faced some challenges related to collaboration. 

During the acquisition phase, we faced issues downloading data from FRED, interpreting NOAA outdated documentation, and navigating redistribution restrictions as we were unfamiliar with the process. These challenges demonstrated to us how important it actually was to understand our sources beyond their contents, particularly when it came to documentation and provenance. 

From a more technical side, reproducibility proved to be more difficult than anticipated. Differences in Python versions and packages, how Git handled lines, and the code itself required a lot of troubleshooting. During the analysis stage, another challenge was determining how to meaningfully compare and display employment changes across states with different conditions, climates, etc. To do mitigate, leveraging prior example works and other projects that exist on Git / Kaggle proved to be very useful. Additionally, ensuring consistency in visualizations and tables represented percentage point changes required careful attention, as to not misreport any facts or figures. Exporting all of the tables required additional considerations around file organization and reproducibility as well. 

On the collaborative side of things, balancing exams, a tough recruiting season for seniors, and other commitments made coordinating deadlines difficult. Leveraging texts and zoom to work around this, and over instead of under communicating every hurdle was extremely useful in this project stage.  

Ultimately, all of the challenges we faced emphasized that success in data science requires far more than analytical capabilities. Documentation, communication, and consistent development across the project lifecycle were all of equal consideration as we worked toward the common goal. 

## Reproducing

**Requirements:** Git and Python 3.12 (we tested with 3.12.10 and 3.12.11). The package versions are in [`requirements.txt`](requirements.txt). No API keys or accounts are needed.

1. Clone the repository and check out the release:

   ```bash
   git clone https://github.com/Luxinglucca/Data-Scientists.git
   cd Data-Scientists
   git checkout final-project
   ```

2. Create and activate a Python 3.12 environment. Use either conda or venv.

   With conda:

   ```bash
   conda create -n group3-is477-project python=3.12 -y
   conda activate group3-is477-project
   ```

   With venv on Windows:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

   With venv on macOS:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Run the full workflow from the project root:

   ```bash
   snakemake --cores 1
   ```

   This runs the whole project with one command and takes about 15 seconds. The steps are in the [`Snakefile`](Snakefile) ([`config.yaml`](profiles/default/config.yaml) makes them all rerun every time). When it finishes it prints `11 of 11 steps (100%) done`.

   The workflow runs these stages in order, each as a separate script in [`scripts/`](scripts/):

   | Stage | Script | Output |
   |---|---|---|
   | Acquire | [`acquire_noaa.py`](scripts/acquire_noaa.py), [`acquire_fema.py`](scripts/acquire_fema.py), [`acquire_fred.py`](scripts/acquire_fred.py) | `data/raw/` |
   | Assess raw quality | [`assess_raw_quality.py`](scripts/assess_raw_quality.py) | [`results/raw_quality_report.md`](results/raw_quality_report.md) |
   | Clean | [`clean_fred.py`](scripts/clean_fred.py), [`clean_noaa.py`](scripts/clean_noaa.py), [`clean_fema.py`](scripts/clean_fema.py) | `data/cleaned/` |
   | Integrate | [`integrate_data.py`](scripts/integrate_data.py) | [`data/integrated/state_month_panel.csv`](data/integrated/state_month_panel.csv) |
   | Assess integrated quality | [`assess_integrated_quality.py`](scripts/assess_integrated_quality.py) | [`results/integrated_quality_report.md`](results/integrated_quality_report.md) |
   | Analyze | [`findings.py`](scripts/findings.py) | result tables in `results/` and [`results/weather_employment.png`](results/weather_employment.png) |

5. Verify raw data integrity: run this from the project root. Every file should report OK (macOS/Linux) or nothing but "Done" should print (Windows).

   macOS:
   ```
   cd data/raw && shasum -a 256 -c checksums.sha256
   ```
   Linux:
   ```
   cd data/raw && sha256sum -c checksums.sha256
   ```
   Windows (PowerShell):
   ```
   Get-Content data/raw/checksums.sha256 | ForEach-Object { $h,$f = $_ -split '\s+',2; if ((Get-FileHash "data/raw/$f" -Algorithm SHA256).Hash -ne $h) { "MISMATCH $f" } }; "Done"
   ```

## Contribution statement

- **Helen:** NOAA acquisition ([`acquire_noaa.py`](scripts/acquire_noaa.py)); the pre-integration quality assessment ([`assess_raw_quality.py`](scripts/assess_raw_quality.py)), including its extension to all 102 FRED series; the cleaning scripts for all three sources ([`clean_fred.py`](scripts/clean_fred.py), [`clean_noaa.py`](scripts/clean_noaa.py), [`clean_fema.py`](scripts/clean_fema.py)); the integration script ([`integrate_data.py`](scripts/integrate_data.py)), covering state-code mapping across the three sources, FEMA county-to-state-month aggregation, and the weather-related FEMA count; the post-integration quality assessment ([`assess_integrated_quality.py`](scripts/assess_integrated_quality.py)); and the Data quality and Data cleaning sections of this README.
- **Sam:** FRED and OpenFEMA acquisition scripts ([`acquire_fred.py`](scripts/acquire_fred.py), [`acquire_fema.py`](scripts/acquire_fema.py)) with checksums and download dates, including fixing FRED blocking the download script; renaming the FEMA raw file to follow our naming rules; re-running FEMA cleaning on the final download and updating the affected numbers in this README; license and citation documentation in [`docs/data_sources_and_licenses.md`](docs/data_sources_and_licenses.md), the [`LICENSE`](LICENSE) file, and the Licenses section; checking the FRED copyright labels; the checksum verification steps in Reproducing; and the FRED and FEMA data profiles and data references. Also did the data dictionary and metadata
- **Lucas:** the [`Snakefile`](Snakefile) that runs all the steps from acquisition through analysis, [`profiles/default/config.yaml`](profiles/default/config.yaml), [`requirements.txt`](requirements.txt), and [`.gitattributes`](.gitattributes); fresh-clone testing of the full workflow; the Reproducing section; the software references; and the project releases.
- **Yash:** project plan and status report management, modeling exploration, the analysis, and the Summary, Findings, Challenges, and Future work sections. ['scripts/findings.py'](.scripts/findings.py) and all of its outputs. 

## Licenses

- **Code:** all scripts in this repository are released under the [MIT License](LICENSE).
- **Documentation and derived data:** the README, the files in `docs/`, and our cleaned and integrated data files are released under [Creative Commons Attribution 4.0 (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). The cleaned and integrated files are our own derived versions, not official data from any source agency.
- **Source data keeps its original terms:**
  - **FRED / BLS:** the BLS series are public domain on FRED, with citation requested. Use is also subject to the [FRED Terms of Use](https://fred.stlouisfed.org/legal/).
  - **NOAA NCEI:** U.S. government data, free to use. NOAA provides no warranty on accuracy.
  - **OpenFEMA:** covered by the [OpenFEMA Terms and Conditions](https://www.fema.gov/about/openfema/terms-conditions). This product uses the Federal Emergency Management Agency's OpenFEMA API, but is not endorsed by FEMA.
- Full license details and required citations for each source are in [`docs/data_sources_and_licenses.md`](docs/data_sources_and_licenses.md).

## Metadata and data documentation

- **Data dictionary:** [`docs/data_dictionary.md`](docs/data_dictionary.md) describes every column of the integrated panel and the three cleaned files, including units, value ranges, and why values are missing.
- **Machine-readable metadata:** [`docs/metadata.json`](docs/metadata.json) describes the integrated panel in [Schema.org](https://schema.org/Dataset) Dataset format (JSON-LD), including creators, license, coverage, variables, and the three source datasets.

## References

**Data**

- Vose, R. S., et al. (2014). *NOAA Monthly U.S. Climate Divisional Database (NClimDiv)*. NOAA National Centers for Environmental Information. https://doi.org/10.7289/V5M32STR. Retrieved November 18, 2026.
- Federal Emergency Management Agency. *OpenFEMA Dataset: Disaster Declarations Summaries, v2*. https://www.fema.gov/openfema-data-page/disaster-declarations-summaries-v2. Retrieved November 19, 2026. This product uses the Federal Emergency Management Agency's OpenFEMA API, but is not endorsed by FEMA.
- U.S. Bureau of Labor Statistics. *2025 lapse in appropriations: revised release dates and notices*. https://www.bls.gov/bls/2025-lapse-revised-release-dates.htm
- NOAA National Centers for Environmental Information. *nClimDiv state readme* (state code list). https://www.ncei.noaa.gov/monitoring-content/data/us/climdiv/monthly/current/state-readme.txt
- U.S. Bureau of Labor Statistics. *Unemployment Rate* ([ST]UR) and *All Employees: Total Nonfarm* ([ST]NA) for the 50 states and DC, retrieved from FRED, Federal Reserve Bank of St. Louis; https://fred.stlouisfed.org/series/ILUR (example series), November 19, 2026.

**Software**

- Mölder, F., et al. (2021). Sustainable data analysis with Snakemake. *F1000Research, 10*, 33. https://doi.org/10.12688/f1000research.29032.2 (Snakemake version 9.27.2 used)
- McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, 56–61. https://doi.org/10.25080/Majora-92bf1922-00a (pandas version 3.1.1 used)
- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95. https://doi.org/10.1109/MCSE.2007.55 (matplotlib version 3.11.2 used)
- Python Software Foundation. *Python* (version 3.12). https://www.python.org
