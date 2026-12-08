from pathlib import Path
import pandas as pd
import joblib

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)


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
        f"Sales amount column not found: {list(df.columns)}"
    )


def train_revenue_model():
    path = DATA_DIR / "cleaned_sales.csv"
    df = pd.read_csv(path)

    revenue_column = find_revenue_column(df)

    df["sale_date"] = pd.to_datetime(
        df["sale_date"], errors="coerce"
    )

    df[revenue_column] = pd.to_numeric(
        df[revenue_column], errors="coerce"
    )

    df = df.dropna(
        subset=["sale_date", revenue_column]
    )

    daily_sales = df.groupby("sale_date").agg(
        daily_revenue=(revenue_column, "sum"),
        transactions=("sale_date", "count")
    ).reset_index()

    daily_sales["day"] = daily_sales["sale_date"].dt.day
    daily_sales["month"] = daily_sales["sale_date"].dt.month
    daily_sales["day_of_week"] = (
        daily_sales["sale_date"].dt.dayofweek
    )

    features = ["day", "month", "day_of_week", "transactions"]

    X = daily_sales[features]
    y = daily_sales["daily_revenue"]

    if len(daily_sales) < 4:
        raise ValueError(
            "At least 4 days of sales data are needed."
        )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.25,
        random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print("\nDAILY REVENUE PREDICTION")
    print("Mean Absolute Error:",
          mean_absolute_error(y_test, predictions))

    if len(y_test) > 1:
        print("R2 Score:", r2_score(y_test, predictions))

    model_path = MODEL_DIR / "revenue_model.pkl"
    joblib.dump(model, model_path)

    print("Revenue model saved:", model_path)

    daily_sales.to_csv(
        DATA_DIR / "daily_revenue_features.csv",
        index=False
    )


if __name__ == "__main__":
    train_revenue_model()