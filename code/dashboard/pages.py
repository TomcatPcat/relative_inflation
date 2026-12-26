"""HTML pages for the static dashboard. Relative paths only."""

from __future__ import annotations

from html import escape
from pathlib import Path

NAV = [
    ("index.html", "Overview"),
    ("income.html", "Income"),
    ("consumption.html", "Consumption"),
    ("age-tenure.html", "Age and tenure"),
    ("provincial.html", "Provincial"),
    ("ranking.html", "Ranking"),
    ("canada-us.html", "Canada and US"),
    ("methods.html", "Methods"),
    ("data.html", "Data"),
]

CSS = """
:root { --ink:#1c2833; --muted:#5d6d7e; --line:#d5d8dc; --bg:#f7f5f2; --card:#fff; --accent:#1f4e79; }
* { box-sizing: border-box; }
body { margin:0; font-family: "Segoe UI", Helvetica, Arial, sans-serif; color:var(--ink); background:var(--bg); line-height:1.5; }
header, main, footer { max-width: 1080px; margin: 0 auto; padding: 0 1.25rem; }
header { padding-top: 1.4rem; }
.brand { margin:0; font-size:1.35rem; font-weight:700; }
.author { margin:0.15rem 0 0.8rem; color:var(--muted); }
nav { display:flex; flex-wrap:wrap; gap:0.4rem 0.8rem; padding:0.6rem 0 1rem; border-bottom:1px solid var(--line); }
nav a { color:var(--accent); text-decoration:none; font-size:0.95rem; }
nav a[aria-current="page"] { font-weight:700; text-decoration:underline; }
main { padding: 1.2rem 1.25rem 2rem; }
h1 { font-size:1.7rem; margin:0 0 0.6rem; }
h2 { font-size:1.2rem; margin:1.6rem 0 0.5rem; }
p, li { max-width: 72ch; }
.lede { font-size:1.05rem; }
.cards { display:grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap:0.8rem; margin:1rem 0 1.4rem; }
.card { background:var(--card); border:1px solid var(--line); padding:0.8rem 0.9rem; }
.card .k { color:var(--muted); font-size:0.82rem; }
.card .v { font-size:1.25rem; font-weight:700; }
figure { margin:1rem 0 1.4rem; background:var(--card); border:1px solid var(--line); padding:0.6rem; }
figure img { width:100%; height:auto; display:block; }
figcaption { color:var(--muted); font-size:0.88rem; margin-top:0.45rem; }
.table-wrap { overflow-x:auto; background:var(--card); border:1px solid var(--line); margin:0.8rem 0 1.2rem; }
table { border-collapse:collapse; width:100%; font-size:0.92rem; }
th, td { padding:0.4rem 0.55rem; border-bottom:1px solid var(--line); text-align:right; }
th:first-child, td:first-child { text-align:left; }
th { background:#eef3f7; }
.note { color:var(--muted); font-size:0.92rem; }
.caveat { background:#fff; border-left:3px solid var(--accent); padding:0.6rem 0.8rem; margin:1rem 0; }
footer { border-top:1px solid var(--line); padding:1rem 1.25rem 2rem; color:var(--muted); font-size:0.82rem; }
footer p { max-width:none; }
a { color:var(--accent); }
"""


def pct(value: float) -> str:
    return f"{value * 100:.2f}%"


def pp(value: float) -> str:
    points = value * 100
    if abs(points) < 0.005:
        return "0.00 pp"
    sign = "+" if points > 0 else "−"
    return f"{sign}{abs(points):.2f} pp"


def month_label(ym: str) -> str:
    year, month = ym.split("-")
    names = [
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ]
    return f"{names[int(month) - 1]} {year}"


