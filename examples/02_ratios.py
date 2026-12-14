# 02_ratios.py - Brightway's statements and ratios
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd
import valuation as v

d = v.load_company("brightway")
inc = pd.DataFrame(d["income_statement"])
print("Income statement ($ millions)")
print(inc.loc[["revenue", "gross_profit", "ebit",
               "net_income", "ebitda"]])

print("\nCash flow 2026 ($ millions)")
for k, x in v.cash_flow(d).items():
    print(f"  {k:<24}{x:>6.0f}")

pct = ["Gross margin", "Operating margin", "Net margin", "ROA",
       "ROE", "ROIC", "FCF margin", "Revenue growth", "EPS growth",
       "FCF yield", "Dividend yield"]
print("\nKey ratios 2026")
for k, x in v.ratios(d).items():
    shown = f"{x:.1%}" if k in pct else f"{x:.2f}"
    print(f"  {k:<20}{shown:>8}")
