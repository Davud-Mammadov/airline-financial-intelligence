# Release checks

## Scope and selection

The release uses annual 10-K and 10-K/A facts filed through **June 30, 2026**. For each chosen tag the extractor selects USD only. Duration facts must start January 1 and end December 31 of the same year. Balances must have no start date. The reporting year is taken from the period end because a later 10-K can repeat several earlier years.

For each component the latest eligible filing wins. Conflicting values on that latest date stop the load. Identical values are resolved by accession. This is a latest-comparative study. It cannot reconstruct what was known on every historical filing date.

| Control | Result |
|---|---:|
| Eligible observations across the mapped tags | 1,226 |
| Selected components | 536 |
| Opening balances in those components | 12 |
| Components for 2019–25 | 524 |
| Annual measures after summing components | 504 |
| Complete issuer-years | 42 |
| Missing required normalized measures | 0 |
| Duplicate selected keys | 0 |
| FY 2025 annual report checks | 30 of 30 matched |

The 30 checks cover sales, assets, net income, operating cash and capex for each of the six parents. [Control values](../data/controls.csv) are in millions and scaled by 1,000,000 before exact comparison. The other observations have automated checks. They have not all been independently transcribed.

## Earlier and later values

Six components differ between their earliest and selected eligible values. Differences can reflect presentation or classification changes. They are not evidence of six formal restatements.

| Issuer | Year | Measure | First, USD m | Selected, USD m |
|---|---:|---|---:|---:|
| ALK | 2020 | Capex | 206 | 222 |
| JBLU | 2018 | Assets | 10,426 | 10,959 |
| JBLU | 2018 | Equity | 4,611 | 4,685 |
| JBLU | 2021 | Current assets | 3,247 | 3,245 |
| UAL | 2018 | Assets | 44,792 | 49,024 |
| UAL | 2018 | Equity | 9,995 | 10,042 |

Filter [lineage.csv](../reports/results/lineage.csv) on usd differing from first_usd to reproduce this table. Changes of tag between filing years require separate review.

## Release procedure

1. Validate the CIK, dates, units, component coverage, signs and controls in Python. Reject missing required inputs.
2. Load the dedicated database within a transaction. [SQL checks](../sql/04_validation.sql) guard coverage and invalid ratios.
3. Independently recompute FCF, margins, liquidity and leverage checks. Compare each staged CSV, cell by cell, with the in-memory SQL result using round-trip float parsing.
4. Run [offline tests](../tests.py) for eligibility, ambiguity, aggregation, opening balances, sign rules and pooled ratios.
5. Read CSVs for the report. Check headline assumptions and text geometry before saving. Review charts against the tables. Two cached runs produced identical hashes for four CSVs, eleven SVGs, four PNGs and the brief on the reference setup.

Use one running refresh per checkout. Database commit and local file replacement are separate operations. If the filesystem is interrupted, rerun before using the reports. Exact image bytes may differ across platforms.

## Static output

[python/visuals.py](../python/visuals.py) uses Matplotlib solely to render static charts and diagrams. SVG glyphs are paths for consistent typography. PNG exports are 3,000 pixels wide. No database driver, API credential or SQL session is needed for this step. Financial definitions and rankings live in the SQL views.
