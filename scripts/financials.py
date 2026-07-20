import yfinance as yf 
import pandas as pd 

# List of companies we're analyzing 
tickers = ["LMT", "RTX", "NOC", "GD", "BA"]

# We'll store each company's data here
all_data = []

for ticker in tickers:
    stock = yf.Ticker(ticker)
    financials = stock.financials  # yearly income statement

    # Pull revenue and net income rows
    revenue = financials.loc["Total Revenue"]
    net_income = financials.loc["Net Income"]

    # Loop through each year of data available
    for date in revenue.index:
        all_data.append({
            "Ticker": ticker,
            "Year": date.year,
            "Revenue": revenue[date],
            "Net Income": net_income[date],
            "Net Margin": net_income[date] / revenue[date]
        })

# Turn it into a clean table
df = pd.DataFrame(all_data)
print(df)

# Save it so we don't have to re-pull every time
df.to_csv("data/financials.csv", index=False)
print("\nSaved to data/financials.csv")