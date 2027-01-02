"""Download Jaravel's public income-quintile D-CPI into data/raw/us_dcpi/.

The series folder link is read from https://www.xavierjaravel.com/dcpi.
Loaders do not use a machine-specific path.
"""

from __future__ import annotations

import csv
import hashlib
import io
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from category_inflation.acquire import MANIFEST_FIELDS, keep_downloaded_at
from category_inflation.paths import USER_AGENT, manifests_dir, raw_dir, repo_root

DCPI_PAGE = "https://www.xavierjaravel.com/dcpi"
QUINTILE_NAME = "income_quintile_cpi.csv"


def us_dcpi_dir() -> Path:
    path = raw_dir() / "us_dcpi"
    path.mkdir(parents=True, exist_ok=True)
    return path


def quintile_path() -> Path:
    return us_dcpi_dir() / QUINTILE_NAME


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _fetch(url: str, timeout: int = 120) -> bytes:
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=timeout) as resp:
        return resp.read()


def series_folder_urls(page_html: str) -> list[str]:
    found = re.findall(
        r"https://www\.dropbox\.com/scl/fo/[^\"'\s<>]+",
        page_html,
        flags=re.I,
    )
    urls: list[str] = []
    for url in found:
        url = url.replace("&amp;", "&")
        if url not in urls:
            urls.append(url)
    return urls


def _as_download_url(folder_url: str) -> str:
    if "dl=1" in folder_url:
        return folder_url
    if "dl=0" in folder_url:
        return folder_url.replace("dl=0", "dl=1")
    joiner = "&" if "?" in folder_url else "?"
    return f"{folder_url}{joiner}dl=1"


def _quintile_member(zf: zipfile.ZipFile) -> zipfile.ZipInfo | None:
    for info in zf.infolist():
        name = info.filename.replace("\\", "/")
        if name.endswith("/" + QUINTILE_NAME) or name == QUINTILE_NAME:
            if "Chained" in name:
                continue
            return info
    return None


def download_us_quintiles(*, force: bool = False) -> dict[str, str]:
    """Download the public quintile file. Raise if the file cannot be obtained."""
    dest = quintile_path()
    page_html = _fetch(DCPI_PAGE, timeout=60).decode("utf-8", errors="replace")
    folder_urls = series_folder_urls(page_html)
    if not folder_urls:
        raise RuntimeError(f"No Dropbox series folder link found on {DCPI_PAGE}")

    last_error: Exception | None = None
    chosen_url = ""
    series_date = ""
    zip_bytes = b""
    member_name = ""
    for folder_url in folder_urls:
        try:
            zip_bytes = _fetch(_as_download_url(folder_url), timeout=180)
            if zip_bytes[:2] != b"PK":
                raise ValueError(f"Download from {folder_url} is not a zip archive")
            with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
                member = _quintile_member(zf)
                if member is None:
                    continue
                payload = zf.read(member)
                member_name = member.filename
                y, m, d, *_ = member.date_time
                series_date = f"{y:04d}-{m:02d}-{d:02d}"
            chosen_url = folder_url
            dest.write_bytes(payload)
            break
        except Exception as exc:  # noqa: BLE001 - try the next folder link
            last_error = exc
            continue
    else:
        detail = f" Last error: {last_error}" if last_error else ""
        raise RuntimeError(
            "Could not download income_quintile_cpi.csv from the D-CPI page."
            + detail
        )

    if dest.stat().st_size < 1000:
        raise ValueError(f"US quintile file is too small: {dest}")
    text = dest.read_text(encoding="utf-8", errors="replace")
    if "income_quintile" not in text.splitlines()[0]:
        raise ValueError("Downloaded file is not the income-quintile D-CPI")

    zip_dest = us_dcpi_dir() / "dcpi_public_series.zip"
    zip_dest.write_bytes(zip_bytes)

    last_month = _last_month(dest)
    row = {
        "source_url": chosen_url,
        "catalogue": "D-CPI",
        "reference_year": last_month,
        "file_name": QUINTILE_NAME,
        "byte_size": str(dest.stat().st_size),
        "sha256": _sha256(dest),
        "downloaded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "layout_path": str(dest.relative_to(repo_root())),
        "notes": (
            f"Xavier Jaravel public D-CPI income quintiles from {DCPI_PAGE}. "
            f"Zip member {member_name}, series date {series_date}, last month {last_month}."
        ),
    }
    row = _upsert_manifest(row)
    meta = us_dcpi_dir() / "download_meta.csv"
    with meta.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "page_url",
                "folder_url",
                "file_name",
                "series_date",
                "last_month",
                "sha256",
                "downloaded_at",
            ],
        )
        writer.writeheader()
        writer.writerow(
            {
                "page_url": DCPI_PAGE,
                "folder_url": chosen_url,
                "file_name": QUINTILE_NAME,
                "series_date": series_date,
                "last_month": last_month,
                "sha256": row["sha256"],
                "downloaded_at": row["downloaded_at"],
            }
        )
    return row


def _last_month(path: Path) -> str:
    last = ""
    with path.open(encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            ym = str(row["ym"])
            last = f"{ym[:4]}-{ym[4:6]}"
    if not last:
        raise ValueError(f"No months in {path}")
    return last


def _upsert_manifest(row: dict[str, str]) -> dict[str, str]:
    dest = manifests_dir() / "downloads.csv"
    rows: list[dict[str, str]] = []
    previous: dict[str, str] | None = None
    if dest.is_file():
        with dest.open(encoding="utf-8") as fh:
            for existing in csv.DictReader(fh):
                if existing.get("layout_path") == row["layout_path"]:
                    previous = existing
                else:
                    rows.append(existing)
    row = keep_downloaded_at(row, previous)
    rows.append(row)
    with dest.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(MANIFEST_FIELDS))
        writer.writeheader()
        writer.writerows(rows)
    return row


def load_us_meta() -> dict[str, str] | None:
    meta = us_dcpi_dir() / "download_meta.csv"
    if not meta.is_file() or not quintile_path().is_file():
        return None
    with meta.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    return rows[0] if rows else None
