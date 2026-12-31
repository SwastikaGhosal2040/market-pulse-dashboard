# Market Pulse: a yfinance + Streamlit dashboard

An interactive dashboard for exploring stocks, indices, ETFs, crypto, commodities and the US dollar against
the rupee. It downloads data from Yahoo Finance with [`yfinance`](https://pypi.org/project/yfinance/).

![Overview tab](docs/screenshots/1_overview.png)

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

## Tabs

- **Overview**: price cards, comparison chart, screener table and period returns.
- **Technicals**: candlestick, OHLC, line or area chart with moving averages, Bollinger Bands, volume, RSI and MACD.
- **Risk & Returns**: risk against return, correlation, drawdowns, return distribution, rolling volatility and monthly returns.
- **Fundamentals**: valuation, profitability, income statement and dividends.
- **Data**: the price table, with CSV downloads.
- **Portfolio**: enter your holdings to see their value, profit or loss and performance against the Nifty 50 or
  S&P 500, in rupees or dollars.

## Sidebar filters

1. **Universe**: market, sector, tickers and any extra Yahoo Finance symbols.
2. **Time**: preset or custom dates, with daily, weekly or monthly bars.
3. **Chart**: price field, chart type, rebase to 100, log scale and indicators.
4. **Screener**: limits for return, volatility and Sharpe ratio, plus the risk-free rate.

## Files

| File | Purpose |
|------|---------|
| `app.py` | The Streamlit app: sidebar filters and six tabs |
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
