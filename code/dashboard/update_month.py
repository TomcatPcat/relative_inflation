"""Monthly dashboard update: refresh CPI sources, rebuild, and copy site/ to docs/.

Run from the repository root:

    python code/dashboard/update_month.py

Force-downloads the CPI zip, the weights zip, and the basket chronology.
Existing survey files are kept. Missing survey files are filled. The command
rebuilds the indexes and site/, copies site/ onto docs/, and keeps
docs/.nojekyll. It exits non-zero if acquisition checks fail, the Canada
all-items month did not move forward, missing_months is not 0, or docs/ and
site/ differ by anything other than .nojekyll.
"""

from __future__ import annotations

import csv
import shutil
import sys
from pathlib import Path

_CODE = Path(__file__).resolve().parents[1]
if str(_CODE) not in sys.path:
    sys.path.insert(0, str(_CODE))

from category_inflation.acquire import acquire_all, download_file, previous_manifest_by_path
from category_inflation.paths import (
    CHRONOLOGY_URL,
    CPI_ZIP_URL,
    WEIGHTS_ZIP_URL,
    cpi_raw_dir,
    output_dir,
    repo_root,
)
from category_inflation.run_jaravel_cpi import main as rebuild_indexes
from dashboard.acquire_us import load_us_meta
from dashboard.build_dashboard import main as rebuild_site
from dashboard.pages import month_label, pct

CPI_LAYOUT = "data/raw/cpi/18100004-eng.zip"
NOJEKYLL = Path(".nojekyll")


class UpdateError(RuntimeError):
    """A monthly update check failed."""


def site_dir() -> Path:
    return repo_root() / "site"


def docs_dir() -> Path:
    return repo_root() / "docs"


def canada_all_items_coverage(path: Path | None = None) -> dict[str, str] | None:
    coverage = path or (output_dir() / "cpi_coverage.csv")
    if not coverage.is_file():
        return None
    with coverage.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("geo") == "Canada" and row.get("category") == "all_items":
                return row
    return None


