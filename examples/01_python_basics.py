# 01_python_basics.py - the ten minutes of Python you need

# Numbers and variables
price = 30.0                # share price in dollars
eps = 1.26                  # earnings per share
pe = price / eps            # the P/E ratio
print("P/E ratio:", round(pe, 1))

# f-strings format numbers neatly
rate = 0.08
print(f"Rate: {rate:.1%}   Price: ${price:,.2f}")

# Future value and present value (Part III)
fv = 100 * (1 + rate) ** 10
pv = 100 / (1 + rate) ** 5
print(f"$100 for 10 years at 8%: ${fv:.2f}")
print(f"$100 in 5 years is worth today: ${pv:.2f}")

# A list and a loop
cash_flows = [5.0, 5.5, 6.0]
total = 0
for year, cf in enumerate(cash_flows, start=1):
    total += cf / (1 + rate) ** year
print(f"Present value of the three cash flows: ${total:.2f}")

# A function: write once, use many times
def gordon(cf_next, r, g):
    """Value of a cash flow growing at g forever."""
    return cf_next / (r - g)

print(f"Gordon value: ${gordon(5, 0.10, 0.02):.2f}")

# A dictionary stores named values
company = {"name": "Brightway", "revenue": 1200, "net_income": 126}
margin = company["net_income"] / company["revenue"]
print(f"{company['name']} net margin: {margin:.1%}")
