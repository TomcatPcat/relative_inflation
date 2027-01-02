# Static dashboard

Build the upload folder from the repository root:

```bash
python code/dashboard/build_dashboard.py
```

The script reads `outputs/jaravel_cpi/` and writes `site/`. It takes the
United States series link from [https://www.xavierjaravel.com/dcpi](https://www.xavierjaravel.com/dcpi)
and stores the income-quintile file under `data/raw/us_dcpi/`. If that download
fails, the Canada–US page says so and does not invent US figures.

The overview table chart options are written to `site/chart-options/` from the
same latest-month rows as the overview table. A monthly rebuild refreshes them.

`site/` uses relative paths. Open `site/index.html`. Do not upload `data/raw/`
or survey microdata.

Author: Thomas Michael Pugh.
