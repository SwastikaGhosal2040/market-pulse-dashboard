"""Check that a ticker Yahoo skips the first time is requested again."""
import sys
from datetime import date
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import data  # noqa: E402

DAYS = pd.to_datetime(["2026-01-01", "2026-01-02"])


def fake(tickers, empty=()):
    fields = ["Open", "High", "Low", "Close", "Volume"]
    return pd.DataFrame({(f, t): [None, None] if t in empty else [1.0, 2.0] for f in fields for t in tickers}, index=DAYS)


def test_missing_ticker_is_retried(monkeypatch):
    calls = []

    def download(tickers, **_):
        calls.append(list(tickers))
        return fake(tickers, empty=["B"] if len(calls) == 1 else [])

    monkeypatch.setattr(data.yf, "download", download)
    data.load_prices.clear()
    out = data.load_prices(("A", "B"), date(2026, 1, 1), date(2026, 1, 2), "1d")
    assert calls == [["A", "B"], ["B"]]
    assert out["Close"]["B"].tolist() == [1.0, 2.0]
    assert out["Close"]["A"].tolist() == [1.0, 2.0]
