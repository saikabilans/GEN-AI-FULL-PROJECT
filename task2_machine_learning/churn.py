from pathlib import Path
import pandas as pd
import joblib

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)


def train_churn_model():
    path = DATA_DIR / "customer_features.csv"

    if not path.exists():
        raise FileNotFoundError(
            "Run preprocessing.py before churn.py"
        )

    df = pd.read_csv(path)

    numeric_features = [
        "age",
        "total_orders",
        "total_spent",
        "average_order_value",
        "days_since_last_purchase"
    ]

    categorical_features = [
        "gender",
        "area",
        "membership_type"
    ]

    features = numeric_features + categorical_features

    X = df[features]
    y = df["churn_risk"].astype(int)

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median"))
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer([
        ("numeric", numeric_pipeline, numeric_features),
        ("categorical", categorical_pipeline, categorical_features)
    ])

    class_counts = y.value_counts()

    if len(class_counts) >= 2 and class_counts.min() >= 2:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=0.25,
            random_state=42,
            stratify=y
        )
    else:
        X_train, X_test, y_train, y_test = X, X, y, y

    if y.nunique() < 2:
        classifier = DummyClassifier(strategy="most_frequent")
        print("Warning: Only one churn class is available.")
        print("Using a baseline model for demonstration.")
    else:
        classifier = RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            class_weight="balanced"
        )

    model = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", classifier)
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print("\nCUSTOMER CHURN RESULTS")
    print("Accuracy:", accuracy_score(y_test, predictions))
    print(classification_report(
        y_test, predictions, zero_division=0
    ))

    model_path = MODEL_DIR / "churn_model.pkl"
    joblib.dump(model, model_path)

    print("Churn model saved:", model_path)


if __name__ == "__main__":
    train_churn_model()