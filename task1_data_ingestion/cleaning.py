from pathlib import Path
import pandas as pd

from .ingestion import DataIngestion


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DATA = PROJECT_ROOT / "data" / "processed"


def clean_dataframe(df, date_columns=None, numeric_columns=None):
    df = df.copy()

    df = df.drop_duplicates()


    for column in df.select_dtypes(include=["object", "str"]).columns:
        df[column] = df[column].apply(
            lambda value: value.strip() if isinstance(value, str) else value
        )

    if numeric_columns:
        for column in numeric_columns:
            if column in df.columns:
                df[column] = pd.to_numeric(
                    df[column], errors="coerce"
                )

    if date_columns:
        for column in date_columns:
            if column in df.columns:
                df[column] = pd.to_datetime(
                    df[column], errors="coerce"
                )

    for column in df.columns:
        if pd.api.types.is_numeric_dtype(df[column]):
            df[column] = df[column].fillna(df[column].median())
        elif pd.api.types.is_datetime64_any_dtype(df[column]):
            continue
        else:
            df[column] = df[column].fillna("Unknown")

    return df


def run_cleaning():

    PROCESSED_DATA.mkdir(parents=True, exist_ok=True)

    ingestion = DataIngestion()
    data = ingestion.load_all_data()

    customers = clean_dataframe(
        data["customers"],
        date_columns=["registration_date"],
        numeric_columns=["customer_id", "age"]
    )

    sales = clean_dataframe(
        data["sales"],
        date_columns=["sale_date"],
        numeric_columns=[
            "bill_number", "customer_id", "employee_id",
            "quantity", "unit_selling_price_inr",
            "discount_inr", "gross_amount_inr",
            "net_amount_inr"
        ]
    )

    products = clean_dataframe(
        data["products"],
        date_columns=["expiry_date"],
        numeric_columns=[
            "purchase_price_inr", "selling_price_inr",
            "stock_quantity"
        ]
    )

    employees = clean_dataframe(data["employees"])

    tickets = pd.DataFrame(data["tickets"])
    tickets = clean_dataframe(
        tickets,
        date_columns=["created_date"],
        numeric_columns=["ticket_id", "customer_id"]
    )

    datasets = {
        "cleaned_customers.csv": customers,
        "cleaned_sales.csv": sales,
        "cleaned_products.csv": products,
        "cleaned_employees.csv": employees,
        "cleaned_support_tickets.csv": tickets
    }

    print("\nFRESHMART DATA CLEANING")
    print("=" * 40)

    for filename, df in datasets.items():
        output_path = PROCESSED_DATA / filename
        df.to_csv(output_path, index=False)

        print(f"{filename}: {len(df)} records saved")

    print("\nData cleaning completed successfully!")


if __name__ == "__main__":
    run_cleaning()