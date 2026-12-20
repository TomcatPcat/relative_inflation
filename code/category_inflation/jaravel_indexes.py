"""Group shares and distributional CPI indexes for the fine public basket."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .baskets import GROUPING_ORDER
from .concordance import (
    EIGHT_CATEGORIES,
    EIGHT_CPI,
    EIGHT_SHELTER_CATEGORIES,
    FINE_CATEGORIES,
    FINE_CPI,
    PROVINCIAL_CATEGORIES,
    PROVINCIAL_CPI,
)
from .paths import COMPARISON_YEARS, SURVEY_YEARS

PUBLISH_FROM = pd.Timestamp("2016-01-01")
BASE_YEAR = 2019
YOY_MONTHS = 12
MIN_GROUP_N = 30
MIN_PROVINCE_QUINTILE_N = 30

BASKET_CATEGORIES = {
    "fine": FINE_CATEGORIES,
    "fine_provincial": PROVINCIAL_CATEGORIES,
    "eight": EIGHT_CATEGORIES,
    "eight_shelter": EIGHT_SHELTER_CATEGORIES,
}

BASKET_CPI = {
    "fine": FINE_CPI,
    "fine_provincial": PROVINCIAL_CPI,
    "eight": EIGHT_CPI,
    "eight_shelter": EIGHT_CPI,
}

COMPLETE_COL = {
    "fine": "complete_fine",
    "fine_provincial": "complete_fine",
    "eight": "complete_primary",
    "eight_shelter": "complete_shelter",
}


def _prepare_provincial_households(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["household_operations_other"] = out["household_operations_other_prov"]
    return out


def expenditure_shares(
    df: pd.DataFrame,
    *,
    basket: str,
    extra_group_cols: list[str] | None = None,
) -> pd.DataFrame:
    categories = BASKET_CATEGORIES[basket]
    work = df.loc[df[COMPLETE_COL[basket]]].copy()
    if basket == "fine_provincial":
        work = _prepare_provincial_households(work)
        work = work[work["province"].notna()].copy()
    specs: list[tuple[str, list[str] | None]] = [
        ("all", None),
        ("inc_q", ["inc_q"]),
        ("cons_d", ["cons_d"]),
        ("age_band", ["age_band"]),
        ("tenure", ["tenure"]),
        ("inc_q_x_tenure", ["inc_q_x_tenure"]),
    ]
    if extra_group_cols:
        specs = [("all", extra_group_cols[:1] if extra_group_cols == ["province"] else None)]
    frames = []
    if basket == "fine_provincial":
        specs = [
            ("province", ["province"]),
            ("province_inc_q", ["province", "inc_q"]),
        ]
    for grouping, cols in specs:
        piece = work
        if cols is None:
            piece = piece.copy()
            piece["group"] = "all"
        else:
            piece = piece.dropna(subset=cols).copy()
            if len(cols) == 1:
                piece["group"] = piece[cols[0]].astype(str)
            else:
                piece["group"] = piece[cols[0]].astype(str) + " | " + piece[cols[1]].astype(str)
        keys = ["year", "group"]
        piece["_w"] = piece["weight"].to_numpy(dtype=float)
        value_cols = list(categories) + ["tc001"]
        for col in value_cols:
            piece[f"_wx_{col}"] = piece["_w"] * piece[col].to_numpy(dtype=float)
        wx_cols = [f"_wx_{col}" for col in value_cols]
        summed = piece.groupby(keys, dropna=False)[wx_cols + ["_w"]].sum()
        counts = piece.groupby(keys, dropna=False).size().rename("n")
        summed = summed.join(counts)
        total = summed["_wx_tc001"].to_numpy(dtype=float)
        long_rows = []
        for category in categories:
            dollars = summed[f"_wx_{category}"]
            share = dollars / total
            long_rows.append(
                pd.DataFrame(
                    {
                        "basket": basket,
                        "grouping": grouping,
                        "group": summed.index.get_level_values("group"),
                        "survey_year": summed.index.get_level_values("year").astype(int),
                        "category": category,
                        "share": share.to_numpy(dtype=float),
                        "w_expenditure": dollars.to_numpy(dtype=float),
                        "w_tc001": total,
                        "n": summed["n"].to_numpy(dtype=int),
                        "weight_sum": summed["_w"].to_numpy(dtype=float),
                    }
                )
            )
        frames.append(pd.concat(long_rows, ignore_index=True))
    out = pd.concat(frames, ignore_index=True)
    sums = out.groupby(["basket", "grouping", "group", "survey_year"])["share"].sum()
    if not np.allclose(sums.to_numpy(dtype=float), 1.0, atol=1e-8):
        bad = sums[~np.isclose(sums, 1.0, atol=1e-8)]
        raise AssertionError(f"Shares do not sum to 1:\n{bad.head(10)}")
    return out


def drop_thin_groups(shares: pd.DataFrame, *, min_n: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    counts = shares.groupby(["basket", "grouping", "group", "survey_year"], as_index=False)["n"].first()
    thin = counts[counts["n"] < int(min_n)].copy()
    thin["reason"] = f"unweighted household count below {min_n}"
    keep = counts[counts["n"] >= int(min_n)][["basket", "grouping", "group", "survey_year"]]
    kept = shares.merge(keep, on=["basket", "grouping", "group", "survey_year"], how="inner")
    return kept, thin


def _weights_lookup(shares: pd.DataFrame, basket: str) -> dict[tuple, pd.Series]:
    sub = shares[shares["basket"] == basket]
    lookup: dict[tuple, pd.Series] = {}
    for (grouping, group, year), g in sub.groupby(["grouping", "group", "survey_year"], sort=False):
        lookup[(grouping, str(group), int(year))] = g.set_index("category")["share"]
    return lookup


def _index_from_weights(
    weights: pd.Series,
    cpi: pd.DataFrame,
    categories: tuple[str, ...],
    category_cpi: dict[str, str],
) -> pd.Series:
    base = cpi.loc[cpi.index.year == BASE_YEAR].mean()
    rel = pd.DataFrame(index=cpi.index)
    for category in categories:
        key = category_cpi[category]
        rel[category] = cpi[key] / float(base[key])
    w = weights.reindex(list(categories)).astype(float)
    if w.isna().any():
        raise ValueError(f"Missing weights for {w[w.isna()].index.tolist()}")
    level = rel.mul(w, axis=1).sum(axis=1) * 100.0
    level.name = "index"
    return level


def held_weight_year(year: int, available: tuple[int, ...] = SURVEY_YEARS) -> int:
    year = int(year)
    if 2017 in available and year <= 2018:
        return 2017
    if year <= 2020:
        return 2019 if 2019 in available else available[0]
    if year <= 2022:
        return 2021 if 2021 in available else available[-1]
    return 2023 if 2023 in available else available[-1]


def interpolate_comparison_weights(
    weights_by_year: dict[int, pd.Series],
    year: int,
    categories: tuple[str, ...],
) -> pd.Series:
    year = int(year)
    names = list(categories)
    for survey_year in COMPARISON_YEARS:
        if survey_year not in weights_by_year:
            raise KeyError(f"No SHS basket for share year {survey_year}")
    if year <= 2017:
        blended = weights_by_year[2017].reindex(names).astype(float)
    elif year >= 2023:
        blended = weights_by_year[2023].reindex(names).astype(float)
    elif year < 2019:
        span = (year - 2017) / (2019 - 2017)
        blended = weights_by_year[2017].reindex(names) * (1.0 - span) + weights_by_year[2019].reindex(names) * span
    else:
        span = (year - 2019) / (2023 - 2019)
        blended = weights_by_year[2019].reindex(names) * (1.0 - span) + weights_by_year[2023].reindex(names) * span
    if blended.isna().any():
        raise ValueError(f"Missing weights for {blended[blended.isna()].index.tolist()}")
    return blended.astype(float)


def _chain(
    cpi: pd.DataFrame,
    categories: tuple[str, ...],
    category_cpi: dict[str, str],
    weights_for_year,
) -> pd.DataFrame:
    months = list(pd.DatetimeIndex(cpi.index).sort_values())
    level = 1.0
    first = months[0]
    records = [{"date": first, "weight_source": str(weights_for_year(int(first.year), True)), "level_raw": level}]
    for prev, month in zip(months, months[1:]):
        weights = weights_for_year(int(month.year), False)
        growth = 0.0
        for category in categories:
            key = category_cpi[category]
            growth += float(weights[category]) * float(cpi.loc[month, key] / cpi.loc[prev, key])
        level *= growth
        records.append(
            {
                "date": month,
                "weight_source": str(weights_for_year(int(month.year), True)),
                "level_raw": level,
            }
        )
    frame = pd.DataFrame(records)
    base_rows = frame.loc[frame["date"].dt.year == BASE_YEAR, "level_raw"]
    frame["index"] = frame["level_raw"] / float(base_rows.mean()) * 100.0
    return frame


def _decorate(frame: pd.DataFrame, cpi: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    out["date"] = pd.to_datetime(out["date"])
    base = float(cpi.loc[cpi.index.year == BASE_YEAR, "all_items"].mean())
    all_items = (cpi["all_items"] / base * 100.0).rename("all_items_index")
    out = out.merge(all_items, left_on="date", right_index=True, how="left")
    out["cum_from_2019"] = out["index"] / 100.0 - 1.0
    out["all_items_cum_from_2019"] = out["all_items_index"] / 100.0 - 1.0
    out["cum_gap"] = out["cum_from_2019"] - out["all_items_cum_from_2019"]
    return out


def _recompute_yoy(frame: pd.DataFrame) -> pd.DataFrame:
    pieces = []
    for path, g in frame.groupby("path", sort=False):
        keys = ["basket", "grouping", "group", "geo"]
        if path == "fixed":
            keys = keys + ["share_year"]
        g = g.sort_values(keys + ["date"]).copy()
        g["inflation"] = g.groupby(keys, sort=False)["index"].pct_change(YOY_MONTHS)
        g["all_items_inflation"] = g.groupby(keys, sort=False)["all_items_index"].pct_change(YOY_MONTHS)
        g["inflation_gap"] = g["inflation"] - g["all_items_inflation"]
        pieces.append(g)
    return pd.concat(pieces, ignore_index=True)


def build_group_indexes(
    shares: pd.DataFrame,
    cpi: pd.DataFrame,
    *,
    basket: str,
    geo: str = "Canada",
    held_years: tuple[int, ...] = SURVEY_YEARS,
    comparison_years: tuple[int, ...] = COMPARISON_YEARS,
) -> pd.DataFrame:
    categories = BASKET_CATEGORIES[basket]
    category_cpi = BASKET_CPI[basket]
    lookup = _weights_lookup(shares, basket)
    groups = sorted({(g, grp) for (g, grp, _y) in lookup})
    rows: list[pd.DataFrame] = []
    for grouping, group in groups:
        vintages = {}
        for year in held_years:
            key = (grouping, group, year)
            if key in lookup:
                vintages[year] = lookup[key]
        for share_year, weights in vintages.items():
            level = _index_from_weights(weights, cpi, categories, category_cpi)
            block = level.rename("index").reset_index()
            if "date" not in block.columns:
                block = block.rename(columns={block.columns[0]: "date"})
            block["path"] = "fixed"
            block["share_year"] = int(share_year)
            block["weight_source"] = str(int(share_year))
            block["grouping"] = grouping
            block["group"] = group
            rows.append(block)
        if all(year in vintages for year in held_years):

            def held_weights(year: int, label_only: bool, vintages=vintages, held_years=held_years):
                source = held_weight_year(year, held_years)
                if label_only:
                    return source
                return vintages[source].reindex(list(categories)).astype(float)

            chained = _chain(cpi, categories, category_cpi, held_weights)
            chained["path"] = "updated"
            chained["share_year"] = pd.NA
            chained["grouping"] = grouping
            chained["group"] = group
            rows.append(chained)
        if comparison_years and all(year in vintages for year in comparison_years):
            comparison_vintages = {year: vintages[year] for year in comparison_years}

            def interp_weights(year: int, label_only: bool, comparison_vintages=comparison_vintages):
                if label_only:
                    if year <= 2017:
                        return "2017"
                    if year < 2019:
                        return "interp_2017_2019"
                    if year == 2019:
                        return "2019"
                    if year < 2023:
                        return "interp_2019_2023"
                    return "2023"
                return interpolate_comparison_weights(comparison_vintages, year, categories)

            chained = _chain(cpi, categories, category_cpi, interp_weights)
            chained["path"] = "updated_interp"
            chained["share_year"] = pd.NA
            chained["grouping"] = grouping
            chained["group"] = group
            rows.append(chained)
    raw = pd.concat(rows, ignore_index=True)
    raw["basket"] = basket
    raw["geo"] = geo
    decorated = _recompute_yoy(_decorate(raw, cpi))
    out = decorated[decorated["date"] >= PUBLISH_FROM].copy()
    out["date"] = pd.to_datetime(out["date"]).dt.strftime("%Y-%m")
    return out.reset_index(drop=True)


def validate_published_indexes(indexes: pd.DataFrame) -> None:
    dated = indexes.copy()
    dated["_year"] = pd.to_datetime(dated["date"]).dt.year
    base = dated[dated["_year"] == BASE_YEAR]
    means = (
        base.groupby(["path", "basket", "geo", "grouping", "group", "share_year"], dropna=False)["index"]
        .mean()
        .dropna()
    )
    if means.empty or not np.allclose(means.to_numpy(dtype=float), 100.0, atol=1e-6):
        worst = (means - 100.0).abs().sort_values(ascending=False).head(5)
        raise AssertionError(f"2019 average of a monthly index is not 100:\n{worst}")
    published = indexes[indexes["path"].isin(["fixed", "updated", "updated_interp"])]
    if published["inflation"].isna().any():
        missing = published.loc[published["inflation"].isna(), ["path", "grouping", "group", "date"]].head()
        raise AssertionError(f"Twelve-month rate missing:\n{missing}")


def nested_eight_comparison(new_indexes: pd.DataFrame, current_path) -> pd.DataFrame:
    current = pd.read_csv(current_path)
    current = current[
        (current["basket"] == "primary")
        & (current["path"] == "updated")
        & (current["grouping"].isin(["all", "inc_q", "cons_d", "age_band", "tenure"]))
    ][["date", "grouping", "group", "index", "inflation"]].copy()
    current["group"] = current["group"].astype(str)
    new = new_indexes[
        (new_indexes["basket"] == "eight")
        & (new_indexes["path"] == "updated_interp")
        & (new_indexes["geo"] == "Canada")
        & (new_indexes["grouping"].isin(["all", "inc_q", "cons_d", "age_band", "tenure"]))
    ][["date", "grouping", "group", "index", "inflation"]].copy()
    new["group"] = new["group"].astype(str)
    merged = current.merge(new, on=["date", "grouping", "group"], suffixes=("_current", "_new"))
    if merged.empty:
        return pd.DataFrame(
            [{"n": 0, "max_abs_index_diff": np.nan, "mae_index": np.nan, "note": "no overlapping rows"}]
        )
    idx_diff = (merged["index_new"] - merged["index_current"]).abs()
    inf_diff = (merged["inflation_new"] - merged["inflation_current"]).abs()
    return pd.DataFrame(
        [
            {
                "n": int(len(merged)),
                "max_abs_index_diff": float(idx_diff.max()),
                "mae_index": float(idx_diff.mean()),
                "max_abs_inflation_diff": float(inf_diff.max()),
                "mae_inflation": float(inf_diff.mean()),
                "note": (
                    "Comparison uses the eight-component basket, waves 2017, 2019 and 2023, "
                    "and the interpolation path. A difference is recorded and does not stop publication."
                ),
            }
        ]
    )


def all_household_gap(indexes: pd.DataFrame) -> pd.DataFrame:
    sub = indexes[
        (indexes["basket"] == "fine")
        & (indexes["path"] == "updated")
        & (indexes["grouping"] == "all")
        & (indexes["group"] == "all")
        & (indexes["geo"] == "Canada")
    ].copy()
    sub["index_minus_all_items"] = sub["index"] - sub["all_items_index"]
    return sub[
        [
            "date",
            "index",
            "all_items_index",
            "index_minus_all_items",
            "inflation",
            "all_items_inflation",
            "inflation_gap",
            "cum_gap",
        ]
    ]
