"""valuation.py - the formulas from *Financial Ratios Made Simple*.

Every function is short and commented, so you can read it next to
the book. Rates are decimals: 10.5% is written 0.105.
"""
import json
import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent    # the repository folder
DATA = ROOT / "data"                      # input files
OUT = ROOT / "outputs"                    # charts are saved here
OUT.mkdir(exist_ok=True)


# ---------------------------------------------- data
def add_subtotals(d):
    """Add gross profit, EBIT, totals etc. and check the balance."""
    for i in d["income_statement"].values():
        i["gross_profit"] = i["revenue"] - i["cogs"]
        i["ebit"] = i["gross_profit"] - i["sga"] - i["da"]
        i["ebt"] = i["ebit"] - i["interest"]
        i["net_income"] = i["ebt"] - i["tax"]
        i["ebitda"] = i["ebit"] + i["da"]
    for b in d["balance_sheet"].values():
        b["current_assets"] = (b["cash"] + b["receivables"]
                               + b["inventory"] + b["other_ca"])
        b["total_assets"] = (b["current_assets"] + b["ppe"]
                             + b["intangibles"])
        b["current_liabilities"] = (b["payables"] + b["short_debt"]
                                    + b["accrued"])
        b["total_liabilities"] = (b["current_liabilities"]
                                  + b["long_debt"] + b["other_ltl"])
        b["equity"] = b["common_stock"] + b["retained"]
        b["debt"] = b["short_debt"] + b["long_debt"]
        gap = b["total_assets"] - b["total_liabilities"] - b["equity"]
        assert abs(gap) < 0.5, f"unbalanced: assets differ by {gap}"
    return d


def load_company(name="brightway"):
    """Read data/<name>.json and add the subtotals."""
    d = json.loads((DATA / f"{name}.json").read_text())
    return add_subtotals(d)


def cash_flow(d, year="2026", prior="2025"):
    """Rebuild the cash flow statement (indirect method)."""
    i = d["income_statement"][year]
    b, b0 = d["balance_sheet"][year], d["balance_sheet"][prior]
    change = lambda k: b[k] - b0[k]        # change in a balance
    wc = (-change("receivables") - change("inventory")
          - change("other_ca") + change("payables")
          + change("accrued"))             # working capital effect
    ocf = i["net_income"] + i["da"] + wc
    capex = change("ppe") + i["da"]   # PP&E growth + depreciation
    return {"operating_cash_flow": ocf, "capex": capex,
            "free_cash_flow": ocf - capex,
            "working_capital_change": wc}


# ---------------------------------------------- ratios
def ratios(d, year="2026", prior="2025"):
    """The main ratios from Part II, returned as a dictionary."""
    i, i0 = d["income_statement"][year], d["income_statement"][prior]
    b, b0 = d["balance_sheet"][year], d["balance_sheet"][prior]
    avg = lambda k: (b[k] + b0[k]) / 2     # average of two years
    fcf = cash_flow(d, year, prior)["free_cash_flow"]
    n, price = d["shares"], d["price"]
    tax_rate = i["tax"] / i["ebt"]
    ic = lambda x: x["debt"] + x["equity"] - x["cash"]
    eps = i["net_income"] / n
    ev = price * n + b["debt"] - b["cash"]
    return {
        "Gross margin": i["gross_profit"] / i["revenue"],
        "Operating margin": i["ebit"] / i["revenue"],
        "Net margin": i["net_income"] / i["revenue"],
        "ROA": i["net_income"] / avg("total_assets"),
        "ROE": i["net_income"] / avg("equity"),
        "ROIC": i["ebit"] * (1 - tax_rate) / ((ic(b) + ic(b0)) / 2),
        "Current ratio": (b["current_assets"]
                          / b["current_liabilities"]),
        "Quick ratio": ((b["cash"] + b["receivables"])
                        / b["current_liabilities"]),
        "Debt/equity": b["debt"] / b["equity"],
        "Net debt/EBITDA": (b["debt"] - b["cash"]) / i["ebitda"],
        "Interest coverage": i["ebit"] / i["interest"],
        "Asset turnover": i["revenue"] / avg("total_assets"),
        "FCF margin": fcf / i["revenue"],
        "Revenue growth": i["revenue"] / i0["revenue"] - 1,
        "EPS growth": i["net_income"] / i0["net_income"] - 1,
        "EPS": eps,
        "P/E": price / eps,
        "P/B": price / (b["equity"] / n),
        "EV/EBITDA": ev / i["ebitda"],
        "FCF yield": fcf / (price * n),
        "Dividend yield": d["dividends_paid"] / n / price,
    }


def per_share(d, year="2026", prior="2025"):
    """Per-share inputs that the valuation models need."""
    i, b = d["income_statement"][year], d["balance_sheet"][year]
    n = d["shares"]
    fcf = cash_flow(d, year, prior)["free_cash_flow"]
    return {"eps": i["net_income"] / n, "bvps": b["equity"] / n,
            "sps": i["revenue"] / n, "fcfps": fcf / n,
            "dps": d["dividends_paid"] / n}


# ---------------------------------------------- discount rate
def capm(risk_free, beta, equity_risk_premium):
    """Cost of equity = risk-free + beta x equity risk premium."""
    return risk_free + beta * equity_risk_premium


def wacc(equity, debt, cost_of_equity, cost_of_debt, tax_rate):
    """Weighted average cost of capital."""
    v = equity + debt
    return (equity / v * cost_of_equity
            + debt / v * cost_of_debt * (1 - tax_rate))


