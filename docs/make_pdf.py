"""Build docs/Market_Pulse_Dashboard.pdf, a short user guide with one screenshot per section."""
from pathlib import Path

from pdf_theme import H1, PageBreak, build, bullets, mm, para, picture, table

HERE = Path(__file__).resolve().parent
SECTIONS = [
    ("1_watchlist", "Watchlist", "See how the selected instruments did at a glance.",
     ["What happened sums up the period in plain English.",
      "The chart starts every instrument at 100, so different prices can be compared.",
      "The table shows a trend line, return, volatility, Sharpe ratio and largest fall for each one."]),
    ("2_chart", "Chart", "Study one instrument in detail.",
     ["Moving averages (SMA, EMA) smooth the price to show its trend.",
      "MACD compares a fast and a slow average to show changes in momentum.",
      "RSI runs from 0 to 100. Above 70 is often called overbought and below 30 oversold."]),
    ("3_risk", "Risk", "See how much risk came with each return.",
     ["Volatility measures how much returns vary. Higher means a bumpier ride.",
      "Correlation shows which instruments move together.", "Drawdown is the fall from the highest price so far."]),
    ("4_company", "Company", "Compare company size, valuation and profitability.",
     ["Includes market cap, P/E, price to book, margins and return on equity.",
      "The deep dive shows the annual income statement and dividend history.",
      "Indices, crypto and currencies have few or no company figures."]),
    ("5_portfolio", "Portfolio", "Enter your holdings and compare them with the Nifty 50 or S&amp;P 500.",
     ["Mix Indian and US stocks, ETFs and crypto, and see the total in rupees or dollars.",
      "See profit or loss, the weight of each holding and the largest fall over the period.",
      "Holdings are not saved. The table resets when the page is reloaded."]),
    ("6_downloads", "Downloads", "Check and download the numbers behind the charts.",
     ["Choose close, open, high, low or volume.", "Download the prices or the summary table as CSV files."]),
]
story = [
    para("Getting started", H1),
    para("Install the packages with <b>pip install -r requirements.txt</b>, start the app with <b>streamlit run app.py</b>, "
         "then open http://localhost:8501."),
    para("Choosing what to see", H1),
    table([["Where", "What it does"], ["Start from a list", "Loads a ready-made list for a market or sector"],
           ["Stocks and markets", "Adds or removes single instruments"],
           ["Period", "Sets the dates, from one month to ten years, or your own range"],
           ["Sidebar: Chart settings", "Price, chart style, indicators and scale"],
           ["Sidebar: Highlight rules", "Ticks the instruments that meet your limits for return, volatility and Sharpe ratio"]], [1, 2.6], 9),
]
for shot, title, intro, points in SECTIONS:
    story += [PageBreak(), para(title, H1), para(intro), *bullets(points),
              picture(HERE / "screenshots" / f"{shot}.png", f"The {title} section.", 175 * mm)]
build(HERE / "Market_Pulse_Dashboard.pdf", "Market Pulse Dashboard", ["User guide", "Built with Python, Streamlit and yfinance"], story)
