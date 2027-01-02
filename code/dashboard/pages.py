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

GROUP_SLUG = {
    "Q1": "q1",
    "Q2": "q2",
    "Q3": "q3",
    "Q4": "q4",
    "Q5": "q5",
    "D01": "d01",
    "D02": "d02",
    "D03": "d03",
    "D04": "d04",
    "D05": "d05",
    "D06": "d06",
    "D07": "d07",
    "D08": "d08",
    "D09": "d09",
    "D10": "d10",
    "<30": "under-30",
    "30-39": "30-39",
    "40-54": "40-54",
    "55-64": "55-64",
    "65-74": "65-74",
    "75+": "75-plus",
    "owner_free_clear": "owner-without-mortgage",
    "owner_mortgage": "owner-with-mortgage",
    "renter": "renter",
}

PROVINCE_SLUG = {
    "Newfoundland and Labrador": "newfoundland-and-labrador",
    "Prince Edward Island": "prince-edward-island",
    "Nova Scotia": "nova-scotia",
    "New Brunswick": "new-brunswick",
    "Quebec": "quebec",
    "Ontario": "ontario",
    "Manitoba": "manitoba",
    "Saskatchewan": "saskatchewan",
    "Alberta": "alberta",
    "British Columbia": "british-columbia",
}

CSS = """
:root {
  --ink: #1b2430;
  --muted: #3d4a59;
  --line: #d5dde6;
  --bg: #f4f7fa;
  --card: #ffffff;
  --accent: #0057b8;
  --accent-dark: #003e84;
  --header: #10233f;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: "Segoe UI", "Helvetica Neue", Helvetica, Arial, sans-serif;
  color: var(--ink);
  background: var(--bg);
  line-height: 1.6;
  font-size: 1.05rem;
}
.site-header {
  background: var(--header);
  color: #fff;
  padding: 1.4rem 0 0;
}
.site-header .wrap,
main,
.site-footer .wrap {
  max-width: 1120px;
  margin: 0 auto;
  padding: 0 1.5rem;
}
.brand {
  margin: 0;
  font-size: 1.55rem;
  font-weight: 700;
  letter-spacing: -0.02em;
}
.author {
  margin: 0.2rem 0 1rem;
  color: #d5deea;
  font-size: 1rem;
}
nav {
  display: flex;
  flex-wrap: wrap;
  gap: 0.15rem 0.15rem;
  padding: 0 0 0.9rem;
}
nav a {
  color: #e8eef6;
  text-decoration: none;
  font-size: 0.95rem;
  padding: 0.35rem 0.7rem;
  border-radius: 999px;
}
nav a[aria-current="page"] {
  background: #fff;
  color: var(--header);
  font-weight: 700;
}
main { padding: 2rem 1.5rem 2.6rem; }
h1 {
  font-size: 2.15rem;
  line-height: 1.2;
  margin: 0 0 0.75rem;
  letter-spacing: -0.03em;
}
h2 {
  font-size: 1.28rem;
  margin: 2rem 0 0.7rem;
}
p, li { max-width: 74ch; overflow-wrap: anywhere; }
a { overflow-wrap: anywhere; }
.kicker {
  margin: 0 0 0.45rem;
  color: var(--accent);
  font-size: 0.82rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.lede { font-size: 1.12rem; color: #243140; }
.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin: 1.2rem 0 1.6rem;
}
.button {
  display: inline-block;
  background: var(--accent);
  color: #fff;
  text-decoration: none;
  font-weight: 700;
  padding: 0.7rem 1.05rem;
  border-radius: 8px;
}
.button.secondary {
  background: #fff;
  color: var(--accent-dark);
  border: 1px solid var(--line);
}
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 0.9rem;
  margin: 0 0 1.6rem;
}
.card {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 1rem 1.05rem 1.05rem;
  box-shadow: 0 1px 2px rgba(16, 35, 63, 0.04);
}
.card .k { color: var(--muted); font-size: 0.86rem; }
.card .v { font-size: 1.7rem; font-weight: 700; letter-spacing: -0.03em; margin-top: 0.2rem; }
.panel {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 1.1rem 1.15rem 1.2rem;
  margin: 1.1rem 0 1.4rem;
}
.chooser {
  display: flex;
  flex-wrap: wrap;
  align-items: end;
  gap: 0.7rem 1rem;
  margin: 1rem 0 0.4rem;
}
html:not(.js) .chooser { display: none; }
html:not(.js) .js-only { display: none; }
.chooser label { font-weight: 700; }
.chooser select {
  min-width: 16rem;
  font: inherit;
  padding: 0.45rem 0.6rem;
  border: 1px solid #b7c3d0;
  border-radius: 8px;
  background: #fff;
  color: var(--ink);
}
.chooser .hint { color: var(--muted); font-size: 0.92rem; margin: 0; }
.view { margin: 0.4rem 0 1.2rem; }
.view h3 { margin: 0.2rem 0 0.6rem; font-size: 1.08rem; }
.js .view[hidden] { display: none; }
figure {
  margin: 1rem 0 1.3rem;
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 0.7rem;
}
.chart-scroll { overflow-x: auto; }
figure img { width: 100%; min-width: 680px; height: auto; display: block; }
figcaption { color: var(--muted); font-size: 0.92rem; margin-top: 0.5rem; }
@media (max-width: 720px) {
  figure img { min-width: 980px; }
  figcaption::after { content: " Scroll sideways to read the chart labels."; }
}
.table-wrap {
  overflow-x: auto;
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 12px;
  margin: 0.8rem 0 1.2rem;
}
.table-fold {
  margin: 0.8rem 0 1.2rem;
}
.table-fold summary {
  cursor: pointer;
  font-weight: 700;
  color: var(--accent-dark);
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 0.7rem 0.95rem;
  list-style: none;
}
.table-fold summary::-webkit-details-marker { display: none; }
.table-fold summary::before {
  content: "▸ ";
  color: var(--accent);
}
.table-fold[open] summary {
  border-radius: 12px 12px 0 0;
}
.table-fold[open] summary::before { content: "▾ "; }
.table-fold .note { margin: 0.7rem 0 0; }
.table-fold .table-wrap {
  margin: 0.55rem 0 0;
  border-radius: 0 0 12px 12px;
}
table { border-collapse: collapse; width: 100%; font-size: 0.95rem; }
th, td { padding: 0.55rem 0.7rem; border-bottom: 1px solid var(--line); text-align: right; }
th:first-child, td:first-child { text-align: left; }
th { background: #eef3f8; font-weight: 700; }
.note { color: var(--muted); font-size: 0.95rem; }
.caveat {
  background: #fff;
  border: 1px solid var(--line);
  border-left: 4px solid var(--accent);
  border-radius: 0 10px 10px 0;
  padding: 0.85rem 1rem;
  margin: 1.2rem 0;
}
.breakdowns {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 0.85rem;
  margin: 0.8rem 0 1.4rem;
}
.breakdowns a {
  display: block;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 0.95rem 1rem;
  text-decoration: none;
  color: var(--ink);
}
.breakdowns a strong { display: block; color: var(--accent-dark); margin-bottom: 0.2rem; }
.download-list { list-style: none; padding: 0; margin: 0.6rem 0 1.2rem; }
.download-list li {
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 10px;
  margin: 0 0 0.55rem;
  max-width: none;
}
.download-list a {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.8rem 0.95rem;
  text-decoration: none;
  color: var(--ink);
  font-weight: 600;
}
.download-list span { color: var(--accent); font-weight: 700; }
.site-footer {
  background: #fff;
  border-top: 1px solid var(--line);
  padding: 1.3rem 0 2rem;
  color: var(--muted);
  font-size: 0.88rem;
}
.site-footer p { max-width: none; margin: 0.45rem 0; }
a { color: var(--accent); }
.chart-toggle {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  margin: 0.2rem 0 0.4rem;
  font-weight: 700;
  color: var(--accent-dark);
}
.chart-toggle input {
  width: 1.05rem;
  height: 1.05rem;
}
noscript .js-only { display: none; }
"""

