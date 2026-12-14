# 07_your_company.py - value any company from a CSV of its numbers
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import valuation as v

# Use the CSV file named after the program, or Harbor Lane
csvs = [a for a in sys.argv[1:] if a.endswith(".csv")]
path = csvs[0] if csvs else v.DATA / "harbor_lane.csv"
d = v.load_csv(path)
y0, y1 = d["years"]
print(d["company"])

r = v.ratios(d, y1, y0)
pct = ["Operating margin", "ROE", "ROIC", "Revenue growth",
       "FCF yield"]
times = ["Current ratio", "Net debt/EBITDA", "Interest coverage",
         "P/E", "EV/EBITDA"]
print("\nSelected ratios")
for k in pct + times:
    s = f"{r[k]:.1%}" if k in pct else f"{r[k]:.2f}"
    print(f"  {k:<20}{s:>8}")

table, fv, ke = v.fair_value_summary(d)
print(f"\nCost of equity: {ke:.1%}")
print(table.to_string(formatters={"Value": "${:.2f}".format,
                                  "vs price": "{:+.0%}".format}))
p = v.per_share(d, y1, y0)
g = v.reverse_dcf(d["price"], p["fcfps"], ke)
mos = v.margin_of_safety(fv, d["price"])
print(f"\nMedian fair value: ${fv:.2f}   price: ${d['price']:.2f}")
print(f"Margin of safety: {mos:.0%}")
print(f"Growth implied by the price (reverse DCF): {g:.1%}")
