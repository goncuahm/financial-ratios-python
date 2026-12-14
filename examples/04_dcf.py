# 04_dcf.py - discounted cash flow, sensitivity, reverse DCF
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd
import matplotlib.pyplot as plt
import valuation as v

d = v.load_company("brightway")
m, p, price = d["market"], v.per_share(d), d["price"]
ke = v.capm(m["risk_free"], m["beta"], m["equity_risk_premium"])

value, table, parts = v.dcf(p["fcfps"], m["growth"], ke,
                            m["terminal_growth"], table=True)
print(table.to_string(index=False, formatters={
    "Growth": "{:.1%}".format, "FCF/share": "${:.3f}".format,
    "PV": "${:.3f}".format}))
for k, x in parts.items():
    print(f"{k:<22}${x:.2f}")
print(f"DCF value per share   ${value:.2f}  (price ${price:.2f})")

# Sensitivity: discount rate (rows) x growth (columns)
rates, growths = [0.095, 0.105, 0.115], [0.08, 0.12, 0.16]
sens = pd.DataFrame(
    [[v.dcf(p["fcfps"], g, r) for g in growths] for r in rates],
    index=[f"{r:.1%}" for r in rates],
    columns=[f"g={g:.0%}" for g in growths])
print("\nSensitivity ($ per share)")
print(sens.round(2))

# Reverse DCF: what growth does the price imply?
g_implied = v.reverse_dcf(price, p["fcfps"], ke)
print(f"\nGrowth implied by ${price:.0f}: {g_implied:.1%} a year")

# Chart: value at each growth rate, with the price as a line
gs = [x / 100 for x in range(0, 31)]           # 0% to 30%
vals = [v.dcf(p["fcfps"], g, ke) for g in gs]
fig, ax = plt.subplots(figsize=(6, 3.4))       # size in inches
ax.plot([g * 100 for g in gs], vals, color="#16325C", lw=2)
ax.axhline(price, color="#0E7C7B", ls="--")    # horizontal line
ax.text(1, price + 1, f"Price ${price:.0f}", color="#0E7C7B")
ax.axvline(g_implied * 100, color="#888888", ls=":")
ax.text(g_implied * 100 + 0.5, 12, f"{g_implied:.1%} implied")
ax.set_xlabel("FCF growth, years 1-5 (%)")
ax.set_ylabel("DCF value per share ($)")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(v.OUT / "dcf_growth.png", dpi=200)  # save the chart
