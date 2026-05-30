"""
Script to generate multi‑dimensional data visualizations for the
CMP_SC‑8630 data visualization assignment.  The script loads three
real‑world datasets related to climate and hydrology and produces
visualizations that explore patterns across multiple variables and
dimensions.  The resulting figures are saved to the ``output``
directory.  The datasets used here include:

* ``weather_data.csv`` – daily weather observations for multiple
  cities in New Zealand (2016–2017) containing temperature,
  humidity, wind, pressure and precipitation variables.  Source:
  mosaicData package within the Rdatasets collection.
* ``global_temp.csv`` – NASA Goddard Institute for Space Studies
  (GISTEMP) global land–ocean temperature anomalies from 1880 to
  2025.  Monthly anomalies relative to the 1951–1980 baseline are
  provided.  Source: NASA GISS via data.giss.nasa.gov.
* ``minnesota_weather.csv`` – monthly weather summary for six
  Minnesota agricultural sites (1927–1936) including cooling and
  heating degree days, precipitation and temperature extremes.
  Source: agridat package within Rdatasets.

The visualizations include heatmaps, scatter plots and line charts
to illustrate how variables such as temperature, humidity and
precipitation vary over time and across different locations.
"""

import os
from typing import List

import matplotlib.lines as mlines
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def ensure_output_dir(path: str) -> None:
    """Ensure that the output directory exists."""
    os.makedirs(path, exist_ok=True)


# ---------------------------------------------------------------------------
# Visualization 1 – Weather heatmap
# ---------------------------------------------------------------------------

