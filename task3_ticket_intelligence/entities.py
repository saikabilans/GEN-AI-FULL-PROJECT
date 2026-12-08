from pathlib import Path
import json
import re
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
TICKET_FILE = BASE_DIR / "data" / "raw" / "support_tickets.json"
PRODUCT_FILE = BASE_DIR / "data" / "raw" / "products.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def load_json_list(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)
    if isinstance(data, dict):
        for key in ("tickets", "support_tickets", "data", "records"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
    if not isinstance(data, list):
        raise ValueError("The JSON file must contain a list of records.")
    return pd.DataFrame(data)

def load_product_names():
    if not PRODUCT_FILE.exists():
        print("products.csv not found; product extraction will be skipped.")
        return []
    products = pd.read_csv(PRODUCT_FILE)
    name_column = next((c for c in ("product_name", "name", "product", "item_name")
                        if c in products.columns), None)
    if name_column is None:
        print("Product name column not found in products.csv.")
        return []
    return products[name_column].dropna().astype(str).unique().tolist()

def get_ticket_text(row):
    fields = ("subject", "title", "description", "message", "issue", "ticket_text")
    return " ".join(str(row[field]) for field in fields
                    if field in row.index and pd.notna(row[field]))

def extract_entities(row, product_names):
    text = get_ticket_text(row)
    found_products = []
    for product in product_names:
        pattern = r"\\b" + re.escape(product) + r"\\b"
        if re.search(pattern, text, flags=re.IGNORECASE):
            found_products.append(product)
    emails = re.findall(r"[\\w.+-]+@[\\w.-]+\\.[A-Za-z]{2,}", text)
    return {
        "extracted_ticket_id": row.get("ticket_id", row.get("id", "Not available")),
        "extracted_customer_id": row.get("customer_id", "Not available"),
        "extracted_product_names": ", ".join(found_products),
        "extracted_email_addresses": ", ".join(sorted(set(emails)))
    }

def run_entity_extraction():
    tickets = load_json_list(TICKET_FILE)
    if tickets.empty:
        raise ValueError("No tickets found.")
    products = load_product_names()
    extracted = tickets.apply(lambda row: extract_entities(row, products),
                              axis=1, result_type="expand")
    result = pd.concat([tickets.reset_index(drop=True),
                        extracted.reset_index(drop=True)], axis=1)
    output = OUTPUT_DIR / "ticket_entities.csv"
    result.to_csv(output, index=False)
    print("Entity extraction completed.")
    print(result[["extracted_ticket_id", "extracted_customer_id",
                  "extracted_product_names", "extracted_email_addresses"]].head())
    print("Saved:", output)

if __name__ == "__main__":
    run_entity_extraction()