def notices(cpi_range: str) -> str:
    return f"""
<p>Adapted from Statistics Canada, Consumer Price Index, monthly, not seasonally adjusted, table 18-10-0004, {escape(cpi_range)}. This does not constitute an endorsement by Statistics Canada of this product.</p>
<p>Adapted from Statistics Canada, Survey of Household Spending: Public Use Microdata File, catalogue 62M0004X, reference years 2017, 2019, 2021 and 2023. This does not constitute an endorsement by Statistics Canada of this product.</p>
<p>Adapted from Statistics Canada, Basket weights of the Consumer Price Index, Canada, provinces, Whitehorse, Yellowknife and Iqaluit, table 18-10-0007, basket years 2017, 2021 and 2023. This does not constitute an endorsement by Statistics Canada of this product.</p>
<p>Adapted from Statistics Canada, Household spending, Canada, regions and provinces, table 11-10-0222, reference years 2017, 2019, 2021 and 2023. This does not constitute an endorsement by Statistics Canada of this product.</p>
<p>The distributional CPI design is Xavier Jaravel’s. This dashboard follows the public design in Xavier Jaravel, “Distributional Consumer Price Indices,” POID Working Paper No. 121, June 2025. The Canadian application is this project’s. It is not a Statistics Canada product, and it is not a Jaravel series. See <a href="methods.html">methods and caveats</a>.</p>
<p>Author: Thomas Michael Pugh.</p>
"""


def layout(title: str, current: str, body: str, cpi_range: str) -> str:
    links = []
    for href, label in NAV:
        current_attr = ' aria-current="page"' if href == current else ""
        links.append(f'<a href="{href}"{current_attr}>{escape(label)}</a>')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} · Canadian distributional CPI</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <header>
    <p class="brand">Canadian distributional CPI</p>
    <p class="author">Thomas Michael Pugh</p>
    <nav>
      {"".join(links)}
    </nav>
  </header>
  <main>
    {body}
  </main>
  <footer>
    {notices(cpi_range)}
  </footer>
</body>
</html>
"""


def table(headers: list[str], rows: list[list[str]]) -> str:
    head = "".join(f"<th>{escape(h)}</th>" for h in headers)
    body = []
    for row in rows:
        body.append("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in row) + "</tr>")
    return (
        '<div class="table-wrap"><table><thead><tr>'
        + head
        + "</tr></thead><tbody>"
        + "".join(body)
        + "</tbody></table></div>"
    )


def figure(src: str, alt: str, caption: str) -> str:
    return (
        f'<figure><img src="{escape(src)}" alt="{escape(alt)}">'
        f"<figcaption>{caption}</figcaption></figure>"
    )


def write_pages(site: Path, ctx: dict) -> None:
    site.mkdir(parents=True, exist_ok=True)
    (site / "styles.css").write_text(CSS, encoding="utf-8")
    cpi_range = ctx["cpi_range"]
    pages = {
        "index.html": overview(ctx),
        "income.html": income(ctx),
        "consumption.html": consumption(ctx),
        "age-tenure.html": age_tenure(ctx),
        "provincial.html": provincial(ctx),
        "ranking.html": ranking(ctx),
        "canada-us.html": canada_us(ctx),
        "methods.html": methods(ctx),
        "data.html": data_page(ctx),
    }
    titles = {
        "index.html": "Overview",
        "income.html": "Income quintiles",
        "consumption.html": "Consumption deciles",
        "age-tenure.html": "Age and tenure",
        "provincial.html": "Provincial results",
        "ranking.html": "Ranking reversal",
        "canada-us.html": "Canada and the United States",
        "methods.html": "Methods and caveats",
        "data.html": "Data downloads",
    }
    for name, body in pages.items():
        (site / name).write_text(layout(titles[name], name, body, cpi_range), encoding="utf-8")


def _group_table(rows: list[dict], latest_label: str) -> str:
    body = []
    for row in rows:
        body.append(
            [
                row["label"],
                pct(row["inflation"]),
                pp(row["inflation_gap"]),
                pct(row["cum_from_2019"]),
                pp(row["cum_gap"]),
            ]
        )
    return table(
        [
            "Group",
            f"Twelve-month inflation, {latest_label}",
            "Gap vs all-items",
            "Price rise since 2019",
            "Cumulative gap vs all-items",
        ],
        body,
    )


def overview(ctx: dict) -> str:
    latest = ctx["latest_label"]
    hh = ctx["all_household"]
    q = {row["group"]: row for row in ctx["income_latest"]}
    return f"""
<h1>Who faced higher inflation in Canada</h1>
<p class="lede">This dashboard reports a public distributional CPI for Canada. Each socio-demographic group has its own Survey of Household Spending basket. Every group is assigned the same official CPI category price change. The primary series is the national fine basket on the updated path. Indexes equal 100 at the 2019 average. The latest month in this build is {escape(latest)}.</p>
<div class="cards">
  <div class="card"><div class="k">All-household twelve-month inflation</div><div class="v">{pct(hh["inflation"])}</div></div>
  <div class="card"><div class="k">All-items CPI</div><div class="v">{pct(hh["all_items_inflation"])}</div></div>
  <div class="card"><div class="k">All-household gap vs all-items</div><div class="v">{pp(hh["inflation_gap"])}</div></div>
  <div class="card"><div class="k">Cumulative gap since 2019</div><div class="v">{pp(hh["cum_gap"])}</div></div>
