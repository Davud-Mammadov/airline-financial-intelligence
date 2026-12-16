# Data dictionary

**Issuer** has a unique ticker and numeric SEC CIK. Left-pad the CIK to ten digits for the API. **Fact** has one row per ticker, calendar year, measure and US GAAP tag. Monetary values are whole USD. Filing date and period end answer different questions.

| Field | Meaning |
|---|---|
| fy, period_end | Calendar year and December 31 measurement date |
| period_start | January 1 for annual flows, empty for point-in-time balances |
| metric, tag | Normalized component name and exact us-gaap concept |
| usd, first_usd | Selected value and earliest observed eligible value for the same key |
| candidates | Eligible source observations before selection, including repeats |
| filed, accession, form | Submission date, EDGAR accession and filing type |

## Standard tag map

| Measure | US GAAP concept | Basis |
|---|---|---|
| revenue | RevenueFromContractWithCustomerExcludingAssessedTax | Flow |
| operating_income | OperatingIncomeLoss | Flow |
| net_income | NetIncomeLoss | Flow |
| ocf | NetCashProvidedByUsedInOperatingActivities | Flow |
| capex | PaymentsToAcquireProductiveAssets | Flow |
| assets, equity | Assets, StockholdersEquity | Closing |
| current_assets, current_liabilities | AssetsCurrent, LiabilitiesCurrent | Closing |
| cash | CashAndCashEquivalentsAtCarryingValue | Closing |
| debt_current, debt_long | LongTermDebtAndCapitalLeaseObligationsCurrent, LongTermDebtAndCapitalLeaseObligations | Closing |

## Issuer exceptions

- AAL reports Cash separately from short-term investments. Its cash figure has narrower scope. Avoid cash-only league tables.
- ALK uses Revenues through 2021. Overlapping 2022 and 2023 values agree. Through 2023 use PaymentsToAcquirePropertyPlantAndEquipment. For 2024–25 sum PaymentsForFlightEquipment, PaymentsToAcquireOtherProductiveAssets and PaymentsToAcquireOtherPropertyPlantAndEquipment. Exclude acquisition payments.
- UAL combines other financial liabilities with borrowings on its balance sheet. Sum LongTermDebtCurrent and FinanceLeaseLiabilityCurrent for current debt and LongTermDebtNoncurrent and FinanceLeaseLiabilityNoncurrent for noncurrent debt. The separate notes avoid including unrelated items.
- ALK uses the same split in 2023. In 2019–22 only the two LongTermDebt components are used. Separate finance lease balances are unavailable for those years. Use combined face amounts from 2024.
- For the combined tags the second amount represents the **noncurrent carrying value** in these filings. Avoid adding gross principal or the lease note again.

[Executable mapping](../python/transform.py) · [Metric definitions](financial_methodology.md) · [Selected components](../reports/results/lineage.csv)

## Exports

| File | Grain | Use |
|---|---|---|
| financials.csv | Issuer × year | Dollar amounts, rates, rankings, next-year FCF |
| group.csv | Year | Dollar sums, pooled margin and recovery, count with positive FCF |
| milestones.csv | Issuer | Recovery years, adjacent positive FCF pairs, endpoint changes |
| lineage.csv | Fact component plus CIK | Audit trail from input to consolidated measures |

Chart units are indicated on each figure. Monetary fields in the four result files are USD. Percentages are expressed on a 0–100 scale with losses and values above 100 permitted. Multiples are unscaled. Empty derived fields indicate suppressed, unavailable or inapplicable comparisons.
