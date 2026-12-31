"""Download the 2026 dataset for every tracked instrument and save it as CSV files."""
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import yfinance as yf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import analytics as an  # noqa: E402
from config import FUNDAMENTAL_FIELDS, UNIVERSE  # noqa: E402

START, END = date(2025, 12, 31), date(2026, 12, 30)  # last close of 2025 to the last full session

raw = yf.download(list(UNIVERSE), start=START, end=END + timedelta(days=1), auto_adjust=True,
                  progress=False, group_by="column")
close = raw["Close"]
close.index = pd.to_datetime(close.index).tz_localize(None)
missing = [t for t in UNIVERSE if t not in close or close[t].notna().sum() < 2]
if missing:
    raise SystemExit(f"No data for {missing}; try again in a few minutes.")
close.to_csv(HERE / "close.csv")
raw["Volume"].to_csv(HERE / "volume.csv")
close.ffill().resample("ME").last().pct_change().iloc[1:].to_csv(HERE / "monthly.csv")

summary = an.summary_table(close, 252, 0.04)
for i, col in enumerate(["Name", "Market", "Sector"]):
    summary[col] = [UNIVERSE[t][i] for t in summary.index]
summary.to_csv(HERE / "summary.csv")


def profile(t):
    try:
        info = yf.Ticker(t).info or {}
    except Exception:
        info = {}
    return {"Ticker": t, **{label: info.get(key) for key, label in FUNDAMENTAL_FIELDS.items()}}


stocks = [t for t, v in UNIVERSE.items() if v[1] in ("US Equities", "India NSE")]
with ThreadPoolExecutor(4) as pool:
    pd.DataFrame(pool.map(profile, stocks)).to_csv(HERE / "fundamentals.csv", index=False)
print(f"{len(summary)} instruments, {close.index[0].date()} to {close.index[-1].date()}")
