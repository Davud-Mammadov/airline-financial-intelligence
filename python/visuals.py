"""Render the research plates and briefing from SQL exports only."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import pandas as pd

plt.rcParams.update({"svg.hashsalt": "aviation", "svg.fonttype": "path"})
OUT = Path("visuals")
NAVY, INK, MUTED = "#0a2138", "#17354b", "#4c6678"
TEAL, MINT, RED = "#007970", "#79e1ce", "#ac403e"
WHITE, PALE, RULE = "#ffffff", "#eff5f6", "#cfdee3"
B = 1e9


def canvas(height, bg=WHITE):
    global fig, ax
    fig = plt.figure(figsize=(12, height/100), dpi=100, facecolor=bg)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1200), ylim=(height, 0))
    ax.axis("off")


def label(x, y, value, size=19, color=INK, bold=False, align="left", family="DejaVu Sans"):
    ax.text(x, y, value, fontsize=size*.72, color=color, ha=align, va="center",
            weight="bold" if bold else "normal", family=family, parse_math=False)


def box(x, y, w, h, color):
    ax.add_patch(Rectangle((x, y), w, h, color=color, lw=0, zorder=0))


def rule(y, x=46, end=1154, color=RULE):
    ax.plot([x, end], [y, y], lw=1, c=color, zorder=1)


def save(name, png=False):
    fig.canvas.draw()
    bounds = [t.get_window_extent() for t in ax.texts]
    for i, a in enumerate(bounds):
        if a.x0 < 0 or a.x1 > 1201 or a.y0 < 0 or a.y1 > fig.bbox.height+1:
            raise ValueError((name, ax.texts[i].get_text()))
        for j, b in enumerate(bounds[:i]):
            if a.overlaps(b):
                raise ValueError((name, ax.texts[i].get_text(), ax.texts[j].get_text()))
    fig.savefig(OUT / f"{name}.svg", metadata={"Date": None, "Creator": "Matplotlib"})
    if png:
        fig.savefig(OUT / f"{name}.png", dpi=250, metadata={"Software": "Matplotlib"})
    plt.close(fig)


def heading(number, title, sub, height=500):
    canvas(height)
    box(0, 0, 1200, 6, TEAL)
    label(46, 39, "AIRLINES     /     FINANCIAL RESEARCH", 16, TEAL, True)
    label(1154, 39, number, 16, MUTED, True, "right")
    label(46, 89, title, 35, NAVY, True)
    label(46, 133, sub, 20, MUTED)
    rule(164)


def footer(y, text):
    rule(y-29)
    label(46, y, text, 16, MUTED)
    label(1154, y, "SEC   /   FORM 10-K", 15, TEAL, True, "right")


def cover(g):
    canvas(470, NAVY)
    label(48, 47, "04     /     TRANSPORTATION     +     U.S. AIRLINES", 18, MINT, True)
    label(1150, 47, "FY 2019   —   2025", 18, WHITE, True, "right")
    rule(84, color="#345067")
    label(46, 156, "Airline Financial Intelligence", 62, WHITE, True, family="DejaVu Serif")
    label(49, 228, "Performance, Cash Flow & Financial Resilience", 30, MINT)
    label(50, 315, "SIX LISTED GROUPS", 16, MINT, True)
    label(49, 352, "DAL   /   UAL   /   AAL   /   LUV   /   JBLU   /   ALK", 20, WHITE)
    xs = [694+i*74 for i in range(7)]
    ys = 384-g.recovery*.77
    ax.plot(xs, ys, color=MINT, lw=2.4, marker="o", ms=6, mfc=NAVY, mew=2)
    label(695, 287, "REVENUE   /   2019 = 100", 14, WHITE, True)
    label(1139, 350, f"{g.iloc[-1].recovery:.1f}", 28, MINT, True, "right")
    rule(399, color="#345067")
    label(49, 434, "Python     /     Pandas     /     Microsoft SQL Server     /     T-SQL     /     REST API", 19, WHITE)
    save("cover", True)


def architecture():
    heading("METHOD   /   01", "From filing to financial benchmark",
            "One annual observation per issuer and measure, with a traceable path back to the filing.", 615)
    steps = [
        ("01", "SEC EDGAR API", "Request consolidated Company Facts by CIK", "Requests  /  HTTPS"),
        ("02", "Raw JSON", "Cache unmodified responses for replay", "6 issuer files"),
        ("03", "Python", "Resolve annual periods, tags and filing dates", "USD components"),
        ("04", "Pandas", "Check keys, signs, coverage and 10-K controls", "Validated rows"),
        ("05", "SQL Server", "Load issuers and facts in one transaction", "PyODBC"),
        ("06", "T-SQL analysis", "Calculate ratios, recovery and peer ranks", "4 verified CSVs"),
        ("07", "Reporting", "Publish charts and the executive briefing", "SVG  /  PNG  /  MD")]
    ax.plot([70, 70], [199, 529], color=RULE, lw=2, zorder=1)
    for i, (n, tech, task, out) in enumerate(steps):
        y = 199+55*i
        ax.scatter(70, y, s=680, c=TEAL if i in (0, 6) else NAVY, zorder=2)
        label(70, y, n, 16, WHITE, True, "center")
        label(118, y, tech, 21, NAVY, True)
        label(367, y, task, 20)
        label(1152, y, out, 18, TEAL, True, "right")
    footer(586, "Control point   /   Compare each CSV with its SQL result before replacing the prior export.")
    save("pipeline", True)
    heading("METHOD   /   02", "Two tables preserve the evidence",
            "The component key allows several reported items to feed one measure without losing their origin.", 529)
    for x, width, title, fields in [
        (46, 337, "dbo.Issuer", ["PK    ticker", "UQ    cik"]),
        (553, 601, "dbo.Fact", ["PK, FK    ticker", "PK          fy, metric, tag", "             usd, first_usd, candidates",
                                "             period_start, period_end", "             filed, accession, form"])]:
        box(x, 193, width, 52, NAVY)
        label(x+20, 219, title, 22, WHITE, True)
        for i, field in enumerate(fields):
            box(x, 245+i*41, width, 41, PALE if i%2==0 else "#f9fbfc")
            label(x+20, 265+i*41, field, 19, INK, family="DejaVu Sans Mono")
    rule(265, 383, 553, TEAL)
    label(398, 242, "1", 20, TEAL, True)
    label(535, 242, "N", 20, TEAL, True, "right")
    label(48, 376, "6 issuers", 22, TEAL, True)
    label(48, 413, "Join on ticker", 20, MUTED)
    footer(501, "Views   /   Annual   →   Metrics   →   Benchmark, Portfolio and Milestones")
    save("er_diagram")


def dashboard(g, latest):
    canvas(1250, NAVY)
    label(45, 46, "EXECUTIVE BRIEF     /     FY 2025", 18, MINT, True)
    label(1154, 46, "U.S. AIRLINES      •      06 ISSUERS", 17, WHITE, True, "right")
    label(43, 106, "Revenue recovered. Margins still lag.", 45, WHITE, True, family="DejaVu Serif")
    rule(158, color="#38536b")
    end, start = g.iloc[-1], g.iloc[0]
    for i, (name, fmt, col) in enumerate([
        ("REVENUE", "${:.1f}bn", "revenue"), ("OPERATING MARGIN", "{:.2f}%", "op_margin"),
        ("FREE CASH FLOW", "${:.2f}bn", "fcf"), ("POSITIVE FCF", "{:.0f} of 6", "positive_fcf")]):
        x = 46+284*i
        unit = B if col in ("revenue", "fcf") else 1
        label(x, 198, name, 17, MINT, True)
        label(x, 249, fmt.format(end[col]/unit), 39, WHITE, True)
        label(x, 296, "2019    "+fmt.format(start[col]/unit), 18, "#c8d8e1")
    box(0, 339, 1200, 575, WHITE)
    label(46, 382, "Operating margin and cash generation", 27, NAVY, True)
    label(1154, 382, "FY 2025    /    USD billions", 18, MUTED, False, "right")
    for x, h in zip([46, 290, 527, 677, 823, 986, 1149],
                    ["Issuer", "Revenue", "Op. margin", "OCF", "Capex", "FCF", "Debt / assets"]):
        label(x, 443, h, 18, MUTED, True, "left" if x==46 else "right")
    rule(467)
    for i, r in enumerate(latest.itertuples()):
        y = 502+56*i
        if i%2 == 0:
            box(41, y-26, 1118, 52, PALE)
        label(49, y, r.ticker, 22, NAVY, True)
        box(362+min(0, r.op_margin)*8, y-8, abs(r.op_margin)*8, 16, TEAL if r.op_margin>0 else RED)
        ax.plot([362, 362], [y-13, y+13], c=MUTED, lw=.8)
        for x, v in zip([290, 527, 677, 823, 986, 1149], [r.revenue/B, r.op_margin, r.ocf/B, r.capex/B, r.fcf/B, r.debt_assets]):
            c = RED if v<0 else TEAL if x==986 else INK
            label(x, y, f"{v:.2f}" + ("%" if x in (527, 1149) else ""), 21, c, x==986, "right")
    rule(821)
    label(46, 863, "FCF = operating cash flow less reported capital spending. Debt includes identified finance leases.", 18, MUTED)
    label(46, 955, "Group trend", 23, WHITE, True)
    for i, (key, title) in enumerate([("revenue", "Revenue ($bn)"), ("op_margin", "Op. margin"), ("fcf", "FCF ($bn)")]):
        y = 1004+i*40
        label(46, y, title, 19, MINT, True)
        for j, row in enumerate(g.itertuples()):
            x = 309+139*j
            if i == 0:
                label(x, 955, row.fy, 18, MINT, True, "right")
            v = getattr(row, key)
            label(x, y, f"{v:.1f}%" if i==1 else f"{v/B:.2f}", 20, WHITE, j==6, "right")
    rule(1120, color="#38536b")
    label(46, 1172, "2022", 21, MINT, True)
    label(160, 1172, "All six groups exceeded 2019 revenue. None regained its 2019 operating margin by 2025.", 20, WHITE)
    label(46, 1213, "2025", 21, MINT, True)
    label(160, 1213, "Delta and United alone generated positive FCF. Review fleet commitments against cash flow.", 20, WHITE)
    save("dashboard", True)

def history(d, col, n, title, sub, note):
    heading(n, title, sub, 603)
    table = d.pivot(index="ticker", columns="fy", values=col).sort_values(2025, ascending=False)
    for i, (ticker, row) in enumerate(table.iterrows()):
        y = 240+53*i
        label(47, y, ticker, 20, NAVY, True)
        for j, (year, val) in enumerate(row.items()):
            x = 226+142*j
            if i == 0:
                label(x, 193, year, 18, MUTED, True, "center")
            delta = val-100 if col=="recovery" else val/B
            scale = 65 if col=="recovery" else 6
            shade = min(1, abs(delta)/scale)
            cmap = plt.cm.GnBu if delta>=0 else plt.cm.Reds
            color = cmap(.08+.83*shade)
            box(x-68, y-24, 136, 48, color)
            label(x, y, f"{val:.1f}" if col=="recovery" else f"{delta:.2f}",
                  20, WHITE if shade>.72 else NAVY, j==6, "center")
    footer(573, note)
    save(col)


def margins(d, latest):
    heading("02   /   PROFITABILITY", "Every carrier ended below its 2019 margin",
            "Operating income as a share of revenue   /   %     •     Open circle = 2019     •     Solid circle = 2025", 582)
    pos = lambda v: 410+43*v
    for t in [-5, 0, 5, 10, 15]:
        x = pos(t)
        ax.plot([x, x], [211, 503], c=RULE if t else MUTED, lw=1)
        label(x, 190, f"{t}%", 17, MUTED, False, "center")
    base = d.query("fy==2019").set_index("ticker")
    for i, r in enumerate(latest.itertuples()):
        a, b, y = base.loc[r.ticker, "op_margin"], r.op_margin, 232+i*51
        label(47, y, r.ticker, 20, NAVY, True)
        rule(y, pos(b), pos(a), MUTED)
        ax.scatter([pos(a), pos(b)], [y, y], s=120, color=[WHITE, TEAL if b>=0 else RED],
                   edgecolors=[MUTED, TEAL if b>=0 else RED], lw=1.6, zorder=3)
        label(pos(b)-17, y, f"{b:.1f}", 19, NAVY, True, "right")
        label(pos(a)+17, y, f"{a:.1f}", 19, MUTED)
    footer(550, "Sorted by 2025 operating margin. United had the smallest gap to its own baseline.")
    save("margins", True)


def bars(latest, col, n, title, sub, note, scale, zero, unit, suffix, extra, extra_label):
    heading(n, title, sub, 580)
    label(1149, 193, extra_label, 17, MUTED, True, "right")
    ax.plot([zero, zero], [205, 503], lw=1, color=MUTED)
    label(zero, 191, "0", 16, MUTED, False, "center")
    for i, (_, r) in enumerate(latest.sort_values(col, ascending=False).iterrows()):
        y = 231+i*51
        v = r[col]/unit
        label(47, y, r.ticker, 20, NAVY, True)
        box(zero+min(0, v)*scale, y-11, abs(v)*scale, 22, TEAL if v>=0 else RED)
        label(zero+v*scale+(13 if v>=0 else -13), y, (f"{v:.3f}" if col=="current_ratio" else f"{v:.2f}")+suffix, 19, INK, True,
              "left" if v>=0 else "right")
        label(1149, y, extra(r), 20, INK, False, "right")
    footer(550, note)
    save(col)


def briefing(g, latest, milestones):
    r = g.iloc[-1]
    winners = " and ".join(latest.loc[latest.fcf>0, "ticker"])
    text = f"""# Finance committee brief | FY 2025