</div>
<p>In {escape(latest)} the all-household index is {hh["index"]:.2f} and all-items is {hh["all_items_index"]:.2f}. Twelve-month inflation is {pct(hh["inflation"])} for all households and {pct(hh["all_items_inflation"])} for all-items. The cumulative gap since the 2019 average is {pp(hh["cum_gap"])}.</p>
<p>On the latest twelve-month rate, Q1 is {pct(q["Q1"]["inflation"])} and Q5 is {pct(q["Q5"]["inflation"])}. Since 2019, Q1 is {pp(q["Q1"]["cum_gap"])} versus all-items and Q5 is {pp(q["Q5"]["cum_gap"])}. The cumulative Q1-minus-Q5 gap is {pp(q["Q1"]["cum_from_2019"] - q["Q5"]["cum_from_2019"])}.</p>
{figure("charts/all-household-vs-all-items-inflation.png", "All-household twelve-month inflation compared with all-items CPI", "Primary national series: fine basket, updated path. The lower panel is the twelve-month gap versus all-items.")}
<h2>Pages</h2>
<ul>
  <li><a href="income.html">Income quintiles</a></li>
  <li><a href="consumption.html">Consumption deciles</a></li>
  <li><a href="age-tenure.html">Age and tenure</a></li>
  <li><a href="provincial.html">Provincial results</a></li>
  <li><a href="ranking.html">June 2022 versus the latest ranking</a></li>
  <li><a href="canada-us.html">Canada and United States income quintiles</a></li>
  <li><a href="methods.html">Methods, caveats, and attribution</a></li>
  <li><a href="data.html">Public data extracts</a></li>
</ul>
<div class="caveat">Every household in a category is assigned the same official price change. The index cannot show different barcodes, unit prices, or products lost by different households.</div>
"""


def income(ctx: dict) -> str:
    latest = ctx["latest_label"]
    q = {row["group"]: row for row in ctx["income_latest"]}
    hottest = max(ctx["income_latest"], key=lambda r: r["inflation"])
    coolest = min(ctx["income_latest"], key=lambda r: r["inflation"])
    return f"""
<h1>Income quintiles</h1>
<p class="lede">National income quintiles, fine basket, updated path. In {escape(latest)}, {escape(coolest["label"])} is the coolest quintile at {pct(coolest["inflation"])} and {escape(hottest["label"])} is the hottest at {pct(hottest["inflation"])}. Since 2019, Q1 is {pp(q["Q1"]["cum_gap"])} versus all-items and Q5 is {pp(q["Q5"]["cum_gap"])}.</p>
{figure("charts/twelve-month-inflation-income-quintile.png", "Twelve-month inflation by income quintile", "Dashed line is all-items CPI. Latest values are in the legend and the table.")}
{figure("charts/cumulative-gap-income-quintile.png", "Cumulative gap versus all-items by income quintile", "Gap in the price rise since the 2019 average. Zero is all-items CPI.")}
<h2>{escape(latest)}</h2>
{_group_table(ctx["income_latest"], latest)}
<p class="note">The latest twelve-month ranking and the cumulative ranking since 2019 are different objects. See <a href="ranking.html">ranking reversal</a>.</p>
<div class="caveat">Common category prices: the index can show that groups with different baskets face different inflation when category prices move differently. It cannot show different prices paid inside a category.</div>
"""


def consumption(ctx: dict) -> str:
    latest = ctx["latest_label"]
    rows = ctx["cons_latest"]
    hottest = max(rows, key=lambda r: r["inflation"])
    coolest = min(rows, key=lambda r: r["inflation"])
    d01 = next(r for r in rows if r["group"] == "D01")
    d09 = next(r for r in rows if r["group"] == "D09")
    return f"""
