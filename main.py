"""SalesClean report generator.

Reads the messy sales CSV, cleans and validates every row, rejects bad rows
with a reason instead of crashing, and writes three verified output files:
output/report.txt, output/rejected_rows.csv and output/clean_transactions.json.

Run it with: python main.py
"""

import csv
import json
from pathlib import Path

from cleaning import clean_row
from reporting import (average_paid_order, counts_by_status, distinct_customers,
                       largest_paid_order, paid_revenue, revenue_by_key,
                       top_customer)
from validation import validate_row

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_FILE = PROJECT_ROOT / "data" / "sales_transactions.csv"
OUTPUT_DIR = PROJECT_ROOT / "output"
REPORT_FILE = OUTPUT_DIR / "report.txt"
REJECTED_FILE = OUTPUT_DIR / "rejected_rows.csv"
CLEAN_JSON_FILE = OUTPUT_DIR / "clean_transactions.json"


def load_rows(path):
    """Read the CSV with csv.DictReader and return the raw row dictionaries."""
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def process_rows(cleaned_rows):
    """Split cleaned rows into valid rows and rejected (row_number, id, reason) records."""
    valid_rows = []
    rejected_rows = []
    seen_ids = set()
    for row_number, row in enumerate(cleaned_rows, start=1):
        try:
            validated = validate_row(row, seen_ids)
        except ValueError as error:
            rejected_rows.append((row_number, row["transaction_id"], str(error)))
            continue
        seen_ids.add(validated["transaction_id"])
        valid_rows.append(validated)
    return valid_rows, rejected_rows


def build_report(rows_read, valid_rows, rejected_rows):
    """Return the report as one string with every figure and the three breakdowns."""
    largest_id, largest_value = largest_paid_order(valid_rows)
    customer_name, customer_revenue = top_customer(valid_rows)
    statuses = counts_by_status(valid_rows)

    lines = [
        "SalesClean report",
        "=================",
        f"Rows read: {rows_read}",
        f"Valid rows: {len(valid_rows)}",
        f"Rejected rows: {len(rejected_rows)}",
        f"Paid rows: {statuses['paid']}",
        f"Paid revenue (EGP): {paid_revenue(valid_rows):.2f}",
        f"Average paid order value (EGP): {average_paid_order(valid_rows):.2f}",
        f"Largest paid order: {largest_id} ({largest_value:.2f} EGP)",
        f"Top customer by paid revenue: {customer_name} ({customer_revenue:.2f} EGP)",
        f"Distinct customers among valid rows: {distinct_customers(valid_rows)}",
        "",
        "Valid rows per status",
        "---------------------",
    ]
    for status in ("paid", "pending", "refunded", "cancelled"):
        lines.append(f"{status}: {statuses[status]}")

    for title, key in (("Paid revenue by city", "city"),
                       ("Paid revenue by month", "date"),
                       ("Paid revenue by product", "product")):
        lines.extend(["", title, "-" * len(title)])
        for group, amount in revenue_by_key(valid_rows, key).items():
            lines.append(f"{group}: {amount:.2f}")

    return "\n".join(lines) + "\n"


def write_report(text):
    """Write report.txt, creating the output folder when it is missing."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text(text, encoding="utf-8")


def write_rejected(rejected_rows):
    """Write rejected_rows.csv with the header row_number,transaction_id,reason."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with REJECTED_FILE.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["row_number", "transaction_id", "reason"])
        writer.writerows(rejected_rows)


def write_clean_json(valid_rows):
    """Write clean_transactions.json as a list of dictionaries with indent 2."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with CLEAN_JSON_FILE.open("w", encoding="utf-8") as handle:
        json.dump(valid_rows, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def main():
    """Run the whole pipeline: load, clean, validate, report, write."""
    if not DATA_FILE.is_file():
        print(f"Input file not found: {DATA_FILE}")
        return

    raw_rows = load_rows(DATA_FILE)
    cleaned_rows = [clean_row(row) for row in raw_rows]
    valid_rows, rejected_rows = process_rows(cleaned_rows)

    write_report(build_report(len(raw_rows), valid_rows, rejected_rows))
    write_rejected(rejected_rows)
    write_clean_json(valid_rows)

    print(f"Rows read: {len(raw_rows)} | valid: {len(valid_rows)} | rejected: {len(rejected_rows)}")
    print(f"Paid revenue (EGP): {paid_revenue(valid_rows):.2f}")
    print(f"Wrote {REPORT_FILE.name}, {REJECTED_FILE.name} and {CLEAN_JSON_FILE.name} in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
