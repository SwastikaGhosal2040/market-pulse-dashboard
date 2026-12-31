"""Check the portfolio calculations against hand-worked numbers. Run: python -m pytest"""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import analytics as pf  # noqa: E402

DAYS = pd.to_datetime(["2026-01-01", "2026-01-02", "2026-01-03", "2026-01-05"])  # Thu, Fri, Sat, Mon
CLOSE = pd.DataFrame({"TCS.NS": [1000, 1100, None, 1200], "AAPL": [100, 100, None, 110],
                      "BTC-USD": [10, 20, 30, 40], "^NSEI": [200, 210, None, 220],
                      "USDINR=X": [80, 80, None, 90]}, index=DAYS)
HOLDINGS = pd.DataFrame({"Ticker": ["TCS.NS", "AAPL"], "Shares": [10.0, 2.0], "Buy price": [900.0, 50.0]})


def test_values_and_profit_in_rupees():
    t = pf.holdings_table(HOLDINGS, CLOSE, "INR").set_index("Ticker")
    assert t.at["TCS.NS", "Value"] == 12000 and t.at["TCS.NS", "Profit"] == 3000
    assert t.at["AAPL", "Value"] == 110 * 2 * 90
    assert t.at["AAPL", "Profit %"] == pytest.approx(120)
    assert t["Weight %"].sum() == pytest.approx(100)


def test_values_in_dollars():
    t = pf.holdings_table(HOLDINGS, CLOSE, "USD").set_index("Ticker")
    assert t.at["TCS.NS", "Value"] == pytest.approx(12000 / 90)
    assert t.at["AAPL", "Value"] == 220


def test_comparison_includes_exchange_rate_and_skips_weekends():
    line = pf.compare(HOLDINGS, CLOSE, "^NSEI", "INR")
    assert len(line) == 3
    start, end = 10 * 1000 + 2 * 100 * 80, 10 * 1200 + 2 * 110 * 90
    assert line["Portfolio"].iloc[-1] == pytest.approx(end / start * 100)
    assert line["Benchmark"].iloc[-1] == pytest.approx(110)


def test_repeated_ticker_is_added_together():
    twice = pd.concat([HOLDINGS, HOLDINGS])
    pd.testing.assert_frame_equal(pf.compare(twice, CLOSE, "^NSEI", "INR"), pf.compare(HOLDINGS, CLOSE, "^NSEI", "INR"))
