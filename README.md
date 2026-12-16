![Airline Financial Intelligence, six US airline groups from 2019 through 2025](visuals/cover.svg)

# Airline Financial Intelligence — Performance, Cash Flow & Financial Resilience

**Would higher revenue justify a larger fleet budget?** All six airline groups surpassed their pre-crisis sales in 2022. Three years later, only Delta and United generated enough operating cash to cover reported capital spending.

This study connects **42 issuer-years** of [SEC EDGAR filings](data/README.md) to a financial benchmark for an airline finance committee.

**Core stack** · Python · Pandas · Microsoft SQL Server · T-SQL · REST API

[Dashboard](#executive-financial-dashboard) · [Findings](#executive-summary) · [12 business questions](reports/financial_analysis.md) · [SQL](#sql-analysis) · [Data](reports/results/financials.csv) · [Reproduce](#reproduction-guide)

## End-to-end data pipeline

![From the SEC API to validated SQL results and executive reports](visuals/pipeline.svg)

Each reported amount retains its accession, filing date and XBRL tag. Follow a number from the [annual panel](reports/results/financials.csv) back to its [source components](reports/results/lineage.csv) before using it in a planning discussion.

## Executive financial dashboard

![2025 margins, cash flow and leverage by airline with seven years of group results](visuals/dashboard.svg)

[High-resolution dashboard](visuals/dashboard.png) · [Finance committee brief](reports/executive_summary.md) · [Annual group totals](reports/results/group.csv)

## Executive summary

| Six-group measure | 2019 | 2020 | 2025 | Planning implication |
|---|---:|---:|---:|---|
| Revenue, USD bn | 175.34 | 65.36 | 228.43 | Separate nominal growth from capacity and pricing |
| Operating margin | 10.72% | −55.93% | 5.41% | Rebuild the cost bridge before expanding |
| Net income, USD bn | 13.10 | −34.09 | 8.41 | Compare recurring earnings with reported profits |
| Free cash flow, USD bn | 9.92 | −23.55 | 3.38 | Align aircraft payments with available cash |
| Groups with positive FCF | 5 | 0 | 2 | Review funding at the issuer level |

**The central finding** is a gap between sales and cash generation. In 2025, combined sales stood 30.3% above 2019, yet operating margin was 5.31 percentage points lower. Delta and United generated USD 6.40bn in combined FCF. The other four groups absorbed USD 3.02bn.

## Business context

An airline finance committee is reviewing fleet commitments after the 2020 disruption. The planning team needs to separate revenue recovery from profitability and understand how much investment operations can support. These six companies form a peer group. Their totals do not represent the entire US airline industry.

### Research objectives and business questions

The review compares recovery dates, operating economics, cash generation and financing capacity. The [full analysis](reports/financial_analysis.md) answers twelve questions, including these three decisions.

- **Capacity** — Which carriers came closest to restoring their 2019 operating margin?
- **Fleet spending** — Who covered reported capital investment from operating cash, and how often?
- **Financing** — Where do liquidity, leverage and asset returns point in different directions?

### Companies and reporting period

The sample covers **Delta Air Lines (DAL), United Airlines Holdings (UAL), American Airlines Group (AAL), Southwest Airlines (LUV), JetBlue Airways (JBLU) and Alaska Air Group (ALK)**. All six have December year-ends and complete normalized inputs for 2019–2025. The study uses consolidated parent figures and twelve additional balances at December 2018 for opening denominators.

### Official data sources

The [source register](data/README.md) links each issuer to the SEC Company Facts REST API and the original FY 2025 Form 10-K. Annual filings through June 30, 2026 are eligible. Later comparative values take precedence within a tag. The [quality review](docs/data_quality.md) details six differences between earlier and selected amounts.

## Industry recovery

![Revenue relative to 2019 for all six issuers and every year](visuals/recovery.svg)

The group recovered to **106.7** in 2022 on a 2019 base of 100. By 2025 Alaska reached 162.2, but the group included Hawaiian from September 18, 2024. Compare equivalent business footprints before using Alaska's growth to set an organic sales target.

## Financial performance

![2019 and 2025 operating margins connected for each carrier](visuals/margins.svg)

Delta led 2025 operating margin at **9.19%**. United was closest to its own baseline, down **1.96 points**. Use Delta as the reference for current margin and United to investigate the smallest remaining recovery gap. Route mix and unit costs are needed to explain either result.

![Annual net profit and loss in billions of dollars](visuals/net_income.svg)

Group net income returned to positive territory in 2022. JetBlue reported a loss every year from 2020 through 2025, including USD 602m in 2025. Separate recurring operating losses from unusual items before estimating the improvement needed to break even.

## Cash flow and liquidity

![Free cash flow and its operating cash and capex components](visuals/fcf.svg)

Combined FCF fell from **USD 5.272bn to 3.378bn** in 2025. The decline reconciles to USD 654m less operating cash and USD 1.240bn more capital spending. Test changes in delivery timing separately from changes in operating performance.

![Current ratios and working capital by issuer](visuals/current_ratio.svg)

JetBlue had the highest current ratio at **0.736×**, yet operating cash was negative. Delta had the lowest at **0.397×** and generated USD 8.342bn in operating cash. Split ticket obligations from near-term cash repayments and review credit facilities before interpreting a ratio below one.

## Debt and financial resilience

![Financial debt divided by assets alongside book equity](visuals/debt_assets.svg)

Debt ranged from **16.86% of assets at Southwest to 51.29% at JetBlue**. American had negative book equity of USD 3.727bn, so its debt-to-equity ratio is suppressed. A maturity schedule and interest burden would give the committee a stronger basis for comparing refinancing exposure.

![Return on average assets and asset turnover](visuals/roa.svg)

Southwest generated more revenue per dollar of average assets than Delta, yet earned **1.40% ROA versus Delta's 6.39%**. Compare net margin alongside utilization when reviewing additional aircraft.

## Key findings and business recommendations

| Observation | Next management review |
|---|---|
| No issuer matched its 2019 margin in 2025 | Require a bridge from fares, capacity and unit costs to operating income |
| Four groups had negative FCF in 2025 | Test aircraft delivery payments against monthly operating cash and committed liquidity |
| American's 27.92× cash conversion coincided with negative FCF | Review absolute profits, working capital movements and spending before using conversion targets |
| Alaska's 2025 revenue rose 21.34% | Request a full-year comparable Hawaiian baseline before attributing growth to operations |

## Data architecture

![Issuer and fact tables with their one-to-many relationship](visuals/er_diagram.svg)

One issuer can have multiple components for a single annual metric. The composite key preserves every component until the annual view sums it. This prevents a join between multiple debt and capex components from multiplying dollar amounts.

### API extraction, cleaning and validation

[Extraction](python/extract.py) caches six raw responses. [Transformation](python/transform.py) separates flows from balances, filters USD facts and resolves repeated filings. The [loader](python/load.py) checks the dedicated database marker and refreshes both tables in a transaction.

Of 1,226 eligible observations, **536 components** were retained. All 30 FY 2025 reference values matched the annual reports. Each exported CSV was read back and compared with the query output. [Controls and exceptions](docs/data_quality.md) · [Tag dictionary](docs/data_dictionary.md)

### Financial methodology

Group margin divides total operating income by total revenue. Returns use average balances. FCF deducts reported capital spending from operating cash. Debt includes identifiable finance leases and excludes operating leases. Zero denominators, nonpositive equity and income sign changes have explicit rules in the [formula guide](docs/financial_methodology.md).

### SQL analysis

| Decision or control | Implementation | Evidence |
|---|---|---|
| How are source facts identified? | [Tables, keys and constraints](sql/01_schema.sql) | [Lineage](reports/results/lineage.csv) |
| How did earnings and returns change? | [Annual pivot, joins and prior-year windows](sql/02_financial_metrics.sql) | [Issuer panel](reports/results/financials.csv) |
| When did recovery occur and how persistent was FCF? | [Peer ranks, forward windows and milestones](sql/03_benchmarking.sql) | [Milestones](reports/results/milestones.csv) |
| Are totals and denominator policies reliable? | [SQL release checks](sql/04_validation.sql) and [offline tests](tests.py) | [Pooled series](reports/results/group.csv) |

## Research limitations

Reported figures include special items and pandemic support. Inflation, route mix, capacity and changes in consolidation affect comparisons. Cash classifications, finance lease availability and aircraft deposit treatment vary by issuer. Annual balances miss seasonal funding peaks. These results support operating review only. They establish neither causality nor an investment recommendation.

## Repository structure

[Data and sources](data/) · [Python modules](python/) · [SQL scripts](sql/) · [Research notes](docs/) · [Reports](reports/) · [CSV exports](reports/results/) · [Visuals](visuals/)

## Reproduction guide

Use Python 3.13, Microsoft SQL Server with permission to create a dedicated database, and ODBC Driver 18. The reference run used Windows integrated authentication. From the repository root in PowerShell, activate your Python environment and run the following commands.

```powershell
python -m pip install -r requirements.txt
$env:SEC_USER_AGENT = Read-Host "Organization and contact email"
$env:AIRLINE_SQL = "DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost;Trusted_Connection=yes;TrustServerCertificate=yes;"
python run_pipeline.py
```

Use the certificate trust override only for a trusted local development instance. The first run creates **AirlineFinancialIntelligence**. Reruns replace the project tables' contents. A database without the project marker is refused. Keep connection details and contact information outside version control.

**Offline mode** uses the committed CSVs. After installing the dependencies, run the following from the root. No service connection is required.

```powershell
python -m unittest tests
python python/visuals.py
```

## References

[SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) · [SEC access policy](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data) · [Six annual reports and API endpoints](data/README.md) · [MIT license](LICENSE)
