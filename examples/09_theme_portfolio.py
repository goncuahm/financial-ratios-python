# 09_theme_portfolio.py - screen a theme and build an equal-weight
# portfolio (the energy-for-AI example from Part VI)
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd
import valuation as v

pd.set_option("display.width", 100)
df = pd.read_csv(v.DATA / "energy_universe.csv", comment="#")

# Step 4: knock-out filters (True = pass)
limit = df["sub_industry"].map(
    lambda s: 5.5 if s == "Regulated utility" else 3.5)
checks = pd.DataFrame({
    "Profitable": df["pe"] > 0,
    "Interest cover >= 2.5x": df["interest_cover"] >= 2.5,
    "Debt within limit": df["net_debt_ebitda"] <= limit,
    "P/E <= 40": df["pe"] <= 40})
for i, row in checks.iterrows():
    failed = [test for test, ok in row.items() if not ok]
    if failed:
        print(f"OUT  {df.loc[i, 'name']:<24}{', '.join(failed)}")
s = df[checks.all(axis=1)].copy()      # keep companies passing all

# Step 5: score each pillar 0-100 against the other survivors
pillars = {"Quality": [("roic", True), ("op_margin", True)],
           "Strength": [("net_debt_ebitda", False),
                        ("interest_cover", True)],
           "Growth": [("eps_growth_5y", True)],
           "Value": [("ev_ebitda", False), ("pe", False)]}

def pillar_score(row, items):
    ranks = [v.pct_rank(list(s[col]), row[col], higher)
             for col, higher in items]
    return sum(ranks) / len(ranks)

for pillar, items in pillars.items():
    s[pillar] = s.apply(pillar_score, axis=1, items=items)
s["Score"] = s[list(pillars)].mean(axis=1)
s = s.sort_values(["Score", "Strength", "Quality"], ascending=False)
print()
cols = ["name", *pillars, "Score"]
print(s[cols].round(1).to_string(index=False))

# Step 6: pick the top 6, at most 2 per sub-industry
picks, count = [], {}
for _, row in s.iterrows():
    sub = row["sub_industry"]
    if len(picks) < 6 and count.get(sub, 0) < 2:
        picks.append(row["name"])
        count[sub] = count.get(sub, 0) + 1

# Step 7: equal weights - split $10,000
budget = 10_000
p = s[s["name"].isin(picks)][["name", "price"]].copy()
p["Weight"] = 1 / len(p)
p["Amount"] = budget * p["Weight"]
p["Shares"] = (p["Amount"] // p["price"]).astype(int)
p["Invested"] = p["Shares"] * p["price"]
print()
print(p.to_string(index=False, formatters={
    "Weight": "{:.1%}".format, "Amount": "${:,.0f}".format,
    "price": "${:,.2f}".format, "Invested": "${:,.2f}".format}))
print(f"Cash left over: ${budget - p['Invested'].sum():,.2f}")
