# Run from the repo root:
#   snakemake --cores 1
# Steps:
#   1. acquire
#   2. assess raw quality
#   3. clean
#   4. integrate
#   5. assess integrated quality
#   6. analyze (findings)

import sys
from glob import glob

# Use the same Python that is running Snakemake (works on Windows and Mac)
PY = f'"{sys.executable}"'

# Raw data files
NOAA_RAW = "data/raw/noaa_climdiv_tmpcst_raw.txt"
NOAA_META = "data/raw/noaa_climdiv_tmpcst_raw.meta.json"
FEMA_RAW = "data/raw/fema_declarations_raw.csv"
FRED_RAW = sorted(glob("data/raw/fred_*_raw.csv"))  # 102 files
FRED_META = "data/raw/fred_raw.meta.json"
CHECKSUMS = "data/raw/checksums.sha256"

# Cleaned and integrated files
NOAA_CLEAN = "data/cleaned/noaa_state_monthly_temperature_cleaned.csv"
FEMA_CLEAN = "data/cleaned/fema_declarations_cleaned.csv"
FRED_CLEAN = "data/cleaned/fred_state_monthly_cleaned.csv"
PANEL = "data/integrated/state_month_panel.csv"

# Analysis outputs from findings.py
FINDINGS = [
    "results/overall_results.csv",
    "results/season_region_results.csv",
    "results/unemployment_results.csv",
    "results/employment_results.csv",
    "results/region_employment_results.csv",
    "results/region_unemployment_results.csv",
    "results/season_employment_results.csv",
    "results/season_unemployment_results.csv",
    "results/weather_employment.png",
]


rule all:
    input:
        "results/integrated_quality_report.md",
        FINDINGS,


# 1. acquire
# Skips files already in data/raw/. Runs one at a time since all three
# write to checksums.sha256.

rule acquire_noaa:
    output:
        touch("logs/acquire_noaa.done"),
    shell:
        f"{PY} scripts/acquire_noaa.py"

rule acquire_fema:
    input:
        "logs/acquire_noaa.done",
    output:
        touch("logs/acquire_fema.done"),
    shell:
        f"{PY} scripts/acquire_fema.py"

rule acquire_fred:
    input:
        "logs/acquire_fema.done",
    output:
        touch("logs/acquire_fred.done"),
    shell:
        f"{PY} scripts/acquire_fred.py"


# 2. assess raw quality

rule assess_raw_quality:
    input:
        "logs/acquire_noaa.done",
        "logs/acquire_fema.done",
        "logs/acquire_fred.done",
        NOAA_RAW,
        NOAA_META,
        FEMA_RAW,
        FRED_RAW,
        FRED_META,
        CHECKSUMS,
    output:
        "results/raw_quality_checks.csv",
        "results/raw_quality_report.md",
        "results/raw_quality_fred_series.csv",
    shell:
        f"{PY} scripts/assess_raw_quality.py"


# 3. clean (each needs the raw quality report first)

rule clean_noaa:
    input:
        NOAA_RAW,
        "results/raw_quality_report.md",
    output:
        NOAA_CLEAN,
        "results/cleaning_log_noaa.csv",
    shell:
        f"{PY} scripts/clean_noaa.py"

rule clean_fema:
    input:
        FEMA_RAW,
        "results/raw_quality_report.md",
    output:
        FEMA_CLEAN,
        "results/cleaning_log_fema.csv",
    shell:
        f"{PY} scripts/clean_fema.py"

rule clean_fred:
    input:
        FRED_RAW,
        "results/raw_quality_report.md",
    output:
        FRED_CLEAN,
        "results/cleaning_log_fred.csv",
    shell:
        f"{PY} scripts/clean_fred.py"


# 4. integrate (join on state + year-month)

rule integrate:
    input:
        FRED_CLEAN,
        NOAA_CLEAN,
        FEMA_CLEAN,
    output:
        PANEL,
    shell:
        f"{PY} scripts/integrate_data.py"


# 5. assess integrated quality

rule assess_integrated_quality:
    input:
        PANEL,
    output:
        "results/integrated_quality_checks.csv",
        "results/integrated_quality_report.md",
    shell:
        f"{PY} scripts/assess_integrated_quality.py"


# 6. analyze (needs the integrated quality report first)

rule findings:
    input:
        PANEL,
        "results/integrated_quality_report.md",
    output:
        FINDINGS,
    shell:
        f"{PY} scripts/findings.py"
