"""Technical indicators, performance and risk metrics, and portfolio calculations."""

import numpy as np
import pandas as pd


# ---------- indicators (operate on a single price Series) ----------

def sma(s: pd.Series, n: int) -> pd.Series:
    return s.rolling(n).mean()


def ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False).mean()


def bollinger(s: pd.Series, n: int = 20, k: float = 2.0):
    mid = sma(s, n)
    sd = s.rolling(n).std()
    return mid + k * sd, mid, mid - k * sd


def rsi(s: pd.Series, n: int = 14) -> pd.Series:
    delta = s.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - 100 / (1 + rs)


def macd(s: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    line = ema(s, fast) - ema(s, slow)
    sig = ema(line, signal)
    return line, sig, line - sig


# ---------- performance metrics (operate on a price DataFrame) ----------

def returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Bar returns per ticker over that ticker's own trading days.

    Crypto trades at weekends, so a mixed frame has NaN stock prices on Saturdays
    and Sundays. Computing per column (after dropna) avoids counting those gaps
    as 0% returns, which would understate volatility.
    """
    return prices.apply(lambda s: s.dropna().pct_change()).dropna(how="all")


def periods_for(ticker: str, periods_per_year: int) -> int:
    """Crypto trades 365 days a year; everything else ~252 on a daily interval."""
    return 365 if periods_per_year == 252 and ticker.endswith("-USD") else periods_per_year


def normalize(prices: pd.DataFrame, base: float = 100.0) -> pd.DataFrame:
    return prices.div(prices.bfill().iloc[0]).mul(base)


def drawdown(prices: pd.DataFrame) -> pd.DataFrame:
    return prices / prices.cummax() - 1


def summary_table(prices: pd.DataFrame, periods_per_year: int, rf: float = 0.0) -> pd.DataFrame:
    """One row per ticker with return, volatility, Sharpe, drawdown etc."""
    rets = returns(prices)
    rows = []
    for t in prices.columns:
        p = prices[t].dropna()
        r = rets[t].dropna()
        if len(p) < 2:
            continue
        ppy = periods_for(t, periods_per_year)
        years = max((p.index[-1] - p.index[0]).days / 365.25, 1e-9)
        total = p.iloc[-1] / p.iloc[0] - 1
        cagr = (1 + total) ** (1 / years) - 1 if years >= 0.9 else np.nan
        vol = r.std() * np.sqrt(ppy)
        ann_ret = r.mean() * ppy
        sharpe = (ann_ret - rf) / vol if vol else np.nan
        downside = r[r < 0].std() * np.sqrt(ppy)
        sortino = (ann_ret - rf) / downside if downside else np.nan
        rows.append({
            "Ticker": t,
            "Last Price": p.iloc[-1],
            "Change %": (p.iloc[-1] / p.iloc[-2] - 1) * 100,
            "Period Return %": total * 100,
            "CAGR %": cagr * 100,
            "Volatility %": vol * 100,
            "Sharpe": sharpe,
            "Sortino": sortino,
            "Max Drawdown %": drawdown(p.to_frame()).min().iloc[0] * 100,
            "Best Period %": r.max() * 100,
            "Worst Period %": r.min() * 100,
            "Period High": p.max(),
            "Period Low": p.min(),
        })
    return pd.DataFrame(rows).set_index("Ticker") if rows else pd.DataFrame()


# ---------- portfolio (value holdings in one currency, compare with a benchmark) ----------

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
