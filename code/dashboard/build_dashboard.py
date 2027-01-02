"""Build the static dashboard into site/.

Run from the repository root:

    python code/dashboard/build_dashboard.py

The script reads outputs/jaravel_cpi/ and, when available, the US quintile
file under data/raw/us_dcpi/. It writes only public extracts, charts, and
HTML into site/. It does not read folders outside the repository.
"""

from __future__ import annotations

import csv
import shutil
import sys
from pathlib import Path

import pandas as pd

_CODE = Path(__file__).resolve().parents[1]
if str(_CODE) not in sys.path:
    sys.path.insert(0, str(_CODE))

from category_inflation.paths import PROVINCES, manifests_dir, output_dir, repo_root
from dashboard.acquire_us import download_us_quintiles, load_us_meta, quintile_path
from dashboard.charts import (
    AGE_COLORS,
    D_COLORS,
    Q_COLORS,
    TENURE_COLORS,
    all_household_chart,
    canada_us_gap_chart,
    cumulative_gap_groups,
    group_view_chart,
    province_view_chart,
    provincial_all_household_gap,
    overview_gap_bars_panels,
    overview_gap_bars_panels_shaded,
    overview_rate_bars_panels,
    overview_rate_bars_panels_shaded,
    overview_rate_bars_single,
    provincial_quintile_gap_bars,
    ranking_chart,
    twelve_month_groups,
)
from dashboard.pages import GROUP_SLUG, PROVINCE_SLUG, month_label, overview_rate_rows, pct, pp, write_pages

DISPLAY_GROUPINGS = ("all", "inc_q", "cons_d", "age_band", "tenure")
LABELS = {
    "all": "All households",
    "Q1": "Q1, lowest income",
    "Q2": "Q2",
    "Q3": "Q3",
    "Q4": "Q4",
    "Q5": "Q5, highest income",
    "D01": "D01, lowest consumption",
    "D02": "D02",
    "D03": "D03",
    "D04": "D04",
    "D05": "D05",
    "D06": "D06",
    "D07": "D07",
    "D08": "D08",
    "D09": "D09",
    "D10": "D10, highest consumption",
    "<30": "Under 30",
    "30-39": "30–39",
    "40-54": "40–54",
    "55-64": "55–64",
    "65-74": "65–74",
    "75+": "75 and over",
    "owner_free_clear": "Owner without a mortgage",
    "owner_mortgage": "Owner with a mortgage",
    "renter": "Renter",
}
ORDER = {
    "all": ["all"],
    "inc_q": ["Q1", "Q2", "Q3", "Q4", "Q5"],
    "cons_d": [f"D{i:02d}" for i in range(1, 11)],
    "age_band": ["<30", "30-39", "40-54", "55-64", "65-74", "75+"],
    "tenure": ["owner_free_clear", "owner_mortgage", "renter"],
}
TENURE_PRETTY = {
    "owner_free_clear": "Owner without a mortgage",
    "owner_mortgage": "Owner with a mortgage",
    "renter": "Renter",
}


def site_dir() -> Path:
    path = repo_root() / "site"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _primary_national(groups: pd.DataFrame) -> pd.DataFrame:
    mask = (
        (groups["basket"] == "fine")
        & (groups["path"] == "updated")
        & (groups["grouping"].isin(DISPLAY_GROUPINGS))
    )
    return groups.loc[mask].copy()


def _label(grouping: str, group: str) -> str:
    if grouping == "all":
        return "All households"
    return LABELS.get(group, group)


def _ordered(frame: pd.DataFrame, grouping: str) -> pd.DataFrame:
    order = {name: i for i, name in enumerate(ORDER[grouping])}
    part = frame.loc[frame["grouping"] == grouping].copy()
    part["ord"] = part["group"].map(order)
    return part.sort_values(["ord", "date"]).drop(columns=["ord"])


