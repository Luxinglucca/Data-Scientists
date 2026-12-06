# Raw data quality report

Generated 2026-12-06. Inputs: raw files in `/Users/helentur/Desktop/Data-Scientists/data/raw` (unmodified).

Summary: 39 PASS, 3 WARN, 0 FAIL, 5 INFO

## all

| Dimension | Check | Status | Detail |
|---|---|---|---|
| accuracy | raw files match recorded SHA-256 | **PASS** | 104 verified; changed: none |
| completeness | every raw file has a checksum | **PASS** | no checksum for: none |
| completeness | every checksum has a file | **PASS** | missing files: none |

## FRED

| Dimension | Check | Status | Detail |
|---|---|---|---|
| completeness | unemployment: series for all 50 states + DC | **PASS** | 51/51 states; missing: none |
| consistency | unemployment: same latest month in every series | **PASS** | latest months: 2026-09 |
| completeness | unemployment: covers analysis window start (1990-01) | **PASS** | latest first-observation: 1976-01 |
| timeliness | unemployment: latest observation within 120 days | **PASS** | latest 2026-09, 96 days ago |
| completeness | nonfarm: series for all 50 states + DC | **PASS** | 51/51 states; missing: none |
| consistency | nonfarm: same latest month in every series | **PASS** | latest months: 2026-09 |
| completeness | nonfarm: covers analysis window start (1990-01) | **PASS** | latest first-observation: 1990-01 |
| timeliness | nonfarm: latest observation within 120 days | **PASS** | latest 2026-09, 96 days ago |
| completeness | missing-value placeholders ('.') | **INFO** | 51 across 51 series |
| accuracy | all values numeric | **PASS** | 0 non-numeric values |
| accuracy | unemployment rate within 0-30% | **WARN** | range 1.7 to 30.5 |
| accuracy | nonfarm employment positive | **PASS** | min 195.7 |
| consistency | no duplicate dates | **PASS** | 0 duplicates |
| consistency | no gaps in monthly sequence | **PASS** | 0 missing months; series: none |
| consistency | dates are valid and first-of-month | **PASS** | 0 unparseable, 0 not on the 1st |

## NOAA

| Dimension | Check | Status | Detail |
|---|---|---|---|
| accuracy | every line has the 94-character data layout and parses | **PASS** | 0 malformed lines of 12810 |
| consistency | element code is 02 (average temperature) and division 0 | **PASS** | elements ['02'], divisions ['0'] |
| consistency | non-state codes present (regions/national) | **INFO** | 48 codes, e.g. 101, 102, 103, 104, 105, 106 ... (+42 more); removed in cleaning |
| completeness | state codes 001-050 present | **PASS** | 50 present; absent: none (049 Hawaii and DC are expected to be absent) |
| consistency | no duplicate state-years | **PASS** | 0 duplicates |
| completeness | no missing years within a state's record | **PASS** | states with gaps: none |
| completeness | contiguous states start 1895, Alaska (050) 1925 | **WARN** | min year 1895; Alaska starts 1925 |
| completeness | missing sentinel (-99.90) only in latest year | **PASS** | 100 sentinels total; 0 before 2026 |
| accuracy | values within NOAA's documented range (-50..140 F) | **PASS** | observed -14.1 to 89.2 |
| accuracy | values plausible for state averages (-40..100 F) | **PASS** | observed -14.1 to 89.2 |
| accuracy | July warmer than January in every state-year | **PASS** | 0 exceptions of 6474 |
| consistency | same latest month for every state | **PASS** | latest months: 2026-10 |
| timeliness | latest state-month within 100 days | **PASS** | latest 2026-10, 66 days ago |
| timeliness | download date and NOAA file version recorded | **PASS** | climdiv-tmpcst-v1.0.0-20261105 downloaded 2026-11-18T04:55:29+00:00 |

## FEMA

| Dimension | Check | Status | Detail |
|---|---|---|---|
| completeness | expected columns present | **PASS** | missing: none |
| completeness | row and disaster counts | **INFO** | 70,599 rows, 5,286 distinct disasters (one row per county/area) |
| completeness | key columns populated | **PASS** | blank %: none |
| consistency | state values are 50 states + DC | **INFO** | 2488 rows in territories/other: PR=2116, MP=97, VI=87, AS=76, MH=53, FM=31, GU=27, PW=1; dropped in cleaning |
| completeness | all 50 states + DC have declarations | **PASS** | missing: none |
| accuracy | incidentBeginDate parses as a date | **PASS** | 0 unparseable (blank ones counted above) |
| accuracy | incident begin dates between 1953 and today | **PASS** | range 1953-05-02 to 2026-10-22 |
| accuracy | incident end not before begin | **WARN** | 2 rows |
| accuracy | declaration date not before incident begin | **INFO** | 153 rows declared before incident began (normal for anticipatory emergency declarations) |
| accuracy | declarationType in DR/EM/FM/FS | **PASS** | counts: DR=46742, EM=21692, FM=2165 |
| consistency | no duplicate id values | **PASS** | 0 duplicate ids, 0 fully identical rows |
| consistency | one fipsStateCode per state | **PASS** | states with >1 code: none |
| consistency | one incident begin date per disaster within a state | **PASS** | 0 disaster-states have several begin dates (month assignment may differ across county rows) |
| timeliness | latest declaration within 180 days | **PASS** | latest declaration 2026-10-27 |
| timeliness | FEMA's lastRefresh within 60 days of today | **PASS** | lastRefresh 2026-11-13 |
