# Defense Sector Comparative Analysis

A small, repeatable financial analysis pipeline in Python that compares five major U.S. defense contractors: Lockheed Martin (LMT), RTX (RTX), Northrop Grumman (NOC), General Dynamics (GD) and Boeing (BA).

Python pulls the numbers and does all the math. The Claude API then searches the web for each company's latest earnings and writes a short explanation of what changed and why, with sources. One more script rewrites the findings in this README from the latest data, so the project can be refreshed with a few commands instead of by hand.

## What This Project Does

- **Annual financials:** pulls revenue, net income and net margin for each company from Yahoo Finance (`financials.py`)
- **Valuation:** pulls P/E, forward P/E, price-to-book and debt-to-equity, and compares each company with the peer median (`valuation.py`)
- **Charts:** draws revenue, net margin and P/E comparison charts (`visualize.py`)
- **Quarterly report:** compares the latest finished quarter with the one before, then has Claude explain the changes using web search (`quarterly_report.py`)
- **README refresh:** rewrites the Findings and Latest Quarter sections below from the current data and the newest report (`update_readme.py`)

## AI Component: Claude API

`scripts/quarterly_report.py` uses the Anthropic Python SDK to add written analysis on top of the numbers.

1. **Python builds the comparison.** For the most recent finished quarter, the script pulls revenue and net income for all five companies from Yahoo Finance. If Yahoo is missing a quarter, it falls back to the SEC's free XBRL filings data (`sec_data.py`). It calculates revenue growth, net margin and margin change itself.
2. **Claude explains it.** The table is sent to Claude (`claude-sonnet-5-6`) with the web search tool turned on, capped at 8 searches per run to limit cost. Claude is told to use the table's numbers as given, cite a source for every outside fact, say so when a source disagrees with the table, and say "no reason found" instead of guessing. It is also told not to give buy or sell advice.
3. **Checks before anything is saved.** The script stops without saving if Claude doesn't finish its answer, if the reply has no report in it, or if no web sources were used.
4. **Output.** The report is saved to `reports/` with the table, Claude's commentary and the list of sources, and the raw numbers are saved to `data/quarters/`. Only the current and previous quarter stay in those folders; older ones move to `archive/`.

The split is on purpose: the AI never does the arithmetic, so every number in the report can be traced back to Yahoo Finance or an SEC filing, and the commentary is labeled as Claude's.

**How it refreshes:** each run checks which quarter last ended. If that quarter's report already exists, it stops. If any company hasn't reported yet, it waits and saves nothing. So it's safe to run as often as you like, and it only produces a new report once a new quarter's data is out. It runs when I run it; there's no scheduled job in this repo.

## Findings

*This section is rewritten by `update_readme.py`. The key findings come straight from the data. The quarterly bullets come from the latest Claude report.*

### Key findings

<!-- AUTO:FINDINGS -->
- **Fastest growth:** Boeing grew revenue 34% from 2022 to 2025. Lockheed Martin was slowest at 14%.
- **Steadiest margins:** General Dynamics kept its net margin between 7.8% and 8.6%.
- **Furthest below its best year:** Lockheed Martin's net margin was 6.7% in 2025, down from 10.2% in 2023.
- **Valuation:** Boeing has the lowest P/E at 16.7x and RTX the highest at 34.0x, against a peer median of 21.8x.
- **Most debt:** Boeing owes 7.4x its equity. The next highest is 2.0x.

*Prices and ratios as of 2026-12-23.*
<!-- END:FINDINGS -->

### Latest quarter

<!-- AUTO:QUARTER -->
### 2026-Q3 vs 2026-Q2

| Company | Revenue 2026-Q3 | Change vs 2026-Q2 | Net margin | Last quarter | Change | P/E when pulled |
|---|---|---|---|---|---|---|
| LMT | $20.7B | +3.2% | 8.9% | 9.2% | -0.2 pts | 22.2x |
| RTX | $25.0B | +1.0% | 10.3% | 8.7% | +1.7 pts | 34.0x |
| NOC | $11.1B | +2.3% | 10.1% | 10.1% | +0.0 pts | 17.8x |
| GD | $14.6B | +3.3% | 8.4% | 8.2% | +0.2 pts | 21.8x |
| BA | $24.2B | -1.5% | -0.5% | -1.8% | +1.3 pts | 16.7x |

- RTX had the largest margin gain, up 1.7 points to 10.3% on revenue of $25.0B (+1.0%).
- Boeing's net margin improved 1.3 points but remained negative at -0.5%, and its revenue was the only one to fall (-1.5%, to $24.2B).
- GD (+3.3%, to $14.6B) and LMT (+3.2%, to $20.7B) grew revenue fastest, while GD's margin rose 0.2 points and LMT's slipped 0.2 points.

*Bullets written by Claude using web search. [Full report with sources](reports/2026-Q3.md)*
<!-- END:QUARTER -->

My own written analysis of the 2022 to 2025 results is in [FINDINGS.md](FINDINGS.md).

## Charts

![Revenue](outputs/revenue.png)
![Net margin](outputs/net_margin.png)
![P/E vs peer median](outputs/valuation.png)

## Tools Used

- **Python:** pandas, matplotlib, yfinance, requests
- **Claude API (Anthropic Python SDK):** writes the quarterly commentary using the web search tool
- **Claude Code:** AI coding assistant I used to help write and refactor the scripts, build the Claude API step and update the findings
- **Data sources:** Yahoo Finance (via yfinance) and SEC EDGAR XBRL company facts

## Project Structure

```
Defense-Sector-Analysis/
├── scripts/
│   ├── config.py            # Tickers, folders and quarter-date helpers
│   ├── pull_data.py         # Quick snapshot: price, market cap, P/E
│   ├── financials.py        # Step 1: annual revenue, net income, margins
│   ├── valuation.py         # Step 2: valuation ratios vs peer median
│   ├── visualize.py         # Step 3: charts
│   ├── quarterly_report.py  # Step 4: quarter comparison + Claude commentary
│   ├── sec_data.py          # Backup quarterly data from SEC filings
│   └── update_readme.py     # Step 5: rewrites the Findings section
├── data/
│   ├── financials.csv
│   ├── valuation.csv
│   └── quarters/            # Raw numbers for each quarterly report
├── reports/                 # Quarterly reports written with Claude
├── outputs/                 # Charts
├── FINDINGS.md
└── README.md
```

## How to Run

1. Clone this repo and move into it.
2. Create and activate a virtual environment:
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
4. For the quarterly report, give the script access to Claude, either by signing in with `ant auth login` or by setting the `ANTHROPIC_API_KEY` environment variable. Keep the key out of the repo. Optionally set `SEC_EMAIL`, since the SEC asks scripts for a contact email when the backup data source is used.
5. Run the steps in order (from the `scripts` folder):
   ```
   cd scripts
   python3 financials.py
   python3 valuation.py
   python3 visualize.py
   python3 quarterly_report.py   # add --force to redo a quarter
   python3 update_readme.py
   ```

## Limitations

- Yahoo Finance data can have gaps or late updates; the SEC fallback only covers revenue and net income.
- P/E is trailing 12 months, so one-time gains or losses (like Boeing's 2025 asset sale) can distort it.
- Claude's commentary depends on what its web searches find. It is instructed to cite sources and flag gaps, but it should be read as a summary, not checked research.
- This is a learning project, not investment advice.
