"""Draw the charts used in the market report from the CSV files saved by collect.py."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import analytics as an  # noqa: E402

OUT = HERE / "charts"
OUT.mkdir(exist_ok=True)
BLUE, ORANGE, DARK, MUTED, GRID = "#0f766e", "#d97706", "#16191d", "#6b7280", "#e5e7eb"
UP, DOWN = "#16a34a", "#dc2626"
MARKET_COLOURS = {"US Equities": BLUE, "India NSE": ORANGE, "Indices": DARK, "ETFs": "#7c3aed",
                  "Crypto": "#db2777", "Commodities & FX": "#0891b2"}
plt.rcParams.update({
    "font.family": ["Arial", "DejaVu Sans"], "font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": DARK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": .6, "axes.axisbelow": True,
    "legend.frameon": False, "figure.dpi": 200,
})
close = pd.read_csv(HERE / "close.csv", index_col=0, parse_dates=True)
summary = pd.read_csv(HERE / "summary.csv", index_col=0)
fund = pd.read_csv(HERE / "fundamentals.csv", index_col=0)
RET = "Period Return %"


def short(t):
    return t.replace(".NS", "").replace("-USD", "").replace("^", "")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, bbox_inches="tight")
    plt.close(fig)


def month_axis(ax):
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))


def line_chart(series, transform, ylabel, name, zero):
    fig, ax = plt.subplots(figsize=(7.2, 3))
    for t, (label, colour) in series.items():
        s = transform(close[t].dropna())
        ax.plot(s.index, s, color=colour, lw=1.5, label=label)
    ax.axhline(zero, color=MUTED, lw=.8, ls=":")
    ax.set_ylabel(ylabel)
    month_axis(ax)
    ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(.5, -.1), fontsize=8)
    save(fig, name)


line_chart({"^GSPC": ("S&P 500", BLUE), "^IXIC": ("Nasdaq", "#7c3aed"), "^NSEI": ("Nifty 50", ORANGE),
            "^BSESN": ("Sensex", "#ca8a04")}, lambda s: s / s.iloc[0] * 100, "31 Dec 2025 = 100", "indices.png", 100)
line_chart({"^GSPC": ("S&P 500", BLUE), "^NSEI": ("Nifty 50", ORANGE), "GC=F": ("Gold", "#ca8a04"),
            "NVDA": ("NVIDIA", "#7c3aed"), "BTC-USD": ("Bitcoin", "#db2777")},
           lambda s: (s / s.cummax() - 1) * 100, "Fall from peak (%)", "drawdowns.png", 0)

# Returns, all instruments
s = summary.sort_values(RET)
fig, ax = plt.subplots(figsize=(7.2, 6.6))
ax.barh([f"{n} ({short(t)})" for t, n in s["Name"].items()], s[RET],
        color=[UP if v >= 0 else DOWN for v in s[RET]], height=.7)
for i, v in enumerate(s[RET]):
    ax.text(v + (1 if v >= 0 else -1), i, f"{v:+.1f}%", va="center", ha="left" if v >= 0 else "right", fontsize=7)
ax.axvline(0, color=DARK, lw=.8)
ax.set_xlim(s[RET].min() - 12, s[RET].max() + 12)
ax.set_xlabel("Return in 2026 (%)")
ax.tick_params(axis="y", labelsize=7.5)
ax.grid(axis="y", visible=False)
save(fig, "returns.png")

# Risk against return
fig, ax = plt.subplots(figsize=(7.2, 4))
for market, g in summary.groupby("Market"):
    ax.scatter(g["Volatility %"], g[RET], s=44, color=MARKET_COLOURS[market], label=market, edgecolor="white", lw=.6)
for t in ["XOM", "JNJ", "CL=F", "NVDA", "TSLA", "BTC-USD", "SOL-USD", "^GSPC", "^NSEI", "SUNPHARMA.NS", "GC=F",
          "USDINR=X", "TMPV.NS", "ETH-USD"]:
    ax.annotate(short(t), (summary.at[t, "Volatility %"], summary.at[t, RET]), xytext=(5, 4),
                textcoords="offset points", fontsize=7)
ax.axhline(0, color=DARK, lw=.7)
ax.set_xlabel("Annualised volatility (%)")
ax.set_ylabel("Return in 2026 (%)")
ax.legend(fontsize=7.5, ncol=6, loc="upper center", bbox_to_anchor=(.5, -.14), columnspacing=1, handletextpad=.2)
save(fig, "risk_return.png")

# Sector averages
stocks = summary[summary["Market"].isin(["US Equities", "India NSE"])]
sec = stocks.groupby(["Sector", "Market"])[RET].mean().unstack()
sec = sec.loc[sec.mean(axis=1).sort_values().index]
fig, ax = plt.subplots(figsize=(7.2, 3))
for j, (market, colour) in enumerate([("US Equities", BLUE), ("India NSE", ORANGE)]):
    y = np.arange(len(sec)) + (j - .5) * .38
    ax.barh(y, sec[market].fillna(0), height=.38, color=colour, label=market)
    for yi, v in zip(y, sec[market]):
        if pd.notna(v):
            ax.text(v + (.8 if v >= 0 else -.8), yi, f"{v:+.0f}%", va="center", ha="left" if v >= 0 else "right", fontsize=7)
ax.set_yticks(range(len(sec)), sec.index)
ax.axvline(0, color=DARK, lw=.8)
ax.margins(x=.12)
ax.set_xlabel("Average return in 2026 (%)")
ax.grid(axis="y", visible=False)
ax.legend(fontsize=8, loc="lower right")
save(fig, "sectors.png")


def heat(table, name, fmt, cmap, lim, size, dark_at):
    fig, ax = plt.subplots(figsize=size)
    ax.imshow(table, cmap=cmap, vmin=-lim, vmax=lim, aspect="auto")
    ax.set_xticks(range(table.shape[1]), table.columns, rotation=30 if table.shape[1] > 5 else 0,
                  ha="right" if table.shape[1] > 5 else "center")
    ax.set_yticks(range(table.shape[0]), table.index)
    for (i, j), v in np.ndenumerate(table.to_numpy()):
        ax.text(j, i, format(v, fmt), ha="center", va="center", fontsize=7.5, color="white" if abs(v) > dark_at else DARK)
    ax.grid(False)
    ax.tick_params(length=0)
    save(fig, name)


names = {"^GSPC": "S&P 500", "^NSEI": "Nifty 50", "NVDA": "NVIDIA", "XOM": "Exxon Mobil", "BTC-USD": "Bitcoin",
         "GC=F": "Gold", "CL=F": "Crude oil", "USDINR=X": "USD / INR"}
corr = an.returns(close[list(names)]).corr().rename(index=names, columns=names)
corr.round(3).to_csv(HERE / "correlation.csv")
heat(corr, "correlation.png", ".2f", "RdBu_r", 1, (6, 4.2), .6)

names = {"^GSPC": "S&P 500", "^IXIC": "Nasdaq", "^NSEI": "Nifty 50", "BTC-USD": "Bitcoin", "GC=F": "Gold", "CL=F": "Crude oil"}
filled = close[list(names)].ffill()
quarters = (pd.concat([filled.iloc[[0]], filled.iloc[1:].resample("QE").last()]).pct_change().iloc[1:] * 100)
quarters.index = [f"Q{i.quarter}" for i in quarters.index]
quarters = quarters.rename(columns=names).T
quarters.round(1).to_csv(HERE / "quarterly.csv")
heat(quarters, "quarterly.png", "+.1f", "RdYlGn", 60, (6.2, 2.6), 42)

# Valuation
f = fund[["Forward P/E"]].join(summary[[RET, "Market"]])
f = f[f["Forward P/E"].between(0, 60)]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
for market, g in f.groupby("Market"):
    ax.scatter(g["Forward P/E"], g[RET], s=44, color=MARKET_COLOURS[market], label=market, edgecolor="white", lw=.6)
    for t, r in g.iterrows():
        ax.annotate(short(t), (r["Forward P/E"], r[RET]), xytext=(5, 3), textcoords="offset points", fontsize=6.5)
ax.axhline(0, color=DARK, lw=.7)
ax.set_xlabel("Forward P/E")
ax.set_ylabel("Return in 2026 (%)")
ax.legend(fontsize=8, ncol=2, loc="upper center", bbox_to_anchor=(.5, -.16))
save(fig, "valuation.png")
print("Charts:", ", ".join(sorted(p.name for p in OUT.glob("*.png"))))
