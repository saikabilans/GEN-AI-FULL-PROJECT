from pathlib import Path
import json
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
TICKET_FILE = BASE_DIR / "data" / "raw" / "support_tickets.json"
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

POSITIVE_WORDS = {"good", "great", "excellent", "thank", "thanks", "happy",
                  "helpful", "quick", "resolved", "satisfied", "love", "perfect"}
NEGATIVE_WORDS = {"bad", "poor", "angry", "upset", "unhappy", "damaged", "broken",
                  "wrong", "late", "missing", "refund", "problem", "issue",
                  "complaint", "rude", "terrible", "disappointed", "expired"}
URGENT_WORDS = {"urgent", "immediately", "emergency", "unsafe", "fraud",
                "allergic", "injury", "danger", "serious"}
HIGH_WORDS = {"refund", "charged", "payment", "damaged", "expired", "missing",
              "wrong", "not received", "cannot use", "can't use"}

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

def detect_sentiment(text):
    words = set(text.lower().split())
    positive = len(words & POSITIVE_WORDS)
    negative = len(words & NEGATIVE_WORDS)
    if negative > positive:
        return "Negative"
    if positive > negative:
        return "Positive"
    return "Neutral"

def detect_priority(text):
    lower = text.lower()
    if any(word in lower for word in URGENT_WORDS):
        return "Urgent"
    if any(word in lower for word in HIGH_WORDS):
        return "High"
    if any(word in lower for word in ("please", "help", "issue", "problem")):
        return "Medium"
    return "Low"

def run_sentiment_analysis():
    tickets = load_tickets()
    if tickets.empty:
        raise ValueError("No tickets found.")
    tickets["ticket_text"] = tickets.apply(get_ticket_text, axis=1)
    tickets["sentiment"] = tickets["ticket_text"].apply(detect_sentiment)
    tickets["priority"] = tickets["ticket_text"].apply(detect_priority)
    tickets["analysis_method"] = "Explainable keyword baseline"
    output = OUTPUT_DIR / "ticket_sentiment_priority.csv"
    tickets.to_csv(output, index=False)
    print("Sentiment and priority analysis completed.")
    print(tickets[["sentiment", "priority"]].head())
    print("Saved:", output)

if __name__ == "__main__":
    run_sentiment_analysis()
