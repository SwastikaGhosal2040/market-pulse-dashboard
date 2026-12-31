"""Portfolio calculations: value holdings in one currency and compare them with a benchmark."""

import numpy as np
import pandas as pd

from analytics import drawdown

FX = "USDINR=X"  # rupees per US dollar


def currency_of(ticker: str) -> str:
    return "INR" if ticker.endswith((".NS", ".BO")) or ticker in ("^NSEI", "^BSESN") else "USD"


def fx_rate(from_currency: str, to_currency: str, usdinr):
    """Multiplier that converts an amount from one currency to the other."""
    if from_currency == to_currency:
        return 1.0
    return usdinr if from_currency == "USD" else 1 / usdinr


def convert(close: pd.DataFrame, base: str) -> pd.DataFrame:
    """Daily prices in the base currency. Closed days carry the last known price forward."""
    filled = close.ffill()
    filled = filled[filled.index.dayofweek < 5]
    usdinr = filled[FX] if FX in filled else None
    return pd.DataFrame({t: filled[t] * fx_rate(currency_of(t), base, usdinr)
                         for t in filled.columns if t != FX}).dropna()


def holdings_table(holdings: pd.DataFrame, close: pd.DataFrame, base: str) -> pd.DataFrame:
    """Value, profit and weight of each holding (needs columns Ticker, Shares, Buy price).

    Cost and value both use the latest exchange rate, so profit shows price changes only.
    """
    last = close.ffill().iloc[-1]
    rows = []
    for h in holdings.itertuples(index=False):
        ticker, shares, buy = h
        rate = fx_rate(currency_of(ticker), base, last.get(FX))
        cost, value = shares * buy * rate, shares * last[ticker] * rate
        rows.append({"Ticker": ticker, "Shares": shares, "Buy price": buy, "Latest price": last[ticker],
                     "Cost": cost, "Value": value, "Profit": value - cost,
                     "Profit %": (value / cost - 1) * 100 if cost else np.nan})
    out = pd.DataFrame(rows)
    out["Weight %"] = out["Value"] / out["Value"].sum() * 100
    return out


def compare(holdings: pd.DataFrame, close: pd.DataFrame, benchmark: str, base: str) -> pd.DataFrame:
    """Portfolio and benchmark over time, both starting at 100, with today's shares held throughout."""
    prices = convert(close, base)
    shares = holdings.groupby("Ticker")["Shares"].sum()
    out = pd.DataFrame({"Portfolio": prices[shares.index].mul(shares).sum(axis=1), "Benchmark": prices[benchmark]})
    return out / out.iloc[0] * 100


def stats(series: pd.Series) -> dict:
    returns = series.pct_change().dropna()
    return {"Return %": (series.iloc[-1] / series.iloc[0] - 1) * 100,
            "Volatility %": returns.std() * np.sqrt(252) * 100,
            "Largest fall %": drawdown(series.to_frame()).min().iloc[0] * 100}
