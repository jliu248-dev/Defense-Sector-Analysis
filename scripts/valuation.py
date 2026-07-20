import yfinance as yf
import pandas as pd

# List of companies we're analyzing
tickers = ["LMT", "RTX", "NOC", "GD", "BA"]

# We'll store each company's valuation data here
valuation_data = []

for ticker in tickers:
    stock = yf.Ticker(ticker)
    info = stock.info

    valuation_data.append({
        "Ticker": ticker,
        "P/E Ratio": info.get("trailingPE"),
        "Forward P/E": info.get("forwardPE"),
        "Price to Book": info.get("priceToBook"),
        "Debt to Equity": info.get("debtToEquity")
    })

# Turn it into a table
df = pd.DataFrame(valuation_data)

# Calculate the group average P/E (excluding any missing values)
avg_pe = df["P/E Ratio"].mean()

# Add a column showing how each company compares to the average
df["P/E vs Peer Avg"] = df["P/E Ratio"] - avg_pe

# Add a simple label: cheap or expensive relative to peers
def label_valuation(row):
    if pd.isna(row["P/E Ratio"]):
        return "No Data"
    elif row["P/E Ratio"] < avg_pe:
        return "Cheap vs Peers"
    else:
        return "Expensive vs Peers"

df["Valuation Call"] = df.apply(label_valuation, axis=1)

print(f"Peer Group Average P/E: {avg_pe:.2f}\n")
print(df)

# Save it
df.to_csv("data/valuation.csv", index=False)
print("\nSaved to data/valuation.csv")