JS = """
document.documentElement.classList.add("js");
document.querySelectorAll("select[data-view-group]").forEach(function (select) {
  var name = select.getAttribute("data-view-group");
  function apply() {
    document.querySelectorAll('.view[data-view-group="' + name + '"]').forEach(function (view) {
      view.hidden = view.getAttribute("data-view") !== select.value;
    });
  }
  select.addEventListener("change", apply);
  apply();
});
var jump = document.getElementById("breakdown-jump");
if (jump) {
  jump.addEventListener("change", function () {
    if (jump.value) window.location.href = jump.value;
  });
}
var shade = document.getElementById("shade-last-month");
var gap = document.getElementById("minus-all-households");
var panel = document.getElementById("overview-panel-chart");
if (shade && gap && panel) {
  var image = panel.querySelector("img");
  var caption = panel.querySelector("figcaption");
  function applyOverviewChart() {
    var last = shade.checked;
    var minus = gap.checked;
    if (minus && last) {
      image.src = "charts/overview-twelve-month-bars-panels-gap-shaded.png";
      image.alt = "Twelve-month gap versus all households, with last month shaded";
      caption.textContent = panel.getAttribute("data-gap-shaded-caption");
    } else if (minus) {
      image.src = "charts/overview-twelve-month-bars-panels-gap.png";
      image.alt = "Twelve-month gap versus all households by breakdown";
      caption.textContent = panel.getAttribute("data-gap-caption");
    } else if (last) {
      image.src = "charts/overview-twelve-month-bars-panels-shaded.png";
      image.alt = "Twelve-month inflation by breakdown, with last month shaded";
      caption.textContent = panel.getAttribute("data-shaded-caption");
    } else {
      image.src = "charts/overview-twelve-month-bars-panels.png";
      image.alt = "Twelve-month inflation by breakdown";
      caption.textContent = panel.getAttribute("data-plain-caption");
    }
  }
  shade.addEventListener("change", applyOverviewChart);
  gap.addEventListener("change", applyOverviewChart);
}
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
<p>Adapted from Statistics Canada, Consumer Price Index, monthly, not seasonally adjusted, table 18-10-0004, {escape(cpi_range)}.</p>
<p>Adapted from Statistics Canada, Survey of Household Spending: Public Use Microdata File, catalogue 62M0004X, reference years 2017, 2019, 2021 and 2023.</p>
<p>Adapted from Statistics Canada, Basket weights of the Consumer Price Index, Canada, provinces, Whitehorse, Yellowknife and Iqaluit, table 18-10-0007, basket years 2017, 2021 and 2023.</p>
<p>Adapted from Statistics Canada, Household spending, Canada, regions and provinces, table 11-10-0222, reference years 2017, 2019, 2021 and 2023.</p>
<p>This dashboard follows the public design in Xavier Jaravel, “Distributional Consumer Price Indices,” POID Working Paper No. 121, June 2025. See <a href="methods.html">methods and caveats</a>.</p>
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
  <script src="dashboard.js" defer></script>
</head>
<body>
  <header class="site-header">
    <div class="wrap">
      <p class="brand">Canadian distributional CPI</p>
      <p class="author">Thomas Michael Pugh</p>
      <nav>
        {"".join(links)}
      </nav>
    </div>
  </header>
  <main>
    {body}
  </main>
  <footer class="site-footer">
    <div class="wrap">
      {"" if current == "methods.html" else notices(cpi_range)}
    </div>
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
        f'<figure><div class="chart-scroll"><img src="{escape(src)}" alt="{escape(alt)}"></div>'
        f"<figcaption>{caption}</figcaption></figure>"
    )


def chooser(group_name: str, label: str, options: list[tuple[str, str]], default: str = "all") -> str:
    opts = []
    for value, text in options:
        selected = " selected" if value == default else ""
        opts.append(f'<option value="{escape(value)}"{selected}>{escape(text)}</option>')
    return f"""
