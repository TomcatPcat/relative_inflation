# Public Canadian distributional CPI

This folder builds group-specific consumer price indexes from public Survey of
Household Spending baskets and official CPI category indexes.

## Rebuild

From the repository root:

```bash
python code/category_inflation/run_jaravel_cpi.py
```

The script downloads every required source into `data/raw/`, writes
`data/manifests/downloads.csv`, runs the acquisition checks, and writes outputs
under `outputs/jaravel_cpi/`.

`data/raw/` is gitignored. Microdata stay out of git.

## Dashboard

From the repository root:

```bash
python code/dashboard/build_dashboard.py
```

That script reads `outputs/jaravel_cpi/`, downloads Xavier Jaravel’s public
income-quintile D-CPI into `data/raw/us_dcpi/` when the file is available, and
writes the upload folder `site/`. The site ships public extracts only.

## Design

- National baseline, with a provincial income-quintile extension where the
  public file identifies the province and the cell has at least 30 households.
- Fine basket below the eight major components.
- Games of chance priced with all-items CPI.
- Financial services priced with `Financial services (200212=100)`, rebased in
  the index.
- Other miscellaneous goods and services priced with Other household services
  nationally, and Services provincially.
- Primary updated index holds each survey basket until the next wave.
- Comparison path interpolates 2017, 2019 and 2023, matching the earlier
  eight-component pipeline.

The index uses common category prices. It does not measure different prices
paid by different households.

Adapted from Statistics Canada, Consumer Price Index table 18-10-0004 and
Survey of Household Spending public-use files, under the Statistics Canada
Open Licence.
