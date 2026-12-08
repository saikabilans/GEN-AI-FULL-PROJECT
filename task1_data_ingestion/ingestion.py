import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA = PROJECT_ROOT / "data" / "raw"


class DataIngestion:

    def load_csv(self, filename):
        path = RAW_DATA / filename

        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        return pd.read_csv(path)

    def load_excel(self, filename):
        path = RAW_DATA / filename

        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        return pd.read_excel(path)

    def load_json(self, filename):
        path = RAW_DATA / filename

        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)

    def load_all_data(self):
        return {
            "customers": self.load_csv("customers.csv"),
            "sales": self.load_csv("sales.csv"),
            "products": self.load_csv("products.csv"),
            "employees": self.load_csv("employees.csv"),
            "company": self.load_json("company_details.json"),
            "tickets": self.load_json("support_tickets.json")
        }


if __name__ == "__main__":

    ingestion = DataIngestion()
    data = ingestion.load_all_data()

    print("\nFRESHMART DATA INGESTION")
    print("=" * 40)

    for name, dataset in data.items():
        if isinstance(dataset, pd.DataFrame):
            print(f"{name}: {len(dataset)} records")
        elif isinstance(dataset, list):
            print(f"{name}: {len(dataset)} records")
        else:
            print(f"{name}: Successfully loaded")

    print("\nAll source files loaded successfully!")