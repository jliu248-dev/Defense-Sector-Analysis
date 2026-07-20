import yfinance as yf

# List of companies we're analyzing
tickers = ["LMT", "RTX", "NOC", "GD", "BA"]

# Loop through each company and pull basic info
for ticker in tickers:
    stock = yf.Ticker(ticker)
    info = stock.info
    
    print(f"--- {ticker} ---")
    print(f"Company Name: {info.get('longName')}")
    print(f"Current Price: {info.get('currentPrice')}")
    print(f"Market Cap: {info.get('marketCap')}")
    print(f"P/E Ratio: {info.get('trailingPE')}")
    print()
