from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DATA = PROJECT_ROOT / "data" / "processed"
REPORTS = PROJECT_ROOT / "reports"


def run_analytics():

    REPORTS.mkdir(parents=True, exist_ok=True)

    sales_path = PROCESSED_DATA / "cleaned_sales.csv"
    products_path = PROCESSED_DATA / "cleaned_products.csv"

    if not sales_path.exists() or not products_path.exists():
        raise FileNotFoundError(
            "Cleaned data not found. Run cleaning.py first."
        )

    sales = pd.read_csv(sales_path)
    products = pd.read_csv(products_path)

    if sales.empty:
        print("No sales records available for analysis.")
        return

    sales["sale_date"] = pd.to_datetime(
        sales["sale_date"], errors="coerce"
    )

    sales["net_amount_inr"] = pd.to_numeric(
        sales["net_amount_inr"], errors="coerce"
    )

    total_transactions = len(sales)
    total_revenue = sales["net_amount_inr"].sum()
    average_sale = sales["net_amount_inr"].mean()

    summary = pd.DataFrame({
        "Metric": [
            "Total Transactions",
            "Total Revenue (INR)",
            "Average Sale (INR)"
        ],
        "Value": [
            total_transactions,
            round(total_revenue, 2),
            round(average_sale, 2)
        ]
    })

    summary.to_csv(
        REPORTS / "sales_summary.csv", index=False
    )

    branch_sales = (
        sales.groupby("branch_id", as_index=False)
        ["net_amount_inr"].sum()
    )

    branch_sales = branch_sales.sort_values(
        "net_amount_inr", ascending=False
    )

    branch_sales.to_csv(
        REPORTS / "sales_by_branch.csv", index=False
    )

    product_sales = (
        sales.groupby("product_id", as_index=False)
        .agg(
            total_quantity=("quantity", "sum"),
            total_revenue=("net_amount_inr", "sum")
        )
    )

    product_sales = product_sales.merge(
        products[["product_id", "product_name", "category"]],
        on="product_id",
        how="left"
    )

    product_sales = product_sales.sort_values(
        "total_quantity", ascending=False
    )

    product_sales.to_csv(
        REPORTS / "top_selling_products.csv", index=False
    )

    daily_sales = (
        sales.dropna(subset=["sale_date"])
        .groupby("sale_date", as_index=False)
        ["net_amount_inr"].sum()
    )

    daily_sales.to_csv(
        REPORTS / "daily_sales.csv", index=False
    )

    if not daily_sales.empty:
        plt.figure(figsize=(10, 5))
        plt.plot(
            daily_sales["sale_date"],
            daily_sales["net_amount_inr"],
            marker="o"
        )
        plt.title("FreshMart Daily Sales")
        plt.xlabel("Date")
        plt.ylabel("Revenue (INR)")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(REPORTS / "daily_sales_chart.png")
        plt.close()

    plt.figure(figsize=(8, 5))
    plt.bar(
        branch_sales["branch_id"],
        branch_sales["net_amount_inr"]
    )
    plt.title("FreshMart Sales by Branch")
    plt.xlabel("Branch")
    plt.ylabel("Revenue (INR)")
    plt.tight_layout()
    plt.savefig(REPORTS / "branch_sales_chart.png")
    plt.close()

    print("\nFRESHMART SALES ANALYTICS")
    print("=" * 40)
    print(f"Total transactions: {total_transactions}")
    print(f"Total revenue: INR {total_revenue:,.2f}")
    print(f"Average sale: INR {average_sale:,.2f}")

    print("\nSales by branch:")
    print(branch_sales.to_string(index=False))

    print("\nTop-selling products:")
    print(product_sales.head(5).to_string(index=False))

    print("\nAnalytics completed successfully!")
    print(f"Reports saved in: {REPORTS}")


if __name__ == "__main__":
    run_analytics()