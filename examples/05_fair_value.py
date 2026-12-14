# 05_fair_value.py - all models, the median and margin of safety
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import matplotlib.pyplot as plt
import valuation as v

d = v.load_company("brightway")
price = d["price"]
table, fv, ke = v.fair_value_summary(d)
print(table.to_string(formatters={"Value": "${:.2f}".format,
                                  "vs price": "{:+.0%}".format}))

print(f"\nMedian fair value (DCF, Graham, peers, DDM): ${fv:.2f}")
print(f"Price ${price:.2f} is {price/fv - 1:.0%} above fair value")
mos = v.margin_of_safety(fv, price)
print(f"Margin of safety at today's price: {mos:.0%}")
for need in (0.15, 0.25, 0.33):
    print(f"Buy below ${fv*(1 - need):.2f} for a {need:.0%} margin")

# Chart: one bar per model, price as a reference line
t = table.sort_values("Value")
fig, ax = plt.subplots(figsize=(6, 3.2))
ax.barh(t.index, t["Value"], color="#16325C", height=0.55)
ax.axvline(price, color="#0E7C7B", ls="--")
ax.text(price + 0.4, -0.45, f"Price ${price:.0f}", color="#0E7C7B")
for y, x in enumerate(t["Value"]):             # label each bar
    ax.text(x + 0.4, y, f"${x:.2f}", va="center", fontsize=8)
ax.set_xlim(0, price * 1.2)
ax.set_xlabel("Value per share ($)")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(v.OUT / "fair_value.png", dpi=200)
