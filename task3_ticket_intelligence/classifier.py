from pathlib import Path
import json
import re
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
import joblib

BASE_DIR = Path(__file__).resolve().parent.parent
TICKET_FILE = BASE_DIR / "data" / "raw" / "support_tickets.json"
OUTPUT_DIR = BASE_DIR / "data" / "processed"
MODEL_DIR = BASE_DIR / "models"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

CATEGORY_KEYWORDS = {
    "Payment": ["payment", "paid", "refund", "billing", "charged", "invoice", "upi", "card"],
    "Delivery": ["delivery", "delivered", "late", "order", "courier", "shipping", "missing order"],
    "Product": ["product", "damaged", "expired", "quality", "item", "packaging", "wrong item"],
    "Staff": ["staff", "employee", "cashier", "rude", "behaviour", "behavior", "service"],
    "Account": ["account", "login", "password", "profile", "sign in"],
}

def load_tickets():
    if not TICKET_FILE.exists():
        raise FileNotFoundError(f"Ticket file not found: {TICKET_FILE}")
    with open(TICKET_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)
    if isinstance(data, dict):
        for key in ("tickets", "support_tickets", "data", "records"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
    if not isinstance(data, list):
        raise ValueError("support_tickets.json must contain a list of ticket records.")
    return pd.DataFrame(data)

def get_ticket_text(row):
    fields = ("subject", "title", "description", "message", "issue", "ticket_text")
    return " ".join(str(row[field]) for field in fields
                    if field in row.index and pd.notna(row[field])).strip()

def classify_with_keywords(ticket_text):
    text = ticket_text.lower()
    scores = {
        category: sum(1 for word in words
                      if re.search(r"\\b" + re.escape(word) + r"\\b", text))
        for category, words in CATEGORY_KEYWORDS.items()
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "Other"

def train_model_if_labels_exist(tickets):
    label_column = next((c for c in ("category", "ticket_category", "label")
                         if c in tickets.columns), None)
    if label_column is None:
        return None
    training = tickets.copy()
    training["ticket_text"] = training.apply(get_ticket_text, axis=1)
    training = training.dropna(subset=[label_column])
    training = training[training["ticket_text"].str.strip() != ""]
    counts = training[label_column].astype(str).value_counts()
    if len(counts) < 2 or counts.min() < 2:
        print("Not enough labelled examples; using keyword classification.")
        return None
    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=3000)),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced"))
    ])
    model.fit(training["ticket_text"], training[label_column].astype(str))
    model_path = MODEL_DIR / "ticket_classifier.pkl"
    joblib.dump(model, model_path)
    print("Trained model saved:", model_path)
    return model

def run_classification():
    tickets = load_tickets()
    if tickets.empty:
        raise ValueError("No tickets found.")
    tickets["ticket_text"] = tickets.apply(get_ticket_text, axis=1)
    model = train_model_if_labels_exist(tickets)
    if model is not None:
        tickets["predicted_category"] = model.predict(tickets["ticket_text"])
        tickets["classification_method"] = "TF-IDF + Logistic Regression"
    else:
        tickets["predicted_category"] = tickets["ticket_text"].apply(classify_with_keywords)
        tickets["classification_method"] = "Explainable keyword baseline"
    output = OUTPUT_DIR / "ticket_classification.csv"
    tickets.to_csv(output, index=False)
    print("Ticket classification completed.")
    print(tickets[["predicted_category", "classification_method"]].head())
    print("Saved:", output)

if __name__ == "__main__":
    run_classification()
