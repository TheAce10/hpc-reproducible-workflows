"""
climate_analysis.py
===================
HPC Linux Fundamentals — First Assignment
Assignment: Climate Data Analysis

This script reads a CSV file of weather observations from three US airports,
performs summary statistics, identifies extreme weather days, and generates
a set of plots saved as PNG files.

Usage (shell):
    python climate_analysis.py

Usage (with a custom data file):
    python climate_analysis.py --input my_data.csv --output my_results/

Author:  [Your Name]
Date:    [Today's Date]
Course:  HPC Linux Fundamentals
"""

# ── Standard library ─────────────────────────────────────────
import argparse
import os
import sys

# ── Third-party libraries ────────────────────────────────────
# If these are missing, install them:
#   pip install pandas matplotlib numpy
try:
    import pandas as pd
    import matplotlib
    matplotlib.use("Agg")          # Non-interactive backend — required on HPC clusters
    import matplotlib.pyplot as plt
    import numpy as np
except ImportError as e:
    print(f"ERROR: Missing library — {e}")
    print("Install with:  pip install pandas matplotlib numpy")
    sys.exit(1)


# ─────────────────────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────────────────────
DEFAULT_INPUT  = "climate_data.csv"
DEFAULT_OUTPUT = "results"

# Colour palette — one colour per station (used consistently across all plots)
STATION_COLORS = {
    "Boston Logan":      "#000000",   # Navy
    "Chicago OHare":     "#222222",   # Teal
    "Los Angeles LAX":   "#414141",   # Amber
}

CONDITION_COLORS = {
    "Clear":  "#3B82F6",
    "Cloudy": "#94A3B8",
    "Rainy":  "#0D9488",
    "Snow":   "#E0F2FE",
}


# ─────────────────────────────────────────────────────────────
# STEP 1 — Load and validate the data
# ─────────────────────────────────────────────────────────────
def load_data(filepath):
    """Read the CSV and do basic validation."""
    print(f"\n[1/5] Loading data from: {filepath}")

    if not os.path.exists(filepath):
        print(f"  ERROR: File not found — {filepath}")
        sys.exit(1)

    df = pd.read_csv(filepath, parse_dates=["date"])

    # Basic validation
    required_cols = [
        "station_id", "station_name", "date",
        "max_temp_c", "min_temp_c", "precipitation_mm",
        "wind_speed_kmh", "humidity_pct", "condition"
    ]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        print(f"  ERROR: Missing columns: {missing}")
        sys.exit(1)

    print(f"  Loaded {len(df):,} rows across {df['station_name'].nunique()} stations.")
    print(f"  Date range: {df['date'].min().date()}  to  {df['date'].max().date()}")
    print(f"  Stations:   {', '.join(df['station_name'].unique())}")

    # Derived columns
    df["avg_temp_c"]  = (df["max_temp_c"] + df["min_temp_c"]) / 2
    df["temp_range_c"] = df["max_temp_c"] - df["min_temp_c"]
    df["month"]        = df["date"].dt.month
    df["month_name"]   = df["date"].dt.strftime("%b")

    return df


