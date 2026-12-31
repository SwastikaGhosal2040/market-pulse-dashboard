"""Build docs/Market_Pulse_Business_Report.pdf. Run collect.py and charts.py first.

Every figure in the text is calculated from the saved data, so re-collecting updates the report.
"""
import sys
from html import escape
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from pdf_theme import H1, H2, PageBreak, build, bullets, mm, para, picture, table  # noqa: E402

S = pd.read_csv(HERE / "summary.csv", index_col=0)
F = pd.read_csv(HERE / "fundamentals.csv", index_col=0)
Q = pd.read_csv(HERE / "quarterly.csv", index_col=0)
C = pd.read_csv(HERE / "correlation.csv", index_col=0)
close = pd.read_csv(HERE / "close.csv", index_col=0, parse_dates=True)
RET, VOL, FALL = "Period Return %", "Volatility %", "Max Drawdown %"
start, end = (f"{d.day} {d:%B %Y}" for d in (close.index[0], close.index[-1]))


def pct(v):
    return f"{v:+.1f}%"


def r(t):
    return pct(S.at[t, RET])


def listing(frame, col=RET, fmt=pct):
    return ", ".join(f"{escape(n)} ({fmt(v)})" for n, v in zip(frame["Name"], frame[col]))


def fig(name, caption, h=120):
    return picture(HERE / "charts" / name, caption, h * mm)


def direction(v):
    return "rose" if v >= 0 else "fell"


ranked = S.sort_values(RET, ascending=False)
us, india, crypto = (ranked[ranked["Market"] == m] for m in ("US Equities", "India NSE", "Crypto"))
gainers = int((S[RET] > 0).sum())
best_sharpe = S.sort_values("Sharpe", ascending=False).head(3)
spx, nifty = S.at["^GSPC", RET], S.at["^NSEI", RET]


def market_section(title, frame, index, index_name):
    beat = int((frame[RET] > S.at[index, RET]).sum())
    rows = [["Company", "Sector", "Return", "Volatility", "Sharpe", "Largest fall"]]
    rows += [[escape(x["Name"]), x["Sector"], pct(x[RET]), f"{x[VOL]:.1f}%", f"{x['Sharpe']:.2f}", f"{x[FALL]:.1f}%"]
             for _, x in frame.iterrows()]
    return [para(title, H1),
            para(f"{int((frame[RET] > 0).sum())} of the {len(frame)} stocks gained and the median return was "
                 f"{pct(frame[RET].median())}. {beat} of them beat the {index_name}, which returned {r(index)}. "
                 f"The strongest were {listing(frame.head(3))}. The weakest were {listing(frame.tail(3).iloc[::-1])}."),
            table(rows, [34, 22, 14, 14, 12, 16], 2)]


headline = [["Measure", "S&amp;P 500", "Nasdaq", "Nifty 50", "Sensex", "Bitcoin", "Gold", "Crude oil"]]
cols = ["^GSPC", "^IXIC", "^NSEI", "^BSESN", "BTC-USD", "GC=F", "CL=F"]
headline += [["Return"] + [r(t) for t in cols], ["Volatility"] + [f"{S.at[t, VOL]:.1f}%" for t in cols],
             ["Largest fall"] + [f"{S.at[t, FALL]:.1f}%" for t in cols],
             ["Sharpe ratio"] + [f"{S.at[t, 'Sharpe']:.2f}" for t in cols]]

swings = Q.stack()
hi, lo = swings.idxmax(), swings.idxmin()
sp_corr = C["S&P 500"].drop("S&P 500").sort_values()
pe = F["Forward P/E"].dropna().rename(index=S["Name"].to_dict())
valued = F[["Forward P/E"]].join(S[RET]).dropna()
valued = valued[valued["Forward P/E"].between(0, 60)]
pe_link = valued.corr().iloc[0, 1]

