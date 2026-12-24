"""Settings and small helpers shared by every script."""
from datetime import timedelta
from pathlib import Path

import pandas as pd

COMPANIES = {
    "LMT": "Lockheed Martin",
    "RTX": "RTX",
    "NOC": "Northrop Grumman",
    "GD": "General Dynamics",
    "BA": "Boeing",
}
TICKERS = list(COMPANIES)

# SEC company IDs, used when Yahoo is missing a quarter
SEC_IDS = {"LMT": 936468, "RTX": 101829, "NOC": 1133421, "GD": 40533, "BA": 12927}

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"
REPORTS = ROOT / "reports"
SNAPSHOTS = DATA / "quarters"


def quarter_label(d):
    """Turn a quarter-end date into a label like 2026-Q3.

    Some companies close a day or two into the next month (Oct 1 is still Q3),
    so step back 15 days before working out the quarter.
    """
    d = pd.Timestamp(d) - timedelta(days=15)
    return f"{d.year}-Q{(d.month - 1) // 3 + 1}"


def last_finished_quarter(today):
    """The most recent calendar quarter that has fully ended."""
    q = (today.month - 1) // 3
    return f"{today.year}-Q{q}" if q else f"{today.year - 1}-Q4"


def previous_quarter(label):
    year, q = int(label[:4]), int(label[-1])
    return f"{year}-Q{q - 1}" if q > 1 else f"{year - 1}-Q4"
