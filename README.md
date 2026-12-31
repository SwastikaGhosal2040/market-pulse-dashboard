# Market Pulse: a yfinance + Streamlit dashboard

An interactive market dashboard that downloads data from Yahoo Finance through the
[`yfinance`](https://pypi.org/project/yfinance/) package. Follow Indian and global markets, and see how your own
portfolio compares with the Nifty 50 or S&P 500.

**Live app: [market-pulse-swastika.streamlit.app](https://market-pulse-swastika.streamlit.app)**

![Watchlist section](docs/screenshots/1_watchlist.png)

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Mac or Linux
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501. To use Google Colab instead,
open the [Market Pulse notebook in Colab](https://colab.research.google.com/drive/1ydnX9nIRpCqtAYs9veaVespb36pDVTbp) and choose
**Runtime > Run all**.

## Files

| File | Purpose |
|------|---------|
| `app.py` | Streamlit app: filters and the six tabs |
| `data.py` | All Yahoo Finance downloads, cached and retried when a ticker is skipped |
| `analytics.py` | Indicators (SMA, EMA, Bollinger, RSI, MACD), risk and return metrics, and portfolio calculations |
| `branding.py` | App name, tagline, colours and logo paths (edit here to change them everywhere) |
| `assets/` | Logos (light for dark backgrounds, dark for white) |
| `config.py` | Ticker list, periods and intervals |
| `requirements.txt` | Python packages |
| `.streamlit/config.toml` | Theme |
| `docs/tests/` | Checks for the portfolio and download code (`python -m pytest`) |
| `docs/Market_Pulse_Colab.ipynb` | The whole app in one Google Colab notebook |
| `docs/capture_screenshots.py` | Takes a screenshot of each tab (Playwright + Chrome) |
| `docs/make_pdf.py` | Builds the user guide, `docs/Market_Pulse_Dashboard.pdf` |
| `docs/report/` | Builds `docs/Market_Pulse_Business_Report.pdf`: run `collect.py`, `charts.py`, then `make_report.py` |

The scripts in `docs/` need the extra packages in `docs/requirements.txt`.

## Filters

1. **Universe**: ready-made lists by market or sector, single instruments, or any other Yahoo Finance symbol.
2. **Time**: one-click periods (1M to 10Y, YTD) or custom dates, with daily, weekly or monthly points.
3. **Chart settings**: price field, chart style, indicators, start every line at 100, log scale.
4. **Highlight rules**: return range, highest volatility, lowest Sharpe ratio, risk-free rate.

## Tabs

- **Watchlist**: plain-English summary, comparison chart and a table with trend lines.
- **Chart**: price chart with moving averages and Bollinger Bands, plus volume, RSI and MACD panels.
- **Risk**: risk against return, correlation, drawdowns, return distribution, rolling volatility, monthly returns.
- **Company**: valuation, metric comparison, annual income statement, dividend history.
- **Portfolio**: value, profit or loss and weight of your holdings, compared with the Nifty 50 or S&P 500.
- **Downloads**: price table with CSV downloads.

Data comes from Yahoo Finance and is meant for learning and research, not investment advice.