<h1>Consumption deciles</h1>
<p class="lede">National consumption deciles, fine basket, updated path. In {escape(latest)}, {escape(coolest["label"])} is at {pct(coolest["inflation"])} and {escape(hottest["label"])} is at {pct(hottest["inflation"])}. Since 2019, D01 is {pp(d01["cum_gap"])} versus all-items and D09 is {pp(d09["cum_gap"])}.</p>
{figure("charts/twelve-month-inflation-consumption-decile.png", "Twelve-month inflation by consumption decile", "Dashed line is all-items CPI.")}
{figure("charts/cumulative-gap-consumption-decile.png", "Cumulative gap versus all-items by consumption decile", "Gap in the price rise since the 2019 average.")}
<h2>{escape(latest)}</h2>
{_group_table(rows, latest)}
<div class="caveat">These deciles use household consumption on the public survey file. They are not income quintiles.</div>
"""


def age_tenure(ctx: dict) -> str:
    latest = ctx["latest_label"]
    age = ctx["age_latest"]
    tenure = ctx["tenure_latest"]
    age_hot = max(age, key=lambda r: r["inflation"])
    age_cool = min(age, key=lambda r: r["inflation"])
    ten_hot = max(tenure, key=lambda r: r["inflation"])
    ten_cool = min(tenure, key=lambda r: r["inflation"])
    return f"""
<h1>Age and tenure</h1>
<p class="lede">National age of the reference person and housing tenure, fine basket, updated path. In {escape(latest)}, {escape(age_hot["label"])} households have the highest age-band rate at {pct(age_hot["inflation"])}, and {escape(age_cool["label"])} have the lowest at {pct(age_cool["inflation"])}. {escape(ten_hot["label"])} are at {pct(ten_hot["inflation"])}; {escape(ten_cool["label"])} are at {pct(ten_cool["inflation"])}.</p>
<h2>Age</h2>
{figure("charts/twelve-month-inflation-age.png", "Twelve-month inflation by age of the reference person", "Dashed line is all-items CPI.")}
{figure("charts/cumulative-gap-age.png", "Cumulative gap versus all-items by age of the reference person", "Gap in the price rise since the 2019 average.")}
{_group_table(age, latest)}
<h2>Tenure</h2>
{figure("charts/twelve-month-inflation-tenure.png", "Twelve-month inflation by tenure", "Dashed line is all-items CPI.")}
{figure("charts/cumulative-gap-tenure.png", "Cumulative gap versus all-items by tenure", "Gap in the price rise since the 2019 average.")}
{_group_table(tenure, latest)}
<div class="caveat">Survey spending on owned housing includes mortgage principal. The CPI owned-accommodation index prices mortgage interest, replacement cost, taxes, insurance, and maintenance. Tenure gaps that run through owned housing inherit that mismatch.</div>
"""


def provincial(ctx: dict) -> str:
    latest = ctx["latest_label"]
    rows = []
    for row in ctx["provincial_latest"]:
        rows.append(
            [
                row["label"],
                pct(row["inflation"]),
                pp(row["inflation_gap"]),
                pct(row["cum_from_2019"]),
                pp(row["cum_gap"]),
            ]
        )
    return f"""
<h1>Provincial results</h1>
<p class="lede">Provincial fine basket, updated path. The page shows the ten provinces’ all-household indexes and published income-quintile cells. There are no provincial consumption, age, or tenure series in this release. Unpublished cells are omitted from the charts and from this table.</p>
{figure("charts/provincial-all-household-cumulative-gap.png", "Provincial all-household cumulative gaps versus each province’s all-items CPI", "Zero is each province’s all-items CPI. Latest month: " + escape(latest) + ".")}
{figure("charts/provincial-income-quintile-gaps.png", "Published provincial Q1 and Q5 cumulative gaps", "Prince Edward Island Q5 is unpublished on the updated path and is omitted.")}
<h2>Published cells, {escape(latest)}</h2>
{table(["Group", "Twelve-month inflation", "Gap vs provincial all-items", "Price rise since 2019", "Cumulative gap"], rows)}
<div class="caveat">
<p>The 2017 public file groups the four Atlantic provinces, and groups the territories. Those households stay in the national index.</p>
<p>Atlantic provincial indexes use 2019 shares through 2018.</p>
<p>Prince Edward Island Q5 is unpublished on the updated path. That cell has 17 households in 2021 and 22 in 2023. A fixed 2019-basket series for that cell is published and is not shown on these updated-path charts. Every other province-quintile cell is published.</p>
<p>There is no territorial distributional CPI.</p>
<p>Provincial prices are not the national prices. Child care and other household services are Canada-only series, so the provincial basket keeps child care inside household operations. Other miscellaneous goods and services use Services provincially.</p>
</div>
"""


def ranking(ctx: dict) -> str:
    latest = ctx["latest_label"]
    peak = ctx["peak_label"]
    rows = []
    ranking = ctx["ranking_table"]
    latest_rows = ranking.loc[ranking["window"] == "latest"]
    for grouping in ["inc_q", "cons_d", "age_band", "tenure"]:
        part = latest_rows.loc[latest_rows["grouping"] == grouping]
        for _, row in part.sort_values("rank").iterrows():
            peak_row = ranking.loc[
                (ranking["grouping"] == grouping)
                & (ranking["group"] == row["group"])
                & (ranking["window"] == "peak")
            ].iloc[0]
            rows.append(
                [
                    row["label"],
                    f"{int(peak_row['rank'])}",
                    pct(peak_row["inflation"]),
                    f"{int(row['rank'])}",
                    pct(row["inflation"]),
                    pp(row["cum_gap"]),
                ]
            )
    q = {row["group"]: row for row in ctx["income_latest"]}
    return f"""
