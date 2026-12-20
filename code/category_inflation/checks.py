"""Acquisition and source checks for the public distributional CPI."""

from __future__ import annotations

import subprocess
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from .concordance import CPI_SERIES, FINE_CATEGORIES, FINE_CPI, PROVINCIAL_CPI
from .cpi import load_cpi_table
from .paths import (
    PROVINCES,
    SURVEY_YEARS,
    TABLE_URLS,
    cpi_raw_dir,
    find_one,
    manifests_dir,
    raw_dir,
    repo_root,
    shs_tables_dir,
    shs_year_dir,
)
from .shs_pumf import documentation_files, extracted_root, load_shs_wave

HARD_FAIL = "fail"
RECORD = "record"
PASS = "pass"


def _row(check: str, status: str, detail: str, **extra) -> dict:
    out = {"check": check, "status": status, "detail": detail}
    out.update(extra)
    return out


def _zip_ok(path: Path, member_substr: str) -> tuple[bool, str]:
    if not path.is_file() or path.stat().st_size <= 0:
        return False, f"missing or empty: {path}"
    head = path.read_bytes()[:200].lstrip().lower()
    if head.startswith(b"<!doctype") or head.startswith(b"<html") or path.read_bytes()[:2] != b"PK":
        return False, f"HTML or non-zip body: {path}"
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        if not any(member_substr in name for name in names):
            return False, f"{path.name} is missing {member_substr}"
    return True, f"{path.name} opens and contains {member_substr}"


def check_gitignore_and_staging() -> list[dict]:
    rows = []
    gitignore = (repo_root() / ".gitignore").read_text(encoding="utf-8")
    ignored = "data/raw/" in gitignore
    rows.append(
        _row(
            "gitignore_data_raw",
            PASS if ignored else HARD_FAIL,
            "data/raw/ is ignored" if ignored else "data/raw/ is not ignored",
        )
    )
    staged = subprocess.check_output(
        ["git", "diff", "--cached", "--name-only"],
        cwd=repo_root(),
        text=True,
    )
    micro = [
        line
        for line in staged.splitlines()
        if line.startswith("data/raw/") or line.endswith(".txt") and "PUMF" in line.upper()
    ]
    rows.append(
        _row(
            "no_microdata_staged",
            PASS if not micro else HARD_FAIL,
            "no microdata staged" if not micro else f"staged microdata: {micro}",
        )
    )
    tracked = subprocess.check_output(["git", "ls-files", "data/raw"], cwd=repo_root(), text=True)
    rows.append(
        _row(
            "no_raw_tracked",
            PASS if not tracked.strip() else HARD_FAIL,
            "no data/raw files tracked" if not tracked.strip() else tracked.strip(),
        )
    )
    return rows


def check_downloads() -> list[dict]:
    rows = []
    cpi = cpi_raw_dir() / "18100004-eng.zip"
    ok, detail = _zip_ok(cpi, "18100004.csv")
    rows.append(_row("cpi_zip", PASS if ok else HARD_FAIL, detail))
    weights = cpi_raw_dir() / "18100007-eng.zip"
    ok, detail = _zip_ok(weights, "18100007.csv")
    rows.append(_row("weights_zip", PASS if ok else HARD_FAIL, detail))
    chronology = cpi_raw_dir() / "basket-update-chronology.html"
    if not chronology.is_file():
        rows.append(_row("chronology", HARD_FAIL, "chronology page missing"))
    else:
        text = chronology.read_text(encoding="utf-8", errors="replace")
        needed = ["2017", "2019", "2020", "2021", "2025", "2026"]
        missing = [item for item in needed if item not in text]
        ok = "basket" in text.lower() and not missing
        rows.append(
            _row(
                "chronology",
                PASS if ok else HARD_FAIL,
                "chronology page names the basket years in the index window"
                if ok
                else f"chronology content incomplete: {missing}",
            )
        )
    for table in TABLE_URLS:
        path = shs_tables_dir() / f"{table}-eng.zip"
        ok, detail = _zip_ok(path, f"{table}.csv")
        rows.append(_row(f"table_{table}", PASS if ok else HARD_FAIL, detail))
    for year in SURVEY_YEARS:
        source = shs_year_dir(year) / "source.zip"
        ok, detail = _zip_ok(source, ".txt")
        rows.append(_row(f"shs_zip_{year}", PASS if ok else HARD_FAIL, detail))
        try:
            extracted_root(year)
            docs = documentation_files(year)
            missing_docs = [name for name, path in docs.items() if path is None]
            rows.append(
                _row(
                    f"shs_docs_{year}",
                    PASS if not missing_docs else HARD_FAIL,
                    "codebook, user guide, and hierarchy present"
                    if not missing_docs
                    else f"missing {missing_docs}",
                )
            )
        except FileNotFoundError as exc:
            rows.append(_row(f"shs_docs_{year}", HARD_FAIL, str(exc)))
    manifest = manifests_dir() / "downloads.csv"
    rows.append(
        _row(
            "manifest",
            PASS if manifest.is_file() else HARD_FAIL,
            "downloads.csv written" if manifest.is_file() else "downloads.csv missing",
        )
    )
    return rows


