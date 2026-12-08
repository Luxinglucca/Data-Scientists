# Data Dictionary

This file describes every column in the integrated panel and the three cleaned files. Row counts and value ranges are from the files committed in the final release. Machine-readable metadata for the integrated panel is in [`metadata.json`](metadata.json).

Conventions used in all files:

- **Format:** CSV, UTF-8, comma-separated, with a header row.
- **Missing values:** empty cells. No values were imputed.
- **Months:** `year_month` is always text in `YYYY-MM` format (for example `2008-05`). It is the key used to join the sources.
- **States:** two-letter U.S. postal codes (for example `IL`). The project covers the 50 states and DC.

## Integrated panel

**File:** [`data/integrated/state_month_panel.csv`](../data/integrated/state_month_panel.csv), built by [`scripts/integrate_data.py`](../scripts/integrate_data.py)

**Rows:** 22,491, one per state per month (51 jurisdictions x 441 months, January 1990 to September 2026)
**Primary key:** `state` + `year_month` (unique)

| Column | Type | Units | Description | Source | Range / values | Missing |
|---|---|---|---|---|---|---|
| `state` | text | | Two-letter postal code of the state or DC | All three, mapped to postal codes | 51 codes (50 states + DC) | 0 |
| `year_month` | text (`YYYY-MM`) | | Calendar month of the observation | All three | 1990-01 to 2026-09 | 0 |
| `nonfarm_employment_thousands` | decimal | thousands of persons | All employees, total nonfarm, seasonally adjusted (FRED series `<ST>NA`) | FRED / BLS | 195.7 to 18,163.0 | 0 |
| `unemployment_rate` | decimal | percent | Unemployment rate, seasonally adjusted (FRED series `<ST>UR`) | FRED / BLS | 1.7 to 30.5 | 51 (October 2025 for every jurisdiction; BLS did not collect it during the federal shutdown) |
| `avg_temp_f` | decimal | degrees Fahrenheit | Statewide average temperature for the month | NOAA nClimDiv | -12.8 to 89.2 | 453 (all of DC, which NOAA does not cover, and Hawaii in 1990, before its record starts) |
| `fema_declarations` | integer | count | Number of distinct FEMA disasters (unique `disaster_number`) whose incident **began** in this state and month, all incident types | OpenFEMA | 0 to 38 | 0 (months with no disaster are 0) |
| `fema_weather_declarations` | integer | count | Same as `fema_declarations`, counting only weather-related incident types (see list below) | OpenFEMA | 0 to 5 | 0 |

**Weather-related incident types** (defined in `WEATHER_INCIDENT_TYPES` in `scripts/integrate_data.py`): Severe Storm, Hurricane, Flood, Snowstorm, Severe Ice Storm, Tornado, Winter Storm, Tropical Storm, Coastal Storm, Freezing, Straight-Line Winds, Mud/Landslide, Drought, Typhoon. Fire is not included because wildfires are only partly driven by weather.

## Cleaned FRED file

**File:** [`data/cleaned/fred_state_monthly_cleaned.csv`](../data/cleaned/fred_state_monthly_cleaned.csv), built by [`scripts/clean_fred.py`](../scripts/clean_fred.py)

**Rows:** 53,499, one per series per month (102 series, 1976-01 to 2026-09). Long format: both measures are stacked in the `value` column.
**Primary key:** `series_id` + `year_month`

| Column | Type | Units | Description | Range / values |
|---|---|---|---|---|
| `series_id` | text | | FRED series ID. The first two letters are the state postal code; the suffix is the measure (`UR` = unemployment rate, `NA` = total nonfarm employment) | 102 IDs, for example `ILUR`, `ILNA` |
| `measure` | text | | What `value` measures | `unemployment_rate_pct`, `nonfarm_employment_thousands` |
| `seasonal_adjustment` | text | | Whether the series is seasonally adjusted | `seasonally_adjusted` (all rows) |
| `year_month` | text (`YYYY-MM`) | | Month of the observation | 1976-01 to 2026-09 (nonfarm series start 1990-01) |
| `value` | decimal | percent or thousands of persons, depending on `measure` | The observed value | 1.7 to 18,163.0 |