<div class="chooser">
  <label for="{escape(group_name)}">{escape(label)}</label>
  <select id="{escape(group_name)}" data-view-group="{escape(group_name)}">
    {"".join(opts)}
  </select>
  <p class="hint">If JavaScript is off, every group view stays visible below.</p>
</div>
<noscript><p class="note">JavaScript is off. Every group view is shown.</p></noscript>
"""


def write_pages(site: Path, ctx: dict) -> None:
    site.mkdir(parents=True, exist_ok=True)
    (site / "styles.css").write_text(CSS, encoding="utf-8")
    (site / "dashboard.js").write_text(JS, encoding="utf-8")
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


def _group_views(prefix: str, rows: list[dict], latest: str, all_charts: str) -> str:
    options = [("all", "All groups")]
    views = [
        f'<div class="view" data-view-group="{escape(prefix)}" data-view="all">{all_charts}{_group_table(rows, latest)}</div>'
    ]
    for row in rows:
        slug = GROUP_SLUG[row["group"]]
        options.append((row["group"], row["label"]))
        chart = figure(
            f"charts/{prefix}-{slug}.png",
            f"{row['label']} inflation and cumulative gap",
            f"{row['label']}: twelve-month inflation and the cumulative gap versus all-items.",
        )
        views.append(
            f'<div class="view" data-view-group="{escape(prefix)}" data-view="{escape(row["group"])}">'
            f"<h3>{escape(row['label'])}</h3>{chart}{_group_table([row], latest)}</div>"
        )
    return chooser(prefix, "Group view", options) + "".join(views)


def overview_rate_rows(ctx: dict) -> list[dict]:
    hh = ctx["all_household"]
    rows = [
        {
            "label": "All-items CPI",
            "inflation": hh["all_items_inflation"],
            "kind": "all_items",
            "group": "all_items",
        },
        {
            "label": "All households",
            "inflation": hh["inflation"],
            "kind": "all",
            "group": "all",
        },
    ]
    for kind, key in (
        ("inc_q", "income_latest"),
        ("cons_d", "cons_latest"),
        ("age_band", "age_latest"),
        ("tenure", "tenure_latest"),
    ):
        for row in ctx[key]:
            rows.append(
                {
                    "label": row["label"],
                    "inflation": row["inflation"],
                    "kind": kind,
                    "group": row["group"],
                }
            )
    return rows


def overview(ctx: dict) -> str:
    latest = ctx["latest_label"]
    rate_rows = [[row["label"], pct(row["inflation"])] for row in overview_rate_rows(ctx)]
    return f"""
