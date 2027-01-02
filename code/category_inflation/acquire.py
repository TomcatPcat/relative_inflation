"""Download every required source into the project layout under data/raw/."""

from __future__ import annotations

import csv
import hashlib
import shutil
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from .paths import (
    CHRONOLOGY_URL,
    CPI_ZIP_URL,
    SHS_URLS,
    SURVEY_YEARS,
    TABLE_URLS,
    USER_AGENT,
    WEIGHTS_ZIP_URL,
    cpi_raw_dir,
    manifests_dir,
    raw_dir,
    shs_tables_dir,
    shs_year_dir,
)

MANIFEST_FIELDS = (
    "source_url",
    "catalogue",
    "reference_year",
    "file_name",
    "byte_size",
    "sha256",
    "downloaded_at",
    "layout_path",
    "notes",
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _looks_like_html(path: Path) -> bool:
    head = path.read_bytes()[:400].lstrip().lower()
    return head.startswith(b"<!doctype") or head.startswith(b"<html") or b"<html" in head[:120]


def _looks_like_zip(path: Path) -> bool:
    return path.read_bytes()[:2] == b"PK"


def download_file(url: str, dest: Path, *, expect_zip: bool, force: bool = False) -> Path:
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and dest.stat().st_size > 0 and not force:
        if expect_zip and (not _looks_like_zip(dest) or _looks_like_html(dest)):
            raise ValueError(f"Existing file is not a zip archive: {dest}")
        if (not expect_zip) and dest.stat().st_size < 1000:
            raise ValueError(f"Existing file is too small: {dest}")
        return dest
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(req, timeout=300) as resp, tmp.open("wb") as fh:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            fh.write(chunk)
    tmp.replace(dest)
    if dest.stat().st_size <= 0:
        raise ValueError(f"Empty download: {dest}")
    if expect_zip:
        if _looks_like_html(dest) or not _looks_like_zip(dest):
            dest.unlink(missing_ok=True)
            raise ValueError(f"Download body is HTML or not a zip: {url}")
        with zipfile.ZipFile(dest) as zf:
            bad = zf.testzip()
            if bad is not None:
                raise ValueError(f"Corrupt zip member {bad} in {dest}")
    elif _looks_like_html(dest):
        text = dest.read_text(encoding="utf-8", errors="replace").lower()
        if "detailed chronology of basket updates" not in text and "basket reference" not in text:
            raise ValueError(f"Chronology download is not the Statistics Canada page: {dest}")
    else:
        raise ValueError(f"Unexpected HTML download: {url}")
    return dest


def unpack_shs(year: int, *, force: bool = False) -> Path:
    year_dir = shs_year_dir(year)
    source = year_dir / "source.zip"
    extracted = year_dir / "extracted"
    if not source.is_file():
        raise FileNotFoundError(source)
    if extracted.exists() and any(extracted.rglob("*")) and not force:
        return extracted
    if extracted.exists():
        shutil.rmtree(extracted)
    extracted.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(source) as zf:
        zf.extractall(extracted)
    return extracted


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_manifest_rows() -> list[dict[str, str]]:
    dest = manifests_dir() / "downloads.csv"
    if not dest.is_file():
        return []
    with dest.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def previous_manifest_by_path() -> dict[str, dict[str, str]]:
    return {row.get("layout_path", ""): row for row in read_manifest_rows() if row.get("layout_path")}


def keep_downloaded_at(row: dict[str, str], previous: dict[str, str] | None) -> dict[str, str]:
    """Keep the previous download time when the file hash is unchanged."""
    if (
        previous
        and previous.get("sha256") == row.get("sha256")
        and previous.get("downloaded_at")
    ):
        kept = dict(row)
        kept["downloaded_at"] = previous["downloaded_at"]
        return kept
    return row


def _manifest_row(
    *,
    url: str,
    catalogue: str,
    year: str,
    path: Path,
    notes: str = "",
    previous: dict[str, str] | None = None,
) -> dict[str, str]:
    row = {
        "source_url": url,
        "catalogue": catalogue,
        "reference_year": year,
        "file_name": path.name,
        "byte_size": str(path.stat().st_size),
        "sha256": _sha256(path),
        "downloaded_at": _now(),
        "layout_path": str(path.relative_to(raw_dir().parent.parent)),
        "notes": notes,
    }
    return keep_downloaded_at(row, previous)


def write_manifest(rows: list[dict[str, str]]) -> Path:
    dest = manifests_dir() / "downloads.csv"
    with dest.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(MANIFEST_FIELDS))
        writer.writeheader()
        writer.writerows(rows)
    return dest


def acquire_all(*, force: bool = False) -> Path:
    """Download CPI, SHS, published tables, and the basket chronology."""
    rows: list[dict[str, str]] = []
    previous = previous_manifest_by_path()
    cpi_dir = cpi_raw_dir()
    cpi_dir.mkdir(parents=True, exist_ok=True)

    cpi_zip = download_file(CPI_ZIP_URL, cpi_dir / "18100004-eng.zip", expect_zip=True, force=force)
    rows.append(
        _manifest_row(
            url=CPI_ZIP_URL,
            catalogue="18-10-0004",
            year="",
            path=cpi_zip,
            previous=previous.get("data/raw/cpi/18100004-eng.zip"),
        )
    )

    weights_zip = download_file(
        WEIGHTS_ZIP_URL, cpi_dir / "18100007-eng.zip", expect_zip=True, force=force
    )
    rows.append(
        _manifest_row(
            url=WEIGHTS_ZIP_URL,
            catalogue="18-10-0007",
            year="",
            path=weights_zip,
            previous=previous.get("data/raw/cpi/18100007-eng.zip"),
        )
    )

    chronology = download_file(
        CHRONOLOGY_URL,
        cpi_dir / "basket-update-chronology.html",
        expect_zip=False,
        force=force,
    )
    rows.append(
        _manifest_row(
            url=CHRONOLOGY_URL,
            catalogue="2301_D70_V1",
            year="",
            path=chronology,
            notes="Saved HTML of the basket-update chronology.",
            previous=previous.get("data/raw/cpi/basket-update-chronology.html"),
        )
    )

    tables_dir = shs_tables_dir()
    tables_dir.mkdir(parents=True, exist_ok=True)
    for table, url in TABLE_URLS.items():
        path = download_file(url, tables_dir / f"{table}-eng.zip", expect_zip=True, force=force)
        catalogue = f"{table[:2]}-{table[2:4]}-{table[4:]}"
        layout = f"data/raw/shs_tables/{table}-eng.zip"
        rows.append(
            _manifest_row(
                url=url,
                catalogue=catalogue,
                year="2017-2023",
                path=path,
                previous=previous.get(layout),
            )
        )

    for year in SURVEY_YEARS:
        url = SHS_URLS[year]
        year_dir = shs_year_dir(year)
        year_dir.mkdir(parents=True, exist_ok=True)
        path = download_file(url, year_dir / "source.zip", expect_zip=True, force=force)
        unpack_shs(year, force=force)
        rows.append(
            _manifest_row(
                url=url,
                catalogue="62M0004X",
                year=str(year),
                path=path,
                notes="Official Statistics Canada public-use package.",
                previous=previous.get(f"data/raw/shs/{year}/source.zip"),
            )
        )

    return write_manifest(rows)


if __name__ == "__main__":
    print(acquire_all())
