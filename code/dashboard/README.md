# Static dashboard

Monthly refresh from the repository root:

```bash
python code/dashboard/update_month.py
```

That command force-downloads the CPI zip, the weights zip, and the basket
chronology, keeps existing survey files, rebuilds the indexes and `site/`,
and copies `site/` onto `docs/` while keeping `docs/.nojekyll`.

Build the upload folder only:

```bash
python code/dashboard/build_dashboard.py
```

The script reads `outputs/jaravel_cpi/` and writes `site/`. It takes the
United States series link from [https://www.xavierjaravel.com/dcpi](https://www.xavierjaravel.com/dcpi)
and stores the income-quintile file under `data/raw/us_dcpi/`. If that download
fails, the Canada–US page says so and does not invent US figures.

The overview four-panel chart is written to `site/charts/` from the same
latest-month rows as the overview table. A monthly rebuild refreshes it.
The shaded previous-month chart is written beside it. Gap charts subtract
that month’s all-household rate from each bar. The overview toggles Show
last month and Minus all households switch among the four charts.

`site/` uses relative paths. Open `site/index.html`. Do not upload `data/raw/`
or survey microdata.

Author: Thomas Michael Pugh.