<p class="kicker">Latest month · {escape(latest)}</p>
<h1>Who faced higher inflation in Canada</h1>
<p class="lede">This dashboard is based upon Xavier Jaravel’s <a href="https://www.xavierjaravel.com/dcpi">Distributional CPI methodology</a>, applied to Canadian data to study the distribution of inflation rates across different groups in Canada, using Statistics Canada's CPI series and the biennial Survey of Household Spending.</p>
<p>The methodology uses different spending baskets between groups to weight the official inflation series at the most granular level publicly available and consider different relative exposures to inflation. Intuitively, if a low income household spends mostly on food and shelter, whereas a high income household buys mostly vehicles and leisure goods, then on this methodology, they will experience different inflation when those goods have different price changes. Of course, this can only go as far as publicly available price data. We cannot speak to different distribution of inflation due to change in prices for 20 year Scotch versus unbranded vodka, or for luxury SUVs versus basic-trim sedans, nor for the relative ease (or unease) of switching down to a 12 year aged whisky versus the lack of products to switch down to at the bottom of a quality index. Nor does this speak to different wealth portfolios or saving rates. Nonetheless, this remains a step forward in public discourse in inflation, namely, a (lower bound) estimate of how much heterogeneity there is in inflation across households.</p>
<p>Note that the single-index baseline ('official CPI') may differ slightly from the SHS-basket-constructed 'all-household' index, which is compared in the <a href="methods.html">methods section</a>.</p>
<p>Each group has its own Survey of Household Spending basket and every group uses the same official CPI category prices.</p>
<div class="hero-actions">
  <a class="button" href="data.html">Download the data</a>
  <a class="button secondary" href="data/canada_latest_month.csv">Latest-month table (CSV)</a>
</div>
<h2>Twelve-month inflation, {escape(latest)}</h2>
<details class="table-fold">
  <summary>Latest-month table</summary>
  <p class="note">All-items CPI and all households are listed first.</p>
  {table(["Group", f"Twelve-month inflation, {latest}"], rate_rows)}
</details>
<label class="chart-toggle js-only" for="shade-last-month">
  <input type="checkbox" id="shade-last-month">
  Show last month
</label>
<label class="chart-toggle js-only" for="minus-all-households">
  <input type="checkbox" id="minus-all-households">
  Minus all households
</label>
<figure id="overview-panel-chart" data-plain-caption="Each panel repeats all-items CPI and all households." data-shaded-caption="Solid bars and bold figures are {escape(latest)}. The lighter shade and bracketed figures are {escape(ctx["previous_label"])}." data-gap-caption="Each bar is that group’s rate minus all households. All households is 0.00 pp. All-items CPI is all-items minus all households." data-gap-shaded-caption="Solid bars and bold figures are {escape(latest)}. The lighter shade and bracketed figures are {escape(ctx["previous_label"])}. Each month uses that month’s all-household rate. All households is 0.00 pp. All-items CPI is all-items minus all households.">
  <div class="chart-scroll"><img src="charts/overview-twelve-month-bars-panels.png" alt="Twelve-month inflation by breakdown"></div>
  <figcaption>Each panel repeats all-items CPI and all households.</figcaption>
</figure>
{figure("charts/twelve-month-inflation-income-quintile.png", "Twelve-month inflation by income quintile", "Dashed line is all-items CPI.")}
<h2>Choose a breakdown</h2>
<div class="chooser">
  <label for="breakdown-jump">Breakdown</label>
  <select id="breakdown-jump">
    <option value="">Select a page</option>
    <option value="income.html">Income quintiles</option>
    <option value="consumption.html">Consumption deciles</option>
    <option value="age-tenure.html">Age and tenure</option>
    <option value="provincial.html">Provincial results</option>
    <option value="ranking.html">Ranking reversal</option>
    <option value="canada-us.html">Canada and the United States</option>
  </select>
  <p class="hint">The links below work if JavaScript is off.</p>