<h1>Ranking reversal</h1>
<p class="lede">The twelve-month ranking and the cumulative ranking since 2019 are different objects. At the {escape(peak)} peak, higher-income, higher-consumption, and owner baskets ran hotter on the twelve-month rate. In {escape(latest)} the twelve-month ranking is narrower. For income, Q1 is the coolest quintile on the latest twelve-month rate, at {pct(q["Q1"]["inflation"])}, and the only quintile above all-items since 2019, at {pp(q["Q1"]["cum_gap"])}.</p>
{figure("charts/june-2022-vs-latest-ranking.png", "Twelve-month inflation ranks at the peak month and in the latest month", "Rank 1 is the highest twelve-month rate in that grouping.")}
<h2>Twelve-month ranks and the cumulative gap</h2>
{table(["Group", f"{peak} rank", f"{peak} inflation", f"{latest} rank", f"{latest} inflation", "Cumulative gap vs all-items"], rows)}
<p class="note">A group can be cool on the latest twelve-month rate and still be above all-items on the price rise since 2019.</p>
"""


def canada_us(ctx: dict) -> str:
    us = ctx["us"]
    latest = ctx["latest_label"]
    if not us["available"]:
        return f"""
<h1>Canada and the United States</h1>
<p class="lede">United States figures are not shown. The dashboard build could not download Xavier Jaravel’s public income-quintile D-CPI file from <a href="https://www.xavierjaravel.com/dcpi">https://www.xavierjaravel.com/dcpi</a>. No US inflation figure on this page has been filled in from an earlier note.</p>
<p>Canadian income-quintile results remain on the <a href="income.html">income page</a>. The latest Canadian month is {escape(latest)}.</p>
<div class="caveat">If a later build obtains the US file, the comparison uses the shared window from the 2019 average through the last month in that file. A later Canadian month has no US counterpart unless the downloaded US file contains that month.</div>
"""
    rows = []
    for row in us["table"]:
        rows.append(
            [
                row["window"],
                row["canada_q1"],
                row["canada_q5"],
                row["canada_gap"],
                row["us_q1"],
                row["us_q5"],
                row["us_gap"],
            ]
        )
    chart = ""
    if us.get("chart"):
        chart = figure(
            "charts/canada-us-q1-minus-q5-gap.png",
            "Canada and United States cumulative Q1 minus Q5 gap on the shared window",
            us["chart_caption"],
        )
    return f"""
