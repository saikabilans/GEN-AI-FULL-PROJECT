from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"


def find_revenue_column(df):
    possible = [
        "net_amount_inr",
        "net_amount",
        "total_amount",
        "total_revenue",
        "amount"
    ]

    for column in possible:
        if column in df.columns:
            return column

    raise ValueError(
        f"Sales amount column not found. Columns: {list(df.columns)}"
    )


def prepare_customer_features():
    customers = pd.read_csv(DATA_DIR / "cleaned_customers.csv")
    sales = pd.read_csv(DATA_DIR / "cleaned_sales.csv")

    required = [
        "customer_id", "age", "gender",
        "area", "membership_type"
    ]

    for column in required:
        if column not in customers.columns:
            raise ValueError(f"Missing customer column: {column}")

    sales["sale_date"] = pd.to_datetime(
        sales["sale_date"], errors="coerce"
    )

    revenue_column = find_revenue_column(sales)

    sales[revenue_column] = pd.to_numeric(
        sales[revenue_column], errors="coerce"
    ).fillna(0)

    sales = sales.dropna(subset=["customer_id", "sale_date"])

    latest_date = sales["sale_date"].max()

    summary = sales.groupby("customer_id").agg(
        total_orders=("customer_id", "count"),
        total_spent=(revenue_column, "sum"),
        average_order_value=(revenue_column, "mean"),
        last_purchase=("sale_date", "max")
    ).reset_index()

    summary["days_since_last_purchase"] = (
        latest_date - summary["last_purchase"]
    ).dt.days

    features = customers.merge(
        summary, on="customer_id", how="left"
    )

    numeric = [
        "total_orders",
        "total_spent",
        "average_order_value",
        "days_since_last_purchase"
    ]

    features[numeric] = features[numeric].fillna(0)

    features["churn_risk"] = (
        features["days_since_last_purchase"] >= 14
    ).astype(int)

    output = DATA_DIR / "customer_features.csv"
    features.to_csv(output, index=False)

    print("Customer features created successfully!")
    print("Customers:", len(features))
    print("Churn risk labels:")
    print(features["churn_risk"].value_counts())
    print("Saved:", output)


if __name__ == "__main__":
    prepare_customer_features()