def plot_weather_heatmap(df: pd.DataFrame, outdir: str) -> str:
    """Create a heatmap of average temperature by city and month.

    Parameters
    ----------
    df : pandas.DataFrame
        Weather data with columns ``city``, ``month`` and ``avg_temp``.
    outdir : str
        Directory to write the output image.

    Returns
    -------
    str
        Path to the saved figure.
    """
    # 1. Compute average monthly temperature for each city
    monthly_avg = (
        df.groupby(["city", "month"])["avg_temp"]
        .mean()
        .reset_index()
    )

    # 2. Pivot to a city × month matrix
    pivot = monthly_avg.pivot(index="city", columns="month", values="avg_temp")

    # 3. Sort columns in calendar order (1–12)
    pivot = pivot.sort_index(axis=1)

    # 4. Draw the heatmap
    fig, ax = plt.subplots(figsize=(10, 4))
    sns.heatmap(
        pivot,
        ax=ax,
        cmap="coolwarm",
        annot=True,
        fmt=".1f",
        linewidths=0.4,
        linecolor="white",
        cbar_kws={"label": "Average temperature (°F)"},
    )

    # 5. Labels and title
    ax.set_title("Average monthly temperature by city", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Month", fontsize=11)
    ax.set_ylabel("City", fontsize=11)
    ax.tick_params(axis="x", rotation=0)
    ax.tick_params(axis="y", rotation=0)

    # 6. Save
    plt.tight_layout()
    out_path = os.path.join(outdir, "weather_heatmap.png")
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


# ---------------------------------------------------------------------------
# Visualization 2 – Weather scatter plot
# ---------------------------------------------------------------------------

def plot_weather_scatter(df: pd.DataFrame, outdir: str) -> str:
    """Create a scatter plot exploring relationships between humidity,
    temperature and precipitation.

    Each point represents a daily observation.  The x‑axis shows
    average humidity, the y‑axis shows average temperature in Fahrenheit,
    the marker size encodes precipitation and colour encodes the city.
    Separate legends are provided for city and precipitation to avoid
    overlap.

    Parameters
    ----------
    df : pandas.DataFrame
        Weather data with columns ``avg_humidity``, ``avg_temp``,
        ``precip`` and ``city``.
    outdir : str
        Directory to write the output image.

    Returns
    -------
    str
        Path to the saved figure.
    """
    # 1. Clean the 'precip' column
    df = df.copy()
    df["precip"] = pd.to_numeric(df["precip"], errors="coerce").fillna(0.0)

    # 2. Figure setup
    fig, ax = plt.subplots(figsize=(9, 6))

    # 3. Marker size range
    size_range = (20, 300)

    # Determine the colour palette for cities
    cities = df["city"].unique()
    palette = sns.color_palette("tab10", n_colors=len(cities))
    color_map = dict(zip(cities, palette))

    # 4. Scatter plot (legend=False so we can build custom legends)
    sns.scatterplot(
        data=df,
        x="avg_humidity",
        y="avg_temp",
        hue="city",
        size="precip",
        sizes=size_range,
        alpha=0.65,
        legend=False,
        ax=ax,
        palette=palette,
    )

    # 5. Custom city legend (hue)
    city_handles = [
        mlines.Line2D(
            [], [],
            marker="o",
            linestyle="None",
            color=color_map[city],
            markersize=7,
            label=city,
        )
        for city in cities
    ]
    leg1 = ax.legend(
        handles=city_handles,
        loc="upper left",
        bbox_to_anchor=(1.02, 1.0),
        title="City",
        frameon=True,
        fontsize=9,
        title_fontsize=10,
    )
    ax.add_artist(leg1)

    # 6. Custom precipitation size legend
    precip_vals = df["precip"]
    max_precip = precip_vals.max()
    # Representative quantile values (0 %, 33 %, 66 %, 100 %)
    quant_values = np.linspace(0, max_precip, 4)
    size_handles = [
        plt.scatter(
            [], [],
            s=np.interp(v, [0, max_precip], size_range),
            color="grey",
            alpha=0.65,
            label=f"{v:.2f} in",
        )
        for v in quant_values
    ]
    ax.legend(
        handles=size_handles,
        loc="lower left",
        bbox_to_anchor=(1.02, 0.0),
        title="Precipitation",
        frameon=True,
        fontsize=9,
        title_fontsize=10,
    )

    # 7. Title and axis labels
    ax.set_title(
        "Daily weather: temperature vs humidity with precipitation (size)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Average relative humidity (%)", fontsize=11)
    ax.set_ylabel("Average temperature (°F)", fontsize=11)

    # 8. Save
    plt.tight_layout()
    out_path = os.path.join(outdir, "weather_scatter.png")
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


# ---------------------------------------------------------------------------
# Visualization 3 – Global temperature anomalies heatmap
# ---------------------------------------------------------------------------

def plot_global_temp_heatmap(df: pd.DataFrame, outdir: str) -> str:
    """Create a heatmap of global temperature anomalies by year and month.

    Parameters
    ----------
    df : pandas.DataFrame
        Global temperature anomalies where rows correspond to years and
        columns to months (Jan–Dec).  The DataFrame should include
        numeric values for anomalies.  Missing values are allowed and
        will appear as blank cells.
    outdir : str
        Directory to write the output image.

    Returns
    -------
    str
        Path to the saved figure.
    """
    # Month abbreviations in calendar order
    month_abbr = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    month_num_map = {abbr: i + 1 for i, abbr in enumerate(month_abbr)}

    # 1. Reshape wide → long, keeping only months Jan–Dec
    long_df = df.melt(
        id_vars="Year",
        value_vars=month_abbr,
        var_name="Month",
        value_name="Anomaly",
    )

    # 2. Map month abbreviations to numbers
    long_df["MonthNum"] = long_df["Month"].map(month_num_map)

    # 3. Pivot to Year × MonthNum matrix
    pivot = long_df.pivot(index="Year", columns="MonthNum", values="Anomaly")

    # 4. Sort years in ascending order
    pivot = pivot.sort_index(ascending=True)

    # 5. Figure setup
    fig, ax = plt.subplots(figsize=(10, 8))

    # 6. Draw the heatmap
    sns.heatmap(
        pivot,
        ax=ax,
        cmap="coolwarm",
        vmin=-1.5,
        vmax=1.5,
        linewidths=0,
        linecolor="white",
        cbar_kws={"label": "Temperature anomaly (°C relative to 1951–1980)"},
    )

    # 7. Customise x-ticks to show month abbreviations
    ax.set_xticks(np.arange(len(month_abbr)) + 0.5)
    ax.set_xticklabels(month_abbr, rotation=45, ha="right", fontsize=9)

    # Thin out y-tick labels to every 4 years for readability (matches output style)
    ytick_labels = pivot.index.tolist()
    step = 4
    ax.set_yticks(
        [i + 0.5 for i, y in enumerate(ytick_labels) if y % step == 0]
    )
    ax.set_yticklabels(
        [y for y in ytick_labels if y % step == 0],
        rotation=0,
        fontsize=8,
    )

    # 8. Title and axis labels
    ax.set_title(
        "Global land–ocean temperature anomalies (1880–2025)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Month", fontsize=11)
    ax.set_ylabel("Year", fontsize=11)

    # 9. Save
    plt.tight_layout()
    out_path = os.path.join(outdir, "global_temp_heatmap.png")
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


# ---------------------------------------------------------------------------
# Visualization 4 – Minnesota precipitation line chart
# ---------------------------------------------------------------------------

def plot_minnesota_precip_line(df: pd.DataFrame, outdir: str) -> str:
    """Create a line chart of monthly precipitation by site over time.

    This figure shows how precipitation varies across the six Minnesota
    sites from 1927 to 1936.  Each line corresponds to a site and
    month; values are aggregated by year and month.

    Parameters
    ----------
    df : pandas.DataFrame
        Minnesota weather data with columns ``site``, ``year``, ``mo`` (month) and
        ``precip``.
    outdir : str
        Directory to write the output image.

    Returns
    -------
    str
        Path to the saved figure.
    """
    # 1. Build a datetime column from year and month (day = 1)
    df = df.copy()
    df["date"] = pd.to_datetime(
        {"year": df["year"], "month": df["mo"], "day": 1}
    )

    # 2. Figure setup
    fig, ax = plt.subplots(figsize=(10, 6))

    # 3. Line plot
    sns.lineplot(
        data=df,
        x="date",
        y="precip",
        hue="site",
        ax=ax,
        linewidth=1.5,
        alpha=0.9,
    )

    # 4. Title
    ax.set_title(
        "Monthly precipitation by Minnesota site (1927–1936)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )

    # Axis labels
    ax.set_xlabel("Year", fontsize=11)
    ax.set_ylabel("Precipitation (inches)", fontsize=11)

    # Format x-axis as years only
    import matplotlib.dates as mdates
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")

    # 5. Legend outside the plot
    ax.legend(
        bbox_to_anchor=(1.05, 1),
        loc="upper left",
        title="Site",
        frameon=True,
        fontsize=9,
        title_fontsize=10,
    )

    # 6. Save
    plt.tight_layout()
    out_path = os.path.join(outdir, "minnesota_precip_line.png")
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> List[str]:
    """Run all visualizations and return a list of generated file paths."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    out_dir = os.path.join(base_dir, "output")
    ensure_output_dir(out_dir)
    figures: List[str] = []

    # Load and plot weather data
    weather_path = os.path.join(data_dir, "weather_data.csv")
    weather_df = pd.read_csv(weather_path)
    # Plot heatmap and scatter
    figures.append(plot_weather_heatmap(weather_df, out_dir))
    figures.append(plot_weather_scatter(weather_df, out_dir))

    # Load and plot global temperature anomalies
    global_path = os.path.join(data_dir, "global_temp.csv")
    global_df = pd.read_csv(global_path, skiprows=1)
    # Replace *** with NA and convert to numeric
    global_df = global_df.replace("***", pd.NA)
    for col in global_df.columns[1:]:
        global_df[col] = pd.to_numeric(global_df[col], errors="coerce")
    figures.append(plot_global_temp_heatmap(global_df, out_dir))

    # Load and plot Minnesota weather data
    minn_path = os.path.join(data_dir, "minnesota_weather.csv")
    minn_df = pd.read_csv(minn_path)
    figures.append(plot_minnesota_precip_line(minn_df, out_dir))
    return figures


if __name__ == "__main__":
    generated = main()
    print("Generated figures:")
    for path in generated:
        print(path)