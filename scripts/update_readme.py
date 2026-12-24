"""Step 5: rewrite the findings in the README from the latest data.

Only text between the AUTO markers changes. Key findings come straight from the
data; the quarterly bullets come from the latest Claude report.
"""
import pandas as pd

from config import COMPANIES, DATA, REPORTS, ROOT

README = ROOT / "README.md"


def key_findings():
    fin = pd.read_csv(DATA / "financials.csv").dropna()
    val = pd.read_csv(DATA / "valuation.csv").set_index("Ticker")
    margins = fin.pivot(index="Year", columns="Ticker", values="Net Margin")
    revenue = fin.pivot(index="Year", columns="Ticker", values="Revenue")
    first, last = margins.index.min(), margins.index.max()

    growth = (revenue.loc[last] / revenue.loc[first] - 1).dropna()
    spread = margins.max() - margins.min()
    steady = spread.idxmin()
    drop = margins.max() - margins.loc[last]
    slid = drop.idxmax()
    pe = val["P/E Ratio"].dropna()
    debt = val["Debt to Equity"].dropna()
    low, high = pe.idxmin(), pe.idxmax()

    lines = [
        f"- **Fastest growth:** {COMPANIES[growth.idxmax()]} grew revenue {growth.max():.0%} "
        f"from {first} to {last}. {COMPANIES[growth.idxmin()]} was slowest at {growth.min():.0%}.",
        f"- **Steadiest margins:** {COMPANIES[steady]} kept its net margin between "
        f"{margins[steady].min():.1%} and {margins[steady].max():.1%}.",
        f"- **Furthest below its best year:** {COMPANIES[slid]}'s net margin was "
        f"{margins.loc[last, slid]:.1%} in {last}, down from {margins[slid].max():.1%} "
        f"in {margins[slid].idxmax()}.",
        f"- **Valuation:** {COMPANIES[low]} has the lowest P/E at {pe[low]:.1f}x and "
        f"{COMPANIES[high]} the highest at {pe[high]:.1f}x, against a peer median of "
        f"{pe.median():.1f}x.",
        f"- **Most debt:** {COMPANIES[debt.idxmax()]} owes {debt.max() / 100:.1f}x its equity. "
        f"The next highest is {debt.nlargest(2).iloc[1] / 100:.1f}x.",
        "",
        f"*Prices and ratios as of {val['Pulled'].iloc[0]}.*",
    ]
    return "\n".join(lines)


def latest_quarter():
    reports = sorted(REPORTS.glob("*-Q*.md"))
    if not reports:
        return "*The first quarterly report hasn't been generated yet.*"
    path = reports[-1]
    text = path.read_text()
    title = text.splitlines()[0].split(": ", 1)[1]
    table = "\n".join(line for line in text.splitlines() if line.startswith("|"))
    changed = text.split("## What changed", 1)[-1].split("\n## ", 1)[0].strip()
    return (f"### {title}\n\n{table}\n\n{changed}\n\n"
            f"*Bullets written by Claude using web search. "
            f"[Full report with sources](reports/{path.name})*")


def fill(text, name, content):
    start, end = f"<!-- AUTO:{name} -->", f"<!-- END:{name} -->"
    before, rest = text.split(start, 1)
    after = rest.split(end, 1)[1]
    return f"{before}{start}\n{content}\n{end}{after}"


def main():
    text = README.read_text()
    text = fill(text, "FINDINGS", key_findings())
    text = fill(text, "QUARTER", latest_quarter())
    README.write_text(text)
    print("Updated README findings")


if __name__ == "__main__":
    main()
