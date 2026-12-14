# Financial Ratios Made Simple: Python Valuation Examples

The Python code for **Part IV, "Valuation with Python"**, of the book
*Financial Ratios Made Simple* by AG Investing Academy.

Every example in the book is here as a script you can run, together with the
output it prints, so you can check your results against the book page by page.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/goncuahm/financial-ratios-python/blob/main/notebooks/valuation_examples.ipynb)

## What is inside

| File | Book chapter | What it does |
|---|---|---|
| `valuation.py` | all | The formulas from the book as short, commented functions |
| `examples/01_python_basics.py` | Getting Started with Python | Variables, loops, functions, present and future value |
| `examples/02_ratios.py` | Ratios in Python | Brightway Coffee's statements, cash flow and 21 key ratios |
| `examples/03_discount_rate.py` | The Discount Rate in Python | CAPM cost of equity, cost of debt and WACC |
| `examples/04_dcf.py` | DCF in Python | 10-year DCF table, sensitivity table, reverse DCF, chart |
| `examples/05_fair_value.py` | Every Model at Once | DCF, Graham, peers, DDM, EPV, Graham number, median, margin of safety |
| `examples/06_monte_carlo.py` | Monte Carlo Valuation | 10,000 DCFs with uncertain inputs: a range instead of one number |
| `examples/07_your_company.py` | Valuing Your Own Company | Full analysis of any company typed into a CSV file |
| `examples/08_live_data_yfinance.py` | Valuing Your Own Company | Optional: ratios and DCF from free Yahoo Finance data |
| `examples/09_theme_portfolio.py` | Screening a Theme in Python | Knock-out filters, pillar scores and an equal-weight portfolio |
| `data/` | | Brightway Coffee (fictional), Harbor Lane Tools (fictional), a blank company template, the energy screening universe (fictional) |
| `outputs/` | | The output of every script, exactly as printed in the book (the charts are saved here when you run the programs) |
| `notebooks/valuation_examples.ipynb` | | All examples in one notebook, ready for Google Colab |

## How to run

**Easiest: Google Colab (nothing to install).** Click the *Open in Colab* button
above, then choose *Runtime > Run all*.

**On your own computer.**

1. Install Python 3.10 or newer from <https://www.python.org> (tick *Add Python to PATH* on Windows).
2. Download this repository: the green **Code** button, then **Download ZIP**, and unzip it.
3. Open a terminal in the unzipped folder and run (on a Mac type `pip3` and
   `python3`; on Windows, if `python` is not found, type `py`):

```bash
pip install -r requirements.txt
python examples/04_dcf.py
```

The programs find their data files themselves, so you can run them from any
folder or with the Run button of an editor such as VS Code.

## Value your own company

Copy `data/company_template.csv`, type in two years of numbers from the
company's annual report (10-K), save it, and run:

```bash
python examples/07_your_company.py data/my_company.csv
```

## Important

All companies in `data/` are **fictional** and were created for teaching. The code
is for **education only** and is not investment advice or a recommendation to buy or
sell any security. Valuation models are only as good as their inputs; check every
number against the company's own reports.

## Companion app

The **AG Stock Market Analyzer** runs the same ratios and models for up to 50 US
stocks in your browser: <https://aginvestingacademy.gumroad.com/l/stock-market-analyzer>

## License

MIT License. See `LICENSE`.
