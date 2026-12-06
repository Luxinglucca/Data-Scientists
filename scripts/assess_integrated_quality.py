"""Assess quality of the integrated panel: accuracy, completeness, timeliness, consistency."""
from pathlib import Path
import re
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PANEL = ROOT / "data" / "integrated" / "state_month_panel.csv"
CHECKS_CSV = ROOT / "results" / "integrated_quality_checks.csv"
REPORT_MD = ROOT / "results" / "integrated_quality_report.md"

RATE, EMP, TEMP, FEMA = "unemployment_rate", "nonfarm_employment_thousands", "avg_temp_f", "fema_declarations"

STATES = set(
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO "
    "MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()
)

checks = []


def check(dimension, name, passed, detail):
    checks.append({"dimension": dimension, "check": name,
                   "result": "PASS" if passed else "FAIL", "detail": detail})


df = pd.read_csv(PANEL)
n_months = df["year_month"].nunique()
n_states = df["state"].nunique()

# ACCURACY: values fall in plausible ranges
r, e, t = df[RATE].dropna(), df[EMP].dropna(), df[TEMP].dropna()
check("Accuracy", "Unemployment rate between 0 and 40 (%)", r.between(0, 40).all(),
      f"min={r.min():.1f}, max={r.max():.1f}")
check("Accuracy", "Nonfarm employment (thousands) is positive", (e > 0).all(),
      f"min={e.min():.1f}, max={e.max():.1f}")
check("Accuracy", "Monthly mean temperature between -40 and 110 F", t.between(-40, 110).all(),
      f"min={t.min():.1f}, max={t.max():.1f}")
check("Accuracy", "FEMA declaration counts are non-negative", (df[FEMA] >= 0).all(),
      f"max={df[FEMA].max()}")
summer = df[df["year_month"].str[5:7].isin(["06", "07", "08"])][TEMP].mean()
winter = df[df["year_month"].str[5:7].isin(["12", "01", "02"])][TEMP].mean()
check("Accuracy", "Summer is warmer than winter (sanity check on month alignment)", summer > winter,
      f"summer mean={summer:.1f} F, winter mean={winter:.1f} F")

# COMPLETENESS: coverage and missingness
missing_states = sorted(STATES - set(df["state"]))
check("Completeness", "All 50 states + DC present", not missing_states,
      f"{n_states} jurisdictions; missing={missing_states}")
check("Completeness", "Rows = jurisdictions x months", len(df) == n_states * n_months,
      f"{len(df)} rows vs {n_states} x {n_months}")
for col in (RATE, EMP, TEMP):
    pct = df[col].isna().mean() * 100
    no_temp = sorted(df.loc[df[col].isna(), "state"].unique()) if pct else []
    check("Completeness", f"Missing share of {col} under 5%", pct < 5,
          f"{pct:.2f}% missing; jurisdictions affected={no_temp}")

# TIMELINESS: temporal coverage and recency
months = pd.PeriodIndex(sorted(df["year_month"].unique()), freq="M")
full = pd.period_range(months.min(), months.max(), freq="M")
check("Timeliness", "No gaps in monthly sequence", len(full) == len(months),
      f"{months.min()} to {months.max()} ({len(months)} of {len(full)} months)")
months_old = (pd.Timestamp.today().to_period("M") - months.max()).n
check("Timeliness", "Latest month is within 12 months of the run date", months_old <= 12,
      f"latest month {months.max()}, {months_old} months before run date")
latest = df[df["year_month"] == str(months.max())]
check("Timeliness", "Latest month has data for both FRED measures",
      latest[[RATE, EMP]].notna().all().all(),
      f"temperature present for {latest[TEMP].notna().sum()} of {len(latest)} jurisdictions")

# CONSISTENCY: keys, formats, uniformity
dups = df.duplicated(["state", "year_month"]).sum()
check("Consistency", "No duplicate state-month keys", dups == 0, f"{dups} duplicates")
check("Consistency", "year_month format YYYY-MM everywhere",
      df["year_month"].map(lambda s: bool(re.fullmatch(r"\d{4}-\d{2}", s))).all(), "")
bad = sorted(set(df["state"]) - STATES)
check("Consistency", "All state codes are valid postal codes", not bad, f"invalid={bad}")
per_state = df.groupby("state").size()
check("Consistency", "Every jurisdiction has the same number of months", per_state.nunique() == 1,
      f"min={per_state.min()}, max={per_state.max()}")

# JOIN COVERAGE: evidence that the three sources actually linked
temp_missing_states = sorted(df.loc[df[TEMP].isna(), "state"].unique())
check("Completeness", "Temperature gaps confined to jurisdictions NOAA does not fully cover (DC, HI start)",
      set(temp_missing_states) <= {"DC", "HI"}, f"jurisdictions with gaps={temp_missing_states}")
rate_missing_months = sorted(df.loc[df[RATE].isna(), "year_month"].unique())
check("Completeness", "Missing unemployment rates confined to a single source-wide month",
      len(rate_missing_months) <= 1, f"months={rate_missing_months}")
covered = df[df["state"] != "DC"][TEMP].notna().mean() * 100
check("Consistency", "At least 99% of non-DC state-months matched a NOAA temperature record",
      covered >= 99, f"{covered:.2f}% matched")
fema_months = (df[FEMA] > 0).mean() * 100
check("Consistency", "FEMA declarations present in a plausible share of state-months (5-60%)",
      5 <= fema_months <= 60, f"{fema_months:.1f}% of state-months have at least one declaration")

out = pd.DataFrame(checks)
CHECKS_CSV.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(CHECKS_CSV, index=False)

passed = int((out["result"] == "PASS").sum())
lines = [
    "# Integrated Data Quality Report", "",
    f"Panel: `data/integrated/state_month_panel.csv` ({len(df):,} rows, {n_states} jurisdictions, "
    f"{n_months} months, {months.min()} to {months.max()}).", "",
    f"**{passed} of {len(out)} checks passed.**", "",
]
for dim in ("Accuracy", "Completeness", "Timeliness", "Consistency"):
    lines += [f"## {dim}", "", "| Check | Result | Detail |", "|---|---|---|"]
    for _, row in out[out["dimension"] == dim].iterrows():
        lines.append(f"| {row['check']} | {row['result']} | {row['detail']} |")
    lines.append("")
REPORT_MD.write_text("\n".join(lines))
print(f"{passed}/{len(out)} checks passed -> {REPORT_MD}")