# ─────────────────────────────────────────────────────────────
# STEP 2 — Summary statistics
# ─────────────────────────────────────────────────────────────
def compute_summary(df):
    """Compute per-station and per-month summary statistics."""
    print("\n[2/5] Computing summary statistics …")

    # Per-station summary
    station_summary = (
        df.groupby("station_name")
        .agg(
            days_recorded    = ("date",             "count"),
            avg_max_temp     = ("max_temp_c",        "mean"),
            avg_min_temp     = ("min_temp_c",        "mean"),
            hottest_day      = ("max_temp_c",        "max"),
            coldest_day      = ("min_temp_c",        "min"),
            total_precip_mm  = ("precipitation_mm",  "sum"),
            avg_wind_kmh     = ("wind_speed_kmh",    "mean"),
            avg_humidity_pct = ("humidity_pct",      "mean"),
        )
        .round(2)
        .reset_index()
    )

    # Per-station, per-month summary
    monthly_summary = (
        df.groupby(["station_name", "month", "month_name"])
        .agg(
            avg_temp   = ("avg_temp_c",       "mean"),
            total_rain = ("precipitation_mm", "sum"),
            avg_wind   = ("wind_speed_kmh",   "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values(["station_name", "month"])
    )

    # Condition frequency per station
    condition_counts = (
        df.groupby(["station_name", "condition"])
        .size()
        .reset_index(name="days")
    )

    # Print a readable summary to the terminal
    print("\n  ── Per-Station Summary ──────────────────────────────────")
    print(station_summary.to_string(index=False))

    return station_summary, monthly_summary, condition_counts


# ─────────────────────────────────────────────────────────────
# STEP 3 — Find extreme days
# ─────────────────────────────────────────────────────────────
def find_extremes(df):
    """Identify notable weather events."""
    print("\n[3/5] Identifying extreme weather days …")

    extremes = {}

    # Hottest and coldest overall
    hottest_row = df.loc[df["max_temp_c"].idxmax()]
    coldest_row = df.loc[df["min_temp_c"].idxmin()]
    wettest_row = df.loc[df["precipitation_mm"].idxmax()]
    windiest_row = df.loc[df["wind_speed_kmh"].idxmax()]

    extremes["hottest"]  = hottest_row
    extremes["coldest"]  = coldest_row
    extremes["wettest"]  = wettest_row
    extremes["windiest"] = windiest_row

    print(f"\n  Hottest day : {hottest_row['date'].date()}  "
          f"{hottest_row['station_name']}  "
          f"Max {hottest_row['max_temp_c']:.1f}°C")

    print(f"  Coldest day : {coldest_row['date'].date()}  "
          f"{coldest_row['station_name']}  "
          f"Min {coldest_row['min_temp_c']:.1f}°C")

    print(f"  Wettest day : {wettest_row['date'].date()}  "
          f"{wettest_row['station_name']}  "
          f"{wettest_row['precipitation_mm']:.1f} mm")

    print(f"  Windiest day: {windiest_row['date'].date()}  "
          f"{windiest_row['station_name']}  "
          f"{windiest_row['wind_speed_kmh']:.1f} km/h")

    # Days above 25°C
    hot_days = df[df["max_temp_c"] >= 25.0]
    print(f"\n  Days with max temp >= 25°C: {len(hot_days)}")

    # Days with precipitation
    rainy_days = df[df["precipitation_mm"] > 0]
    print(f"  Days with any precipitation: {len(rainy_days)} "
          f"({100 * len(rainy_days) / len(df):.1f}% of all records)")

    return extremes


# ─────────────────────────────────────────────────────────────
# STEP 4 — Generate plots
# ─────────────────────────────────────────────────────────────
def make_plots(df, monthly_summary, condition_counts, output_dir):
    """Create and save four(now five) analysis plots based on all or a specified station. """
    print(f"\n[4/5] Generating plots → {output_dir}/")
    os.makedirs(output_dir, exist_ok=True)

    stations = df["station_name"].unique()

    # ── Plot 1: Temperature trends over time (line chart) ────
    fig, ax = plt.subplots(figsize=(12, 5))
    for station in stations:
        sub = df[df["station_name"] == station].sort_values("date")
        color = STATION_COLORS.get(station, "grey")
        ax.plot(sub["date"], sub["max_temp_c"],
                color=color, linewidth=1.8, label=f"{station} (max)")
        ax.fill_between(sub["date"], sub["min_temp_c"], sub["max_temp_c"],
                        color=color, alpha=0.12)

    ax.axhline(0, color="black", linewidth=0.8, linestyle="--", alpha=0.4)
    ax.set_title("Daily Temperature Range by Station (Jan–Apr 2024)",
                 fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Date", fontsize=11)
    ax.set_ylabel("Temperature (°C)", fontsize=11)
    ax.legend(fontsize=10, framealpha=0.9)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    path1 = os.path.join(output_dir, "plot1_temperature_trends.png")
    fig.savefig(path1, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {path1}")

    # ── Plot 2: Monthly average temperature (bar chart) ──────
    months  = sorted(monthly_summary["month"].unique())
    mnames  = monthly_summary[monthly_summary["station_name"] == stations[0]]\
                .sort_values("month")["month_name"].tolist()

    x       = np.arange(len(months))
    bar_w   = 0.25
    fig, ax = plt.subplots(figsize=(10, 5))

    for i, station in enumerate(stations):
        sub    = monthly_summary[monthly_summary["station_name"] == station]\
                     .sort_values("month")
        color  = STATION_COLORS.get(station, "grey")
        ax.bar(x + i * bar_w, sub["avg_temp"], bar_w,
               label=station, color=color, alpha=0.88, edgecolor="white")

    ax.set_xticks(x + bar_w)
    ax.set_xticklabels(mnames, fontsize=11)
    ax.set_title("Monthly Average Temperature by Station (2024)",
                 fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Month", fontsize=11)
    ax.set_ylabel("Avg Temperature (°C)", fontsize=11)
    ax.legend(fontsize=10, framealpha=0.9)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    path2 = os.path.join(output_dir, "plot2_monthly_avg_temp.png")
    fig.savefig(path2, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {path2}")

    # ── Plot 3: Total precipitation per month (stacked bar) ──
    fig, ax = plt.subplots(figsize=(10, 5))
    bottom  = np.zeros(len(months))

    for i, station in enumerate(stations):
        sub   = monthly_summary[monthly_summary["station_name"] == station]\
                    .sort_values("month")
        color = STATION_COLORS.get(station, "grey")
        ax.bar(mnames, sub["total_rain"].values, label=station,
               color=color, alpha=0.88, bottom=bottom, edgecolor="white")
        bottom += sub["total_rain"].values

    ax.set_title("Total Monthly Precipitation by Station (2024)",
                 fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Month", fontsize=11)
    ax.set_ylabel("Precipitation (mm)", fontsize=11)
    ax.legend(fontsize=10, framealpha=0.9)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    path3 = os.path.join(output_dir, "plot3_precipitation.png")
    fig.savefig(path3, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {path3}")

    # ── Plot 4: Weather condition breakdown (pie charts) ──────
    fig, axes = plt.subplots(1, len(stations), figsize=(13, 5))
    if len(stations) == 1:
        axes = [axes]

    for ax, station in zip(axes, stations):
        sub    = condition_counts[condition_counts["station_name"] == station]
        labels = sub["condition"].tolist()
        sizes  = sub["days"].tolist()
        colors = [CONDITION_COLORS.get(c, "#CBD5E1") for c in labels]

        wedges, texts, autotexts = ax.pie(
            sizes, labels=labels, colors=colors,
            autopct="%1.0f%%", startangle=90,
            pctdistance=0.82, textprops={"fontsize": 10}
        )
        for autotext in autotexts:
            autotext.set_fontweight("bold")

        ax.set_title(station, fontsize=12, fontweight="bold", pad=10)

    fig.suptitle("Weather Condition Distribution (Jan–Apr 2024)",
                 fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    path4 = os.path.join(output_dir, "plot4_conditions.png")
    fig.savefig(path4, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {path4}")

    # ── Plot 5: Wind speed vs humidity (scatter plot) ────────
    fig, ax = plt.subplots(figsize=(10, 6))
    for station in stations:
        sub   = df[df["station_name"] == station]
        color = STATION_COLORS.get(station, "grey")
        ax.scatter(sub["humidity_pct"], sub["wind_speed_kmh"],
                   label=station, color=color, alpha=0.6, s=40, edgecolors="black", linewidth=0.5)

    ax.set_title("Wind Speed vs Humidity by Station (Jan–Apr 2024)",
                 fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Humidity (%)", fontsize=11)
    ax.set_ylabel("Wind Speed (km/h)", fontsize=11)
    ax.legend(fontsize=10, framealpha=0.9)
    ax.grid(linestyle="--", alpha=0.4)
    fig.tight_layout()
    path5 = os.path.join(output_dir, "plot5_wind_vs_humidity.png")
    fig.savefig(path5, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {path5}")

    return [path1, path2, path3, path4, path5]


# ─────────────────────────────────────────────────────────────
# STEP 5 — Save summary CSV report
# ─────────────────────────────────────────────────────────────
def save_report(station_summary, monthly_summary, output_dir):
    """Save summary tables as CSV files."""
    print(f"\n[5/5] Saving summary CSV reports …")

    os.makedirs(output_dir, exist_ok=True)

    p1 = os.path.join(output_dir, "summary_by_station.csv")
    p2 = os.path.join(output_dir, "summary_by_month.csv")

    station_summary.to_csv(p1, index=False)
    monthly_summary.to_csv(p2, index=False)

    print(f"  Saved: {p1}")
    print(f"  Saved: {p2}")


# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────
def parse_args():
    parser = argparse.ArgumentParser(
        description="Climate Data Analysis — HPC Linux Fundamentals Assignment"
    )
    parser.add_argument(
        "--input", "-i",
        default=DEFAULT_INPUT,
        help=f"Path to the input CSV file (default: {DEFAULT_INPUT})"
    )
    parser.add_argument(
        "--output", "-o",
        default=DEFAULT_OUTPUT,
        help=f"Output directory for plots and reports (default: {DEFAULT_OUTPUT}/)"
    )
    parser.add_argument(
        "--station", "-s",
        default=None,
        help="Filter analysis to a specific station by name (optional)"
    )
    return parser.parse_args()


def main():
    print("=" * 60)
    print("  Climate Data Analysis")
    print("  HPC Linux Fundamentals — First Assignment")
    print("=" * 60)

    args = parse_args()

    # Run the pipeline
    df = load_data(args.input)

    # Filter by station if specified
    if args.station:
        available_stations = df["station_name"].unique().tolist()
        if args.station not in available_stations:
            print(f"\n  ERROR: Station '{args.station}' not found.")
            print(f"  Available stations: {', '.join(available_stations)}")
            sys.exit(1)
        print(f"\n  Filtering to station: {args.station}")
        df = df[df["station_name"] == args.station]

    station_summary, monthly_summary, conds  = compute_summary(df)
    extremes                                 = find_extremes(df)
    plots                                    = make_plots(df, monthly_summary, conds, args.output)
    save_report(station_summary, monthly_summary, args.output)

    print("\n" + "=" * 60)
    print("  Analysis complete!")
    print(f"  Results saved in:  {args.output}/")
    print("  Files:")
    for p in plots:
        print(f"    {p}")
    print(f"    {args.output}/summary_by_station.csv")
    print(f"    {args.output}/summary_by_month.csv")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
