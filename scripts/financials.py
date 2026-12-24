"""Step 1: pull annual revenue, net income and net margin for each company."""
import pandas as pd
import yfinance as yf

from config import DATA, TICKERS


def main():
    rows = []
    for ticker in TICKERS:
        statement = yf.Ticker(ticker).financials  # yearly income statement
        revenue = statement.loc["Total Revenue"]
        net_income = statement.loc["Net Income"]
        for day in revenue.index:
            rows.append({
                "Ticker": ticker,
                "Year": day.year,
                "Revenue": revenue[day],
                "Net Income": net_income[day],
                "Net Margin": net_income[day] / revenue[day],
            })

    df = pd.DataFrame(rows).dropna()  # Yahoo leaves the oldest year blank
    df.to_csv(DATA / "financials.csv", index=False)
    print(f"Saved annual financials ({len(df)} rows)")


if __name__ == "__main__":
    main()
