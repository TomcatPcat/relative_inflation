"""PNG charts for the static dashboard."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

INK = "#1b2430"
MUTED = "#243140"
GRID = "#e6ebf0"
ALL_ITEMS = "#1b2430"
HOUSEHOLD = "#0057b8"
OVERVIEW_HOUSEHOLD = "#8c4a2f"
US_LINE = "#d7263d"
Q_COLORS = {
    "Q1": "#0057b8",
    "Q2": "#008f8c",
    "Q3": "#2e9b3a",
    "Q4": "#e07a00",
    "Q5": "#d7263d",
}
D_COLORS = [
    "#0057b8",
    "#0077c8",
    "#008f8c",
    "#1f9d55",
    "#2e9b3a",
    "#c9a000",
    "#e07a00",
    "#e05a00",
    "#d7263d",
    "#8e1b2c",
]
AGE_COLORS = {
    "<30": "#0057b8",
    "30-39": "#008f8c",
    "40-54": "#2e9b3a",
    "55-64": "#e07a00",
    "65-74": "#d7263d",
    "75+": "#7b2cbf",
}
TENURE_COLORS = {
    "owner_free_clear": "#0057b8",
    "owner_mortgage": "#e07a00",
    "renter": "#d7263d",
}
PROVINCE_COLORS = [
    "#0057b8",
    "#008f8c",
    "#2e9b3a",
    "#c9a000",
    "#e07a00",
    "#d7263d",
    "#7b2cbf",
    "#0b6e4f",
    "#c2185b",
    "#1b2430",
]


def _style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": "#c5ced6",
            "axes.labelcolor": INK,
            "axes.labelsize": 11,
            "xtick.color": INK,
            "ytick.color": INK,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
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
        f"table 18-10-0004, {cpi_range}."
    )
    blocks.append(
        "Adapted from Statistics Canada, Survey of Household Spending: Public Use Microdata File, "
        "catalogue 62M0004X, reference years 2017, 2019, 2021 and 2023."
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
    top: float = 0.80,
    bottom_extra: float = 0.0,
    left: float = 0.16,
    wspace: float | None = None,
    hspace: float | None = None,
) -> None:
    footer = _footer_lines(cpi_range, extra)
    bottom = 0.10 + 0.032 * len(footer) + bottom_extra
    adjust = {"left": left, "right": 0.98, "top": top, "bottom": bottom}
    if wspace is not None:
        adjust["wspace"] = wspace
    if hspace is not None:
        adjust["hspace"] = hspace
    fig.subplots_adjust(**adjust)
    fig.suptitle(title, x=0.01, y=0.985, ha="left", va="top", fontsize=14, fontweight="bold")
    fig.text(0.01, 0.925, subtitle, ha="left", va="top", fontsize=9.5, color=INK)
    y = 0.012
    for line in reversed(footer):
        fig.text(0.01, y, line, ha="left", va="bottom", fontsize=8, color=INK)
        y += 0.028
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
            lw=2.6,
            label=f"{labels[group]} ({latest['inflation'] * 100:.2f}%)",
        )
    if all_items is not None:
        ax.plot(
            all_items.index,
            all_items.values * 100,
            color=ALL_ITEMS,
            lw=2.0,
            ls="--",
            label=f"All-items CPI ({all_items.iloc[-1] * 100:.2f}%)",
        )
    ax.set_ylabel("Twelve-month inflation (percent)")
    ax.set_xlabel("Month")
    n_labels = len(groups) + (1 if all_items is not None else 0)
    if n_labels >= 8:
        ax.legend(
            frameon=False,
            fontsize=8.5,
            loc="upper center",
            bbox_to_anchor=(0.5, -0.16),
            ncol=3,
        )
        _finish(
            fig,
            dest,
            title=title,
            subtitle=subtitle,
            cpi_range=cpi_range,
            bottom_extra=0.16,
        )
    else:
        ax.legend(frameon=False, fontsize=9.5, loc="upper left", ncol=2)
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
            lw=2.6,
            label=f"{labels[group]} ({sign}{gap:.2f} pp)",
        )
    ax.axhline(0, color=ALL_ITEMS, lw=1.2)
    ax.set_ylabel("Cumulative gap versus all-items\n(percentage points)")
    ax.set_xlabel("Month")
    ax.legend(
        frameon=False,
        fontsize=9,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.16),
        ncol=3,
    )
    _finish(fig, dest, title=title, subtitle=subtitle, cpi_range=cpi_range, top=0.80, bottom_extra=0.14)


def all_household_chart(frame: pd.DataFrame, dest: Path, cpi_range: str, latest_label: str) -> None:
    _style()
    fig, axes = plt.subplots(2, 1, figsize=(10.4, 7.6), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    dates = _dates(frame["date"])
    axes[0].plot(dates, frame["all_items_inflation"] * 100, color=ALL_ITEMS, lw=2.2, label="All-items CPI")
    axes[0].plot(dates, frame["inflation"] * 100, color=HOUSEHOLD, lw=2.8, label="All-household index")
    last = frame.iloc[-1]
    axes[0].set_ylabel("Twelve-month inflation (percent)")
    axes[0].legend(frameon=False, fontsize=10)
    axes[1].plot(dates, frame["inflation_gap"] * 100, color=HOUSEHOLD, lw=2.4)
    axes[1].axhline(0, color=ALL_ITEMS, lw=1.2)
    axes[1].set_ylabel("Gap versus all-items (pp)")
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
    fig, axes = plt.subplots(2, 2, figsize=(12.8, 9.2))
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
                lw=2.4,
                color=PROVINCE_COLORS[len(ax.lines) % len(PROVINCE_COLORS)],
            )
            ax.text(
                1.04,
                row_latest["rank"],
                f"{row_latest['label']}  {row_latest['inflation'] * 100:.2f}%",
                ha="left",
                va="center",
                fontsize=8,
            )
            ax.text(
                -0.04,
                row_peak["rank"],
                f"{row_peak['inflation'] * 100:.2f}%",
                ha="right",
                va="center",
                fontsize=8,
            )
        n = int(part["rank"].max())
        ax.set_ylim(n + 0.6, 0.4)
        ax.set_yticks(list(range(1, n + 1)))
        ax.set_xlim(-0.42, 2.55)
        ax.set_xticks([0, 1], [peak_label, latest_label])
        ax.set_ylabel("Rank")
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    _finish(
        fig,
        dest,
        title=f"Twelve-month inflation ranking: {peak_label} peak versus {latest_label}",
        subtitle="Rank 1 is the highest twelve-month rate. Left labels are peak-month rates. Right labels are latest-month rates.",
        cpi_range=cpi_range,
        top=0.78,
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
            lw=2.3,
            label=f"{province} ({sign}{latest:.2f} pp)",
        )
    ax.axhline(0, color=ALL_ITEMS, lw=1.0)
    ax.set_ylabel("Cumulative gap (percentage points)")
    ax.set_xlabel("Month")
    ax.legend(
        frameon=False,
        fontsize=8.5,
        ncol=2,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.16),
    )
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
        top=0.82,
        bottom_extra=0.16,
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
        left=0.24,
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
    ax.plot(series["date"], series["canada_gap_pp"], color=HOUSEHOLD, lw=2.8, label="Canada Q1 minus Q5")
    ax.plot(series["date"], series["us_gap_pp"], color=US_LINE, lw=2.8, label="United States Q1 minus Q5")
    ax.axhline(0, color=ALL_ITEMS, lw=1.2)
    ax.set_ylabel("Cumulative Q1 minus Q5 gap (percentage points)")
    ax.set_xlabel("Month")
    ax.legend(frameon=False, fontsize=10)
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


def group_view_chart(
    frame: pd.DataFrame,
    *,
    label: str,
    color: str,
    dest: Path,
    cpi_range: str,
    latest_label: str,
    all_items: pd.Series | None = None,
) -> None:
    _style()
    fig, axes = plt.subplots(2, 1, figsize=(10.2, 7.2), sharex=False, gridspec_kw={"height_ratios": [1.15, 1]})
    part = frame.sort_values("date")
    axes[0].plot(_dates(part["date"]), part["inflation"] * 100, color=color, lw=2.8, label=label)
    if all_items is not None:
        axes[0].plot(all_items.index, all_items.values * 100, color=ALL_ITEMS, lw=2.0, ls="--", label="All-items CPI")
    axes[0].set_ylabel("Twelve-month inflation (percent)")
    axes[0].legend(frameon=False, fontsize=10)
    gap = part.loc[part["date"] >= "2019-01"]
    axes[1].plot(_dates(gap["date"]), gap["cum_gap"] * 100, color=color, lw=2.8, label=label)
    axes[1].axhline(0, color=ALL_ITEMS, lw=1.2)
    axes[1].set_ylabel("Cumulative gap versus all-items\n(percentage points)")
    axes[1].set_xlabel("Month")
    last = part.iloc[-1]
    _finish(
        fig,
        dest,
        title=f"{label}, Canada",
        subtitle=(
            f"Latest month: {latest_label}. Twelve-month inflation {last['inflation'] * 100:.2f}%. "
            f"Cumulative gap versus all-items {last['cum_gap'] * 100:+.2f} pp."
        ),
        cpi_range=cpi_range,
        top=0.88,
    )


def _overview_bar_color(row: dict) -> str:
    kind = row["kind"]
    group = row["group"]
    if kind == "all_items":
        return ALL_ITEMS
    if kind == "all":
        return OVERVIEW_HOUSEHOLD
    if kind == "inc_q":
        return Q_COLORS[group]
    if kind == "cons_d":
        return D_COLORS[int(group[1:]) - 1]
    if kind == "age_band":
        return AGE_COLORS[group]
    return TENURE_COLORS[group]


def _draw_rate_bars(ax, rows: list[dict], xmax: float) -> None:
    labels = [row["label"] for row in rows]
    values = [row["inflation"] * 100 for row in rows]
    colors = [_overview_bar_color(row) for row in rows]
    y = list(range(len(rows)))
    ax.barh(y, values, color=colors, height=0.72)
    ax.set_yticks(y, labels)
    ax.tick_params(axis="y", labelsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(0, xmax)
    ax.set_xlabel("Twelve-month inflation (percent)")
    for i, value in enumerate(values):
        ax.text(value + xmax * 0.012, i, f"{value:.2f}%", va="center", ha="left", fontsize=8, color=INK)


def overview_rate_bars_single(
    rows: list[dict],
    dest: Path,
    cpi_range: str,
    latest_label: str,
) -> None:
    _style()
    fig, ax = plt.subplots(figsize=(10.6, 11.4))
    xmax = max(row["inflation"] for row in rows) * 100 * 1.18
    _draw_rate_bars(ax, rows, xmax)
    _finish(
        fig,
        dest,
        title=f"Twelve-month inflation, {latest_label}",
        subtitle="Same groups and rates as the overview table.",
        cpi_range=cpi_range,
        top=0.90,
        left=0.26,
    )


def _draw_rate_bars_shaded(ax, rows: list[dict], xmax: float) -> None:
    labels = [row["label"] for row in rows]
    values = [row["inflation"] * 100 for row in rows]
    prev_values = [row["inflation_prev"] * 100 for row in rows]
    colors = [_overview_bar_color(row) for row in rows]
    y = list(range(len(rows)))
    ax.barh(y, values, color=colors, height=0.72, zorder=2)
    ax.barh(y, prev_values, color=colors, height=0.72, alpha=0.38, zorder=3)
    ax.set_yticks(y, labels)
    ax.tick_params(axis="y", labelsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(0, xmax)
    ax.set_xlabel("Twelve-month inflation (percent)")
    for i, (value, prev) in enumerate(zip(values, prev_values)):
        x = max(value, prev) + xmax * 0.012
        current = ax.text(
            x,
            i,
            f"{value:.2f}%",
            va="center",
            ha="left",
            fontsize=8,
            color=INK,
            fontweight="bold",
        )
        ax.annotate(
            f" ({prev:.2f}%)",
            xy=(1.0, 0.5),
            xycoords=current,
            va="center",
            ha="left",
            fontsize=8,
            color=INK,
            fontweight="normal",
            annotation_clip=False,
        )


def overview_rate_bars_panels(
    rows: list[dict],
    dest: Path,
    cpi_range: str,
    latest_label: str,
) -> None:
    _style()
    fig, axes = plt.subplots(2, 2, figsize=(13.8, 10.4))
    baselines = [row for row in rows if row["kind"] in {"all_items", "all"}]
    panels = [
        ("inc_q", "Income quintile"),
        ("cons_d", "Consumption decile"),
        ("age_band", "Age of the reference person"),
        ("tenure", "Tenure"),
    ]
    xmax = max(row["inflation"] for row in rows) * 100 * 1.22
    for ax, (kind, title) in zip(axes.ravel(), panels):
        part = baselines + [row for row in rows if row["kind"] == kind]
        _draw_rate_bars(ax, part, xmax)
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    _finish(
        fig,
        dest,
        title=f"Twelve-month inflation by breakdown, {latest_label}",
        subtitle="Each panel repeats all-items CPI and all households, then the groups in that breakdown.",
        cpi_range=cpi_range,
        top=0.88,
        left=0.16,
        wspace=0.62,
        hspace=0.38,
    )


def overview_rate_bars_panels_shaded(
    rows: list[dict],
    dest: Path,
    cpi_range: str,
    latest_label: str,
    previous_label: str,
) -> None:
    _style()
    fig, axes = plt.subplots(2, 2, figsize=(14.4, 10.4))
    baselines = [row for row in rows if row["kind"] in {"all_items", "all"}]
    panels = [
        ("inc_q", "Income quintile"),
        ("cons_d", "Consumption decile"),
        ("age_band", "Age of the reference person"),
        ("tenure", "Tenure"),
    ]
    xmax = max(max(row["inflation"], row["inflation_prev"]) for row in rows) * 100 * 1.38
    for ax, (kind, title) in zip(axes.ravel(), panels):
        part = baselines + [row for row in rows if row["kind"] == kind]
        _draw_rate_bars_shaded(ax, part, xmax)
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    _finish(
        fig,
        dest,
        title=f"Twelve-month inflation by breakdown, {latest_label}",
        subtitle=(
            f"Solid bars and bold figures are {latest_label}. "
            f"The lighter shade and bracketed figures are {previous_label}."
        ),
        cpi_range=cpi_range,
        top=0.88,
        left=0.16,
        wspace=0.62,
        hspace=0.38,
    )


def _gap_pp(value: float) -> str:
    points = value * 100
    if abs(points) < 0.005:
        return "0.00 pp"
    sign = "+" if points > 0 else "−"
    return f"{sign}{abs(points):.2f} pp"


def _gap_xlim(values: list[float], shaded: bool) -> tuple[float, float]:
    span = max(abs(value) for value in values) * 100
    limit = span + (0.42 if shaded else 0.22)
    limit = max(limit, span * (1.85 if shaded else 1.55))
    return -limit, limit


def _gap_label_side(value: float, prev: float | None = None) -> str:
    other = 0.0 if prev is None else prev
    right = max(value, other, 0.0)
    left = min(value, other, 0.0)
    return "right" if right >= abs(left) else "left"


def _draw_gap_bars(ax, rows: list[dict], xlim: tuple[float, float]) -> None:
    labels = [row["label"] for row in rows]
    values = [row["gap"] * 100 for row in rows]
    colors = [_overview_bar_color(row) for row in rows]
    y = list(range(len(rows)))
    ax.barh(y, values, color=colors, height=0.72, zorder=2)
    ax.axvline(0, color=ALL_ITEMS, lw=1.1, zorder=4)
    ax.set_yticks(y, labels)
    ax.tick_params(axis="y", labelsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(*xlim)
    ax.set_xlabel("Gap versus all households (percentage points)")
    span = xlim[1] - xlim[0]
    for i, value in enumerate(values):
        offset = span * 0.014
        if _gap_label_side(value) == "right":
            ax.text(
                max(value, 0) + offset,
                i,
                _gap_pp(value / 100),
                va="center",
                ha="left",
                fontsize=8,
                color=INK,
            )
        else:
            ax.text(
                min(value, 0) - offset,
                i,
                _gap_pp(value / 100),
                va="center",
                ha="right",
                fontsize=8,
                color=INK,
            )


def _draw_gap_bars_shaded(ax, rows: list[dict], xlim: tuple[float, float]) -> None:
    labels = [row["label"] for row in rows]
    values = [row["gap"] * 100 for row in rows]
    prev_values = [row["gap_prev"] * 100 for row in rows]
    colors = [_overview_bar_color(row) for row in rows]
    y = list(range(len(rows)))
    ax.barh(y, values, color=colors, height=0.72, zorder=2)
    ax.barh(y, prev_values, color=colors, height=0.72, alpha=0.38, zorder=3)
    ax.axvline(0, color=ALL_ITEMS, lw=1.1, zorder=4)
    ax.set_yticks(y, labels)
    ax.tick_params(axis="y", labelsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(*xlim)
    ax.set_xlabel("Gap versus all households (percentage points)")
    span = xlim[1] - xlim[0]
    for i, (value, prev) in enumerate(zip(values, prev_values)):
        side = _gap_label_side(value, prev)
        offset = span * 0.014
        current_text = _gap_pp(value / 100)
        prev_text = f" ({_gap_pp(prev / 100)})"
        if side == "right":
            current = ax.text(
                max(value, prev, 0) + offset,
                i,
                current_text,
                va="center",
                ha="left",
                fontsize=8,
                color=INK,
                fontweight="bold",
            )
            ax.annotate(
                prev_text,
                xy=(1.0, 0.5),
                xycoords=current,
                va="center",
                ha="left",
                fontsize=8,
                color=INK,
                fontweight="normal",
                annotation_clip=False,
            )
        else:
            bracket = ax.text(
                min(value, prev, 0) - offset,
                i,
                prev_text,
                va="center",
                ha="right",
                fontsize=8,
                color=INK,
                fontweight="normal",
            )
            ax.annotate(
                current_text,
                xy=(0.0, 0.5),
                xycoords=bracket,
                va="center",
                ha="right",
                fontsize=8,
                color=INK,
                fontweight="bold",
                annotation_clip=False,
            )


def overview_gap_bars_panels(
    rows: list[dict],
    dest: Path,
    cpi_range: str,
    latest_label: str,
) -> None:
    _style()
    fig, axes = plt.subplots(2, 2, figsize=(13.8, 10.4))
    baselines = [row for row in rows if row["kind"] in {"all_items", "all"}]
    panels = [
        ("inc_q", "Income quintile"),
        ("cons_d", "Consumption decile"),
        ("age_band", "Age of the reference person"),
        ("tenure", "Tenure"),
    ]
    xlim = _gap_xlim([row["gap"] for row in rows], shaded=False)
    for ax, (kind, title) in zip(axes.ravel(), panels):
        part = baselines + [row for row in rows if row["kind"] == kind]
        _draw_gap_bars(ax, part, xlim)
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    _finish(
        fig,
        dest,
        title=f"Twelve-month gap versus all households, {latest_label}",
        subtitle=(
            "Each bar is that group’s rate minus all households. "
            "All households is 0.00 pp. All-items CPI is all-items minus all households."
        ),
        cpi_range=cpi_range,
        top=0.88,
        left=0.16,
        wspace=0.62,
        hspace=0.38,
    )


def overview_gap_bars_panels_shaded(
    rows: list[dict],
    dest: Path,
    cpi_range: str,
    latest_label: str,
    previous_label: str,
) -> None:
    _style()
    fig, axes = plt.subplots(2, 2, figsize=(14.4, 10.4))
    baselines = [row for row in rows if row["kind"] in {"all_items", "all"}]
    panels = [
        ("inc_q", "Income quintile"),
        ("cons_d", "Consumption decile"),
        ("age_band", "Age of the reference person"),
        ("tenure", "Tenure"),
    ]
    values = [row["gap"] for row in rows] + [row["gap_prev"] for row in rows]
    xlim = _gap_xlim(values, shaded=True)
    for ax, (kind, title) in zip(axes.ravel(), panels):
        part = baselines + [row for row in rows if row["kind"] == kind]
        _draw_gap_bars_shaded(ax, part, xlim)
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    _finish(
        fig,
        dest,
        title=f"Twelve-month gap versus all households, {latest_label}",
        subtitle=(
            f"Solid bars and bold figures are {latest_label}. "
            f"The lighter shade and bracketed figures are {previous_label}."
        ),
        cpi_range=cpi_range,
        top=0.86,
        left=0.16,
        wspace=0.62,
        hspace=0.38,
    )


def province_view_chart(
    frame: pd.DataFrame,
    *,
    province: str,
    dest: Path,
    cpi_range: str,
    latest_label: str,
) -> None:
    _style()
    fig, ax = plt.subplots(figsize=(10.2, 6.2))
    plot = frame.loc[(frame["geography"] == province) & (frame["date"] >= "2019-01")]
    hh = plot.loc[plot["grouping"] == "province"].sort_values("date")
    ax.plot(
        _dates(hh["date"]),
        hh["cum_gap"] * 100,
        color=INK,
        lw=3.0,
        label="All households",
    )
    q = plot.loc[plot["grouping"] == "province_inc_q"]
    for quintile, color in Q_COLORS.items():
        part = q.loc[q["group"] == f"{province} | {quintile}"].sort_values("date")
        if part.empty:
            continue
        ax.plot(
            _dates(part["date"]),
            part["cum_gap"] * 100,
            color=color,
            lw=2.3,
            label=quintile,
        )
    ax.axhline(0, color=ALL_ITEMS, lw=1.2)
    ax.set_ylabel("Cumulative gap (percentage points)")
    ax.set_xlabel("Month")
    ax.legend(frameon=False, fontsize=9.5, ncol=3)
    extra = "Provincial fine basket, updated path. Published cells only."
    if province == "Prince Edward Island":
        extra += " Prince Edward Island Q5 is unpublished on the updated path and is omitted."
    if province in {
        "Newfoundland and Labrador",
        "Prince Edward Island",
        "Nova Scotia",
        "New Brunswick",
    }:
        extra += " Atlantic indexes use 2019 shares through 2018."
    _finish(
        fig,
        dest,
        title=f"{province}: cumulative gap versus provincial all-items",
        subtitle=f"Price rise since the 2019 average. Latest month: {latest_label}.",
        cpi_range=cpi_range,
        extra=extra,
        top=0.80,
    )
