# 03_discount_rate.py - CAPM and WACC
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import valuation as v

d = v.load_company("brightway")
m = d["market"]
i = d["income_statement"]["2026"]
b, b0 = d["balance_sheet"]["2026"], d["balance_sheet"]["2025"]

ke = v.capm(m["risk_free"], m["beta"], m["equity_risk_premium"])
kd = i["interest"] / ((b["debt"] + b0["debt"]) / 2)
tax = i["tax"] / i["ebt"]
equity = d["price"] * d["shares"]          # market value
debt = b["debt"]
w = v.wacc(equity, debt, ke, kd, tax)

print(f"Cost of equity (CAPM): {ke:.2%}")
print(f"Cost of debt: {kd:.2%}  after tax: {kd * (1 - tax):.2%}")
print(f"Weights: equity {equity / (equity + debt):.1%}, "
      f"debt {debt / (equity + debt):.1%}")
print(f"WACC: {w:.2%}")

# How the cost of equity changes with beta
for beta in (0.7, 1.0, 1.1, 1.5):
    ke_b = v.capm(m["risk_free"], beta, m["equity_risk_premium"])
    print(f"  beta {beta:.1f} -> cost of equity {ke_b:.2%}")
