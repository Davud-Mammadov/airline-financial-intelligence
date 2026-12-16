"""Select annual observations at a fixed filing cutoff and preserve lineage."""
import json
import pandas as pd

from python.extract import RAW, ISSUERS

TAGS = {
    "assets": "Assets", "equity": "StockholdersEquity",
    "current_assets": "AssetsCurrent", "current_liabilities": "LiabilitiesCurrent",
    "cash": "CashAndCashEquivalentsAtCarryingValue",
    "revenue": "RevenueFromContractWithCustomerExcludingAssessedTax",
    "operating_income": "OperatingIncomeLoss", "net_income": "NetIncomeLoss",
    "ocf": "NetCashProvidedByUsedInOperatingActivities",
    "capex": "PaymentsToAcquireProductiveAssets",
    "debt_current": "LongTermDebtAndCapitalLeaseObligationsCurrent",
    "debt_long": "LongTermDebtAndCapitalLeaseObligations",
}
FLOWS = {"revenue", "operating_income", "net_income", "ocf", "capex"}
CUTOFF = "2026-06-30"


def mapping(symbol, year):
    if year == 2018:
        return {m: TAGS[m] for m in ("assets", "equity")}
    tags = TAGS.copy()
    if symbol == "AAL":
        tags["cash"] = "Cash"
    if symbol == "ALK":
        if year < 2022:
            tags["revenue"] = "Revenues"
        tags["capex"] = ("PaymentsToAcquirePropertyPlantAndEquipment" if year < 2024 else
                         "PaymentsForFlightEquipment PaymentsToAcquireOtherProductiveAssets "
                         "PaymentsToAcquireOtherPropertyPlantAndEquipment")
    if symbol == "UAL" or (symbol == "ALK" and year < 2024):
        tags.update(debt_current="LongTermDebtCurrent", debt_long="LongTermDebtNoncurrent")
        if symbol == "UAL" or year == 2023:
            tags["debt_current"] += " FinanceLeaseLiabilityCurrent"
            tags["debt_long"] += " FinanceLeaseLiabilityNoncurrent"
    return tags


def select(entries, year, flow):
    start = f"{year}-01-01" if flow else None
    rows = [t for t in entries if t["form"] in ("10-K", "10-K/A")
            and t["filed"] <= CUTOFF and t["end"] == f"{year}-12-31"
            and t.get("start") == start]
    if not rows:
        raise ValueError("Missing annual USD fact")
    rows.sort(key=lambda t: (t["filed"], t["accn"]))
    last = rows[-1]
    if len({t["val"] for t in rows if t["filed"] == last["filed"]}) != 1:
        raise ValueError("Conflicting values on latest filing date")
    if not isinstance(last["val"], int):
        raise ValueError("Expected whole dollars")
    return last, len(rows), rows[0]["val"]


def transform():
    records = []
    for symbol, cik in ISSUERS.items():
        facts = json.loads((RAW / f"{symbol}.json").read_bytes())["facts"]["us-gaap"]
        for year in range(2018, 2026):
            for metric, tags in mapping(symbol, year).items():
                for tag in tags.split():
                    try:
                        t, n, first = select(facts[tag]["units"]["USD"], year, metric in FLOWS)
                    except (KeyError, ValueError) as exc:
                        raise ValueError((symbol, year, metric, tag)) from exc
                    records.append((symbol, year, metric, tag, t["val"], t.get("start"),
                                    t["end"], t["filed"], t["accn"], t["form"], n, first))
    frame = pd.DataFrame(records, columns="ticker fy metric tag usd period_start period_end filed accession form candidates first_usd".split())
    if frame.duplicated(["ticker", "fy", "metric", "tag"]).any():
        raise ValueError("Duplicate component")
    totals = frame.groupby(["ticker", "fy", "metric"]).usd.sum().unstack()
    panel = totals.loc[totals.index.get_level_values("fy") >= 2019]
    if panel.shape != (42, 12) or panel.isna().any().any():
        raise ValueError("Incomplete panel")
    if (panel[["assets", "revenue", "current_liabilities"]] <= 0).any().any() or (panel.capex < 0).any():
        raise ValueError("Review signs and scale")
    controls = pd.read_csv("data/controls.csv").set_index("ticker")
    actual = panel.xs(2025, level="fy")[controls.columns]
    pd.testing.assert_frame_equal(actual.rename_axis(columns=None), controls.sort_index() * 1000000, check_dtype=False)
    return frame.sort_values(["ticker", "fy", "metric", "tag"])
