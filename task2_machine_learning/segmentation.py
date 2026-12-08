from pathlib import Path
import pandas as pd
import joblib

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)


def train_customer_segmentation():
    path = DATA_DIR / "customer_features.csv"

    if not path.exists():
        raise FileNotFoundError(
            "Run preprocessing.py before segmentation.py"
        )

    df = pd.read_csv(path)

    features = [
        "age",
        "total_orders",
        "total_spent",
        "average_order_value",
        "days_since_last_purchase"
    ]

    X = df[features].copy()

    X = X.fillna(X.median())

    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(X)

    number_of_clusters = min(3, len(df))

    if number_of_clusters < 2:
        raise ValueError("At least 2 customers are required.")

    model = KMeans(
        n_clusters=number_of_clusters,
        random_state=42,
        n_init=10
    )

    df["customer_segment"] = model.fit_predict(scaled_data)

    segment_names = {
        0: "Regular Customers",
        1: "High Value Customers",
        2: "Occasional Customers"
    }

    df["segment_name"] = df["customer_segment"].map(
        segment_names
    )

    output = DATA_DIR / "customer_segments.csv"
    df.to_csv(output, index=False)

    model_path = MODEL_DIR / "customer_segmentation.pkl"

    joblib.dump({
        "scaler": scaler,
        "model": model,
        "features": features
    }, model_path)

    print("\nCUSTOMER SEGMENTATION RESULTS")
    print(df["segment_name"].value_counts())
    print("Segment data saved:", output)
    print("Segmentation model saved:", model_path)


if __name__ == "__main__":
    train_customer_segmentation()