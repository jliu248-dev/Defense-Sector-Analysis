"""Step 4: compare the latest quarter with the one before, with help from Claude.

1. Pull each company's latest quarter (Yahoo first, SEC filings for any gaps)
2. Compare it with the quarter before (Python does the math, not the AI)
3. Ask Claude to search the web and explain what changed
4. Save the report and move anything older than two quarters to archive/

Needs a Claude login (ant auth login) or the ANTHROPIC_API_KEY environment
variable. Add --force to redo a quarter.
"""
import json
import sys
from datetime import date

import anthropic
import pandas as pd
import yfinance as yf

from config import (REPORTS, ROOT, SNAPSHOTS, TICKERS, last_finished_quarter,
                    previous_quarter, quarter_label)
from sec_data import sec_quarters

MODEL = "claude-sonnet-5-6"
MAX_SEARCHES = 8   # caps the cost of each run
KEEP = 2           # current quarter + last quarter stay out of the archive


def figures(revenue, net_income, source):
    return {"revenue": float(revenue), "net_income": float(net_income),
            "net_margin": float(net_income / revenue), "source": source}


def pull_company(ticker, wanted):
    """Return ({quarter: figures}, P/E) for the quarters we want."""
    stock = yf.Ticker(ticker)
    statement = stock.quarterly_income_stmt.reindex(["Total Revenue", "Net Income"])
    quarters = {}
    for day in statement.columns:
        revenue, net_income = statement[day]
        if pd.notna(revenue) and pd.notna(net_income):
            quarters[quarter_label(day)] = figures(revenue, net_income, "Yahoo")

    gaps = [q for q in wanted if q not in quarters]
    if gaps:
        print(f"{ticker}: Yahoo is missing {', '.join(gaps)}, checking SEC filings")
        try:
            filed = sec_quarters(ticker)
        except Exception as error:
            print(f"{ticker}: SEC lookup failed ({error})")
            filed = {}
        for q in gaps:
            if q in filed:
                quarters[q] = figures(*filed[q], "SEC")
    return quarters, stock.info.get("trailingPE")


def build_snapshot(quarter):
    """Collect this quarter and last quarter for all five companies."""
    before = previous_quarter(quarter)
    companies, missing = {}, []
    for ticker in TICKERS:
        quarters, pe = pull_company(ticker, [quarter, before])
        if quarter not in quarters or before not in quarters:
            missing.append(ticker)
            continue
        companies[ticker] = {"now": quarters[quarter], "before": quarters[before], "pe": pe}
    return {"quarter": quarter, "previous": before, "pulled": str(date.today()),
            "companies": companies}, missing


def comparison_table(snap):
    lines = [
        f"| Company | Revenue {snap['quarter']} | Change vs {snap['previous']} | Net margin "
        f"| Last quarter | Change | P/E when pulled |",
        "|---|---|---|---|---|---|---|",
    ]
    for ticker, c in snap["companies"].items():
        now, before = c["now"], c["before"]
        growth = now["revenue"] / before["revenue"] - 1
        margin_change = (now["net_margin"] - before["net_margin"]) * 100
        pe = f"{c['pe']:.1f}x" if c["pe"] else "n/a"
        lines.append(
            f"| {ticker} | ${now['revenue'] / 1e9:.1f}B | {growth:+.1%} | {now['net_margin']:.1%} "
            f"| {before['net_margin']:.1%} | {margin_change:+.1f} pts | {pe} |"
        )
    return "\n".join(lines)


