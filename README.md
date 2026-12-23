# Defense Sector Comparative Analysis

A Python-based financial analysis comparing five major U.S. defense contractors — Lockheed Martin (LMT), RTX Corporation (RTX), Northrop Grumman (NOC), General Dynamics (GD), and Boeing (BA) — using live market data, historical financials, and relative valuation metrics.

## What This Project Does

- Pulls live stock data (price, market cap, P/E) for each company using the Yahoo Finance API
- Analyzes historical revenue, net income, and profit margins from 2022-2025
- Calculates peer-relative valuation metrics (P/E, Forward P/E, Price-to-Book, Debt-to-Equity)
- Visualizes trends with revenue, margin, and comparative bar charts
- Produces a written findings summary with an investment-style takeaway

## Tools Used

- **Python** — yfinance, pandas, matplotlib
- **Data sources** — Yahoo Finance (via yfinance API)

## Project Structure
```
Defense-Sector-Analysis/
├── scripts/
│   ├── pull_data.py ---># Pulls current stock snapshot data
│   ├── financials.py ---># Pulls historical revenue/income/margins
│   ├── visualize.py ---># Generates comparison charts
│   └── valuation.py -----># Calculates peer-relative valuation metrics
├── data/
│   ├── financials.csv
│   └── valuation.csv
├── outputs/
│   ├── revenue_over_time.png
│   ├── margin_over_time.png
│   └── revenue_comparison.png
└── README.md
```

## How to Run

1. Clone this repo and navigate into it

2. Create and activate a virtual environment:

python3 -m venv venv
source venv/bin/activate

3. Install dependencies:

pip install -r requirements.txt

4. Run scripts in order:

python3 scripts/pull_data.py
python3 scripts/financials.py
python3 scripts/visualize.py
python3 scripts/valuation.py

## Findings 
REVENUE AND PROFITABILITY
All five companies are in a very high demand market as the US government will always need defense technology and production to operate a successful military. All five companies grew revenue from 2022 to 2025. The profitability of investment on the other hand, told a different story. Lockheed Martin and General Dynamics were the most consistent. LMT held net margins between 6% and 10% over the four years from 2022 to 2025 meaning that their operating cost, interest owed and taxes hasn't fluctuated too much. General dynamics has an even more consistent net margin holding between 7.8%-8.6% of its revenues from 2022 to 2025. Northrop Grumman has a more volatile margin holding between 13.4% margin in 2022 down to 5.2% in 2023 which means the company is keeping less and less of its profit for every dollar of sales they eventually recovered to 10% from 2024-2025. RTX showed clear improvement climbing from a 4.6% margin to a 7.6% all in 2 years (2023-2025). 

Boeing was the outlier as it posted heavy net loss in 2022 with a -7.4% margin, in 2023 a -2.9% margin and then an astounding -17.8%  margin in 2024. In simple terms for every $100 in revenue Boeing brings in they lose $17.8 from costs incurred. Not necessarily meaning that Boeing doesn't have the chance to be profitable but they may need to find some more cost effective ways to reduce their operating costs. By 2025, Boeing did turn a corner with a 2.5% margin but still it wasn't a lot comparatively to its peers. I also found that Boeing was leading in revenue with 89.5 Billion dollars meaning that the struggles are internally as the bottom line is still low. 

COMPANY VALUATION
When comparing P/e rations across the group (peer average: 39.6x), three companies traded below average with NOC(16.6x), GD(23.4x) and LMT(24.7x) suggesting that the market is pricing more conservatively despite stronger and more stable margins. RTX traded at peer average and Boeing traded more than the group average which is a byproduct of their loss in earnings rather than people wanting to invest. 

Boeing also carried a large debt to equity ratio from (828.7 vs under 280 for every other company) meaning that there is a higher financial risk to investing in Boeing. Was