def previous_month(frame: pd.DataFrame, latest: str) -> str:
    dates = sorted({str(value) for value in frame["date"]})
    earlier = [date for date in dates if date < latest]
    if not earlier:
        raise RuntimeError("No month before the latest month")
    return earlier[-1]


def overview_rates_with_previous(
    rows: list[dict],
    national: pd.DataFrame,
    household: pd.DataFrame,
    previous: str,
) -> list[dict]:
    hh = household.loc[household["date"] == previous].iloc[0]
    prev_groups = {
        (str(rec.grouping), str(rec.group)): float(rec.inflation)
        for rec in national.loc[national["date"] == previous].itertuples(index=False)
    }
    shaded = []
    for row in rows:
        item = dict(row)
        if row["kind"] == "all_items":
            item["inflation_prev"] = float(hh["all_items_inflation"])
        elif row["kind"] == "all":
            item["inflation_prev"] = float(hh["inflation"])
        else:
            item["inflation_prev"] = prev_groups[(row["kind"], row["group"])]
        shaded.append(item)
    return shaded


def overview_gap_rows(
    rows: list[dict],
    household_now: float,
    household_prev: float,
) -> list[dict]:
    gaps = []
    for row in rows:
        item = dict(row)
        item["gap"] = float(row["inflation"]) - household_now
        item["gap_prev"] = float(row["inflation_prev"]) - household_prev
        gaps.append(item)
    return gaps


def _latest_rows(frame: pd.DataFrame, grouping: str, latest: str) -> list[dict]:
    part = _ordered(frame.loc[frame["date"] == latest], grouping)
    rows = []
    for rec in part.itertuples(index=False):
        rows.append(
            {
                "grouping": grouping,
                "group": rec.group,
                "label": _label(grouping, rec.group),
                "index": float(rec.index),
                "inflation": float(rec.inflation),
                "inflation_gap": float(rec.inflation_gap),
                "cum_from_2019": float(rec.cum_from_2019),
                "cum_gap": float(rec.cum_gap),
                "all_items_inflation": float(rec.all_items_inflation),
            }
        )
    return rows


def write_extracts(
    site: Path,
    national: pd.DataFrame,
    household: pd.DataFrame,
    provincial: pd.DataFrame,
    ranking: pd.DataFrame,
    income_tenure: pd.DataFrame,
    us_extract: pd.DataFrame | None,
    notes: pd.DataFrame,
) -> None:
    data = site / "data"
    data.mkdir(parents=True, exist_ok=True)
    household.to_csv(data / "all_household_vs_all_items.csv", index=False)
    cols = [
        "date",
        "grouping",
        "group",
        "index",
        "inflation",
        "inflation_gap",
        "cum_from_2019",
        "cum_gap",
        "all_items_index",
        "all_items_inflation",
    ]
    national.loc[:, cols].to_csv(data / "canada_primary_groups.csv", index=False)
    latest = national["date"].max()
    latest_frame = national.loc[national["date"] == latest, ["grouping", "group"] + cols[3:]]
    latest_frame.to_csv(data / "canada_latest_month.csv", index=False)
    ranking.to_csv(data / "ranking_june2022_latest.csv", index=False)
    prov_cols = [
        "date",
        "grouping",
        "group",
        "geography",
        "index",
        "inflation",
        "inflation_gap",
        "cum_from_2019",
        "cum_gap",
        "all_items_index",
        "all_items_inflation",
    ]
    provincial.loc[:, prov_cols].to_csv(data / "canada_provincial_groups.csv", index=False)
    provincial.loc[provincial["date"] == latest, ["grouping", "group", "geography"] + prov_cols[4:]].to_csv(
        data / "canada_provincial_latest_month.csv", index=False
    )
    income_tenure.to_csv(data / "canada_income_tenure_latest.csv", index=False)
    notes.to_csv(data / "notes.csv", index=False)
    us_path = data / "canada_us_income_quintiles.csv"
    if us_extract is None:
        if us_path.exists():
            us_path.unlink()
    else:
        us_extract.to_csv(us_path, index=False)


