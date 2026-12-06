"""Integrate cleaned FRED, NOAA, and FEMA data into one state-month panel.

Linkage key: (state postal code, year_month 'YYYY-MM').
  FRED : one row per series-month; state = first two letters of series_id
  NOAA : numeric climate-division state code mapped to postal code
  FEMA : one row per county per declaration; collapsed to unique disasters per state-month
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CLEANED = ROOT / "data" / "cleaned"
FRED_FILE = CLEANED / "fred_state_monthly_cleaned.csv"
NOAA_FILE = CLEANED / "noaa_state_monthly_temperature_cleaned.csv"
FEMA_FILE = CLEANED / "fema_declarations_cleaned.csv"
OUT_FILE = ROOT / "data" / "integrated" / "state_month_panel.csv"
KEYS = ["state", "year_month"]

STATES = set(
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO "
    "MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()
)
# FEMA incident types treated as weather-related. Edit this set to change the definition.
WEATHER_INCIDENT_TYPES = {
    "Severe Storm", "Hurricane", "Flood", "Snowstorm", "Severe Ice Storm", "Tornado",
    "Winter Storm", "Tropical Storm", "Coastal Storm", "Freezing", "Straight-Line Winds",
    "Mud/Landslide", "Drought", "Typhoon",
}

# NOAA climate-division state codes: alphabetical 1-48 (contiguous states), 50 = Alaska
_NOAA_ORDER = (
    "AL AZ AR CA CO CT DE FL GA ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV "
    "NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY"
).split()
NOAA_CODE_TO_POSTAL = dict(zip(range(1, 49), _NOAA_ORDER))
NOAA_CODE_TO_POSTAL[49] = "HI"
NOAA_CODE_TO_POSTAL[50] = "AK"

def load_fred():
    fred = pd.read_csv(FRED_FILE)
    fred["state"] = fred["series_id"].str[:2].str.upper()
    wide = fred.pivot(index=KEYS, columns="measure", values="value").reset_index()
    wide.columns.name = None
    rename = {}
    for col in wide.columns:
        if "unemploy" in col.lower():
            rename[col] = "unemployment_rate"
        elif "nonfarm" in col.lower():
            rename[col] = "nonfarm_employment_thousands"
    wide = wide.rename(columns=rename)
    for needed in ("unemployment_rate", "nonfarm_employment_thousands"):
        if needed not in wide.columns:
            raise ValueError(f"Could not find {needed} in FRED measures: {list(wide.columns)}")
    return wide


def load_noaa():
    noaa = pd.read_csv(NOAA_FILE)
    noaa["state"] = noaa["noaa_state_code"].map(NOAA_CODE_TO_POSTAL)
    unmapped = sorted(noaa.loc[noaa["state"].isna(), "noaa_state_code"].unique())
    if unmapped:
        print(f"WARNING: dropping unmapped NOAA state codes: {unmapped}")
    noaa = noaa.dropna(subset=["state"])
    return noaa[KEYS + ["avg_temp_f"]]


def load_fema():
    fema = pd.read_csv(FEMA_FILE)
    fema["state"] = fema["state"].astype(str).str.strip().str.upper()
    fema = fema[fema["state"].isin(STATES)]          # drops territories (PR, GU, VI, AS, MP)
    # Anchor to when the incident began; fall back to the cleaned year_month
    begin = fema["incident_begin_date"].astype(str).str[:7]
    fema["year_month"] = begin.where(begin.str.fullmatch(r"\d{4}-\d{2}"), fema["year_month"])
    total = fema.groupby(KEYS)["disaster_number"].nunique().rename("fema_declarations")
    weather = (
        fema[fema["incident_type"].isin(WEATHER_INCIDENT_TYPES)]
        .groupby(KEYS)["disaster_number"].nunique().rename("fema_weather_declarations")
    )
    return pd.concat([total, weather], axis=1).fillna(0).astype(int).reset_index()


def main():
    fred, noaa, fema = load_fred(), load_noaa(), load_fema()

    # Restrict to months where every FRED measure exists
    measures = ["unemployment_rate", "nonfarm_employment_thousands"]
    start = max(fred.loc[fred[m].notna(), "year_month"].min() for m in measures)
    end = min(fred.loc[fred[m].notna(), "year_month"].max() for m in measures)
    fred = fred[(fred["year_month"] >= start) & (fred["year_month"] <= end)]
    print(f"Panel period: {start} to {end}")

    panel = fred.merge(noaa, on=KEYS, how="left", validate="one_to_one")
    panel = panel.merge(fema, on=KEYS, how="left", validate="one_to_one")
    for col in ("fema_declarations", "fema_weather_declarations"):
        panel[col] = panel[col].fillna(0).astype(int)
    panel = panel.sort_values(KEYS).reset_index(drop=True)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    panel.to_csv(OUT_FILE, index=False)
    print(f"Wrote {len(panel)} rows, {panel['state'].nunique()} states -> {OUT_FILE}")
    print("Missing values per column:")
    print(panel.isna().sum())


if __name__ == "__main__":
    main()