</div>
<div class="breakdowns">
  <a href="income.html"><strong>Income quintiles</strong>Twelve-month rates and gaps since 2019.</a>
  <a href="consumption.html"><strong>Consumption deciles</strong>Household consumption groups.</a>
  <a href="age-tenure.html"><strong>Age and tenure</strong>Age of the reference person and housing tenure.</a>
  <a href="provincial.html"><strong>Provincial results</strong>Published provincial cells only.</a>
  <a href="ranking.html"><strong>Ranking reversal</strong>June 2022 versus the latest month.</a>
  <a href="canada-us.html"><strong>Canada and US</strong>Income quintiles on the shared window.</a>
  <a href="methods.html"><strong>Methods and caveats</strong>Design, limits, and attribution.</a>
  <a href="data.html"><strong>Data downloads</strong>Public aggregate extracts.</a>
</div>
<div class="caveat">These pages and this work stem solely from the personal curiosity and views of the author and do not necessarily represent the views of the Bank of Canada or, frankly, anyone. Take them with an ocean's worth of salt.</div>
"""


def income(ctx: dict) -> str:
    latest = ctx["latest_label"]
    q = {row["group"]: row for row in ctx["income_latest"]}
    hottest = max(ctx["income_latest"], key=lambda r: r["inflation"])
    coolest = min(ctx["income_latest"], key=lambda r: r["inflation"])
    all_charts = (
        figure("charts/twelve-month-inflation-income-quintile.png", "Twelve-month inflation by income quintile", "Dashed line is all-items CPI. Latest values are in the legend and the table.")
        + figure("charts/cumulative-gap-income-quintile.png", "Cumulative gap versus all-items by income quintile", "Gap in the price rise since the 2019 average. Zero is all-items CPI.")
    )
    return f"""
<p class="kicker">National · income</p>
<h1>Income quintiles</h1>
<p class="lede">National income quintiles, fine basket, updated path. In {escape(latest)}, {escape(coolest["label"])} is the coolest quintile at {pct(coolest["inflation"])} and {escape(hottest["label"])} is the hottest at {pct(hottest["inflation"])}. Since 2019, Q1 is {pp(q["Q1"]["cum_gap"])} versus all-items and Q5 is {pp(q["Q5"]["cum_gap"])}.</p>
{_group_views("income", ctx["income_latest"], latest, all_charts)}
<p class="note">Twelve-month ranks and cumulative ranks since 2019 can differ. See <a href="ranking.html">ranking reversal</a>.</p>
<div class="caveat">Groups with different baskets can face different inflation when category prices move differently. Prices inside a category are common to every group.</div>
"""


def consumption(ctx: dict) -> str:
    latest = ctx["latest_label"]
    rows = ctx["cons_latest"]
    hottest = max(rows, key=lambda r: r["inflation"])
    coolest = min(rows, key=lambda r: r["inflation"])
    d01 = next(r for r in rows if r["group"] == "D01")
    d09 = next(r for r in rows if r["group"] == "D09")
    all_charts = (
        figure("charts/twelve-month-inflation-consumption-decile.png", "Twelve-month inflation by consumption decile", "Dashed line is all-items CPI.")
        + figure("charts/cumulative-gap-consumption-decile.png", "Cumulative gap versus all-items by consumption decile", "Gap in the price rise since the 2019 average.")
    )
    return f"""
<p class="kicker">National · consumption</p>
<h1>Consumption deciles</h1>
<p class="lede">National consumption deciles, fine basket, updated path. In {escape(latest)}, {escape(coolest["label"])} is at {pct(coolest["inflation"])} and {escape(hottest["label"])} is at {pct(hottest["inflation"])}. Since 2019, D01 is {pp(d01["cum_gap"])} versus all-items and D09 is {pp(d09["cum_gap"])}.</p>
{_group_views("consumption", rows, latest, all_charts)}
<div class="caveat">These deciles use household consumption on the public survey file.</div>
"""


def age_tenure(ctx: dict) -> str:
    latest = ctx["latest_label"]
    age = ctx["age_latest"]
    tenure = ctx["tenure_latest"]
    age_hot = max(age, key=lambda r: r["inflation"])
    age_cool = min(age, key=lambda r: r["inflation"])
    ten_hot = max(tenure, key=lambda r: r["inflation"])
    ten_cool = min(tenure, key=lambda r: r["inflation"])
    age_charts = (
        figure("charts/twelve-month-inflation-age.png", "Twelve-month inflation by age of the reference person", "Dashed line is all-items CPI.")
        + figure("charts/cumulative-gap-age.png", "Cumulative gap versus all-items by age of the reference person", "Gap in the price rise since the 2019 average.")
    )
    tenure_charts = (
        figure("charts/twelve-month-inflation-tenure.png", "Twelve-month inflation by tenure", "Dashed line is all-items CPI.")
        + figure("charts/cumulative-gap-tenure.png", "Cumulative gap versus all-items by tenure", "Gap in the price rise since the 2019 average.")
    )
    return f"""
