"""Project paths for the public Canadian distributional CPI.

All sources live under ``data/raw/`` in the repository. Loaders do not read
folders outside the repository and do not use machine-specific path files.
"""

from __future__ import annotations

from pathlib import Path

SURVEY_YEARS: tuple[int, ...] = (2017, 2019, 2021, 2023)
COMPARISON_YEARS: tuple[int, ...] = (2017, 2019, 2023)

CPI_ZIP_URL = "https://www150.statcan.gc.ca/n1/tbl/csv/18100004-eng.zip"
WEIGHTS_ZIP_URL = "https://www150.statcan.gc.ca/n1/tbl/csv/18100007-eng.zip"
CHRONOLOGY_URL = "https://www.statcan.gc.ca/en/statistical-programs/document/2301_D70_V1"

SHS_URLS: dict[int, str] = {
    2017: "https://www150.statcan.gc.ca/n1/en/pub/62m0004x/2017001/SHS_EDM_2017-eng.zip",
    2019: "https://www150.statcan.gc.ca/n1/en/pub/62m0004x/2017001/SHS_EDM_2019.zip",
    2021: "https://www150.statcan.gc.ca/n1/pub/62m0004x/2017001/SHS_EDM_2021.zip",
    2023: "https://www150.statcan.gc.ca/n1/pub/62m0004x/2017001/SHS_EDM_2023.zip",
}

TABLE_URLS: dict[str, str] = {
    "11100222": "https://www150.statcan.gc.ca/n1/tbl/csv/11100222-eng.zip",
    "11100223": "https://www150.statcan.gc.ca/n1/tbl/csv/11100223-eng.zip",
    "11100225": "https://www150.statcan.gc.ca/n1/tbl/csv/11100225-eng.zip",
    "11100227": "https://www150.statcan.gc.ca/n1/tbl/csv/11100227-eng.zip",
    "11100125": "https://www150.statcan.gc.ca/n1/tbl/csv/11100125-eng.zip",
}

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
)

PROVINCE_CODES: dict[str, str] = {
    "10": "Newfoundland and Labrador",
    "11": "Prince Edward Island",
    "12": "Nova Scotia",
    "13": "New Brunswick",
    "24": "Quebec",
    "35": "Ontario",
    "46": "Manitoba",
    "47": "Saskatchewan",
    "48": "Alberta",
    "59": "British Columbia",
}

PROVINCES: tuple[str, ...] = tuple(PROVINCE_CODES.values())

# Public-file territorial codes. These stay in national totals and are not
# published as a territorial distributional CPI.
TERRITORY_CODES: dict[int, frozenset[str]] = {
    2017: frozenset({"60", "61", "62", "63"}),
    2019: frozenset({"60", "61", "62", "63"}),
    2021: frozenset({"60", "61", "62", "63", "70"}),
    2023: frozenset({"60", "61", "62", "63", "70"}),
}

# The 2017 public file groups the four Atlantic provinces as code 14.
ATLANTIC_2017_CODE = "14"
PROVINCES_IN_ALL_WAVES: tuple[str, ...] = (
    "Quebec",
    "Ontario",
    "Manitoba",
    "Saskatchewan",
    "Alberta",
    "British Columbia",
)


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def data_dir() -> Path:
    return repo_root() / "data"


def raw_dir() -> Path:
    return data_dir() / "raw"


def cpi_raw_dir() -> Path:
    return raw_dir() / "cpi"


def shs_year_dir(year: int) -> Path:
    return raw_dir() / "shs" / str(int(year))


def shs_tables_dir() -> Path:
    return raw_dir() / "shs_tables"


def manifests_dir() -> Path:
    path = data_dir() / "manifests"
    path.mkdir(parents=True, exist_ok=True)
    return path


def interim_dir() -> Path:
    path = data_dir() / "interim"
    path.mkdir(parents=True, exist_ok=True)
    return path


def output_dir() -> Path:
    path = repo_root() / "outputs" / "jaravel_cpi"
    path.mkdir(parents=True, exist_ok=True)
    return path


def current_pipeline_output_dir() -> Path:
    return repo_root() / "outputs" / "category_inflation"


def find_one(root: Path, pattern: str) -> Path:
    matches = sorted(Path(root).rglob(pattern))
    files = [path for path in matches if path.is_file()]
    if not files:
        raise FileNotFoundError(f"No file matching {pattern!r} under {root}")
    if len(files) > 1:
        # Prefer the shortest path so a nested duplicate does not win.
        files = sorted(files, key=lambda path: (len(path.parts), str(path)))
    return files[0]