story = [
    para("1. Summary", H1),
    para(f"This report covers {len(S)} instruments tracked by the Market Pulse dashboard from the close on {start} to the "
         f"close on {end}: US and Indian large-cap stocks, equity indices, ETFs, cryptocurrencies, commodities and "
         "the US dollar against the rupee."),
    *bullets([
        f"<b>Overall:</b> {gainers} instruments gained and {len(S) - gainers} lost.",
        f"<b>US and India:</b> the S&amp;P 500 {direction(spx)} ({pct(spx)}) and the Nifty 50 {direction(nifty)} "
        f"({pct(nifty)}), a gap of {abs(spx - nifty):.1f} percentage points.",
        f"<b>Best returns:</b> {listing(ranked.head(3))}.",
        f"<b>Worst returns:</b> {listing(ranked.tail(3).iloc[::-1])}.",
        f"<b>Best return for the risk taken (Sharpe ratio):</b> {listing(best_sharpe, 'Sharpe', '{:.2f}'.format)}."]),
    para("Key figures", H2), table(headline, [24] + [14] * 7),
    fig("indices.png", "Figure 1. Main equity indices, each starting at 100.", 75), PageBreak(),
    para("2. How the year unfolded", H1),
    para(f"The largest quarterly gain in the table below was {escape(hi[0])} in {hi[1]} ({pct(swings[hi])}) and the largest "
         f"quarterly loss was {escape(lo[0])} in {lo[1]} ({pct(swings[lo])}). Full-year totals hide moves of this size."),
    fig("quarterly.png", f"Figure 2. Return in each quarter (%). Q4 ends on {end}.", 70),
    fig("drawdowns.png", "Figure 3. How far each asset was below its highest close so far.", 75), PageBreak(),
    para("3. Every instrument ranked", H1), fig("returns.png", f"Figure 4. Return from {start} to {end}.", 200), PageBreak(),
    *market_section("4. US stocks", us, "^GSPC", "S&amp;P 500"), PageBreak(),
    *market_section("5. Indian stocks", india, "^NSEI", "Nifty 50"),
    fig("sectors.png", "Figure 5. Average return by sector. Each average covers only one to three stocks, so it describes "
        "this list and not the whole sector.", 75),
    para("Tata Motors split into two listed companies, so the passenger-vehicle (TMPV) and commercial-vehicle (TMCV) "
         "businesses are shown separately."), PageBreak(),
    para("6. Crypto, commodities and the rupee", H1),
    *bullets([
        f"<b>Crypto:</b> {listing(crypto)}. Bitcoin's largest fall from a peak was {abs(S.at['BTC-USD', FALL]):.1f}%.",
        f"<b>Crude oil</b> returned {r('CL=F')} with volatility of {S.at['CL=F', VOL]:.1f}%.",
        f"<b>Gold</b> futures returned {r('GC=F')}, close to the gold ETF's {r('GLD')}.",
        f"<b>US dollar against the rupee:</b> {r('USDINR=X')}. A positive number means the rupee weakened. Measured in "
        f"dollars, the Nifty 50 returned about {pct(((1 + nifty / 100) / (1 + S.at['USDINR=X', RET] / 100) - 1) * 100)}."]),
    para("7. Risk and diversification", H1),
    fig("risk_return.png", "Figure 6. Return against volatility. Higher and further left is better.", 88), PageBreak(),
    para(f"Of the assets in Figure 7, {escape(sp_corr.index[0])} moved least in step with the S&amp;P 500 (correlation "
         f"{sp_corr.iloc[0]:.2f}) and {escape(sp_corr.index[-1])} moved most in step ({sp_corr.iloc[-1]:.2f}). Indian and US "
         "markets trade at different hours, so same-day correlation can understate how connected they are."),
    fig("correlation.png", "Figure 7. Correlation of daily returns: 1 means moving together, -1 means moving opposite.", 95),
    para("8. Valuation", H1),
    para(f"Forward P/E compares today's price with expected earnings. The highest is {escape(pe.idxmax())} ({pe.max():.1f}) and "
         f"the lowest is {escape(pe.idxmin())} ({pe.min():.1f}). Across the stocks in Figure 8, the correlation between "
         f"forward P/E and the year's return was {pe_link:.2f}. Because P/E uses the latest price, it describes where "
         "stocks ended the year and does not show what caused their returns."),
    fig("valuation.png", "Figure 8. Forward P/E against return. Stocks with a forward P/E above 60 are left out.", 88), PageBreak(),
    para("9. Method and limits", H1),
    *bullets([
        "Prices are daily closes from Yahoo Finance, adjusted for splits and dividends. Each return is in the instrument's own currency.",
        "Volatility is the standard deviation of daily returns, annualised over 252 trading days (365 for crypto).",
        "The Sharpe ratio is the average annualised return above a 4% risk-free rate, divided by volatility. The same rate is used in every market.",
        "The stocks were chosen for the dashboard and are not a random sample, so results do not represent whole markets.",
        "One year is a short period. Past returns do not predict future returns.",
        "Forward P/E relies on analyst estimates, and Yahoo Finance data can contain errors."]),
]
build(HERE.parent / "Market_Pulse_Business_Report.pdf", "Global Markets in 2026", [f"{start} to {end}",
      "US and Indian stocks, indices, crypto, commodities and the rupee"], story)
