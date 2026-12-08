import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/integrated/state_month_panel.csv") 
df["date"] = pd.to_datetime(df["year_month"])
df = df.sort_values(["state", "date"]).reset_index(drop=True)
df["month"] = df["date"].dt.month

seasons = {1: "Winter", 2: "Winter", 3: "Spring", 4: "Spring",
           5: "Spring", 6: "Summer", 7: "Summer", 8: "Summer",
           9: "Fall", 10: "Fall", 11: "Fall", 12: "Winter"}
df["season"] = df["month"].map(seasons)

regions = {
    "Northeast": "CT ME MA NH RI VT NJ NY PA",
    "Midwest": "IL IN MI OH WI IA KS MN MO NE ND SD",
    "South": "DE FL GA MD NC SC VA DC WV AL KY MS TN AR LA OK TX",
    "West": "AZ CO ID MT NV NM UT WY AK CA HI OR WA"
}
for region in regions:
    df.loc[df["state"].isin(regions[region].split()), "region"] = region

# Define extreme weather as bottom 10% (cold) and top 10% (hot) of temps in a month
groups = df.groupby(["state", "month"])["avg_temp_f"]
df["low_temp"] = groups.transform("quantile", q=0.10)
df["high_temp"] = groups.transform("quantile", q=0.90)
df["temperature"] = "Normal"
df.loc[df["avg_temp_f"] <= df["low_temp"], "temperature"] = "Extreme cold"
df.loc[df["avg_temp_f"] >= df["high_temp"], "temperature"] = "Extreme heat"
df.loc[df["avg_temp_f"].isna(), "temperature"] = pd.NA

# A weather disaster month has at least one FEMA weather-related declaration
df["disaster"] = "No weather disaster"
df.loc[df["fema_weather_declarations"] > 0, "disaster"] = "Weather disaster"

# Calculate changes from the month BEFORE the event through months 1-6. Also calculate the change during the event month (month = 0)
for i in range(7):
    unemployment_before = df.groupby("state")["unemployment_rate"].shift(1)
    employment_before = df.groupby("state")["nonfarm_employment_thousands"].shift(1)
    unemployment_after = df.groupby("state")["unemployment_rate"].shift(-i)
    employment_after = df.groupby("state")["nonfarm_employment_thousands"].shift(-i)
    df["unemployment_" + str(i)] = unemployment_after - unemployment_before
    df["employment_" + str(i)] = 100 * (employment_after / employment_before - 1)

# Compare event months with normal months within each state and calendar month
def compare(data, exposure, event, reference, lag):
    rows = []
    for month in lag:
        for outcome in ["unemployment", "employment"]:
            column = outcome + "_" + str(month)
            averages = data.groupby(["state", "month", exposure])[column].mean().unstack()
            counts = data.groupby(["state", "month", exposure])[column].count().unstack()
            if event not in averages.columns or reference not in averages.columns:
                continue
            differences = (averages[event] - averages[reference]).dropna()
            rows.append({"event": event, "month": month, "outcome": outcome,
                         "difference": differences.mean(),
                         "matched_groups": len(differences),
                         "event_observations": counts.loc[differences.index, event].sum(),
                         "reference_observations": counts.loc[differences.index, reference].sum()})
    return pd.DataFrame(rows)

def analyze(data):
    cold = compare(data, "temperature", "Extreme cold", "Normal", range(1, 7))
    heat = compare(data, "temperature", "Extreme heat", "Normal", range(1, 7))
    disaster = compare(data, "disaster", "Weather disaster","No weather disaster", range(7))
    return pd.concat([cold, heat, disaster], ignore_index=True)

# overall associations
overall = analyze(df)

# repeat the comparisons by event season and region.
subgroup_results = []
for variable in ["season", "region"]:
    for group in df[variable].dropna().unique():
        result = analyze(df[df[variable] == group])
        result["group_type"] = variable
        result["group"] = group
        subgroup_results.append(result)

subgroups = pd.concat(subgroup_results, ignore_index=True)
print("\nSEASON AND REGION RESULTS (1, 3 AND 6 MONTHS)")
print(subgroups[subgroups["month"].isin([1, 3, 6])].round(3).to_string(index=False))

overall.to_csv("overall_results.csv", index=False)
subgroups.to_csv("season_region_results.csv", index=False)

# Plot results into interpretable figure
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for i, outcome in enumerate(["unemployment", "employment"]):
    for event in overall["event"].unique():
        plot_data = overall[(overall["outcome"] == outcome) &
                            (overall["event"] == event)]
        axes[i].plot(plot_data["month"], plot_data["difference"],
                     marker="o", label=event)
    axes[i].axhline(0, color="gray", linestyle="--")
    axes[i].set_xlabel("Months after event (0 = event month)")
    axes[i].set_xticks(range(7))
    axes[i].grid(alpha=0.2)
    axes[i].legend()
axes[0].set_title("Unemployment rate")
axes[0].set_ylabel("Difference in change (percentage points)")
axes[1].set_title("Nonfarm employment")
axes[1].set_ylabel("Difference in growth (percentage points)")
fig.suptitle("Labor market changes after extreme weather vs. comparison months")
plt.tight_layout()
plt.savefig("weather_employment.png")
plt.show()

# Display preliminary findings as named pandas DataFrames
results = overall[overall["month"] > 0]
events = ["Extreme cold", "Extreme heat", "Weather disaster"]

unemployment_results = results[results["outcome"] == "unemployment"].pivot(
    index="month", columns="event", values="difference")
unemployment_results = unemployment_results[events].round(3)

employment_results = results[results["outcome"] == "employment"].pivot(
    index="month", columns="event", values="difference")
employment_results = employment_results[events].round(3)

# Regional and seasonal comparisons for both labor market outcomes.
regional = subgroups[(subgroups["group_type"] == "region") &
                     (subgroups["month"] == 1)]
seasonal = subgroups[(subgroups["group_type"] == "season") &
                     (subgroups["month"] == 1)]

region_results = regional[regional["outcome"] == "employment"].pivot(
    index="group", columns="event", values="difference")[events].round(3)
season_results = seasonal[seasonal["outcome"] == "employment"].pivot(
    index="group", columns="event", values="difference")[events].round(3)
region_unemployment_results = regional[regional["outcome"] == "unemployment"].pivot(
    index="group", columns="event", values="difference")[events].round(3)
season_unemployment_results = seasonal[seasonal["outcome"] == "unemployment"].pivot(
    index="group", columns="event", values="difference")[events].round(3)

print("Unemployment rate changes (percentage points)")
display(unemployment_results)
print("Nonfarm employment growth differences (percentage points)")
display(employment_results)
print("One-month employment growth differences by region")
display(region_results)
print("One-month employment growth differences by season")
display(season_results)
print("One-month unemployment rate changes by region")
display(region_unemployment_results)
print("One-month unemployment rate changes by season")
display(season_unemployment_results)

# Export overall and subgroup results
overall.to_csv("results/overall_results.csv", index=False)
subgroups.to_csv("results/season_region_results.csv", index=False)

# Export individual preliminary results tables
unemployment_results.to_csv("results/unemployment_results.csv")
employment_results.to_csv("results/employment_results.csv")

# Export regional comparisons
region_results.to_csv("results/region_employment_results.csv")
region_unemployment_results.to_csv("results/region_unemployment_results.csv")

# Export seasonal comparisons
season_results.to_csv("results/season_employment_results.csv")
season_unemployment_results.to_csv("results/season_unemployment_results.csv")
