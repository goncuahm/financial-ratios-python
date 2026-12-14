# 06_monte_carlo.py - a range of values instead of one number
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import matplotlib.pyplot as plt
import valuation as v

d = v.load_company("brightway")
p, price = v.per_share(d), d["price"]

rng = np.random.default_rng(42)      # fixed seed: same result
n = 10_000
growth = rng.normal(0.12, 0.04, n)   # 12% +/- 4 points
rate = rng.normal(0.105, 0.01, n)    # 10.5% +/- 1 point
term = rng.uniform(0.02, 0.03, n)    # 2% to 3%
rate = np.maximum(rate, term + 0.03) # keep r well above g

values = np.array([v.dcf(p["fcfps"], g, r, t)
                   for g, r, t in zip(growth, rate, term)])

print(f"Simulations: {n:,}")
for q in (5, 25, 50, 75, 95):
    x = np.percentile(values, q)
    print(f"  {q:>2}th percentile: ${x:6.2f}")
print(f"Mean value: ${values.mean():.2f}")
above = (values > price).mean()
print(f"Chance the value is above ${price:.0f}: {above:.1%}")
print(f"Chance the value is below $15: {(values < 15).mean():.1%}")

fig, ax = plt.subplots(figsize=(6, 3.2))
ax.hist(values, bins=60, color="#16325C", edgecolor="white",
        linewidth=0.3)                 # a histogram: 60 buckets
ax.axvline(price, color="#0E7C7B", ls="--")
ax.text(price + 0.5, ax.get_ylim()[1] * 0.9, f"Price ${price:.0f}",
        color="#0E7C7B")
ax.set_xlim(0, np.percentile(values, 99.9))
ax.set_xlabel("DCF value per share ($)")
ax.set_ylabel("Number of simulations")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(v.OUT / "monte_carlo.png", dpi=200)
