# Market Pulse: a yfinance + Streamlit dashboard

An interactive dashboard for exploring stocks, indices, ETFs, crypto, commodities and the US dollar against
the rupee. It downloads data from Yahoo Finance with [`yfinance`](https://pypi.org/project/yfinance/).

**Live app: [market-pulse-swastika.streamlit.app](https://market-pulse-swastika.streamlit.app)**

![Watchlist section](docs/screenshots/1_watchlist.png)

## Run it

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```

**Mac or Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Then open http://localhost:8501.

**Google Colab:** upload `Market_Pulse_Colab.ipynb` to [Colab](https://colab.research.google.com) and choose
**Runtime > Run all**. The notebook creates every file it needs.

## Sections

- **Watchlist**: a plain-English summary, a comparison chart and a table with a trend line for each instrument.
- **Chart**: candlestick, OHLC, line or area chart with moving averages, Bollinger Bands, volume, RSI and MACD.
- **Risk**: risk against return, correlation, drawdowns, return distribution, rolling volatility and monthly returns.
- **Company**: valuation, profitability, income statement and dividends.
- **Portfolio**: enter your holdings to see their value, profit or loss and performance against the Nifty 50 or
  S&P 500, in rupees or dollars.
- **Downloads**: the price table, with CSV downloads.

## Choosing what to see

- **At the top of the page:** start from a ready-made list (by market or sector), add or remove instruments, and pick a period.
- **In the sidebar:** add any other Yahoo Finance symbol, switch to weekly or monthly points, change the chart
  settings, or set highlight rules for return, volatility and Sharpe ratio.

## Files

| File | Purpose |
|------|---------|
| `app.py` | The Streamlit app: page layout and six sections |
| `data.py` | Downloads from Yahoo Finance, with caching |
| `analytics.py` | Indicators and risk and return calculations |
| `portfolio.py` | Values holdings in one currency and compares them with a benchmark |
| `config.py` | Ticker list, periods and other settings |
| `Market_Pulse_Colab.ipynb` | The whole app in one Google Colab notebook |
| `tests/` | Checks for the portfolio calculations (`python -m pytest`) |
| `docs/Market_Pulse_Dashboard.pdf` | User guide |
| `docs/Market_Pulse_Business_Report.pdf` | Report on how the tracked markets did in 2026 |
| `docs/report/` | Data, charts and scripts behind the report |

## Rebuild the documents

```bash
pip install -r docs/requirements.txt
python docs/report/collect.py
python docs/report/charts.py
python docs/report/make_report.py
```

For the user guide, start the app, then run `python docs/capture_screenshots.py` (needs Google Chrome) and
`python docs/make_pdf.py`.

## Limits

Yahoo Finance data can be delayed, incomplete or temporarily unavailable. This project is for learning and
research, not investment advice.
