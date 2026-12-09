import pandas as pd
import matplotlib.pyplot as plt

# Load data
df = pd.read_csv("sales_data.csv")

df["Date"] = pd.to_datetime(df["Date"])

# Calculate revenue and profit
df["Revenue"] = df["Quantity"] * df["Unit_Price"]

df["Profit"] = df["Quantity"] * (
    df["Unit_Price"] - df["Cost_Price"]
)

df["Month"] = df["Date"].dt.to_period("M").astype(str)

# Product analysis
product_report = df.groupby("Product").agg(
    Quantity_Sold=("Quantity", "sum"),
    Total_Revenue=("Revenue", "sum"),
    Total_Profit=("Profit", "sum")
).sort_values("Total_Revenue", ascending=False)

# Category analysis
category_report = df.groupby("Category").agg(
    Quantity_Sold=("Quantity", "sum"),
    Total_Revenue=("Revenue", "sum"),
    Total_Profit=("Profit", "sum")
)

# Monthly analysis
monthly_report = df.groupby("Month").agg(
    Total_Revenue=("Revenue", "sum"),
    Total_Profit=("Profit", "sum")
)

# General statistics
total_sales = df["Revenue"].sum()
total_profit = df["Profit"].sum()

profit_margin = (
    total_profit / total_sales * 100
    if total_sales else 0
)

print("\n===== BUSINESS SUMMARY =====")
print(f"Total Revenue: {total_sales:,.2f}")
print(f"Total Profit: {total_profit:,.2f}")
print(f"Profit Margin: {profit_margin:.2f}%")

print("\n===== PRODUCT PERFORMANCE =====")
print(product_report)

print("\n===== CATEGORY PERFORMANCE =====")
print(category_report)

print("\n===== MONTHLY PERFORMANCE =====")
print(monthly_report)

# Create summary
summary = pd.DataFrame({
    "Metric": [
        "Total Revenue",
        "Total Profit",
        "Profit Margin",
        "Total Orders",
        "Unique Products"
    ],
    "Value": [
        total_sales,
        total_profit,
        round(profit_margin, 2),
        len(df),
        df["Product"].nunique()
    ]
})

# Export multi-sheet Excel report
with pd.ExcelWriter("sales_report.xlsx") as writer:
    summary.to_excel(writer, sheet_name="Summary", index=False)
    df.to_excel(writer, sheet_name="Sales Data", index=False)
    product_report.to_excel(writer, sheet_name="Products")
    category_report.to_excel(writer, sheet_name="Categories")
    monthly_report.to_excel(writer, sheet_name="Monthly Sales")

# Monthly sales chart
monthly_report["Total_Revenue"].plot(
    kind="bar",
    title="Monthly Revenue"
)

plt.xlabel("Month")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig("monthly_sales.png")
plt.close()

# Top products chart
product_report["Total_Revenue"].head(5).plot(
    kind="bar",
    title="Top 5 Products by Revenue"
)

plt.xlabel("Product")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig("top_products.png")
plt.close()

print("\nProfessional reports generated successfully!")