## Cleaned NOAA file

**File:** [`data/cleaned/noaa_state_monthly_temperature_cleaned.csv`](../data/cleaned/noaa_state_monthly_temperature_cleaned.csv), built by [`scripts/clean_noaa.py`](../scripts/clean_noaa.py)

**Rows:** 77,588, one per NOAA state code per month (50 codes, 1895-01 to 2026-10)
**Primary key:** `noaa_state_code` + `year_month`

| Column | Type | Units | Description | Range / values |
|---|---|---|---|---|
| `noaa_state_code` | text (3 digits) | | NOAA's numeric state code: `001` (Alabama) through `048` (Wyoming) in alphabetical order of the contiguous states, `049` = Hawaii, `050` = Alaska. Mapped to postal codes during integration | `001` to `050` |
| `year` | integer | | Calendar year | 1895 to 2026 |
| `month` | integer | | Calendar month | 1 to 12 |
| `year_month` | text (`YYYY-MM`) | | Year and month combined | 1895-01 to 2026-10 |
| `avg_temp_f` | decimal | degrees Fahrenheit | Statewide average temperature for the month. NOAA's missing-value flag (-99.90) was removed during cleaning | -14.1 to 89.2 |

Alaska starts in 1925 and Hawaii in 1991-01; the other 48 states start in 1895. DC is not covered by NOAA.

## Cleaned FEMA file

**File:** [`data/cleaned/fema_declarations_cleaned.csv`](../data/cleaned/fema_declarations_cleaned.csv), built by [`scripts/clean_fema.py`](../scripts/clean_fema.py)

**Rows:** 68,111, one per declared county or area within a disaster (5,098 distinct disasters, 1953-05 to 2026-10). One disaster usually has many rows; count distinct `disaster_number` to count disasters.
**Primary key:** `id`

| Column | Type | Description | Range / values |
|---|---|---|---|
| `id` | text (UUID) | FEMA's unique ID for the record | unique |
| `disaster_number` | integer | FEMA's number for the disaster. Shared by all county rows of the same disaster | 1 to 5,679 |
| `fema_declaration_string` | text | FEMA's label for the declaration: type, disaster number, and state (for example `DR-4332-TX`) | 5,098 values |
| `declaration_type` | text | `DR` = major disaster, `EM` = emergency, `FM` = fire management assistance | `DR`, `EM`, `FM` |
| `state` | text | Two-letter postal code. Territories were removed during cleaning | 50 states + DC |
| `fips_state_code` | text (2 digits) | Federal FIPS code for the state | `01` to `56` |
| `fips_county_code` | text (3 digits) | Federal FIPS code for the county. `000` means a statewide declaration | `000` to `840` |
| `designated_area` | text | Name of the declared area, for example `Adams (County)` or `Statewide` | |
| `incident_type` | text | FEMA's category for the incident, for example Hurricane, Flood, Severe Storm, Biological | 27 categories |
| `declaration_date` | date (`YYYY-MM-DD`) | Date the declaration was made | 1953-05-02 onward |
| `incident_begin_date` | date (`YYYY-MM-DD`) | Date the incident began | 1953-05-02 onward |
| `incident_end_date` | date (`YYYY-MM-DD`) | Date the incident ended. Empty if FEMA has no end date or the end date was before the begin date | 616 empty |
| `ih_program_declared` | True/False | Whether the Individuals and Households program was declared | |
| `ia_program_declared` | True/False | Whether the Individual Assistance program was declared | |
| `pa_program_declared` | True/False | Whether the Public Assistance program was declared | |
| `hm_program_declared` | True/False | Whether the Hazard Mitigation program was declared | |
| `year_month` | text (`YYYY-MM`) | Month of `incident_begin_date`. Used to assign the disaster to a state-month during integration | 1953-05 to 2026-10 |

## Raw files

The raw files in `data/raw/` are kept exactly as downloaded. Their formats, sources, download dates, and checksums are described in the README's Data profile section, the `*.meta.json` files, and [`data_sources_and_licenses.md`](data_sources_and_licenses.md).