<p class="kicker">National · age and tenure</p>
<h1>Age and tenure</h1>
<p class="lede">National age of the reference person and housing tenure, fine basket, updated path. In {escape(latest)}, {escape(age_hot["label"])} households have the highest age-band rate at {pct(age_hot["inflation"])}, and {escape(age_cool["label"])} have the lowest at {pct(age_cool["inflation"])}. {escape(ten_hot["label"])} are at {pct(ten_hot["inflation"])}; {escape(ten_cool["label"])} are at {pct(ten_cool["inflation"])}.</p>
<h2>Age</h2>
{_group_views("age", age, latest, age_charts)}
<h2>Tenure</h2>
{_group_views("tenure", tenure, latest, tenure_charts)}
<div class="caveat">Survey spending on owned housing includes mortgage principal. The CPI owned-accommodation index prices mortgage interest, replacement cost, taxes, insurance, and maintenance.</div>
"""


def provincial(ctx: dict) -> str:
    latest = ctx["latest_label"]
    rows = ctx["provincial_latest"]
    table_rows = [
        [
            row["label"],
            pct(row["inflation"]),
            pp(row["inflation_gap"]),
            pct(row["cum_from_2019"]),
            pp(row["cum_gap"]),
        ]
        for row in rows
    ]
    all_charts = (
        figure("charts/provincial-all-household-cumulative-gap.png", "Provincial all-household cumulative gaps versus each province’s all-items CPI", "Zero is each province’s all-items CPI. Latest month: " + escape(latest) + ".")
        + figure("charts/provincial-income-quintile-gaps.png", "Published provincial Q1 and Q5 cumulative gaps", "Prince Edward Island Q5 is unpublished on the updated path and is omitted.")
        + table(["Group", "Twelve-month inflation", "Gap vs provincial all-items", "Price rise since 2019", "Cumulative gap"], table_rows)
    )
    options = [("all", "All provinces")]
    views = [f'<div class="view" data-view-group="province" data-view="all">{all_charts}</div>']
    provinces = []
    for row in rows:
        if row["geography"] not in provinces:
            provinces.append(row["geography"])
    for province in provinces:
        slug = PROVINCE_SLUG[province]
        options.append((province, province))
        part = [row for row in rows if row["geography"] == province]
        part_rows = [
            [
                row["label"],
                pct(row["inflation"]),
                pp(row["inflation_gap"]),
                pct(row["cum_from_2019"]),
                pp(row["cum_gap"]),
            ]
            for row in part
        ]
        views.append(
            f'<div class="view" data-view-group="province" data-view="{escape(province)}">'
            f"<h3>{escape(province)}</h3>"
            + figure(
                f"charts/province-{slug}.png",
                f"{province} cumulative gaps versus provincial all-items",
                "Published cells only. Zero is this province’s all-items CPI.",
            )
            + table(["Group", "Twelve-month inflation", "Gap vs provincial all-items", "Price rise since 2019", "Cumulative gap"], part_rows)
            + "</div>"
        )
    return f"""
