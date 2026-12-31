"""Build docs/Market_Pulse_Dashboard.pdf, a short user guide with one screenshot per tab."""
from pathlib import Path

from pdf_theme import H1, PageBreak, build, bullets, mm, para, picture, table

HERE = Path(__file__).resolve().parent
TABS = [
    ("1_overview", "Overview", "Compare the selected instruments and see which ones pass the screener.",
     ["Cards show the last price and the return over the chosen period.",
      "The line chart starts every instrument at 100, so different prices can be compared.",
      "The screener table lists return, volatility, Sharpe ratio and largest fall."]),
    ("2_technicals", "Technicals", "Study one instrument in detail.",
     ["Moving averages (SMA, EMA) smooth the price to show its trend.",
      "RSI runs from 0 to 100. Above 70 is often called overbought and below 30 oversold.",
      "MACD compares a fast and a slow average to show changes in momentum."]),
    ("3_risk", "Risk & Returns", "See how much risk came with each return.",
     ["Volatility measures how much returns vary. Higher means a bumpier ride.",
      "Correlation shows which instruments move together.", "Drawdown is the fall from the highest price so far."]),
    ("4_fundamentals", "Fundamentals", "Compare company size, valuation and profitability.",
     ["Includes market cap, P/E, price to book, margins and return on equity.",
      "The deep dive shows the annual income statement and dividend history.",
      "Indices, crypto and currencies have few or no fundamentals."]),
    ("5_data", "Data", "Check and download the numbers behind the charts.",
     ["Choose close, open, high, low or volume.", "Download the prices or the screener table as CSV files."]),
    ("6_portfolio", "Portfolio", "Enter your holdings and compare them with the Nifty 50 or S&amp;P 500.",
     ["Mix Indian and US stocks, ETFs and crypto, and see the total in rupees or dollars.",
      "See profit or loss, the weight of each holding and the largest fall over the period.",
      "Holdings are not saved. The table resets when the page is reloaded."]),
]
story = [
    para("Getting started", H1),
    para("Install the packages with <b>pip install -r requirements.txt</b>, start the app with <b>streamlit run app.py</b>, "
         "then open http://localhost:8501."),
    para("Sidebar filters", H1),
    table([["Section", "What it controls"], ["1. Universe", "Markets, sectors, tickers and any extra Yahoo Finance symbols"],
           ["2. Time", "A preset or custom date range, with daily, weekly or monthly bars"],
           ["3. Chart", "Price field, chart type, rebasing to 100, log scale and indicators"],
           ["4. Screener", "Limits for return, volatility and Sharpe ratio, plus the risk-free rate"]], [1, 3.4], 9),
]
for shot, title, intro, points in TABS:
    story += [PageBreak(), para(title.replace("&", "&amp;"), H1), para(intro), *bullets(points),
              picture(HERE / "screenshots" / f"{shot}.png", f"The {title.replace('&', '&amp;')} tab.", 175 * mm)]
build(HERE / "Market_Pulse_Dashboard.pdf", "Market Pulse Dashboard", ["User guide", "Built with Python, Streamlit and yfinance"], story)
