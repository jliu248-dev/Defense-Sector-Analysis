"""Step 2: pull valuation ratios and compare each company with the group."""
from datetime import date

import pandas as pd
import yfinance as yf

from config import DATA, TICKERS


def label_valuation(gap):
    if pd.isna(gap):
        return "No data"
    if gap < -0.10:
        return "Below peers"
    if gap > 0.10:
        return "Above peers"
    return "In line"


def add_peer_comparison(df):
    # Median, not average: one extreme P/E (Boeing's) would drag an average up
    # and make everyone else look cheap.
    median = df["P/E Ratio"].median()
    df["P/E vs Median"] = df["P/E Ratio"] / median - 1
    df["Valuation Call"] = df["P/E vs Median"].apply(label_valuation)
    return df


def main():
    rows = []
    for ticker in TICKERS:
        info = yf.Ticker(ticker).info
        rows.append({
            "Ticker": ticker,
            "P/E Ratio": info.get("trailingPE"),
            "Forward P/E": info.get("forwardPE"),
            "Price to Book": info.get("priceToBook"),
            "Debt to Equity": info.get("debtToEquity"),  # a percent: 100 means debt = equity
            "Pulled": str(date.today()),
        })
    df = add_peer_comparison(pd.DataFrame(rows))
    df.to_csv(DATA / "valuation.csv", index=False)
    print("Saved valuation ratios")


if __name__ == "__main__":
    main()