def previous_canada_month() -> str | None:
    row = canada_all_items_coverage()
    if row and row.get("last_month"):
        return row["last_month"]
    household = output_dir() / "all_household_vs_all_items.csv"
    if not household.is_file():
        return None
    last = ""
    with household.open(encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            last = rec.get("date", last)
    return last or None


def canada_all_items_rate(month: str) -> float:
    household = output_dir() / "all_household_vs_all_items.csv"
    with household.open(encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            if rec.get("date") == month:
                return float(rec["all_items_inflation"])
    raise UpdateError(f"No Canada all-items rate for {month}")


def acquisition_failures(path: Path | None = None) -> list[str]:
    checks = path or (output_dir() / "acquisition_checks.csv")
    if not checks.is_file():
        return ["acquisition_checks.csv missing"]
    failed = []
    with checks.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("status") != "pass":
                failed.append(f"{row.get('check', '?')}: {row.get('detail', '')}")
    return failed


def force_monthly_cpi_downloads() -> None:
    cpi = cpi_raw_dir()
    cpi.mkdir(parents=True, exist_ok=True)
    download_file(CPI_ZIP_URL, cpi / "18100004-eng.zip", expect_zip=True, force=True)
    download_file(WEIGHTS_ZIP_URL, cpi / "18100007-eng.zip", expect_zip=True, force=True)
    download_file(
        CHRONOLOGY_URL,
        cpi / "basket-update-chronology.html",
        expect_zip=False,
        force=True,
    )


def copy_site_to_docs(site: Path | None = None, docs: Path | None = None) -> None:
    site = site or site_dir()
    docs = docs or docs_dir()
    docs.mkdir(parents=True, exist_ok=True)
    keep = {NOJEKYLL}
    for path in docs.rglob("*"):
        rel = path.relative_to(docs)
        if rel in keep:
            continue
        target = site / rel
        if path.is_file() and not target.exists():
            path.unlink()
    for path in sorted(docs.rglob("*"), reverse=True):
        rel = path.relative_to(docs)
        if path.is_dir() and rel != Path(".") and not any(path.iterdir()):
            path.rmdir()
    for path in site.rglob("*"):
        dest = docs / path.relative_to(site)
        if path.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)
    nojekyll = docs / ".nojekyll"
    if not nojekyll.is_file():
        nojekyll.write_bytes(b"")


def docs_site_differences(site: Path | None = None, docs: Path | None = None) -> list[str]:
    site = site or site_dir()
    docs = docs or docs_dir()
    diffs: list[str] = []
    site_files = {path.relative_to(site) for path in site.rglob("*") if path.is_file()}
    docs_files = {path.relative_to(docs) for path in docs.rglob("*") if path.is_file()}
    extra_docs = sorted(docs_files - site_files - {NOJEKYLL})
    missing_docs = sorted(site_files - docs_files)
    for rel in extra_docs:
        diffs.append(f"only in docs/: {rel.as_posix()}")
    for rel in missing_docs:
        diffs.append(f"only in site/: {rel.as_posix()}")
    for rel in sorted(site_files & docs_files):
        if (site / rel).read_bytes() != (docs / rel).read_bytes():
            diffs.append(f"content differs: {rel.as_posix()}")
    if not (docs / ".nojekyll").is_file():
        diffs.append("docs/.nojekyll missing")
    return diffs


def cpi_manifest_row() -> dict[str, str]:
    row = previous_manifest_by_path().get(CPI_LAYOUT)
    if not row:
        raise UpdateError("CPI row missing from data/manifests/downloads.csv")
    return row


def us_last_month() -> str:
    meta = load_us_meta()
    if meta and meta.get("last_month"):
        return meta["last_month"]
    return "unavailable"


def print_summary(
    *,
    previous_month: str | None,
    new_month: str,
    rate: float,
    us_month: str,
    cpi_row: dict[str, str],
    docs_match: bool,
) -> None:
    previous_label = month_label(previous_month) if previous_month else "none"
    print(f"Previous month: {previous_label} ({previous_month or 'none'})")
    print(f"New month: {month_label(new_month)} ({new_month})")
    print(f"Canada all-items twelve-month rate: {pct(rate)}")
    print(f"US last month: {us_month}")
    print(
        "CPI download: "
        f"{cpi_row.get('downloaded_at', '')} {cpi_row.get('sha256', '')}"
    )
    print(f"docs/ matches site/: {'yes' if docs_match else 'no'}")


def main() -> int:
    previous_month = previous_canada_month()
    print("Force-downloading CPI zip, weights zip, and basket chronology...")
    force_monthly_cpi_downloads()
    print("Filling missing survey files and rewriting the manifest...")
    acquire_all(force=False)
    print("Rebuilding indexes...")
    rebuild_indexes()
    print("Rebuilding site/...")
    rebuild_site()
    print("Copying site/ onto docs/...")
    copy_site_to_docs()

    failures = acquisition_failures()
    if failures:
        raise UpdateError("Acquisition checks failed:\n" + "\n".join(failures))

    coverage = canada_all_items_coverage()
    if coverage is None:
        raise UpdateError("Canada all-items coverage row missing")
    new_month = coverage["last_month"]
    missing = int(coverage.get("missing_months") or 0)
    if missing != 0:
        raise UpdateError(f"Canada all-items missing_months is {missing}")
    if previous_month is not None and new_month <= previous_month:
        raise UpdateError(
            f"Canada month did not move forward: {previous_month} -> {new_month}"
        )

    diffs = docs_site_differences()
    if diffs:
        raise UpdateError("docs/ and site/ differ:\n" + "\n".join(diffs))

    print_summary(
        previous_month=previous_month,
        new_month=new_month,
        rate=canada_all_items_rate(new_month),
        us_month=us_last_month(),
        cpi_row=cpi_manifest_row(),
        docs_match=True,
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except UpdateError as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1) from exc
