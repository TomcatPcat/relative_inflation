"""PNG charts for the static dashboard."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

INK = "#1c2833"
MUTED = "#5d6d7e"
GRID = "#e5e8eb"
ALL_ITEMS = "#2c3e50"
HOUSEHOLD = "#1a5276"
Q_COLORS = {
    "Q1": "#1f4e79",
    "Q2": "#2e86ab",
    "Q3": "#1e8449",
    "Q4": "#d68910",
    "Q5": "#c0392b",
}
D_COLORS = [
    "#1f4e79",
    "#2471a3",
    "#2e86ab",
    "#148f77",
    "#1e8449",
    "#b7950b",
    "#d68910",
    "#ca6f1e",
    "#c0392b",
    "#7b241c",
]
AGE_COLORS = {
    "<30": "#1f4e79",
    "30-39": "#2e86ab",
    "40-54": "#1e8449",
    "55-64": "#d68910",
    "65-74": "#c0392b",
    "75+": "#6c3483",
}
TENURE_COLORS = {
    "owner_free_clear": "#1f4e79",
    "owner_mortgage": "#d68910",
    "renter": "#c0392b",
}
PROVINCE_COLORS = [
    "#1f4e79",
    "#2e86ab",
    "#148f77",
    "#1e8449",
    "#b7950b",
    "#d68910",
    "#ca6f1e",
    "#c0392b",
    "#6c3483",
    "#2c3e50",
]


def _style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": "#d5d8dc",
            "axes.labelcolor": INK,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "text.color": INK,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.grid": True,
            "grid.color": GRID,
            "grid.linewidth": 0.6,
            "axes.axisbelow": True,
        }
    )


def _wrap(text: str, width: int = 118) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        if len(trial) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _footer_lines(cpi_range: str, extra: str = "") -> list[str]:
    blocks = []
    if extra:
        blocks.append(extra)
    blocks.append(
        "Adapted from Statistics Canada, Consumer Price Index, monthly, not seasonally adjusted, "
        f"table 18-10-0004, {cpi_range}. This does not constitute an endorsement by Statistics Canada of this product."
    )
    blocks.append(
        "Adapted from Statistics Canada, Survey of Household Spending: Public Use Microdata File, "
        "catalogue 62M0004X, reference years 2017, 2019, 2021 and 2023. "
        "This does not constitute an endorsement by Statistics Canada of this product."
    )
    lines: list[str] = []
    for block in blocks:
        lines.extend(_wrap(block))
    return lines


def _finish(
    fig: plt.Figure,
    dest: Path,
    *,
    title: str,
    subtitle: str,
    cpi_range: str,
    extra: str = "",
    top: float = 0.86,
) -> None:
    footer = _footer_lines(cpi_range, extra)
    bottom = 0.045 + 0.028 * len(footer)
    fig.tight_layout(rect=(0.01, bottom, 0.99, top))
    fig.suptitle(title, x=0.01, y=0.985, ha="left", va="top", fontsize=13, fontweight="bold")
    fig.text(0.01, 0.935, subtitle, ha="left", va="top", fontsize=8.5, color=MUTED)
    y = 0.012
    for line in reversed(footer):
        fig.text(0.01, y, line, ha="left", va="bottom", fontsize=7, color=MUTED)
        y += 0.026
    dest.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(dest, dpi=120, facecolor="white")
    plt.close(fig)


def _dates(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series + "-01")


def twelve_month_groups(
    frame: pd.DataFrame,
    *,
    groups: list[str],
    labels: dict[str, str],
    colors: dict[str, str] | list[str],
    title: str,
    subtitle: str,
    dest: Path,
    cpi_range: str,
    all_items: pd.Series | None = None,
) -> None:
    _style()
    fig, ax = plt.subplots(figsize=(10.4, 6.4))
    for i, group in enumerate(groups):
        part = frame.loc[frame["group"] == group].sort_values("date")
        color = colors[group] if isinstance(colors, dict) else colors[i]
        latest = part.iloc[-1]
        ax.plot(
            _dates(part["date"]),
            part["inflation"] * 100,
            color=color,
            lw=1.8,
            label=f"{labels[group]} ({latest['inflation'] * 100:.2f}%)",
        )
    if all_items is not None:
        ax.plot(
            all_items.index,
            all_items.values * 100,
            color=ALL_ITEMS,
            lw=1.4,
            ls="--",
            label=f"All-items CPI ({all_items.iloc[-1] * 100:.2f}%)",
        )
    ax.set_ylabel("Twelve-month inflation (percent)")
    ax.set_xlabel("Month")
    ax.legend(frameon=False, fontsize=8, loc="upper left", ncol=2)
    _finish(fig, dest, title=title, subtitle=subtitle, cpi_range=cpi_range)


def cumulative_gap_groups(
    frame: pd.DataFrame,
    *,
    groups: list[str],
    labels: dict[str, str],
    colors: dict[str, str] | list[str],
    title: str,
    subtitle: str,
    dest: Path,
    cpi_range: str,
) -> None:
    _style()
    fig, ax = plt.subplots(figsize=(10.4, 6.4))
    plot = frame.loc[frame["date"] >= "2019-01"]
    for i, group in enumerate(groups):
        part = plot.loc[plot["group"] == group].sort_values("date")
        color = colors[group] if isinstance(colors, dict) else colors[i]
        latest = part.iloc[-1]
        gap = latest["cum_gap"] * 100
        sign = "+" if gap > 0 else ""
        ax.plot(
            _dates(part["date"]),
            part["cum_gap"] * 100,
            color=color,
            lw=1.8,
            label=f"{labels[group]} ({sign}{gap:.2f} pp)",
        )
    ax.axhline(0, color=ALL_ITEMS, lw=1.0)
    ax.set_ylabel("Cumulative gap versus all-items (percentage points)")
    ax.set_xlabel("Month")
    ax.legend(frameon=False, fontsize=8, loc="best", ncol=2)
    _finish(fig, dest, title=title, subtitle=subtitle, cpi_range=cpi_range)


def all_household_chart(frame: pd.DataFrame, dest: Path, cpi_range: str, latest_label: str) -> None:
    _style()
    fig, axes = plt.subplots(2, 1, figsize=(10.4, 7.6), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    dates = _dates(frame["date"])
    axes[0].plot(dates, frame["all_items_inflation"] * 100, color=ALL_ITEMS, lw=1.6, label="All-items CPI")
    axes[0].plot(dates, frame["inflation"] * 100, color=HOUSEHOLD, lw=1.8, label="All-household index")
    last = frame.iloc[-1]
    axes[0].set_ylabel("Twelve-month inflation (percent)")
    axes[0].legend(frameon=False, fontsize=8)
    axes[1].plot(dates, frame["inflation_gap"] * 100, color=HOUSEHOLD, lw=1.6)
    axes[1].axhline(0, color=ALL_ITEMS, lw=1.0)
    axes[1].set_ylabel("Gap versus all-items (percentage points)")
    axes[1].set_xlabel("Month")
    subtitle = (
        f"Twelve-month inflation. Latest month: {latest_label}. "
        f"All-household {last['inflation'] * 100:.2f}%. All-items {last['all_items_inflation'] * 100:.2f}%."
    )
    _finish(
        fig,
        dest,
        title="All-household inflation versus all-items CPI, Canada",
        subtitle=subtitle,
        cpi_range=cpi_range,
        top=0.88,
    )


def ranking_chart(
    ranking: pd.DataFrame,
    dest: Path,
    cpi_range: str,
    peak_label: str,
    latest_label: str,
) -> None:
    _style()
    fig, axes = plt.subplots(2, 2, figsize=(11.4, 9.0))
    panels = [
        ("inc_q", "Income quintile"),
        ("cons_d", "Consumption decile"),
        ("age_band", "Age of the reference person"),
        ("tenure", "Tenure"),
    ]
    for ax, (grouping, title) in zip(axes.ravel(), panels):
        part = ranking.loc[ranking["grouping"] == grouping].copy()
        groups = list(dict.fromkeys(part.sort_values("rank")["group"]))
        # Keep a stable group order from the latest ranks only for drawing;
        # each line still uses that group's own ranks.
        groups = list(dict.fromkeys(part["group"]))
        for group in groups:
            row_peak = part.loc[(part["group"] == group) & (part["window"] == "peak")].iloc[0]
            row_latest = part.loc[(part["group"] == group) & (part["window"] == "latest")].iloc[0]
            ax.plot(
                [0, 1],
                [row_peak["rank"], row_latest["rank"]],
                marker="o",
                lw=1.6,
            )
            ax.text(
                1.04,
                row_latest["rank"],
                f"{row_latest['label']}  {row_latest['inflation'] * 100:.2f}%",
                ha="left",
                va="center",
                fontsize=7,
            )
            ax.text(
                -0.04,
                row_peak["rank"],
                f"{row_peak['inflation'] * 100:.2f}%",
                ha="right",
                va="center",
                fontsize=7,
            )
        n = int(part["rank"].max())
        ax.set_ylim(n + 0.6, 0.4)
        ax.set_xlim(-0.38, 1.85)
        ax.set_xticks([0, 1], [peak_label, latest_label])
        ax.set_ylabel("Rank")
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    _finish(
        fig,
        dest,
        title=f"Twelve-month inflation ranking: {peak_label} peak versus {latest_label}",
        subtitle="Rank 1 is the highest twelve-month rate. Left labels are peak-month rates. Right labels are latest-month rates.",
        cpi_range=cpi_range,
        top=0.88,
    )


def provincial_all_household_gap(frame: pd.DataFrame, dest: Path, cpi_range: str, latest_label: str) -> None:
    _style()
    fig, ax = plt.subplots(figsize=(10.6, 6.8))
    plot = frame.loc[(frame["grouping"] == "province") & (frame["date"] >= "2019-01")]
    provinces = list(dict.fromkeys(plot["geography"]))
    for i, province in enumerate(provinces):
        part = plot.loc[plot["geography"] == province].sort_values("date")
        latest = part.iloc[-1]["cum_gap"] * 100
        sign = "+" if latest > 0 else ""
        ax.plot(
            _dates(part["date"]),
            part["cum_gap"] * 100,
            color=PROVINCE_COLORS[i % len(PROVINCE_COLORS)],
            lw=1.6,
            label=f"{province} ({sign}{latest:.2f} pp)",
        )
    ax.axhline(0, color=ALL_ITEMS, lw=1.0)
    ax.set_ylabel("Cumulative gap versus provincial all-items (percentage points)")
    ax.set_xlabel("Month")
    ax.legend(frameon=False, fontsize=7, ncol=2, loc="best")
    _finish(
        fig,
        dest,
        title="Provincial all-household cumulative gap versus provincial all-items",
        subtitle=(
            f"Price rise since the 2019 average. Latest month: {latest_label}. "
            "Zero is each province’s all-items CPI."
        ),
        cpi_range=cpi_range,
        extra="Provincial fine basket, updated path. Atlantic indexes use 2019 shares through 2018.",
    )


def provincial_quintile_gap_bars(latest: pd.DataFrame, dest: Path, cpi_range: str, latest_label: str) -> None:
    _style()
    fig, ax = plt.subplots(figsize=(10.6, 6.8))
    q = latest.loc[latest["grouping"] == "province_inc_q"].copy()
    provinces = list(dict.fromkeys(latest.loc[latest["grouping"] == "province", "geography"]))
    labels = []
    q1_vals = []
    q5_vals = []
    for province in provinces:
        labels.append(province)
        q1 = q.loc[(q["geography"] == province) & (q["group"].str.endswith("Q1"))]
        q5 = q.loc[(q["geography"] == province) & (q["group"].str.endswith("Q5"))]
        q1_vals.append(float(q1.iloc[0]["cum_gap"]) * 100 if len(q1) else float("nan"))
        q5_vals.append(float(q5.iloc[0]["cum_gap"]) * 100 if len(q5) else float("nan"))
    y = range(len(labels))
    height = 0.38
    ax.barh([i + height / 2 for i in y], q1_vals, height=height, color=Q_COLORS["Q1"], label="Q1, lowest income")
    ax.barh([i - height / 2 for i in y], q5_vals, height=height, color=Q_COLORS["Q5"], label="Q5, highest income")
    ax.axvline(0, color=ALL_ITEMS, lw=1.0)
    ax.set_yticks(list(y), labels)
    ax.invert_yaxis()
    ax.set_xlabel("Cumulative gap versus provincial all-items (percentage points)")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    _finish(
        fig,
        dest,
        title=f"Published provincial income-quintile gaps, {latest_label}",
        subtitle="Price rise since the 2019 average. Prince Edward Island Q5 is unpublished on the updated path and is omitted.",
        cpi_range=cpi_range,
        extra="Provincial fine basket, updated path. Published cells only.",
    )


def canada_us_gap_chart(
    series: pd.DataFrame,
    dest: Path,
    cpi_range: str,
    us_last_label: str,
    extra: str,
) -> None:
    _style()
    fig, ax = plt.subplots(figsize=(10.4, 6.4))
    ax.plot(series["date"], series["canada_gap_pp"], color=HOUSEHOLD, lw=2.0, label="Canada Q1 minus Q5")
    ax.plot(series["date"], series["us_gap_pp"], color="#c0392b", lw=2.0, label="United States Q1 minus Q5")
    ax.axhline(0, color=ALL_ITEMS, lw=1.0)
    ax.set_ylabel("Cumulative Q1 minus Q5 gap (percentage points)")
    ax.set_xlabel("Month")
    ax.legend(frameon=False, fontsize=8)
    _finish(
        fig,
        dest,
        title="Canada and the United States: cumulative income-quintile gap",
        subtitle=(
            f"Q1 minus Q5 price rise from the 2019 average through {us_last_label}. "
            "A positive gap means the lowest-income quintile’s prices rose more."
        ),
        cpi_range=cpi_range,
        extra=extra,
        top=0.86,
    )
