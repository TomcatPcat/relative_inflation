"""Load official SHS public-use files from data/raw/shs/{year}/extracted/."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .baskets import AGE_LABELS, TENURE_LABELS
from .concordance import EIGHT_CATEGORIES, FINE_CATEGORIES, wave_variables
from .layouts import colspecs_for, parse_layout
from .paths import PROVINCE_CODES, SURVEY_YEARS, find_one, shs_year_dir

MISSING_NUMERIC = 99_999_999.96

DATA_FILES: dict[int, str] = {
    2017: "pumf_shs2017_diary_flatfile.txt",
    2019: "pumf_shs2019_flatfile.txt",
    2021: "PUMF_SHS_2021.txt",
    2023: "PUMF_SHS_2023.txt",
}

LAYOUT_FILES: dict[int, str] = {
    2017: "pumf_shs2017_diary_layout.txt",
    2019: "pumf_shs2019_layout.txt",
    2021: "PUMF_SHS_2021_i.SAS",
    2023: "pumf_SHS_2023_i.SAS",
}


def extracted_root(year: int) -> Path:
    path = shs_year_dir(year) / "extracted"
    if not path.is_dir():
        raise FileNotFoundError(path)
    return path


def data_path(year: int) -> Path:
    return find_one(extracted_root(year), DATA_FILES[int(year)])


def layout_path(year: int) -> Path:
    year = int(year)
    root = extracted_root(year)
    if year in (2021, 2023):
        matches = [
            path
            for path in root.rglob(LAYOUT_FILES[year])
            if path.is_file() and "layout" in str(path.parent).lower()
        ]
        if matches:
            return sorted(matches, key=lambda path: len(path.parts))[0]
    return find_one(root, LAYOUT_FILES[year])


def _to_num(series: pd.Series) -> pd.Series:
    values = pd.to_numeric(series.astype(str).str.strip(), errors="coerce")
    return values.where(values < MISSING_NUMERIC)


def _read_wave(year: int) -> pd.DataFrame:
    mapping = wave_variables(year)
    specs = parse_layout(layout_path(year))
    source_names = list(dict.fromkeys(mapping.values()))
    ordered, colspecs = colspecs_for(specs, source_names)
    raw = pd.read_fwf(
        data_path(year),
        colspecs=colspecs,
        names=ordered,
        encoding="latin-1",
        dtype=str,
    )
    rename = {source.upper(): harmonized for harmonized, source in mapping.items()}
    raw = raw.rename(columns=rename)
    return raw


def _strict_sum(df: pd.DataFrame, cols: list[str]) -> pd.Series:
    return df[cols].sum(axis=1, min_count=len(cols))


def _weighted_groups(values: np.ndarray, weight: np.ndarray, n_groups: int) -> np.ndarray:
    labels = np.full(values.size, np.nan)
    ok = np.isfinite(values) & np.isfinite(weight) & (weight > 0) & (values > 0)
    if int(ok.sum()) < n_groups:
        return labels
    xx = values[ok]
    ww = weight[ok]
    order = np.argsort(xx, kind="mergesort")
    w_ord = ww[order]
    cum = np.cumsum(w_ord)
    total = float(cum[-1])
    if total <= 0:
        return labels
    start = cum - w_ord
    lab_ord = np.clip(np.floor(start / total * n_groups).astype(int) + 1, 1, n_groups)
    out = np.empty(xx.size, dtype=float)
    out[order] = lab_ord
    labels[np.flatnonzero(ok)] = out
    return labels


def attach_groups(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    age_code = pd.to_numeric(out["rp_agegp"], errors="coerce")
    tenure_code = pd.to_numeric(out["tenure_code"], errors="coerce")
    out["age_band"] = age_code.map(lambda v: AGE_LABELS.get(int(v)) if pd.notna(v) else np.nan)
    out["tenure"] = tenure_code.map(lambda v: TENURE_LABELS.get(int(v)) if pd.notna(v) else np.nan)
    pieces = []
    for _, g in out.groupby("year", sort=True):
        income_labels = _weighted_groups(
            g["hhtotinc"].to_numpy(dtype=float),
            g["weight"].to_numpy(dtype=float),
            n_groups=5,
        )
        cons_labels = _weighted_groups(
            g["tc001"].to_numpy(dtype=float),
            g["weight"].to_numpy(dtype=float),
            n_groups=10,
        )
        g = g.copy()
        g["inc_q"] = pd.Series(income_labels, index=g.index).map(
            lambda v: f"Q{int(v)}" if pd.notna(v) else np.nan
        )
        g["cons_d"] = pd.Series(cons_labels, index=g.index).map(
            lambda v: f"D{int(v):02d}" if pd.notna(v) else np.nan
        )
        pieces.append(g)
    out = pd.concat(pieces, ignore_index=True)
    both = out["inc_q"].notna() & out["tenure"].notna()
    out["inc_q_x_tenure"] = np.where(both, out["inc_q"] + " | " + out["tenure"], np.nan)
    return out


def attach_baskets(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if "fd1100" not in out.columns:
        out["fd1100"] = 0.0
    else:
        out["fd1100"] = out["fd1100"].fillna(0.0)
    out["food"] = out["fd001"]
    out["food_stores"] = out["fd003"]
    out["food_restaurants"] = out["fd990"] + out["fd1100"]
    out["shelter"] = out["sh001"]
    out["rent"] = out["sh003"]
    out["owned"] = out["sh010"]
    out["water_fuel"] = out["sh030"]
    out["other_shelter"] = out["sh001"] - _strict_sum(out, ["sh003", "sh010", "sh030"])
    out["household"] = _strict_sum(out, ["ho001", "hf001"])
    out["communications"] = out["cs"]
    out["child_care"] = out["cc001"]
    out["household_operations_other"] = out["ho001"] - _strict_sum(out, ["cs", "cc001"])
    out["furnishings"] = out["hf001"]
    out["clothing"] = out["cl"]
    out["transportation"] = out["tr001"]
    out["private_transport"] = out["tr002"]
    out["public_transport"] = out["tr_public"]
    out["health_personal"] = _strict_sum(out, ["hc001", "pc001"])
    out["health_care"] = out["hc001"]
    out["personal_care"] = out["pc001"]
    out["recreation_education"] = _strict_sum(out, ["re001", "ed002", "ro001"])
    out["recreation"] = out["re001"]
    out["education"] = out["ed002"]
    out["reading"] = out["ro001"]
    out["alcohol_tobacco"] = out["ta"]
    out["alcohol"] = out["ta005"]
    out["tobacco"] = out["ta_tobacco"]
    out["games_of_chance"] = out["gc001"]
    out["financial_services"] = out["me_financial"]
    out["other_miscellaneous"] = out["me_other"]
    mapped_fine = [c for c in FINE_CATEGORIES if c != "classification_gap"]
    out["classification_gap"] = out["tc001"] - _strict_sum(out, mapped_fine)
    out["residual"] = out["tc001"] - _strict_sum(
        out,
        [
            "food",
            "shelter",
            "household",
            "clothing",
            "transportation",
            "health_personal",
            "recreation_education",
            "alcohol_tobacco",
        ],
    )
    # Provincial basket keeps child care inside other household operations.
    out["household_operations_other_prov"] = out["ho001"] - out["cs"]
    weight_ok = out["weight"].notna() & (out["weight"] > 0)
    tc_ok = out["tc001"].notna() & (out["tc001"] > 0)
    eight_ok = out[list(EIGHT_CATEGORIES)].notna().all(axis=1)
    fine_ok = out[list(FINE_CATEGORIES)].notna().all(axis=1)
    out["complete_primary"] = weight_ok & tc_ok & eight_ok
    shelter_ok = out[["rent", "owned", "water_fuel", "other_shelter"]].notna().all(axis=1)
    out["complete_shelter"] = out["complete_primary"] & shelter_ok
    out["complete_fine"] = weight_ok & tc_ok & fine_ok
    return out


def finalize_wave(raw: pd.DataFrame, year: int) -> pd.DataFrame:
    out = raw.copy()
    out["year"] = int(year)
    out["caseid"] = out["caseid"].astype(str).str.strip()
    out["prov"] = out["prov"].astype(str).str.strip().str.zfill(2)
    out["province"] = out["prov"].map(PROVINCE_CODES)
    out["weight"] = _to_num(out["weight"])
    skip = {"caseid", "prov", "province", "rp_agegp", "tenure_code", "year", "weight"}
    for col in out.columns:
        if col in skip:
            continue
        out[col] = _to_num(out[col])
    # Keep age and tenure as codes, not missing-sentinel dollars.
    out["rp_agegp"] = raw["rp_agegp"].astype(str).str.strip()
    out["tenure_code"] = raw["tenure_code"].astype(str).str.strip()
    n_before = int(len(out))
    out = out[out["weight"].notna() & (out["weight"] > 0)].copy()
    out.attrs["n_before_weight_filter"] = n_before
    out.attrs["n_after_weight_filter"] = int(len(out))
    out = attach_baskets(out)
    return out.reset_index(drop=True)


def load_shs_wave(year: int) -> pd.DataFrame:
    raw = _read_wave(int(year))
    return finalize_wave(raw, int(year))


def load_shs_categories(years: tuple[int, ...] | None = None) -> pd.DataFrame:
    years = SURVEY_YEARS if years is None else tuple(int(y) for y in years)
    frames = [load_shs_wave(year) for year in years]
    households = pd.concat(frames, ignore_index=True)
    return attach_groups(households)


def documentation_files(year: int) -> dict[str, Path | None]:
    root = extracted_root(year)
    found: dict[str, Path | None] = {"codebook": None, "user_guide": None, "hierarchy": None}
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        name = path.name.lower()
        if found["codebook"] is None and (
            "dictionary" in name or "codebook" in name or name.startswith("shs 2021 pumf_e") or "pumf_2023_e" in name or "shs_pumf_2023_e" in name
        ):
            if path.suffix.lower() in {".pdf", ".doc", ".docx"}:
                found["codebook"] = path
        if found["user_guide"] is None and "user" in name and "guide" in name and "fr" not in name and "_f." not in name:
            if path.suffix.lower() in {".pdf", ".doc", ".docx"}:
                found["user_guide"] = path
        if found["hierarchy"] is None and "hierarchy" in name.replace("expendiuture", "expenditure"):
            if "hiérarchie" not in name and "hierarchie" not in name:
                found["hierarchy"] = path
        if found["hierarchy"] is None and "expendiuture hierarchy" in name:
            found["hierarchy"] = path
    return found
