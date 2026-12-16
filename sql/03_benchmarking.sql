-- Who leads each year, and did positive free cash flow persist?
CREATE OR ALTER VIEW dbo.Benchmark AS
SELECT m.*,
 RANK() OVER(PARTITION BY fy ORDER BY op_margin DESC) AS margin_rank,
 DENSE_RANK() OVER(PARTITION BY fy ORDER BY fcf DESC) AS fcf_rank,
 LEAD(fcf) OVER(PARTITION BY ticker ORDER BY fy) AS next_fcf,
 op_margin-AVG(op_margin) OVER(PARTITION BY fy) AS vs_mean_pp
FROM dbo.Metrics m;
GO
-- When did the group recover, and how widespread was cash generation?
CREATE OR ALTER VIEW dbo.Portfolio AS
SELECT fy, SUM(revenue) AS revenue,SUM(operating_income) AS operating_income,
 SUM(net_income) AS net_income,SUM(ocf) AS ocf,SUM(capex) AS capex,SUM(fcf) AS fcf,
 100e0*SUM(operating_income)/NULLIF(SUM(revenue),0) AS op_margin,
 100e0*SUM(revenue)/NULLIF((SELECT SUM(revenue) FROM dbo.Annual WHERE fy=2019),0) AS recovery,
 SUM(CASE WHEN fcf>0 THEN 1 ELSE 0 END) AS positive_fcf
FROM dbo.Metrics GROUP BY fy;
GO
-- Did operating margin recover alongside revenue?
CREATE OR ALTER VIEW dbo.Milestones AS
WITH dates AS (
 SELECT ticker, MIN(CASE WHEN recovery>=100 THEN fy END) AS sales_back,
 MIN(CASE WHEN operating_income>0 THEN fy END) AS op_positive,
 SUM(CASE WHEN fcf>0 AND next_fcf>0 THEN 1 ELSE 0 END) AS positive_pairs
 FROM dbo.Benchmark WHERE fy>2020 GROUP BY ticker
)
SELECT b.ticker,d.sales_back,d.op_positive,d.positive_pairs,
 m.op_margin-b.op_margin AS margin_change_pp,
 m.debt-b.debt AS debt_change,m.fcf-b.fcf AS fcf_change
FROM dbo.Metrics b JOIN dbo.Metrics m ON b.ticker=m.ticker AND m.fy=2025
LEFT JOIN dates d ON b.ticker=d.ticker WHERE b.fy=2019;
