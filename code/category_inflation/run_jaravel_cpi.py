"""Build the public Canadian distributional CPI.

Run from the repository root:

    python code/category_inflation/run_jaravel_cpi.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

_CODE = Path(__file__).resolve().parents[1]
if str(_CODE) not in sys.path:
    sys.path.insert(0, str(_CODE))

from category_inflation.acquire import acquire_all
from category_inflation.checks import (
    check_cpi_coverage,
    check_shs_waves,
    official_weight_comparison,
    published_table_comparison,
    run_hard_checks,
)
from category_inflation.concordance import CPI_SERIES, concordance_rows
from category_inflation.cpi import cpi_panel_wide, load_cpi_panel
from category_inflation.jaravel_indexes import (
    MIN_GROUP_N,
    MIN_PROVINCE_QUINTILE_N,
    all_household_gap,
    build_group_indexes,
    drop_thin_groups,
    expenditure_shares,
    nested_eight_comparison,
    validate_published_indexes,
)
from category_inflation.paths import (
    PROVINCES,
    SURVEY_YEARS,
    current_pipeline_output_dir,
    output_dir,
)
from category_inflation.shs_pumf import load_shs_categories, load_shs_wave

LIMIT_NOTE = (
    "This index uses common category prices from the official CPI. "
    "It does not measure different prices paid by different households. "
    "Adapted from Statistics Canada, Consumer Price Index and Survey of Household Spending, "
    "under the Statistics Canada Open Licence."
)


def _national_series() -> dict[str, dict[str, str]]:
    keys = {
        spec_key
        for spec_key in CPI_SERIES
        if spec_key != "services" or True
    }
    return {key: CPI_SERIES[key] for key in CPI_SERIES}


def _provincial_series() -> dict[str, dict[str, str]]:
    skip = {"child_care", "other_household_services"}
    return {key: CPI_SERIES[key] for key in CPI_SERIES if key not in skip}


def main() -> dict[str, pd.DataFrame]:
    out = output_dir()
    print("Acquiring sources into data/raw/...")
    acquire_all(force=False)

    print("Running acquisition checks...")
    hard = run_hard_checks()
    hard.to_csv(out / "acquisition_checks.csv", index=False)

    print("Loading CPI panels...")
    national_panel = load_cpi_panel(_national_series(), geos=["Canada"])
    provincial_panel = load_cpi_panel(_provincial_series(), geos=list(PROVINCES))
    coverage = pd.concat(
        [check_cpi_coverage(national_panel), check_cpi_coverage(provincial_panel)],
        ignore_index=True,
    )
    coverage.to_csv(out / "cpi_coverage.csv", index=False)
    canada_cpi = cpi_panel_wide(national_panel, "Canada")

    print("Loading SHS public-use files...")
    waves = {year: load_shs_wave(year) for year in SURVEY_YEARS}
    households = load_shs_categories()
    shs_checks = check_shs_waves(waves)
    shs_checks.to_csv(out / "shs_wave_checks.csv", index=False)
    print(shs_checks.to_string(index=False))
    if (shs_checks["max_abs_adding_up_gap"] > 0.05).any():
        raise AssertionError("Fine categories do not rebuild TC001 within a few cents")

    concordance = pd.DataFrame(concordance_rows())
    concordance.to_csv(out / "concordance.csv", index=False)

    print("Computing group shares...")
    fine_shares = expenditure_shares(households, basket="fine")
    eight_shares = expenditure_shares(households, basket="eight")
    eight_shelter_shares = expenditure_shares(households, basket="eight_shelter")
    fine_shares, thin_national = drop_thin_groups(fine_shares, min_n=MIN_GROUP_N)
    eight_shares, thin_eight = drop_thin_groups(eight_shares, min_n=MIN_GROUP_N)
    shares = pd.concat([fine_shares, eight_shares, eight_shelter_shares], ignore_index=True)
    shares["pandemic_wave"] = shares["survey_year"].eq(2021)
    shares.to_csv(out / "shares_by_group.csv", index=False)
    thin = pd.concat([thin_national, thin_eight], ignore_index=True)
    thin.to_csv(out / "thin_groups.csv", index=False)

    print("Comparing shares with published tables and official CPI weights...")
    published_table_comparison(households).to_csv(out / "published_table_comparison.csv", index=False)
    official_weight_comparison(shares).to_csv(out / "official_weight_comparison.csv", index=False)

    print("Building national indexes...")
    fine_indexes = build_group_indexes(fine_shares, canada_cpi, basket="fine")
    eight_indexes = build_group_indexes(eight_shares, canada_cpi, basket="eight")
    national = pd.concat([fine_indexes, eight_indexes], ignore_index=True)
    validate_published_indexes(national)
    national.to_csv(out / "group_inflation.csv", index=False)
    all_household_gap(fine_indexes).to_csv(out / "all_household_vs_all_items.csv", index=False)

    current_path = current_pipeline_output_dir() / "group_inflation.csv"
    nested = nested_eight_comparison(eight_indexes, current_path)
    nested.to_csv(out / "nested_eight_component_comparison.csv", index=False)
    print(nested.to_string(index=False))

    print("Building provincial income-quintile indexes...")
    prov_shares = expenditure_shares(households, basket="fine_provincial")
    prov_shares, thin_prov = drop_thin_groups(prov_shares, min_n=MIN_PROVINCE_QUINTILE_N)
    prov_shares["pandemic_wave"] = prov_shares["survey_year"].eq(2021)
    prov_shares.to_csv(out / "provincial_shares.csv", index=False)
    thin_prov.to_csv(out / "thin_provincial_cells.csv", index=False)
    prov_frames = []
    for province in PROVINCES:
        sub = prov_shares[prov_shares["group"].astype(str).str.startswith(province)]
        if sub.empty:
            continue
        cpi = cpi_panel_wide(provincial_panel, province)
        years_present = tuple(sorted(int(y) for y in sub["survey_year"].unique()))
        held_years = tuple(year for year in (2017, 2019, 2021, 2023) if year in years_present)
        comparison_years = tuple(year for year in (2017, 2019, 2023) if year in years_present)
        built = build_group_indexes(
            sub,
            cpi,
            basket="fine_provincial",
            geo=province,
            held_years=held_years,
            comparison_years=comparison_years if len(comparison_years) == 3 else tuple(),
        )
        if not built.empty:
            prov_frames.append(built)
    if prov_frames:
        provincial = pd.concat(prov_frames, ignore_index=True)
        validate_published_indexes(provincial)
        provincial.to_csv(out / "provincial_group_inflation.csv", index=False)
    else:
        provincial = pd.DataFrame()
        print("No provincial cells passed the sample-size check.")

    notes = pd.DataFrame(
        [
            {"item": "limit", "text": LIMIT_NOTE},
            {
                "item": "primary_updated_path",
                "text": (
                    "The primary updated index holds 2017 shares through 2018, 2019 shares for 2019-2020, "
                    "2021 shares for 2021-2022, and 2023 shares from 2023 onward."
                ),
            },
            {
                "item": "comparison_path",
                "text": (
                    "The comparison path interpolates linearly between 2017, 2019 and 2023, matching the "
                    "current eight-component pipeline. The nested check uses that path."
                ),
            },
            {
                "item": "residual_prices",
                "text": (
                    "Games of chance are priced with All-items. Financial services are priced with "
                    "Financial services (200212=100). Other miscellaneous goods and services are priced "
                    "with Other household services nationally and Services provincially."
                ),
            },
            {
                "item": "2021",
                "text": "The 2021 wave was collected during the pandemic and is flagged in the share outputs.",
            },
            {
                "item": "2017_geography",
                "text": (
                    "The 2017 public file groups the four Atlantic provinces as code 14 and the "
                    "territories as code 63. Those households stay in the national index. Provincial "
                    "indexes for Atlantic provinces start with the 2019 file."
                ),
            },
            {
                "item": "owned_accommodation",
                "text": (
                    "SHS owned spending includes mortgage principal. The CPI owned-accommodation index "
                    "does not price principal."
                ),
            },
        ]
    )
    notes.to_csv(out / "notes.csv", index=False)
    print("Wrote", out)
    return {
        "households": households,
        "shares": shares,
        "indexes": national,
        "provincial": provincial,
        "nested": nested,
    }


if __name__ == "__main__":
    main()