def published_provincial(frame: pd.DataFrame) -> pd.DataFrame:
    mask = (frame["basket"] == "fine_provincial") & (frame["path"] == "updated")
    part = frame.loc[mask].copy()
    unpublished = part["index"].isna() | (part["group"] == "Prince Edward Island | Q5")
    part = part.loc[~unpublished].copy()
    part["geography"] = part["geo"]
    return part


def ranking_table(national: pd.DataFrame, peak: str, latest: str) -> pd.DataFrame:
    rows = []
    for grouping in ("inc_q", "cons_d", "age_band", "tenure"):
        for window, month in (("peak", peak), ("latest", latest)):
            part = national.loc[(national["grouping"] == grouping) & (national["date"] == month)].copy()
            part = part.sort_values("inflation", ascending=False)
            part["rank"] = range(1, len(part) + 1)
            for rec in part.itertuples(index=False):
                rows.append(
                    {
                        "window": window,
                        "date": month,
                        "grouping": grouping,
                        "group": rec.group,
                        "label": _label(grouping, rec.group),
                        "inflation": rec.inflation,
                        "rank": rec.rank,
                        "cum_gap": rec.cum_gap,
                    }
                )
    return pd.DataFrame(rows)


def peak_month(household: pd.DataFrame) -> str:
    idx = household["all_items_inflation"].idxmax()
    return str(household.loc[idx, "date"])


def us_comparison(national: pd.DataFrame, us_path: Path, meta: dict[str, str]) -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    us = pd.read_csv(us_path)
    us["date"] = us["ym"].astype(str).str[:4] + "-" + us["ym"].astype(str).str[4:6]
    last = meta["last_month"]
    canada = national.loc[national["grouping"] == "inc_q", ["date", "group", "index", "cum_from_2019", "inflation"]].copy()
    base = (
        us.loc[us["date"].str.startswith("2019")]
        .groupby("income_quintile")["price_index"]
        .mean()
        .rename("base_2019")
    )
    us = us.merge(base, on="income_quintile")
    us["cum_from_2019"] = us["price_index"] / us["base_2019"] - 1
    us["group"] = "Q" + us["income_quintile"].astype(str)

    months = sorted(set(canada["date"]).intersection(set(us["date"])))
    months = [m for m in months if "2019-01" <= m <= last]
    series_rows = []
    extract_rows = []
    for month in months:
        c_q1 = float(canada.loc[(canada["date"] == month) & (canada["group"] == "Q1"), "cum_from_2019"].iloc[0])
        c_q5 = float(canada.loc[(canada["date"] == month) & (canada["group"] == "Q5"), "cum_from_2019"].iloc[0])
        u_q1 = float(us.loc[(us["date"] == month) & (us["group"] == "Q1"), "cum_from_2019"].iloc[0])
        u_q5 = float(us.loc[(us["date"] == month) & (us["group"] == "Q5"), "cum_from_2019"].iloc[0])
        series_rows.append(
            {
                "date": pd.to_datetime(month + "-01"),
                "canada_gap_pp": (c_q1 - c_q5) * 100,
                "us_gap_pp": (u_q1 - u_q5) * 100,
            }
        )
        for q in ("Q1", "Q2", "Q3", "Q4", "Q5"):
            extract_rows.append(
                {
                    "window": "shared",
                    "date": month,
                    "group": q,
                    "canada_cum_from_2019": float(
                        canada.loc[(canada["date"] == month) & (canada["group"] == q), "cum_from_2019"].iloc[0]
                    ),
                    "us_cum_from_2019": float(
                        us.loc[(us["date"] == month) & (us["group"] == q), "cum_from_2019"].iloc[0]
                    ),
                    "canada_only": False,
                }
            )

    latest_ca = str(national["date"].max())
    if latest_ca > last:
        for q in ("Q1", "Q2", "Q3", "Q4", "Q5"):
            extract_rows.append(
                {
                    "window": "canada_only",
                    "date": latest_ca,
                    "group": q,
                    "canada_cum_from_2019": float(
                        canada.loc[(canada["date"] == latest_ca) & (canada["group"] == q), "cum_from_2019"].iloc[0]
                    ),
                    "us_cum_from_2019": "",
                    "canada_only": True,
                }
            )

    def window_row(month: str, canada_only: bool) -> dict[str, str]:
        c_q1 = float(canada.loc[(canada["date"] == month) & (canada["group"] == "Q1"), "cum_from_2019"].iloc[0])
        c_q5 = float(canada.loc[(canada["date"] == month) & (canada["group"] == "Q5"), "cum_from_2019"].iloc[0])
        label = f"2019 average to {month_label(month)}"
        row = {
            "window": label,
            "canada_q1": pct(c_q1),
            "canada_q5": pct(c_q5),
            "canada_gap": pp(c_q1 - c_q5),
            "us_q1": "—",
            "us_q5": "—",
            "us_gap": "—",
        }
        if not canada_only:
            u_q1 = float(us.loc[(us["date"] == month) & (us["group"] == "Q1"), "cum_from_2019"].iloc[0])
            u_q5 = float(us.loc[(us["date"] == month) & (us["group"] == "Q5"), "cum_from_2019"].iloc[0])
            row["us_q1"] = pct(u_q1)
            row["us_q5"] = pct(u_q5)
            row["us_gap"] = pp(u_q1 - u_q5)
        return row

    table = []
    if "2024-11" in months:
        table.append(window_row("2024-11", False))
    table.append(window_row(last, False))
    if latest_ca != last:
        table.append(window_row(latest_ca, True))

    ctx = {
        "available": True,
        "file_name": meta["file_name"],
        "series_date": meta["series_date"],
        "last_month": last,
        "last_label": month_label(last),
        "table": table,
        "chart": True,
        "chart_caption": (
            f"Shared window from the 2019 average through {month_label(last)}."
        ),
    }
    return pd.DataFrame(extract_rows), ctx, pd.DataFrame(series_rows)


