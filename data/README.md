# Source register

| Group | Ticker | Company Facts | FY 2025 report |
|---|---|---|---|
| Delta Air Lines | DAL | [0000027904](https://data.sec.gov/api/xbrl/companyfacts/CIK0000027904.json) | [10-K](https://www.sec.gov/Archives/edgar/data/27904/000002790426000013/dal-20251231.htm) |
| United Airlines Holdings | UAL | [0000100517](https://data.sec.gov/api/xbrl/companyfacts/CIK0000100517.json) | [10-K](https://www.sec.gov/Archives/edgar/data/100517/000010051726000023/ual-20251231.htm) |
| American Airlines Group | AAL | [0000006201](https://data.sec.gov/api/xbrl/companyfacts/CIK0000006201.json) | [10-K](https://www.sec.gov/Archives/edgar/data/6201/000000620126000014/aal-20251231.htm) |
| Southwest Airlines | LUV | [0000092380](https://data.sec.gov/api/xbrl/companyfacts/CIK0000092380.json) | [10-K](https://www.sec.gov/Archives/edgar/data/92380/000009238026000004/luv-20251231.htm) |
| JetBlue Airways | JBLU | [0001158463](https://data.sec.gov/api/xbrl/companyfacts/CIK0001158463.json) | [10-K](https://www.sec.gov/Archives/edgar/data/1158463/000115846326000007/jblu-20251231.htm) |
| Alaska Air Group | ALK | [0000766421](https://data.sec.gov/api/xbrl/companyfacts/CIK0000766421.json) | [10-K](https://www.sec.gov/Archives/edgar/data/766421/000076642126000010/alk-20251231.htm) |

[controls.csv](controls.csv) contains USD **millions** transcribed from consolidated FY 2025 financial statements. Revenue and earnings come from the income statement, assets from the balance sheet and OCF and spending from the cash flow statement. ALK additions are 1,063 + 216 + 309. Cash outflows are positive spending magnitudes. Use the parent columns for combined filings.

The [SEC API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) delivers company-wide standard taxonomy facts. Issuer-specific extensions and segment facts may be absent. Set SEC_USER_AGENT to a real organization or researcher's name followed by a monitored email address. The client declares gzip and deflate, waits 550 ms before each request and retries transient failures up to three times. It stops on access denial. Coordinate other clients under the [SEC fair access rules](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data) of at most ten requests per second in aggregate.

The raw directory is private to each checkout. For a fresh download, move the six cached JSON files out of data/raw before running. A fixed filing cutoff restricts eligibility but the SEC may subsequently correct its extraction. Use [lineage](../reports/results/lineage.csv) for the exact selected values and filing identifiers of this release.

The MIT license covers project code and original presentation. SEC and issuer materials remain subject to their respective terms.