**Decision under review** — How much confidence should the fleet plan place in higher sales?

Across six issuers, revenue reached USD {r.revenue/B:.3f}bn, {r.recovery-100:.1f}% above 2019 in nominal terms.
Operating margin was {r.op_margin:.2f}% against {g.iloc[0].op_margin:.2f}% in 2019.
Operating cash flow of USD {r.ocf/B:.3f}bn funded USD {r.capex/B:.3f}bn of reported capital spending,
leaving USD {r.fcf/B:.3f}bn. Only {winners} had positive residual cash flow.

![Executive dashboard](../visuals/dashboard.svg)

## Priorities

1. Require a margin bridge by route and cost category before extending capacity.
2. Match fleet payment dates to operating cash and available credit by issuer.
3. Assess maturities alongside ticket liabilities. Cash and current ratios capture different exposures.

## First return to baseline

| Group | Revenue ≥ 2019 | Positive operating income after 2020 | 2025 margin gap (pp) |
|---|---:|---:|---:|
"""
    for m in milestones.itertuples():
        year = int(m.op_positive) if pd.notna(m.op_positive) else "None through 2025"
        text += f"| {m.ticker} | {m.sales_back} | {year} | {m.margin_change_pp:.2f} |\n"
    text += "\n[Source data](results/financials.csv) · [Definitions and scope](../docs/financial_methodology.md)\n"
    Path("reports/executive_summary.md").write_text(text, encoding="utf8", newline="\n")


def render():
    OUT.mkdir(exist_ok=True)
    data = Path("reports/results")
    d = pd.read_csv(data / "financials.csv")
    g = pd.read_csv(data / "group.csv")
    m = pd.read_csv(data / "milestones.csv")
    latest = d.query("fy==2025").sort_values("margin_rank")
    if (len(d)!=42 or len(g)!=7 or len(m)!=6 or not m.sales_back.eq(2022).all()
            or not m.margin_change_pp.lt(0).all() or m.loc[m.margin_change_pp.idxmax(),"ticker"]!="UAL"
            or set(latest.loc[latest.fcf>0,"ticker"])!={"DAL","UAL"}):
        raise ValueError("Review editorial findings for the new panel")
    cover(g)
    architecture()
    dashboard(g, latest)
    history(d, "recovery", "01   /   RECOVERY", "All six cleared the revenue baseline in 2022",
            "Nominal revenue index   /   2019 = 100     •     Red below baseline, teal above",
            "Alaska includes Hawaiian from September 2024. Its reported growth includes a change in scope.")
    margins(d, latest)
    history(d, "net_income", "03   /   EARNINGS", "Net income followed different paths",
            "Annual net income   /   USD billions     •     Red indicates losses, blue indicates profits",
            "Darker shades indicate larger absolute amounts. Color intensity saturates at $6bn.")
    bars(latest, "fcf", "04   /   CASH FLOW", "Two carriers funded capex from operations",
         "FY 2025   /   Free cash flow in USD billions", "Negative values show the gap between operating cash and reported capital expenditures.",
         122, 380, B, "", lambda r: f"{r.ocf/B:.2f}   /   {r.capex/B:.2f}", "OCF / Capex ($bn)")
    bars(latest, "current_ratio", "05   /   LIQUIDITY", "Current liabilities exceeded current assets",
         "FY 2025   /   Current assets per dollar of current liabilities", "Ticket prepayments can create current liabilities. Assess cash obligations separately.",
         870, 165, 1, "×", lambda r: f"{r.working_capital/B:.2f}", "Working capital ($bn)")
    bars(latest, "debt_assets", "06   /   LEVERAGE", "Debt ranged from 17% to 51% of total assets",
         "FY 2025   /   Financial debt including identified finance leases, divided by assets",
         "AAL had negative book equity. Debt to equity is omitted for that observation.",
         13, 165, 1, "%", lambda r: f"{r.equity/B:.2f}", "Equity ($bn)")
    bars(latest, "roa", "07   /   CAPITAL USE", "High asset turnover did not ensure high returns",
         "FY 2025   /   Net income divided by average assets", "Both measures use the mean of opening and closing total assets.",
         62, 460, 1, "%", lambda r: f"{r.asset_turnover:.2f}×", "Asset turnover")
    briefing(g, latest, m)


if __name__ == "__main__":
    render()