CITED_LAYOUTS = {
    "data/raw/cpi/18100004-eng.zip",
    "data/raw/cpi/18100007-eng.zip",
    "data/raw/cpi/basket-update-chronology.html",
    "data/raw/shs_tables/11100222-eng.zip",
    "data/raw/shs/2017/source.zip",
    "data/raw/shs/2019/source.zip",
    "data/raw/shs/2021/source.zip",
    "data/raw/shs/2023/source.zip",
    "data/raw/us_dcpi/income_quintile_cpi.csv",
}


def download_rows() -> list[list[str]]:
    path = manifests_dir() / "downloads.csv"
    rows = []
    with path.open(encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            if rec.get("layout_path") not in CITED_LAYOUTS:
                continue
            rows.append(
                [
                    rec.get("catalogue", ""),
                    rec.get("file_name", ""),
                    rec.get("downloaded_at", ""),
                    rec.get("layout_path", ""),
                ]
            )
    return rows


def notes_extract() -> pd.DataFrame:
    notes = pd.read_csv(output_dir() / "notes.csv")
    extra = pd.DataFrame(
        [
            {
                "item": "dashboard_attribution",
                "text": (
                    "Adapted from Statistics Canada, Consumer Price Index, monthly, not seasonally adjusted, "
                    "table 18-10-0004, and Survey of Household Spending: Public Use Microdata File, catalogue 62M0004X. "
                    "The distributional CPI design is Xavier Jaravel’s, POID Working Paper No. 121, June 2025. "
                    "Author: Thomas Michael Pugh."
                ),
            }
        ]
    )
    notes = notes.copy()
    notes.loc[notes["item"] == "limit", "text"] = (
        "This index uses common category prices from the official CPI. "
        "Adapted from Statistics Canada, Consumer Price Index, monthly, not seasonally adjusted, "
        "table 18-10-0004, and Survey of Household Spending: Public Use Microdata File, catalogue 62M0004X."
    )
    return pd.concat([notes, extra], ignore_index=True)


def provincial_latest_rows(provincial: pd.DataFrame, latest: str) -> list[dict]:
    part = provincial.loc[provincial["date"] == latest].copy()
    rows = []
    for province in PROVINCES:
        hh = part.loc[(part["grouping"] == "province") & (part["geography"] == province)]
        if hh.empty:
            continue
        rec = hh.iloc[0]
        rows.append(
            {
                "label": f"{province}, all households",
                "inflation": float(rec["inflation"]),
                "inflation_gap": float(rec["inflation_gap"]),
                "cum_from_2019": float(rec["cum_from_2019"]),
                "cum_gap": float(rec["cum_gap"]),
                "grouping": "province",
                "geography": province,
                "group": rec["group"],
            }
        )
        for q in ("Q1", "Q2", "Q3", "Q4", "Q5"):
            cell = part.loc[
                (part["grouping"] == "province_inc_q")
                & (part["geography"] == province)
                & (part["group"] == f"{province} | {q}")
            ]
            if cell.empty:
                continue
            rec = cell.iloc[0]
            rows.append(
                {
                    "label": f"{province}, {LABELS[q]}",
                    "inflation": float(rec["inflation"]),
                    "inflation_gap": float(rec["inflation_gap"]),
                    "cum_from_2019": float(rec["cum_from_2019"]),
                    "cum_gap": float(rec["cum_gap"]),
                    "grouping": "province_inc_q",
                    "geography": province,
                    "group": rec["group"],
                }
            )
    return rows


def draw_charts(
    site: Path,
    national: pd.DataFrame,
    household: pd.DataFrame,
    provincial: pd.DataFrame,
    ranking: pd.DataFrame,
    cpi_range: str,
    latest_label: str,
    peak_label: str,
    us_series: pd.DataFrame | None,
    us_ctx: dict,
    overview_rates: list[dict],
    overview_rates_shaded: list[dict],
    overview_gaps_shaded: list[dict],
    previous_label: str,
) -> None:
    charts = site / "charts"
    charts.mkdir(parents=True, exist_ok=True)
    options = site / "chart-options"
    options.mkdir(parents=True, exist_ok=True)
    overview_rate_bars_single(
        overview_rates,
        options / "overview-twelve-month-bars-single.png",
        cpi_range,
        latest_label,
    )
    overview_rate_bars_panels(
        overview_rates,
        options / "overview-twelve-month-bars-panels.png",
        cpi_range,
        latest_label,
    )
    shutil.copyfile(
        options / "overview-twelve-month-bars-panels.png",
        charts / "overview-twelve-month-bars-panels.png",
    )
    overview_rate_bars_panels_shaded(
        overview_rates_shaded,
        options / "overview-twelve-month-bars-panels-shaded.png",
        cpi_range,
        latest_label,
        previous_label,
    )
    shutil.copyfile(
        options / "overview-twelve-month-bars-panels-shaded.png",
        charts / "overview-twelve-month-bars-panels-shaded.png",
    )
    overview_gap_bars_panels(
        overview_gaps_shaded,
        options / "overview-twelve-month-bars-panels-gap.png",
        cpi_range,
        latest_label,
    )
    shutil.copyfile(
        options / "overview-twelve-month-bars-panels-gap.png",
        charts / "overview-twelve-month-bars-panels-gap.png",
    )
    overview_gap_bars_panels_shaded(
        overview_gaps_shaded,
        options / "overview-twelve-month-bars-panels-gap-shaded.png",
        cpi_range,
        latest_label,
        previous_label,
    )
    shutil.copyfile(
        options / "overview-twelve-month-bars-panels-gap-shaded.png",
        charts / "overview-twelve-month-bars-panels-gap-shaded.png",
    )
    start_label = month_label(str(national["date"].min()))
    all_items = (
        national.loc[national["grouping"] == "all", ["date", "all_items_inflation"]]
        .drop_duplicates("date")
        .sort_values("date")
    )
    all_items_series = pd.Series(
        all_items["all_items_inflation"].to_numpy(),
        index=pd.to_datetime(all_items["date"] + "-01"),
    )
    all_household_chart(
        household.sort_values("date"),
        charts / "all-household-vs-all-items-inflation.png",
        cpi_range,
        latest_label,
    )
    specs = [
        ("inc_q", ORDER["inc_q"], {g: LABELS[g] for g in ORDER["inc_q"]}, Q_COLORS, "income-quintile", "income quintile"),
        ("cons_d", ORDER["cons_d"], {g: LABELS[g] for g in ORDER["cons_d"]}, D_COLORS, "consumption-decile", "consumption decile"),
        ("age_band", ORDER["age_band"], {g: LABELS[g] for g in ORDER["age_band"]}, AGE_COLORS, "age", "age of the reference person"),
        ("tenure", ORDER["tenure"], {g: LABELS[g] for g in ORDER["tenure"]}, TENURE_COLORS, "tenure", "tenure"),
    ]
    for grouping, groups, labels, colors, slug, title_bit in specs:
        frame = national.loc[national["grouping"] == grouping]
        twelve_month_groups(
            frame,
            groups=groups,
            labels=labels,
            colors=colors,
            title=f"Twelve-month inflation by {title_bit}, Canada",
            subtitle=f"{start_label} to {latest_label}. Dashed line is all-items CPI. Latest month: {latest_label}.",
            dest=charts / f"twelve-month-inflation-{slug}.png",
            cpi_range=cpi_range,
            all_items=all_items_series,
        )
        cumulative_gap_groups(
            frame,
            groups=groups,
            labels=labels,
            colors=colors,
            title=f"Cumulative gap versus all-items by {title_bit}, Canada",
            subtitle=f"Gap in the price rise since the 2019 average. Latest month: {latest_label}. Zero is all-items CPI.",
            dest=charts / f"cumulative-gap-{slug}.png",
            cpi_range=cpi_range,
        )
        prefix = {
            "inc_q": "income",
            "cons_d": "consumption",
            "age_band": "age",
            "tenure": "tenure",
        }[grouping]
        for i, group in enumerate(groups):
            color = colors[group] if isinstance(colors, dict) else colors[i]
            group_view_chart(
                frame.loc[frame["group"] == group],
                label=labels[group],
                color=color,
                dest=charts / f"{prefix}-{GROUP_SLUG[group]}.png",
                cpi_range=cpi_range,
                latest_label=latest_label,
                all_items=all_items_series,
            )
    ranking_chart(
        ranking,
        charts / "june-2022-vs-latest-ranking.png",
        cpi_range,
        peak_label,
        latest_label,
    )
    provincial_all_household_gap(
        provincial,
        charts / "provincial-all-household-cumulative-gap.png",
        cpi_range,
        latest_label,
    )
    latest = str(national["date"].max())
    provincial_quintile_gap_bars(
        provincial.loc[provincial["date"] == latest],
        charts / "provincial-income-quintile-gaps.png",
        cpi_range,
        latest_label,
    )
    for province, slug in PROVINCE_SLUG.items():
        province_view_chart(
            provincial,
            province=province,
            dest=charts / f"province-{slug}.png",
            cpi_range=cpi_range,
            latest_label=latest_label,
        )
    gap_chart = charts / "canada-us-q1-minus-q5-gap.png"
    if us_series is not None and us_ctx.get("available"):
        canada_us_gap_chart(
            us_series,
            gap_chart,
            cpi_range,
            us_ctx["last_label"],
            extra=(
                f"United States figures: Xavier Jaravel, “Distributional Consumer Price Indices,” "
                f"POID Working Paper No. 121, June 2025. File {us_ctx['file_name']}, "
                f"series dated {us_ctx['series_date']}, last month {us_ctx['last_label']}. "
                "https://www.xavierjaravel.com/dcpi"
            ),
        )
    elif gap_chart.exists():
        gap_chart.unlink()


def main() -> Path:
    out = output_dir()
    groups = pd.read_csv(out / "group_inflation.csv")
    household = pd.read_csv(out / "all_household_vs_all_items.csv")
    provincial_raw = pd.read_csv(out / "provincial_group_inflation.csv")
    national = _primary_national(groups)
    provincial = published_provincial(provincial_raw)
    latest = str(national["date"].max())
    start = str(national["date"].min())
    peak = peak_month(household)
    latest_label = month_label(latest)
    start_label = month_label(start)
    peak_label = month_label(peak)
    cpi_range = f"{start_label} to {latest_label}"

    ranking = ranking_table(national, peak, latest)
    income_tenure = groups.loc[
        (groups["basket"] == "fine")
        & (groups["path"] == "updated")
        & (groups["grouping"] == "inc_q_x_tenure")
        & (groups["date"] == latest),
        [
            "date",
            "group",
            "index",
            "inflation",
            "inflation_gap",
            "cum_from_2019",
            "cum_gap",
        ],
    ].copy()

    us_extract = None
    us_series = None
    us_ctx: dict = {"available": False}
    try:
        download_us_quintiles()
        meta = load_us_meta()
        if meta is None:
            raise RuntimeError("US download metadata missing")
        us_extract, us_ctx, us_series = us_comparison(national, quintile_path(), meta)
    except Exception as exc:  # noqa: BLE001 - page must say the download failed
        print(f"US quintile file unavailable: {exc}")
        us_ctx = {"available": False, "error": str(exc)}

    site = site_dir()
    write_extracts(
        site,
        national,
        household,
        provincial,
        ranking,
        income_tenure,
        us_extract,
        notes_extract(),
    )
    hh_latest = household.loc[household["date"] == latest].iloc[0]
    ctx = {
        "latest_label": latest_label,
        "previous_label": month_label(previous_month(national, latest)),
        "start_label": start_label,
        "peak_label": peak_label,
        "cpi_range": cpi_range,
        "all_household": {
            "index": float(hh_latest["index"]),
            "all_items_index": float(hh_latest["all_items_index"]),
            "inflation": float(hh_latest["inflation"]),
            "all_items_inflation": float(hh_latest["all_items_inflation"]),
            "inflation_gap": float(hh_latest["inflation_gap"]),
            "cum_gap": float(hh_latest["cum_gap"]),
        },
        "income_latest": _latest_rows(national, "inc_q", latest),
        "cons_latest": _latest_rows(national, "cons_d", latest),
        "age_latest": _latest_rows(national, "age_band", latest),
        "tenure_latest": _latest_rows(national, "tenure", latest),
        "provincial_latest": provincial_latest_rows(provincial, latest),
        "ranking_table": ranking,
        "us": us_ctx,
        "download_rows": download_rows(),
    }
    overview_rates = overview_rate_rows(ctx)
    previous = previous_month(national, latest)
    previous_label = month_label(previous)
    overview_rates_shaded = overview_rates_with_previous(
        overview_rates, national, household, previous
    )
    hh_previous = household.loc[household["date"] == previous].iloc[0]
    overview_gaps_shaded = overview_gap_rows(
        overview_rates_shaded,
        float(hh_latest["inflation"]),
        float(hh_previous["inflation"]),
    )
    draw_charts(
        site,
        national,
        household,
        provincial,
        ranking,
        cpi_range,
        latest_label,
        peak_label,
        us_series,
        us_ctx,
        overview_rates,
        overview_rates_shaded,
        overview_gaps_shaded,
        previous_label,
    )
    write_pages(site, ctx)
    print(site)
    return site


if __name__ == "__main__":
    main()
