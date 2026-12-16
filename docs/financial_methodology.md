# Financial methodology

Read together with the [source map](data_dictionary.md) and [T-SQL implementation](../sql/02_financial_metrics.sql). All changes use unrounded values. A zero denominator produces a blank. Negative operating and net results remain visible in margins, ROA and eligible ROE.

| Output | Definition | Interpretation and boundary |
|---|---|---|
| op_margin, net_margin | 100 × operating income or net income / revenue | Reported earnings per sales dollar. Includes special items |
| sales_yoy | 100 × (sales / previous sales − 1) | Starts in 2020 |
| op_yoy | 100 × (operating income / prior operating income − 1) | Both years must show positive income |
| recovery | 100 × revenue / 2019 revenue | Nominal index, 100 marks parity |
| sales_cagr | 100 × ((revenue / 2019 revenue) raised to 1 / (fy − 2019) − 1) | Six intervals to 2025. Baseline year suppressed |
| current_ratio | Current assets / current liabilities | Closing coverage in multiples |
| working_capital | Current assets − current liabilities | Includes ticket-related liabilities |
| liabilities | Assets − book equity | Residual approach assumes no separate redeemable or noncontrolling capital outside equity |
| debt | Current plus noncurrent financing debt and identifiable finance leases | Carrying amounts, excluding operating leases. See ALK exception |
| debt_equity | Debt / closing equity | Suppressed for nonpositive equity |
| debt_assets | 100 × debt / closing assets | Asset exposure, independent of book equity sign |
| roa | 100 × net income / mean assets | Mean of opening and closing balances |
| roe | 100 × net income / mean equity | Both equity endpoints must be positive |
| asset_turnover | Sales / mean assets | Times per year. Timing of acquisitions affects the average |
| fcf | OCF − capex | Residual after reported spending, before financing. Excludes purchases of businesses |
| ocf_margin | 100 × OCF / revenue | Operating cash per sales dollar |
| cash_conversion | OCF / net income | Positive earnings only. Small profits can make this multiple extreme |

Flows cover January through December. The 2018 balances support only the 2019 averages. Revenue and income are consolidated. No inflation, currency, subsidy or pro forma adjustments are applied.

## Why cash measures differ

Capex uses positive reported expenditures. AAL includes aircraft purchase deposits. UAL nets deposit returns. LUV labels the amount net. JBLU discloses pre-delivery deposits separately. Its 2025 reported capex of USD 1,078m excludes USD 44m of those payments. Including them would move FCF from −1,172m to −1,216m without changing its sign. See the [JetBlue cash flow statement](https://www.sec.gov/Archives/edgar/data/1158463/000115846326000007/jblu-20251231.htm). Compare the direction of large gaps before ranking small differences. Issuer-adjusted FCF can use other definitions.

## Peer comparisons

The [benchmark views](../sql/03_benchmarking.sql) rank descending within each year. Margin rank skips positions after ties. Dense FCF rank does not skip positions. The peer spread in percentage points subtracts the **unweighted** mean of the six margins. Group operating margin instead divides total operating income by total sales. Group recovery uses total 2019 sales as the denominator.

Sales recovery is the first year after 2020 with index ≥100. Operating recovery records the first positive operating result after 2020, even if temporary. Positive pairs count overlapping consecutive years with FCF above zero in 2021–25. The final year has no lead observation. Endpoint changes compare 2025 with 2019 in percentage points or USD. No composite score is assigned.
