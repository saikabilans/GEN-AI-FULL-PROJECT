import csv
import json


def test_raw_data_folder_exists(raw_data_folder):
    assert raw_data_folder.is_dir(), "data/raw folder was not found."


def test_customer_csv_can_be_read(raw_data_folder):
    path = raw_data_folder / "customers.csv"
    assert path.is_file(), "customers.csv was not found."
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    assert rows, "customers.csv has a header but no data rows."


def test_sales_csv_can_be_read(raw_data_folder):
    path = raw_data_folder / "sales.csv"
    assert path.is_file(), "sales.csv was not found."
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    assert rows, "sales.csv has a header but no data rows."