# ---------------------------------------------- DCF
def dcf(fcf0, growth, rate, terminal_growth=0.025,
        years_high=5, years_fade=5, table=False):
    """Two-stage DCF per share.

    FCF grows at `growth` for `years_high` years; then growth fades
    in a straight line to `terminal_growth` over `years_fade` years.
    A Gordon-growth terminal value is added after the last year.
    """
    rows, fcf, pv_sum = [], fcf0, 0.0
    n = years_high + years_fade
    for t in range(1, n + 1):
        if t <= years_high:
            g = growth
        else:                         # straight-line fade
            step = (t - years_high) / years_fade
            g = growth + (terminal_growth - growth) * step
        fcf *= 1 + g                  # next year's cash flow
        pv = fcf / (1 + rate) ** t    # discounted to today
        pv_sum += pv
        rows.append({"Year": t, "Growth": g,
                     "FCF/share": fcf, "PV": pv})
    terminal = fcf * (1 + terminal_growth)      # Gordon formula
    terminal /= rate - terminal_growth
    pv_terminal = terminal / (1 + rate) ** n
    value = pv_sum + pv_terminal
    if not table:
        return value
    parts = {"PV of years 1-10": pv_sum,
             "Terminal value": terminal,
             "PV of terminal value": pv_terminal}
    return value, pd.DataFrame(rows), parts


def reverse_dcf(price, fcf0, rate, terminal_growth=0.025,
                lo=-0.05, hi=0.50):
    """Growth rate that makes the DCF value equal the price."""
    if fcf0 <= 0:
        return float("nan")    # needs positive free cash flow
    for _ in range(80):               # bisection: halve the range
        mid = (lo + hi) / 2
        if dcf(fcf0, mid, rate, terminal_growth) < price:
            lo = mid
        else:
            hi = mid
    return mid


# ---------------------------------------------- other models
def ddm(dps, growth, rate):
    """Gordon dividend discount model: D1 / (r - g)."""
    return dps * (1 + growth) / (rate - growth)


def graham_formula(eps, growth_pct, aaa_yield_pct):
    """Graham's revised formula: EPS x (8.5 + 2g) x 4.4 / Y."""
    return eps * (8.5 + 2 * growth_pct) * 4.4 / aaa_yield_pct


def graham_number(eps, bvps):
    """sqrt(22.5 x EPS x book value per share)."""
    return math.sqrt(22.5 * eps * bvps)


def epv(eps, rate):
    """Earnings power value: today's earnings forever, no growth."""
    return eps / rate


def peer_value(eps, sps, peer_pe, peer_ps):
    """Average of the P/E-based and P/S-based values."""
    return (eps * peer_pe + sps * peer_ps) / 2


def fair_value_summary(d):
    """Run every model; return a table, the median and the rate."""
    y0, y1 = d.get("years", ("2025", "2026"))
    m, p = d["market"], per_share(d, y1, y0)
    ke = capm(m["risk_free"], m["beta"], m["equity_risk_premium"])
    g = m["growth"]
    div_g = min(g, m["terminal_growth"] + 0.02)  # slower growth
    models = {
        "DCF": dcf(p["fcfps"], g, ke, m["terminal_growth"]),
        "Graham growth formula": graham_formula(
            p["eps"], g * 100, m["aaa_yield"] * 100),
        "Peer multiples": peer_value(
            p["eps"], p["sps"], m["peer_pe"], m["peer_ps"]),
        "Dividend discount": ddm(p["dps"], div_g, ke),
        "Earnings power value": epv(p["eps"], ke),
        "Graham number": graham_number(p["eps"], p["bvps"]),
    }
    core = sorted(models[k] for k in ("DCF", "Graham growth formula",
                                      "Peer multiples",
                                      "Dividend discount"))
    median = (core[1] + core[2]) / 2       # middle two of four
    table = pd.DataFrame({"Value": models}).rename_axis("Model")
    table["vs price"] = table["Value"] / d["price"] - 1
    return table, median, ke


def margin_of_safety(value, price):
    """(Value - price) / value. Negative: price above value."""
    return (value - price) / value


# ---------------------------------------------- screening
def pct_rank(values, v, higher_is_better=True):
    """Share of the others that v beats (ties count half), 0-100."""
    others = len(values) - 1
    if higher_is_better:
        beats = sum(1 for x in values if x < v)
    else:
        beats = sum(1 for x in values if x > v)
    ties = sum(1 for x in values if x == v) - 1
    return 100 * (beats + 0.5 * ties) / others


# ---------------------------------------------- your own company
STATEMENT_ITEMS = {
    "income_statement": ["revenue", "cogs", "sga", "da",
                         "interest", "tax"],
    "balance_sheet": ["cash", "receivables", "inventory", "other_ca",
                      "ppe", "intangibles", "payables", "short_debt",
                      "accrued", "long_debt", "other_ltl",
                      "common_stock", "retained"],
}
MARKET_ITEMS = ["risk_free", "equity_risk_premium", "beta",
                "aaa_yield", "peer_pe", "peer_ps", "growth",
                "terminal_growth"]


def load_csv(path):
    """Read a company from a two-year CSV (see the template)."""
    df = pd.read_csv(path, comment="#", dtype=str).set_index("item")
    y0, y1 = [c for c in df.columns if c != "note"][:2]
    num = lambda k, y=y1: float(df.loc[k, y])
    d = {"company": df.loc["company", y1], "years": (y0, y1),
         "shares": num("shares"), "price": num("price"),
         "dividends_paid": num("dividends_paid"),
         "market": {k: num(k) for k in MARKET_ITEMS}}
    for part, items in STATEMENT_ITEMS.items():
        d[part] = {y: {k: num(k, y) for k in items} for y in (y0, y1)}
    return add_subtotals(d)