def ask_claude(snap, table):
    """Have Claude search the web and explain the numbers. Returns (text, cited pages, searched pages)."""
    client = anthropic.Anthropic()
    prompt = f"""Here is a comparison of five U.S. defense contractors for {snap['quarter']}
against {snap['previous']}, calculated from Yahoo Finance and SEC filings:

{table}

Search the web for their {snap['quarter']} earnings and explain what changed.
Write markdown with these sections:
## What changed
Three bullets at most, one sentence each, covering the biggest moves.
## Why it changed
One bullet per company, one or two sentences each.
## What to watch next quarter

Rules: use the table's numbers and do not recalculate them. If a source disagrees
with the table, say so. If you can't find a reason, say that instead of guessing.
Cite a source for every outside fact. Write for someone reading a public report:
say "the table", never "your table", and don't describe your own checking.
P/E is trailing 12 months, so point out one-time gains or losses that distort it.
Do not give buy or sell advice. Start directly with the first heading."""

    messages = [{"role": "user", "content": prompt}]
    tools = [{"type": "web_search_20250305", "name": "web_search", "max_uses": MAX_SEARCHES}]
    blocks = []
    for _ in range(5):
        response = client.messages.create(
            model=MODEL, max_tokens=8000, messages=messages, tools=tools
        )
        blocks += response.content
        if response.stop_reason != "pause_turn":
            break
        # A long search can pause; send the reply back so Claude continues.
        messages.append({"role": "assistant", "content": response.content})
    if response.stop_reason != "end_turn":
        sys.exit(f"Claude didn't finish (stop reason: {response.stop_reason}). Nothing saved.")

    text, sources, searched = "", {}, {}
    for block in blocks:
        if block.type == "web_search_tool_result" and isinstance(block.content, list):
            for page in block.content:
                searched[page.url] = page.title or page.url
        if block.type == "text":
            text += block.text
            for cite in block.citations or []:
                if getattr(cite, "url", None):
                    sources[cite.url] = cite.title or cite.url
    start = text.find("## ")
    if start == -1:
        sys.exit("Claude's reply had no report in it. Nothing saved.")
    if not sources and not searched:
        sys.exit("Claude didn't use any web sources. Nothing saved.")
    return text[start:].strip(), sources, searched


def archive_old(folder, pattern):
    """Keep the newest KEEP files and move the rest to archive/."""
    for old in sorted(folder.glob(pattern))[:-KEEP]:
        (folder / "archive").mkdir(exist_ok=True)
        old.replace(folder / "archive" / old.name)
        print(f"Archived {old.name}")


def main():
    quarter = last_finished_quarter(date.today())
    report_path = REPORTS / f"{quarter}.md"
    if report_path.exists() and "--force" not in sys.argv:
        print(f"{quarter} report already exists. Use --force to redo it.")
        return

    snap, missing = build_snapshot(quarter)
    if missing:
        print(f"No {quarter} report yet. Still waiting on data for: {', '.join(missing)}")
        return

    table = comparison_table(snap)
    print(table)
    text, sources, searched = ask_claude(snap, table)

    REPORTS.mkdir(exist_ok=True)
    SNAPSHOTS.mkdir(parents=True, exist_ok=True)
    from_sec = [t for t, c in snap["companies"].items()
                if "SEC" in (c["now"]["source"], c["before"]["source"])]
    data_note = "Yahoo Finance" + (f" (SEC filings for {', '.join(from_sec)})" if from_sec else "")
    # Prefer pages Claude cited; otherwise list what it searched, labeled that way
    heading = "Sources" if sources else "Pages searched (none cited directly)"
    source_list = "\n".join(f"- [{title}]({url})" for url, title in (sources or searched).items())
    report_path.write_text(
        f"# Defense Sector Report: {quarter} vs {snap['previous']}\n\n"
        f"*Data pulled {snap['pulled']}. Numbers calculated in Python from {data_note}; "
        f"commentary written by Claude ({MODEL}) using web search.*\n\n"
        f"{table}\n\n{text}\n\n## {heading}\n{source_list}\n"
    )
    (SNAPSHOTS / f"{quarter}.json").write_text(json.dumps(snap, indent=2))
    archive_old(REPORTS, "*-Q*.md")
    archive_old(SNAPSHOTS, "*-Q*.json")
    print(f"Saved {report_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
