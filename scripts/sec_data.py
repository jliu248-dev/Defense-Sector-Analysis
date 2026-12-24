"""Backup data source: quarterly revenue and net income from SEC filings.

Yahoo sometimes has blank quarters. The SEC publishes the numbers from every
10-Q and 10-K for free, so this fills the gaps.
"""
import os

import pandas as pd
import requests

from config import SEC_IDS, quarter_label

URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{:010d}.json"

REVENUE_TAGS = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"]
INCOME_TAGS = ["NetIncomeLoss"]


def contact_header():
    """The SEC blocks scripts that don't give a contact email."""
    email = os.environ.get("SEC_EMAIL") or input("Your email (the SEC requires one): ").strip()
    return {"User-Agent": f"Justin Liu {email}"}


def by_quarter(facts, tag):
    """Return {quarter: value} for one line item."""
    rows = facts.get(tag, {}).get("units", {}).get("USD", [])
    periods = {}
    # Later filings overwrite earlier ones, so corrected numbers win
    for row in sorted(rows, key=lambda r: r["filed"]):
        if "start" in row:
            periods[(row["start"], row["end"])] = row["val"]

    quarters, years = {}, {}
    for (start, end), value in periods.items():
        days = (pd.Timestamp(end) - pd.Timestamp(start)).days
        if 80 <= days <= 100:
            quarters[quarter_label(end)] = value
        elif 350 <= days <= 380:
            years[quarter_label(end)[:4]] = value

    # Q4 isn't reported on its own: it's the full year minus the first three quarters
    for year, total in years.items():
        first_three = [quarters.get(f"{year}-Q{q}") for q in (1, 2, 3)]
        if f"{year}-Q4" not in quarters and None not in first_three:
            quarters[f"{year}-Q4"] = total - sum(first_three)
    return quarters


def first_available(facts, tags):
    merged = {}
    for tag in tags:
        for quarter, value in by_quarter(facts, tag).items():
            merged.setdefault(quarter, value)
    return merged


def sec_quarters(ticker):
    """Return {quarter: (revenue, net_income)} for one company."""
    response = requests.get(URL.format(SEC_IDS[ticker]), headers=contact_header(), timeout=60)
    response.raise_for_status()
    facts = response.json()["facts"]["us-gaap"]
    revenue = first_available(facts, REVENUE_TAGS)
    income = first_available(facts, INCOME_TAGS)
    return {q: (revenue[q], income[q]) for q in revenue if q in income}
