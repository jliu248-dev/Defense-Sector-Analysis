import pandas as pd
import matplotlib.pyplot as plt

# Load the data we saved earlier
df = pd.read_csv("data/financials.csv")

# Drop any rows with missing data (like that 2021 NaN row)
df = df.dropna()

# --- Chart 1: Revenue over time for each company ---
plt.figure(figsize=(10, 6))
for ticker in df["Ticker"].unique():
    company_data = df[df["Ticker"] == ticker].sort_values("Year")
    plt.plot(company_data["Year"], company_data["Revenue"], marker="o", label=ticker)

plt.title("Revenue Over Time")
plt.xlabel("Year")
plt.ylabel("Revenue ($)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.savefig("outputs/revenue_over_time.png")
print("Saved outputs/revenue_over_time.png")

# --- Chart 2: Net Margin over time for each company ---
plt.figure(figsize=(10, 6))
for ticker in df["Ticker"].unique():
    company_data = df[df["Ticker"] == ticker].sort_values("Year")
    plt.plot(company_data["Year"], company_data["Net Margin"], marker="o", label=ticker)

plt.title("Net Profit Margin Over Time")
plt.xlabel("Year")
plt.ylabel("Net Margin")
plt.legend()
plt.grid(True, alpha=0.3)
plt.savefig("outputs/margin_over_time.png")
print("Saved outputs/margin_over_time.png")

# --- Chart 3: Most recent year revenue comparison (bar chart) ---
latest_year = df["Year"].max()
latest_data = df[df["Year"] == latest_year].sort_values("Revenue", ascending=False)

plt.figure(figsize=(10, 6))
plt.bar(latest_data["Ticker"], latest_data["Revenue"])
plt.title(f"Revenue Comparison ({latest_year})")
plt.xlabel("Company")
plt.ylabel("Revenue ($)")
plt.savefig("outputs/revenue_comparison.png")
print("Saved outputs/revenue_comparison.png")

print("\nAll charts saved to outputs/ folder!")
plt.ylabel("Net Margin")
plt.legend()
plt.grid(True, alpha=0.3)
plt.savefig("outputs/margin_over_time.png")
print("Saved outputs/margin_over_time.png")

# --- Chart 3: Most recent year revenue comparison (bar chart) ---
latest_year = df["Year"].max()
latest_data = df[df["Year"] == latest_year].sort_values("Revenue", ascending=False)

plt.figure(figsize=(10, 6))
plt.bar(latest_data["Ticker"], latest_data["Revenue"])
plt.title(f"Revenue Comparison ({latest_year})")
plt.xlabel("Company")
plt.ylabel("Revenue ($)")
plt.savefig("outputs/revenue_comparison.png")
print("Saved outputs/revenue_comparison.png")

print("\nAll charts saved to outputs/ folder!")
