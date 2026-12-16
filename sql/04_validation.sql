-- Can the comparison be released?
IF (SELECT COUNT(*) FROM dbo.Metrics)<>42 OR
   (SELECT COUNT(*) FROM dbo.Annual WHERE fy=2018)<>6
 THROW 51000,'Incomplete years',1;
IF EXISTS (SELECT 1 FROM dbo.Metrics WHERE
 revenue IS NULL OR assets IS NULL OR liabilities IS NULL OR debt IS NULL
 OR working_capital IS NULL OR cash IS NULL OR fcf IS NULL OR roa IS NULL
 OR op_margin IS NULL OR (fy=2019 AND recovery<>100)
 OR (equity<=0 AND (debt_equity IS NOT NULL OR roe IS NOT NULL))
 OR (net_income<=0 AND cash_conversion IS NOT NULL)
 OR fcf<>ocf-capex OR debt<0 OR current_ratio IS NULL)
 THROW 51001,'Invalid benchmark inputs',1;
IF EXISTS (SELECT fy FROM dbo.Benchmark GROUP BY fy HAVING COUNT(*)<>6 OR MIN(margin_rank)<>1)
 THROW 51002,'Peer set mismatch',1;