<p class="kicker">Provincial · updated path</p>
<h1>Provincial results</h1>
<p class="lede">Provincial fine basket, updated path. Ten provinces: all-household indexes and published income-quintile cells. Unpublished cells are omitted.</p>
{chooser("province", "Province view", options)}
{"".join(views)}
<div class="caveat">
<p>The 2017 public file groups the four Atlantic provinces and the territories. Those households stay in the national index.</p>
<p>Atlantic provincial indexes use 2019 shares through 2018.</p>
<p>Prince Edward Island Q5 is unpublished on the updated path. That cell has 17 households in 2021 and 22 in 2023. A fixed 2019-basket series for that cell is published. These charts use the updated path. Every other province-quintile cell is published.</p>
<p>There is no territorial distributional CPI.</p>
<p>Provincial CPI series price the provincial baskets. Child care and other household services are Canada-only series, so the provincial basket keeps child care inside household operations. Other miscellaneous goods and services use Services provincially.</p>
</div>
"""


def ranking(ctx: dict) -> str:
    latest = ctx["latest_label"]
    peak = ctx["peak_label"]
    ranking = ctx["ranking_table"]
    latest_rows = ranking.loc[ranking["window"] == "latest"]
    labels = {
        "inc_q": "Income quintile",
        "cons_d": "Consumption decile",
        "age_band": "Age of the reference person",
        "tenure": "Tenure",
    }

    def ranking_rows(grouping: str | None) -> list[list[str]]:
        rows = []
        groupings = [grouping] if grouping else ["inc_q", "cons_d", "age_band", "tenure"]
        for item in groupings:
            part = latest_rows.loc[latest_rows["grouping"] == item]
            for _, row in part.sort_values("rank").iterrows():
                peak_row = ranking.loc[
                    (ranking["grouping"] == item)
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
        return rows

    headers = ["Group", f"{peak} rank", f"{peak} inflation", f"{latest} rank", f"{latest} inflation", "Cumulative gap vs all-items"]
    options = [("all", "All breakdowns")] + [(key, labels[key]) for key in labels]
    views = [
        '<div class="view" data-view-group="ranking" data-view="all">'
        + figure("charts/june-2022-vs-latest-ranking.png", "Twelve-month inflation ranks at the peak month and in the latest month", "Rank 1 is the highest twelve-month rate in that grouping.")
        + table(headers, ranking_rows(None))
        + "</div>"
    ]
    for key, label in labels.items():
        views.append(
            f'<div class="view" data-view-group="ranking" data-view="{key}"><h3>{escape(label)}</h3>'
            + table(headers, ranking_rows(key))
            + "</div>"
        )
    q = {row["group"]: row for row in ctx["income_latest"]}
    return f"""
<p class="kicker">Ranking</p>
<h1>Ranking reversal</h1>
<p class="lede">At the {escape(peak)} peak, higher-income, higher-consumption, and owner baskets ran hotter on the twelve-month rate. In {escape(latest)} the twelve-month ranking is narrower. For income, Q1 is the coolest quintile on the latest twelve-month rate, at {pct(q["Q1"]["inflation"])}, and the only quintile above all-items since 2019, at {pp(q["Q1"]["cum_gap"])}.</p>
{chooser("ranking", "Breakdown view", options)}
{"".join(views)}
<p class="note">A group can be cool on the latest twelve-month rate and still be above all-items on the price rise since 2019.</p>
"""


def canada_us(ctx: dict) -> str:
    us = ctx["us"]
    latest = ctx["latest_label"]
    if not us["available"]:
        return f"""
<p class="kicker">Comparison</p>
<h1>Canada and the United States</h1>
<p class="lede">The dashboard build could not download Xavier Jaravel’s public income-quintile D-CPI file from <a href="https://www.xavierjaravel.com/dcpi">https://www.xavierjaravel.com/dcpi</a>. US figures are omitted.</p>
<p>Canadian income-quintile results remain on the <a href="income.html">income page</a>. The latest Canadian month is {escape(latest)}.</p>
<div class="caveat">If a later build obtains the US file, the comparison uses the shared window from the 2019 average through the last month in that file.</div>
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
<p class="kicker">Comparison</p>
<h1>Canada and the United States</h1>
<p class="lede">Household income quintiles. Shared window from the 2019 average through {escape(us["last_label"])}, the last month in the downloaded US file. Canada’s later endpoint is a Canada-only row.</p>
{chart}
{table(["Window", "Canada Q1", "Canada Q5", "Canada Q1−Q5", "US Q1", "US Q5", "US Q1−Q5"], rows)}
<div class="caveat">
<p>United States figures on this page are from Xavier Jaravel’s public Distributional CPI. Paper: Xavier Jaravel, “Distributional Consumer Price Indices,” POID Working Paper No. 121, June 2025. Series: the income-quintile file downloaded from <a href="https://www.xavierjaravel.com/dcpi">https://www.xavierjaravel.com/dcpi</a>. File: {escape(us["file_name"])}, series dated {escape(us["series_date"])}, last month {escape(us["last_label"])}.</p>
<p>The comparison uses the shared window from the 2019 average through that last US month. Canada starts in 2016.</p>
<p>A later Canadian month has a US counterpart only when the downloaded US file contains that month.</p>
<p>Owned housing is priced differently in the two official CPIs. The Canadian basket is coarser than the US item structure.</p>
</div>
"""


def methods(ctx: dict) -> str:
    downloads = ctx["download_rows"]
    latest = ctx["latest_label"]
    hh = ctx["all_household"]
    return f"""