def check_cpi_coverage(panel: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (geo, category), g in panel.groupby(["geo", "category"], sort=True):
        rows.append(
            {
                "geo": geo,
                "category": category,
                "first_month": pd.to_datetime(g["date"]).min().strftime("%Y-%m"),
                "last_month": pd.to_datetime(g["date"]).max().strftime("%Y-%m"),
                "n_months": int(len(g)),
                "missing_months": int(g["value"].isna().sum()),
            }
        )
    return pd.DataFrame(rows)


def check_cpi_identity(raw: pd.DataFrame | None = None) -> list[dict]:
    raw = load_cpi_table() if raw is None else raw
    labels = {
        "All-items",
        "Food",
        "Shelter",
        "Rented accommodation",
        "Owned accommodation",
        "Water, fuel and electricity",
        "Household operations, furnishings and equipment",
        "Clothing and footwear",
        "Transportation",
        "Health and personal care",
        "Recreation, education and reading",
        "Alcoholic beverages, tobacco products and recreational cannabis",
    }
    present = set(
        raw.loc[
            (raw["GEO"] == "Canada") & (raw["UOM"] == "2002=100"),
            "Products and product groups",
        ]
    )
    missing = sorted(labels - present)
    return [
        _row(
            "cpi_eight_component_labels",
            PASS if not missing else HARD_FAIL,
            "current eight-component labels present" if not missing else f"missing {missing}",
        )
    ]


def check_shs_waves(households_by_year: dict[int, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    expected_n = {2017: 4012, 2019: 7930, 2021: 6533, 2023: 5485}
    for year, df in households_by_year.items():
        n = int(len(df))
        weight_sum = float(df["weight"].sum())
        complete = df[df["complete_fine"]]
        gap = (
            float((complete[list(FINE_CATEGORIES)].sum(axis=1) - complete["tc001"]).abs().max())
            if len(complete)
            else float("nan")
        )
        rows.append(
            {
                "year": year,
                "n_households": n,
                "expected_public_file_n": expected_n[year],
                "n_complete_fine": int(len(complete)),
                "weight_sum": weight_sum,
                "weighted_mean_tc001": float(np.average(complete["tc001"], weights=complete["weight"]))
                if len(complete)
                else float("nan"),
                "max_abs_adding_up_gap": gap,
                "classification_gap_share": float(
                    np.sum(complete["weight"] * complete["classification_gap"])
                    / np.sum(complete["weight"] * complete["tc001"])
                )
                if len(complete)
                else float("nan"),
                "games_share": float(
                    np.sum(complete["weight"] * complete["games_of_chance"])
                    / np.sum(complete["weight"] * complete["tc001"])
                )
                if len(complete)
                else float("nan"),
                "miscellaneous_share": float(
                    np.sum(complete["weight"] * (complete["financial_services"] + complete["other_miscellaneous"]))
                    / np.sum(complete["weight"] * complete["tc001"])
                )
                if len(complete)
                else float("nan"),
                "n_missing_tc001": int(df["tc001"].isna().sum()),
                "diary_file": year == 2017,
            }
        )
    return pd.DataFrame(rows)


def _read_table(table: str) -> pd.DataFrame:
    path = shs_tables_dir() / f"{table}-eng.zip"
    with zipfile.ZipFile(path) as zf:
        with zf.open(f"{table}.csv") as fh:
            return pd.read_csv(fh, low_memory=False)


def published_table_comparison(households: pd.DataFrame) -> pd.DataFrame:
    """Compare diary-weighted PUMF means with published SHS averages.

    Differences are recorded. They do not stop the build: published tables use
    questionnaire weights and exclude the territories.
    """
    table = _read_table("11100222")
    table = table[
        (table["GEO"] == "Canada")
        & (table["Statistic"] == "Average expenditure per household")
        & (table["REF_DATE"].isin(SURVEY_YEARS))
    ].copy()
    mapping = {
        "Total current consumption": "tc001",
        "Food expenditures": "food",
        "Shelter": "shelter",
        "Household operations": "ho001",
        "Household furnishings and equipment": "hf001",
        "Clothing and accessories": "clothing",
        "Transportation": "transportation",
        "Health care": "health_care",
        "Personal care": "personal_care",
        "Recreation": "recreation",
        "Education": "education",
        "Reading materials and other printed matter": "reading",
        "Games of chance": "games_of_chance",
        "Miscellaneous expenditures": "me001",
    }
    rows = []
    provinces = households[households["province"].notna() & households["complete_fine"]]
    for year in SURVEY_YEARS:
        pumf = provinces[provinces["year"] == year]
        published = table[table["REF_DATE"] == year]
        for label, col in mapping.items():
            pub = published[published["Household expenditures, summary-level categories"] == label]
            pub_val = float(pub["VALUE"].iloc[0]) if len(pub) and pd.notna(pub["VALUE"].iloc[0]) else float("nan")
            if col not in pumf.columns:
                pumf_val = float("nan")
            else:
                ok = pumf[col].notna()
                pumf_val = (
                    float(np.average(pumf.loc[ok, col], weights=pumf.loc[ok, "weight"]))
                    if ok.any()
                    else float("nan")
                )
            rows.append(
                {
                    "table": "11-10-0222",
                    "year": year,
                    "category": label,
                    "published_mean": pub_val,
                    "pumf_diary_weighted_mean_provinces": pumf_val,
                    "difference": pumf_val - pub_val if pd.notna(pumf_val) and pd.notna(pub_val) else float("nan"),
                    "note": (
                        "Published tables combine questionnaire and diary estimates and cover the "
                        "provinces. The public file is diary-weighted and includes territorial households "
                        "in the national index; this comparison uses provincial public-file households."
                    ),
                }
            )
    return pd.DataFrame(rows)


def official_weight_comparison(shares: pd.DataFrame) -> pd.DataFrame:
    path = cpi_raw_dir() / "18100007-eng.zip"
    with zipfile.ZipFile(path) as zf:
        weights = pd.read_csv(zf.open("18100007.csv"), low_memory=False)
    weights = weights[
        (weights["GEO"] == "Canada")
        & (weights["UOM"] == "Percent")
        & (weights["Geographic distribution of weight"] == "Distribution to selected geographies")
        & (weights["Price period of weight"] == "Weight at basket link month prices")
    ].copy()
    # There is no 2019 official basket. Compare 2017 SHS with the 2017 basket,
    # 2019 SHS with the 2017 basket still in force, 2021 with 2021, 2023 with 2023.
    basket_for_year = {2017: 2017, 2019: 2017, 2021: 2021, 2023: 2023}
    label_for_eight = {
        "food": "Food",
        "shelter": "Shelter",
        "household": "Household operations, furnishings and equipment",
        "clothing": "Clothing and footwear",
        "transportation": "Transportation",
        "health_personal": "Health and personal care",
        "recreation_education": "Recreation, education and reading",
        "alcohol_tobacco": "Alcoholic beverages, tobacco products and recreational cannabis",
    }
    all_shares = shares[(shares["basket"] == "eight") & (shares["grouping"] == "all") & (shares["group"] == "all")]
    rows = []
    for year, basket_year in basket_for_year.items():
        official = weights[weights["REF_DATE"].astype(int) == basket_year]
        shs = all_shares[all_shares["survey_year"] == year]
        for category, label in label_for_eight.items():
            off = official[official["Products and product groups"] == label]
            off_share = float(off["VALUE"].iloc[0]) / 100.0 if len(off) else float("nan")
            shs_row = shs[shs["category"] == category]
            shs_share = float(shs_row["share"].iloc[0]) if len(shs_row) else float("nan")
            rows.append(
                {
                    "survey_year": year,
                    "official_basket_year": basket_year,
                    "category": category,
                    "cpi_label": label,
                    "official_share": off_share,
                    "shs_share": shs_share,
                    "gap": shs_share - off_share if pd.notna(shs_share) and pd.notna(off_share) else float("nan"),
                    "note": "No 2019 official basket is published. 2019 SHS shares are compared with the 2017 basket.",
                }
            )
    return pd.DataFrame(rows)


def run_hard_checks() -> pd.DataFrame:
    rows = []
    rows.extend(check_gitignore_and_staging())
    rows.extend(check_downloads())
    rows.extend(check_cpi_identity())
    frame = pd.DataFrame(rows)
    failed = frame[frame["status"] == HARD_FAIL]
    if not failed.empty:
        raise AssertionError("Acquisition checks failed:\n" + failed.to_string(index=False))
    return frame
