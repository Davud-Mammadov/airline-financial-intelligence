"""Offline regression tests for the released panel. Run with python -m unittest tests."""
import unittest
from pathlib import Path

import pandas as pd

from python.transform import select, mapping

RESULTS = Path("reports/results")


class PanelChecks(unittest.TestCase):
    def test_selection(self):
        # Real ALK capex comparisons in the released source history.
        source = pd.read_csv(RESULTS / "lineage.csv")
        r = source.query("ticker=='ALK' and fy==2020 and metric=='capex'").iloc[0]
        latest = dict(start=r.period_start, end=r.period_end, filed=r.filed,
                      accn=r.accession, val=int(r.usd), form=r.form)
        self.assertEqual(select([latest], 2020, True)[0]["val"], 222000000)
        for bad in [dict(form="10-Q"), dict(start="2020-10-01"), dict(filed="2026-07-01")]:
            with self.assertRaises(ValueError):
                select([{**latest, **bad}], 2020, True)
        with self.assertRaises(ValueError):
            select([latest], 2020, False)
        with self.assertRaises(ValueError):
            select([latest, dict(latest, val=int(r.first_usd))], 2020, True)

    def test_components_and_ratios(self):
        facts = pd.read_csv(RESULTS / "lineage.csv")
        panel = pd.read_csv(RESULTS / "financials.csv")
        group = pd.read_csv(RESULTS / "group.csv").set_index("fy")
        self.assertEqual(len(panel), 42)
        self.assertFalse(panel.duplicated(["ticker", "fy"]).any())
        for (symbol, year), rows in facts.groupby(["ticker", "fy"]):
            expected = [(k, t) for k, tags in mapping(symbol, year).items() for t in tags.split()]
            self.assertCountEqual(zip(rows.metric, rows.tag), expected)
        balances = facts.groupby(["ticker", "fy", "metric"]).usd.sum().unstack()
        for r in panel.itertuples():
            before = balances.loc[(r.ticker, r.fy-1)]
            now = balances.loc[(r.ticker, r.fy)]
            self.assertEqual(r.debt, now.debt_current + now.debt_long)
            self.assertAlmostEqual(r.roa, 200*r.net_income/(before.assets+r.assets))
            self.assertAlmostEqual(r.recovery, 100*r.revenue/balances.loc[(r.ticker, 2019), "revenue"])
            if min(before.equity, r.equity) <= 0:
                self.assertTrue(pd.isna(r.roe))
            else:
                self.assertAlmostEqual(r.roe, 200*r.net_income/(before.equity+r.equity))
            self.assertEqual(pd.isna(r.cash_conversion), r.net_income <= 0)
            self.assertEqual(pd.isna(r.op_yoy), r.fy == 2019 or before.operating_income <= 0 or r.operating_income <= 0)
        for year, rows in panel.groupby("fy"):
            self.assertEqual(rows.revenue.sum(), group.loc[year, "revenue"])
            self.assertEqual((rows.ocf-rows.capex).sum(), group.loc[year, "fcf"])
            self.assertAlmostEqual(100*rows.operating_income.sum()/rows.revenue.sum(),
                                   group.loc[year, "op_margin"])
