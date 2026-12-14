# 08_live_data_yfinance.py - quick ratios and DCF for a real stock
# Needs internet and the yfinance library (pip install yfinance).
# Yahoo Finance data is free but unofficial: check key numbers
# against the company's 10-K before relying on them.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import yfinance as yf
import valuation as v

args = [a for a in sys.argv[1:] if not a.startswith("-")]
ticker = args[0] if args else "MSFT"
t = yf.Ticker(ticker)
info = t.info
price = info.get("currentPrice") or info["regularMarketPrice"]
shares = info["sharesOutstanding"]
fcf = t.cashflow.loc["Free Cash Flow"].iloc[0]   # latest year
fcfps = fcf / shares

print(f"{info['shortName']} ({ticker})  price ${price:,.2f}")
pe = info.get("trailingPE", float("nan"))
print(f"Trailing P/E:      {pe:.1f}")
print(f"Operating margin:  {info.get('operatingMargins', 0):.1%}")
print(f"Return on equity:  {info.get('returnOnEquity', 0):.1%}")
print(f"Debt/equity:       {info.get('debtToEquity', 0) / 100:.2f}")
print(f"FCF per share:     ${fcfps:,.2f}")
if info.get("financialCurrency") != info.get("currency"):
    print("WARNING: the statements and the price use different"
          " currencies, so per-share figures are not comparable.")
if fcfps <= 0:
    sys.exit("Free cash flow is negative: a DCF gives no answer.")

beta = info.get("beta") or 1.0
ke = v.capm(0.045, beta, 0.05)   # update the risk-free rate!
growth = 0.10                    # YOUR estimate, not a forecast
value = v.dcf(fcfps, growth, ke)
implied = v.reverse_dcf(price, fcfps, ke)
print(f"Cost of equity:    {ke:.1%} (beta {beta:.2f})")
print(f"DCF value at {growth:.0%} growth: ${value:,.2f}")
print(f"Growth implied by today's price: {implied:.1%}")
