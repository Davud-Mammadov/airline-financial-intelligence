"""Transactional refresh of the dedicated research database."""
import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import pyodbc

from python.extract import ISSUERS

DB = "AirlineFinancialIntelligence"
RESULTS = Path("reports/results")
EXPORTS = {
    "financials": "SELECT * FROM dbo.Benchmark ORDER BY fy,ticker",
    "group": "SELECT * FROM dbo.Portfolio ORDER BY fy",
    "milestones": "SELECT * FROM dbo.Milestones ORDER BY ticker",
    "lineage": """SELECT f.*,i.cik FROM dbo.Fact f JOIN dbo.Issuer i ON f.ticker=i.ticker
                  ORDER BY f.ticker,fy,metric,tag""",
}


def validate(df):
    # Independent checks on every exported year.
    for r in df.itertuples():
        assert r.fcf == r.ocf - r.capex
        assert abs(r.op_margin - 100 * r.operating_income / r.revenue) < 1e-7
        assert abs(r.current_ratio - r.current_assets / r.current_liabilities) < 1e-7
        assert abs(r.debt_assets - 100 * r.debt / r.assets) < 1e-7
        assert pd.isna(r.debt_equity) == (r.equity <= 0)
        assert pd.isna(r.cash_conversion) == (r.net_income <= 0)


def load(frame):
    if not __debug__:
        raise RuntimeError("Run with validation enabled")
    RESULTS.mkdir(parents=True, exist_ok=True)
    cn = pyodbc.connect(os.environ["AIRLINE_SQL"], autocommit=True, timeout=10)
    try:
        cur = cn.cursor()
        cur.execute("SET XACT_ABORT ON; SET NOCOUNT ON; USE master")
        if cur.execute("SELECT DB_ID(?)", DB).fetchone()[0] is None:
            cur.execute(f"CREATE DATABASE [{DB}]")
            cur.execute(f"USE [{DB}]")
            cur.execute("EXEC sys.sp_addextendedproperty 'AirlineStudy','v1'")
        cur.execute(f"USE [{DB}]")
        if not cur.execute("""SELECT 1 FROM sys.extended_properties
            WHERE class=0 AND name='AirlineStudy' AND value='v1'""").fetchone():
            raise RuntimeError("Unrecognized database. No refresh performed.")
        cn.autocommit = False
        for script in sorted(Path("sql").glob("0[1-4]_*.sql")):
            for batch in re.split(r"(?im)^GO\s*$", script.read_text(encoding="utf8")):
                if batch.strip():
                    cur.execute(batch)
            if script.name.startswith("01"):
                cur.execute("DELETE FROM dbo.Fact; DELETE FROM dbo.Issuer")
                cur.executemany("INSERT dbo.Issuer VALUES(?,?)", list(ISSUERS.items()))
                rows = frame.astype(object).where(frame.notna(), None)
                cur.executemany("INSERT dbo.Fact VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                                list(rows.itertuples(index=False, name=None)))
        with TemporaryDirectory(dir=RESULTS) as tmp:
            for name, sql in EXPORTS.items():
                cur.execute(sql)
                df = pd.DataFrame.from_records(cur.fetchall(), columns=[c[0] for c in cur.description])
                if name == "financials":
                    validate(df)
                path = Path(tmp) / (name + ".csv")
                df.to_csv(path, index=False, lineterminator="\n")
                back = pd.read_csv(path, float_precision="round_trip")
                for c in ("period_start", "period_end", "filed"):
                    if c in df:
                        df[c] = df[c].astype("string")
                pd.testing.assert_frame_equal(df, back, check_dtype=False, check_exact=True)
            cn.commit()
            for path in Path(tmp).glob("*.csv"):
                path.replace(RESULTS / path.name)
    except Exception:
        if not cn.autocommit:
            cn.rollback()
        raise
    finally:
        cn.close()
