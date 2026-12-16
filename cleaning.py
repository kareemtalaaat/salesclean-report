"""Cleaning helpers for the SalesClean report generator.

The raw CSV mixes capitalisation, padding spaces and a price written as
"EGP 220", so every row is cleaned before it is validated. The raw file is
never modified: cleaning returns new dictionaries.
"""

TEXT_FIELDS = ("transaction_id", "date", "customer_name", "city", "product", "status")


def clean_price_text(value):
    """Remove the currency word EGP and every space from a price string."""
    text = "" if value is None else str(value)
    return text.replace("EGP", "").replace(" ", "")


def clean_row(raw_row):
    """Return a cleaned copy of one CSV row.

    Text fields are stripped, customer_name and city are title-cased,
    status is lower-cased and unit_price becomes numeric-ready text.
    """
    row = {field: (raw_row.get(field) or "").strip() for field in TEXT_FIELDS}
    row["customer_name"] = row["customer_name"].title()
    row["city"] = row["city"].title()
    row["status"] = row["status"].lower()
    row["quantity"] = (raw_row.get("quantity") or "").strip()
    row["unit_price"] = clean_price_text(raw_row.get("unit_price"))
    return row