<p class="kicker">Methods</p>
<h1>Methods and caveats</h1>
<p class="lede">This dashboard follows the methodology in Xavier Jaravel, “Distributional Consumer Price Indices,” POID Working Paper No. 121, June 2025, <a href="https://poid.lse.ac.uk/textonly/publications/downloads/poidwp121.pdf">https://poid.lse.ac.uk/textonly/publications/downloads/poidwp121.pdf</a>. The same paper is also circulated as CEPR Discussion Paper DP19802. Jaravel’s public US series are posted at <a href="https://www.xavierjaravel.com/dcpi">https://www.xavierjaravel.com/dcpi</a>.</p>
<p>In that design, each socio-demographic group has its own basket weights, and every group is assigned the same official category price change. We use Survey of Household Spending baskets and Statistics Canada CPI category indexes.</p>
<p>Games of chance are priced with all-items CPI. Financial services are priced with the CPI financial-services index, rebased inside the index. Other miscellaneous goods and services are priced with Other household services in the national index.</p>
<h2>All-household and all-items</h2>
<div class="cards">
  <div class="card"><div class="k">All-household twelve-month inflation</div><div class="v">{pct(hh["inflation"])}</div></div>
  <div class="card"><div class="k">All-items CPI</div><div class="v">{pct(hh["all_items_inflation"])}</div></div>
  <div class="card"><div class="k">All-household gap vs all-items</div><div class="v">{pp(hh["inflation_gap"])}</div></div>
  <div class="card"><div class="k">Cumulative gap since 2019</div><div class="v">{pp(hh["cum_gap"])}</div></div>
</div>
<div class="panel">
  <p>In {escape(latest)} the all-household index is {hh["index"]:.2f} and all-items is {hh["all_items_index"]:.2f}. Twelve-month inflation is {pct(hh["inflation"])} for all households and {pct(hh["all_items_inflation"])} for all-items. The cumulative gap since the 2019 average is {pp(hh["cum_gap"])}.</p>
</div>
{figure("charts/all-household-vs-all-items-inflation.png", "All-household twelve-month inflation compared with all-items CPI", "Primary national series: fine basket, updated path. The lower panel is the twelve-month gap versus all-items.")}
<h2>Caveats</h2>
<ul>
  <li>Every household in a category uses the same official price change. Barcodes, unit prices, and product exit sit outside this index.</li>
  <li>Prince Edward Island Q5 is unpublished on the updated path. That cell has 17 households in 2021 and 22 in 2023.</li>
  <li>The 2017 public file groups the Atlantic provinces and the territories. There is no territorial distributional CPI.</li>
  <li>Survey spending on owned housing includes mortgage principal. The CPI owned-accommodation index prices mortgage interest and replacement cost.</li>
  <li>The 2021 basket was collected during the pandemic. It is used for 2021 and 2022.</li>
  <li>The all-household SHS basket differs from the official CPI basket.</li>
</ul>
<h2>Statistics Canada products</h2>
<p>The dashboard cites the Statistics Canada Open Licence: <a href="https://www.statcan.gc.ca/en/terms-conditions/open-licence">https://www.statcan.gc.ca/en/terms-conditions/open-licence</a>.</p>
<ul>
  <li>Consumer Price Index, monthly, not seasonally adjusted, table 18-10-0004, DOI <a href="https://doi.org/10.25318/1810000401-eng">https://doi.org/10.25318/1810000401-eng</a>. Months used: {escape(ctx["cpi_range"])}.</li>
  <li>Survey of Household Spending: Public Use Microdata File, catalogue 62M0004X, DOI <a href="https://doi.org/10.25318/62m0004x-eng">https://doi.org/10.25318/62m0004x-eng</a>. Reference years 2017, 2019, 2021 and 2023.</li>
  <li>Basket weights of the Consumer Price Index, Canada, provinces, Whitehorse, Yellowknife and Iqaluit, table 18-10-0007. Basket years used: 2017, 2021 and 2023.</li>
  <li>Household spending, Canada, regions and provinces, table 11-10-0222. Reference years 2017, 2019, 2021 and 2023.</li>
  <li>Basket-update chronology, Statistics Canada document 2301_D70_V1, saved as documentation.</li>
</ul>
<p>Download dates from the build manifest:</p>
{table(["Product", "File", "Downloaded at (UTC)", "Layout path"], downloads)}
<p>Author: Thomas Michael Pugh.</p>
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
    lis = "".join(
        f'<li><a href="{href}" download><span>{escape(label)}</span><span>Download CSV</span></a></li>'
        for href, label in items
    )
    extra = ""
    if not ctx["us"]["available"]:
        extra = "<p>The Canada–US extract is omitted because the US quintile file could not be downloaded for this build.</p>"
    return f"""
<p class="kicker">Downloads</p>
<h1>Data downloads</h1>
<p class="lede">These files are public aggregate extracts.</p>
<ul class="download-list">
{lis}
</ul>
{extra}
<p>Income crossed with tenure is published nationally. The smallest 2023 cell is top-quintile renters, 78 households. That split is a download only.</p>
"""
