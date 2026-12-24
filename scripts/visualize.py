"""Step 3: draw the charts used in the README."""
import matplotlib

matplotlib.use("Agg")  # save files without opening a window
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter

from config import COMPANIES, DATA, OUTPUTS, TICKERS

BLUE, INK, MUTED, GRID = "#257de0", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 11, "text.color": INK, "axes.edgecolor": GRID, "axes.titlesize": 14,
    "axes.titleweight": "bold", "axes.titlelocation": "left", "xtick.color": MUTED,
    "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
})


def save(fig, name):
    fig.savefig(OUTPUTS / name, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def bar_chart(names, values, labels, title, name, line=None):
    fig, ax = plt.subplots(figsize=(9, 3.8))
    bars = ax.barh(names, values, color=BLUE, height=0.55)
    ax.bar_label(bars, labels, padding=6, color=INK, zorder=5,
                 bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5})
    ax.invert_yaxis()
    ax.set_title(title, pad=22 if line else 12)
    ax.set_xlim(0, max(values) * 1.22)
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", length=0, labelcolor=INK)
    if line:
        ax.axvline(line, color=INK, linewidth=1.2, linestyle="--", zorder=3)
        ax.text(line, 1.02, f"Peer median {line:.1f}x", transform=ax.get_xaxis_transform(),
                ha="center", color=MUTED, fontsize=10)
    save(fig, name)


def main():
    OUTPUTS.mkdir(exist_ok=True)
    fin = pd.read_csv(DATA / "financials.csv").dropna()
    val = pd.read_csv(DATA / "valuation.csv")
    first, last = fin["Year"].min(), fin["Year"].max()

    # Revenue in the latest year, with growth since the first year
    table = fin.pivot(index="Ticker", columns="Year", values="Revenue")
    table = table.dropna(subset=[first, last]).sort_values(last, ascending=False)
    labels = [f"${row[last] / 1e9:.1f}B  ({row[last] / row[first] - 1:+.0%} since {first})"
              for _, row in table.iterrows()]
    bar_chart([COMPANIES[t] for t in table.index], table[last] / 1e9, labels,
              f"Revenue, {last}", "revenue.png")

    # Net margin, one panel per company so the lines never tangle
    fig, axes = plt.subplots(1, len(TICKERS), figsize=(13, 3.4), sharey=True)
    for ax, ticker in zip(axes, TICKERS):
        d = fin[fin["Ticker"] == ticker].sort_values("Year")
        ax.axhline(0, color=MUTED, linewidth=1)
        ax.plot(d["Year"], d["Net Margin"], color=BLUE, linewidth=2, marker="o", markersize=6)
        end = d.iloc[-1]
        ax.annotate(f"{end['Net Margin']:.1%}", (end["Year"], end["Net Margin"]),
                    xytext=(0, 10), textcoords="offset points", ha="center", fontweight="bold")
        ax.set_title(COMPANIES[ticker], fontsize=11)
        ax.set_xticks([first, last])
        ax.set_xlim(first - 0.4, last + 0.6)
        ax.grid(axis="y", color=GRID)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    fig.suptitle("Net margin (profit per dollar of sales)", x=0.09, y=1.07, ha="left",
                 fontsize=14, fontweight="bold")
    save(fig, "net_margin.png")

    # Price-to-earnings against the peer median
    val = val.dropna(subset=["P/E Ratio"]).sort_values("P/E Ratio")
    bar_chart([COMPANIES[t] for t in val["Ticker"]], val["P/E Ratio"],
              [f"{pe:.1f}x" for pe in val["P/E Ratio"]],
              "Price-to-earnings ratio", "valuation.png", line=val["P/E Ratio"].median())
    print("Saved 3 charts")


if __name__ == "__main__":
    main()
