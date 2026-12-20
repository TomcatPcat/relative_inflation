# Public Canadian distributional CPI

Group indexes priced with official CPI category series. Every household in a
category is assigned the same price change.

Rebuild from the repository root:

```bash
python code/category_inflation/run_jaravel_cpi.py
```

## Main files

- `group_inflation.csv`: national monthly indexes, twelve-month inflation, and
  the gap versus all-items. The primary updated path is `path=updated`. The
  comparison interpolation path is `path=updated_interp`.
- `shares_by_group.csv`: plutocratic shares by wave and group. 2021 is flagged.
- `concordance.csv`: four-wave map from public SHS variables to CPI series.
- `provincial_group_inflation.csv`: provincial income-quintile indexes where
  the unweighted cell has at least 30 households.
- `published_table_comparison.csv`: diary-weighted public-file means versus
  published SHS tables. Differences are recorded.
- `official_weight_comparison.csv`: all-household SHS shares versus CPI basket
  weights. There is no 2019 official basket.
- `nested_eight_component_comparison.csv`: eight-component interpolation path
  using 2017, 2019 and 2023, compared with the earlier pipeline.
- `notes.csv`: category-price limit, residual price proxies, and licence note.

Adapted from Statistics Canada, Consumer Price Index and Survey of Household
Spending, under the Statistics Canada Open Licence.
