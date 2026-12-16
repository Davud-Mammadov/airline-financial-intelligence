-- What did each issuer report? Sum components before joining years.
CREATE OR ALTER VIEW dbo.Annual AS
SELECT ticker,fy,assets,equity,assets-equity AS liabilities,current_assets,current_liabilities,
 cash,revenue,operating_income,net_income,ocf,capex,ocf-capex AS fcf,
 debt_current+debt_long AS debt, current_assets-current_liabilities AS working_capital
FROM (SELECT ticker,fy,metric,usd FROM dbo.Fact) src
PIVOT (SUM(usd) FOR metric IN (assets,equity,current_assets,current_liabilities,cash,
 revenue,operating_income,net_income,ocf,capex,debt_current,debt_long)) p;
GO
-- How much revenue, earnings and cash did the asset base generate?
CREATE OR ALTER VIEW dbo.Metrics AS
WITH history AS (
 SELECT a.*,
 LAG(assets) OVER(PARTITION BY ticker ORDER BY fy) AS prior_assets,
 LAG(equity) OVER(PARTITION BY ticker ORDER BY fy) AS prior_equity,
 LAG(revenue) OVER(PARTITION BY ticker ORDER BY fy) AS prior_sales,
 LAG(operating_income) OVER(PARTITION BY ticker ORDER BY fy) AS prior_op
 FROM dbo.Annual a
)
SELECT h.ticker,h.fy,h.revenue,h.operating_income,h.net_income,h.assets,h.liabilities,
 h.equity,h.current_assets,h.current_liabilities,h.cash,h.working_capital,h.debt,h.ocf,h.capex,h.fcf,
 100e0*h.operating_income/NULLIF(h.revenue,0) AS op_margin,
 100e0*h.net_income/NULLIF(h.revenue,0) AS net_margin,
 100e0*(h.revenue-prior_sales)/NULLIF(prior_sales,0) AS sales_yoy,
 CASE WHEN prior_op>0 AND h.operating_income>0 THEN
  100e0*(h.operating_income-prior_op)/NULLIF(prior_op,0) END AS op_yoy,
 100e0*h.revenue/NULLIF(b.revenue,0) AS recovery,
 CASE WHEN h.fy>2019 THEN 100*(POWER(1e0*h.revenue/NULLIF(b.revenue,0),
  1e0/NULLIF(h.fy-2019,0))-1) END AS sales_cagr,
 1e0*h.current_assets/NULLIF(h.current_liabilities,0) AS current_ratio,
 CASE WHEN h.equity>0 THEN 1e0*h.debt/NULLIF(h.equity,0) END AS debt_equity,
 100e0*h.debt/NULLIF(h.assets,0) AS debt_assets,
 200e0*h.net_income/NULLIF(h.assets+prior_assets,0) AS roa,
 CASE WHEN h.equity>0 AND prior_equity>0 THEN
  200e0*h.net_income/NULLIF(h.equity+prior_equity,0) END AS roe,
 2e0*h.revenue/NULLIF(h.assets+prior_assets,0) AS asset_turnover,
 100e0*h.ocf/NULLIF(h.revenue,0) AS ocf_margin,
 CASE WHEN h.net_income>0 THEN 1e0*h.ocf/NULLIF(h.net_income,0) END AS cash_conversion
FROM history h JOIN dbo.Annual b ON b.ticker=h.ticker AND b.fy=2019
WHERE h.fy>=2019;
