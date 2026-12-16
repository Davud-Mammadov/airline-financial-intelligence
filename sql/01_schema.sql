IF OBJECT_ID('dbo.Issuer','U') IS NULL
CREATE TABLE dbo.Issuer(
 ticker varchar(4) PRIMARY KEY,
 cik int NOT NULL UNIQUE CHECK(cik>0)
);
IF OBJECT_ID('dbo.Fact','U') IS NULL
CREATE TABLE dbo.Fact(
 ticker varchar(4) NOT NULL REFERENCES dbo.Issuer(ticker),
 fy smallint NOT NULL CHECK(fy BETWEEN 2018 AND 2025),
 metric varchar(24) NOT NULL, tag varchar(120) NOT NULL,
 usd bigint NOT NULL, period_start date, period_end date NOT NULL,
 filed date NOT NULL, accession char(20) NOT NULL, form varchar(6) NOT NULL,
 candidates int NOT NULL CHECK(candidates>0), first_usd bigint NOT NULL,
 PRIMARY KEY(ticker,fy,metric,tag),
 CHECK(form IN ('10-K','10-K/A') AND filed>=period_end),
 CHECK(period_end=DATEFROMPARTS(fy,12,31)),
 CHECK((metric IN ('revenue','operating_income','net_income','ocf','capex')
        AND period_start IS NOT NULL AND period_start=DATEFROMPARTS(fy,1,1))
    OR (metric IN ('assets','equity','current_assets','current_liabilities','cash','debt_current','debt_long')
        AND period_start IS NULL))
);