<h1>Canada and the United States</h1>
<p class="lede">Household income quintiles only. The comparison uses the shared window from the 2019 average through {escape(us["last_label"])}, the last month in the downloaded US file. Canada’s later endpoint is shown only as a Canada-only row.</p>
{chart}
{table(["Window", "Canada Q1", "Canada Q5", "Canada Q1−Q5", "US Q1", "US Q5", "US Q1−Q5"], rows)}
<div class="caveat">
<p>United States figures on this page are from Xavier Jaravel’s public Distributional CPI. Paper: Xavier Jaravel, “Distributional Consumer Price Indices,” POID Working Paper No. 121, June 2025. Series: the income-quintile file downloaded from <a href="https://www.xavierjaravel.com/dcpi">https://www.xavierjaravel.com/dcpi</a>. File: {escape(us["file_name"])}, series dated {escape(us["series_date"])}, last month {escape(us["last_label"])}.</p>
<p>The comparison uses the shared window from the 2019 average through that last US month. Canada starts in 2016. Canada has no matching 2002 start, so the US long-run gap is not placed beside the Canadian gap since 2019.</p>
<p>A later Canadian month, including the current Canadian endpoint, has no US counterpart unless the downloaded US file contains that month.</p>
<p>Jaravel’s 2019 scanner result is a different comparison. It uses barcode prices for retail goods. It is not the public category D-CPI, and it is not shown as a Canada–US result here.</p>
<p>Owned housing is priced differently in the two official CPIs. The Canadian basket is coarser than the US item structure. The two gaps are not the same statistic measured in two countries.</p>
</div>
"""


def methods(ctx: dict) -> str:
    downloads = ctx["download_rows"]
    return f"""
<h1>Methods and caveats</h1>
<p class="lede">The distributional CPI design is Xavier Jaravel’s. This dashboard follows the public design in Xavier Jaravel, “Distributional Consumer Price Indices,” POID Working Paper No. 121, June 2025, <a href="https://poid.lse.ac.uk/textonly/publications/downloads/poidwp121.pdf">https://poid.lse.ac.uk/textonly/publications/downloads/poidwp121.pdf</a>. The same paper is also circulated as CEPR Discussion Paper DP19802. Jaravel’s public US series are posted at <a href="https://www.xavierjaravel.com/dcpi">https://www.xavierjaravel.com/dcpi</a>.</p>
<p>In that design, each socio-demographic group has its own basket weights, and every group is assigned the same official category price change. The Canadian application is this project’s. It uses Survey of Household Spending baskets and Statistics Canada CPI category indexes. It is not a Statistics Canada product, and it is not a Jaravel series.</p>
<p>This project’s departures from Jaravel’s US design include the Canadian survey and CPI, a 24-category national concordance, held survey baskets between waves, a Lowe index, and the residual price proxies below. Those choices are this project’s.</p>
<p>Games of chance are priced with all-items CPI. Financial services are priced with the CPI financial-services index, rebased inside the index. Other miscellaneous goods and services are priced with Other household services in the national index. These proxies are this project’s, not Jaravel’s.</p>
<p>The index uses common category prices. It does not measure different prices paid by different households, barcode substitution, or product exit.</p>
<p>A different design that this dashboard does not replicate is Xavier Jaravel, “The Unequal Gains from Product Innovations: Evidence from the U.S. Retail Sector,” <em>Quarterly Journal of Economics</em> 134, no. 2 (2019): 715–783.</p>
<h2>Primary series</h2>
<p>National charts and tables use the fine basket and the updated path. The updated index holds 2017 shares through 2018, 2019 shares for 2019–2020, 2021 shares for 2021–2022, and 2023 shares from 2023 onward. Indexes equal 100 at the 2019 average. Twelve-month charts run from {escape(ctx["start_label"])}. The latest month in this build is {escape(ctx["latest_label"])}.</p>
<p>The provincial page uses the provincial fine basket and the updated path. Fixed-basket paths, the interpolation path, the eight-component basket, and income crossed with tenure are not headline charts. Income crossed with tenure is a latest-month download on the <a href="data.html">data page</a>.</p>
<h2>Caveats</h2>
<ul>
  <li><strong>Common category prices.</strong> Every household in a category is assigned the same official price change. The index cannot show different barcodes, unit prices, or products lost by different households.</li>
  <li><strong>Residual proxies.</strong> Games of chance, about 0.25 percent of 2023 consumption, are priced with all-items. Financial services use the financial-services index. Other miscellaneous goods and services use Other household services nationally, and Services provincially.</li>
  <li><strong>Prince Edward Island Q5 unpublished on the updated path.</strong> That cell has 17 households in 2021 and 22 in 2023. The updated and interpolated provincial series are not published. A fixed 2019-basket series is published. Every other province-quintile cell is published.</li>
  <li><strong>2017 Atlantic provinces grouped.</strong> The 2017 public file groups the four Atlantic provinces, and groups the territories. Those households stay in the national index. Atlantic provincial indexes use 2019 shares through 2018. There is no territorial distributional CPI.</li>
  <li><strong>Published-table checks recorded, not matched.</strong> Diary-weighted public-file means differ from published SHS tables. Published tables combine questionnaire and diary estimates and cover the provinces. The differences are recorded in the project comparison file. They are not a claim that the two sources match.</li>
  <li><strong>Nested check limited to the interpolation path.</strong> The eight-component check uses waves 2017, 2019, and 2023 and the interpolation path. The recorded maximum absolute index difference is about 9e-9. That check does not validate the primary held-basket path, and it does not use the 2021 wave.</li>
  <li><strong>Owned accommodation.</strong> Survey spending on owned housing includes mortgage principal. The CPI owned-accommodation index does not price principal.</li>
  <li><strong>2021 basket.</strong> The 2021 wave was collected during the pandemic. It is used for 2021 and 2022.</li>
  <li><strong>Official weights.</strong> The all-household SHS basket is not the official CPI basket. Table 18-10-0007 is a comparison, not a group weight. There is no 2019 official basket.</li>
