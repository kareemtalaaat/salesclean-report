"""Self-checks for SalesClean: compare every figure with a hand calculation.

The expected values below were worked out by hand from data/sales_transactions.csv
before this script was run: 15 data rows, 9 valid, 6 rejected, and paid revenue
of 11921.50 EGP. Only the actual values come from the project functions.

Run it with: python checks.py
"""

from cleaning import clean_row
from main import DATA_FILE, load_rows, process_rows
from reporting import (average_paid_order, counts_by_status, distinct_customers,
                       largest_paid_order, paid_revenue, revenue_by_key,
                       top_customer)

raw_rows = load_rows(DATA_FILE)
cleaned_rows = [clean_row(row) for row in raw_rows]
valid_rows, rejected_rows = process_rows(cleaned_rows)


def show(label, condition):
    """Print one labelled True or False line."""
    print(f"{label}: {condition}")


# Counts, typed by hand from the file: 15 data rows, 9 valid, 6 rejected.
show("Rows read == 15", len(raw_rows) == 15)
show("Valid rows == 9", len(valid_rows) == 9)
show("Rejected rows == 6", len(rejected_rows) == 6)
show("Valid + rejected == rows read", len(valid_rows) + len(rejected_rows) == len(raw_rows))
show("Rejected row numbers == [5, 6, 7, 10, 14, 15]",
     [row[0] for row in rejected_rows] == [5, 6, 7, 10, 14, 15])

# Money figures, worked out by hand.
show("Paid revenue == 11921.50", paid_revenue(valid_rows) == 11921.50)
show("Average paid order == 1986.92", average_paid_order(valid_rows) == 1986.92)
show("Largest paid order == T009 / 6401.00", largest_paid_order(valid_rows) == ("T009", 6401.00))
show("Top customer == Ahmed / 6401.00", top_customer(valid_rows) == ("Ahmed", 6401.00))
show("Distinct customers == 7", distinct_customers(valid_rows) == 7)

# Status counts and the three breakdowns.
show("Status counts == paid 6, pending 1, refunded 1, cancelled 1",
     counts_by_status(valid_rows) == {"paid": 6, "pending": 1, "refunded": 1, "cancelled": 1})
show("Paid revenue by city == Alexandria 3200.50, Cairo 1200.00, Giza 7521.00",
     revenue_by_key(valid_rows, "city") == {"Alexandria": 3200.50, "Cairo": 1200.00, "Giza": 7521.00})
show("Paid revenue by month == 2024-03 10721.50, 2024-04 1200.00",
     revenue_by_key(valid_rows, "date") == {"2024-03": 10721.50, "2024-04": 1200.00})
show("Paid revenue by product == Headset 300.00, Keyboard 1800.00, Monitor 9601.50, Mouse 220.00",
     revenue_by_key(valid_rows, "product") == {"Headset": 300.00, "Keyboard": 1800.00,
                                               "Monitor": 9601.50, "Mouse": 220.00})

# Cleaning rules, checked on the examples the brief names.
example = clean_row({"transaction_id": " T9 ", "date": "2024-03-01", "customer": " Karim ",
                     "city": "GIZA", "product": "Mouse", "quantity": " 2 ", "unit_price": "EGP 220",
                     "status": "Paid"})
show("clean_row titles the customer and city, lowercases status, strips EGP and spaces",
     (example["customer"], example["city"], example["status"], example["unit_price"]) ==
     ("Karim", "Giza", "paid", "220"))

# Line totals and the duplicate rule, checked on real rows.
show("Every valid row has line_total == quantity * unit_price",
     all(row["line_total"] == round(row["quantity"] * row["unit_price"], 2) for row in valid_rows))
show("Duplicate T003 is rejected with a duplicate reason",
     any(row[1] == "T003" and "duplicate" in row[2] for row in rejected_rows))
