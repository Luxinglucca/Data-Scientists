# Integrated Data Quality Report

Panel: `data/integrated/state_month_panel.csv` (22,491 rows, 51 jurisdictions, 441 months, 1990-01 to 2026-09).

**21 of 21 checks passed.**

## Accuracy

| Check | Result | Detail |
|---|---|---|
| Unemployment rate between 0 and 40 (%) | PASS | min=1.7, max=30.5 |
| Nonfarm employment (thousands) is positive | PASS | min=195.7, max=18163.0 |
| Monthly mean temperature between -40 and 110 F | PASS | min=-12.8, max=89.2 |
| FEMA declaration counts are non-negative | PASS | max=38 |
| Summer is warmer than winter (sanity check on month alignment) | PASS | summer mean=71.7 F, winter mean=33.3 F |

## Completeness

| Check | Result | Detail |
|---|---|---|
| All 50 states + DC present | PASS | 51 jurisdictions; missing=[] |
| Rows = jurisdictions x months | PASS | 22491 rows vs 51 x 441 |
| Missing share of unemployment_rate under 5% | PASS | 0.23% missing; jurisdictions affected=['AK', 'AL', 'AR', 'AZ', 'CA', 'CO', 'CT', 'DC', 'DE', 'FL', 'GA', 'HI', 'IA', 'ID', 'IL', 'IN', 'KS', 'KY', 'LA', 'MA', 'MD', 'ME', 'MI', 'MN', 'MO', 'MS', 'MT', 'NC', 'ND', 'NE', 'NH', 'NJ', 'NM', 'NV', 'NY', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC', 'SD', 'TN', 'TX', 'UT', 'VA', 'VT', 'WA', 'WI', 'WV', 'WY'] |
| Missing share of nonfarm_employment_thousands under 5% | PASS | 0.00% missing; jurisdictions affected=[] |
| Missing share of avg_temp_f under 5% | PASS | 2.01% missing; jurisdictions affected=['DC', 'HI'] |
| Temperature gaps confined to jurisdictions NOAA does not fully cover (DC, HI start) | PASS | jurisdictions with gaps=['DC', 'HI'] |
| Missing unemployment rates confined to a single source-wide month | PASS | months=['2025-10'] |

## Timeliness

| Check | Result | Detail |
|---|---|---|
| No gaps in monthly sequence | PASS | 1990-01 to 2026-09 (441 of 441 months) |
| Latest month is within 12 months of the run date | PASS | latest month 2026-09, 3 months before run date |
| Latest month has data for both FRED measures | PASS | temperature present for 50 of 51 jurisdictions |

## Consistency

| Check | Result | Detail |
|---|---|---|
| No duplicate state-month keys | PASS | 0 duplicates |
| year_month format YYYY-MM everywhere | PASS |  |
| All state codes are valid postal codes | PASS | invalid=[] |
| Every jurisdiction has the same number of months | PASS | min=441, max=441 |
| At least 99% of non-DC state-months matched a NOAA temperature record | PASS | 99.95% matched |
| FEMA declarations present in a plausible share of state-months (5-60%) | PASS | 12.2% of state-months have at least one declaration |