</ul>
<p>National groups in this release all pass the 30-household rule. The smallest 2023 national cells recorded for this project are under-30 households (178) and top-quintile renters (78).</p>
<h2>Statistics Canada products</h2>
<p>The dashboard cites the Statistics Canada Open Licence: <a href="https://www.statcan.gc.ca/en/terms-conditions/open-licence">https://www.statcan.gc.ca/en/terms-conditions/open-licence</a>. The information is licensed as is, with no warranty. The site does not use the Statistics Canada crest, logo, or Government of Canada symbols. It does not ship survey microdata.</p>
<ul>
  <li>Consumer Price Index, monthly, not seasonally adjusted, table 18-10-0004, DOI <a href="https://doi.org/10.25318/1810000401-eng">https://doi.org/10.25318/1810000401-eng</a>. Months used: {escape(ctx["cpi_range"])}.</li>
  <li>Survey of Household Spending: Public Use Microdata File, catalogue 62M0004X, DOI <a href="https://doi.org/10.25318/62m0004x-eng">https://doi.org/10.25318/62m0004x-eng</a>. Reference years 2017, 2019, 2021 and 2023.</li>
  <li>Basket weights of the Consumer Price Index, Canada, provinces, Whitehorse, Yellowknife and Iqaluit, table 18-10-0007. Basket years used: 2017, 2021 and 2023.</li>
  <li>Household spending, Canada, regions and provinces, table 11-10-0222. Reference years 2017, 2019, 2021 and 2023.</li>
  <li>Basket-update chronology, Statistics Canada document 2301_D70_V1, saved as documentation. It is not a plotted series.</li>
</ul>
<p>Download dates from the build manifest:</p>
{table(["Product", "File", "Downloaded at (UTC)", "Layout path"], downloads)}
<p>Author: Thomas Michael Pugh. This dashboard is not endorsed by Statistics Canada or by Xavier Jaravel.</p>
"""


def data_page(ctx: dict) -> str:
    items = [
        ("data/all_household_vs_all_items.csv", "National all-household index versus all-items CPI"),
        ("data/canada_primary_groups.csv", "National fine-basket updated path for displayed groups"),
        ("data/canada_latest_month.csv", "Latest-month table for displayed national groups"),
        ("data/ranking_june2022_latest.csv", "Twelve-month rates and ranks at the peak month and the latest month"),
        ("data/canada_provincial_groups.csv", "Provincial updated path, published cells only"),
        ("data/canada_provincial_latest_month.csv", "Latest-month published provincial cells"),
        ("data/canada_income_tenure_latest.csv", "Latest-month income crossed with tenure, download only"),
        ("data/notes.csv", "Publication notes and dashboard attribution"),
    ]
    if ctx["us"]["available"]:
        items.insert(
            4,
            ("data/canada_us_income_quintiles.csv", "Canada and US income quintiles on the shared window"),
        )
    lis = "".join(f'<li><a href="{href}">{escape(label)}</a></li>' for href, label in items)
    extra = ""
    if not ctx["us"]["available"]:
        extra = "<p>The Canada–US extract is omitted because the US quintile file could not be downloaded for this build.</p>"
    return f"""
<h1>Data downloads</h1>
<p class="lede">These files are public aggregate extracts. They are not survey microdata. The full national and provincial repository tables are not shipped here.</p>
<ul>
{lis}
</ul>
{extra}
<p>Income crossed with tenure is published nationally. The smallest 2023 cell is top-quintile renters, 78 households. That split is a download only.</p>
"""
